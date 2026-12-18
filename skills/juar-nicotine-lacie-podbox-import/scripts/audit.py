#!/usr/bin/env python3
"""Read-only audio inspection, full decode and optional prepared-album checks."""

import argparse
import concurrent.futures
import hashlib
import io
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import mutagen
from compare_audio import AUDIO
from mutagen.flac import FLAC
from mutagen.mp3 import MP3
from mutagen.mp4 import MP4
from PIL import Image


def image_info(raw):
    with Image.open(io.BytesIO(raw)) as im:
        im.load()
        return {
            "width": im.width,
            "height": im.height,
            "mode": im.mode,
            "format": im.format,
            "size": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest(),
            "baseline": (
                im.format == "JPEG"
                and b"\xff\xc0" in raw
                and not im.info.get("progressive")
                and raw.count(b"\xff\xda") == 1
            ),
        }


def pictures(audio):
    if isinstance(audio, FLAC):
        return [(p.type, p.data) for p in audio.pictures]
    if isinstance(audio, MP3) and audio.tags:
        return [(p.type, p.data) for p in audio.tags.getall("APIC")]
    if isinstance(audio, MP4) and audio.tags:
        return [(3, bytes(p)) for p in audio.tags.get("covr", [])]
    return []


def decode(path, audio):
    # Compare native integer FLAC audio to the STREAMINFO checksum when present.
    check = isinstance(audio, FLAC) and audio.info.bits_per_sample in (8, 16, 24, 32)
    fmt = (
        ("s8" if audio.info.bits_per_sample == 8 else f"s{audio.info.bits_per_sample}le")
        if check
        else "s32le"
    )
    cmd = [
        "ffmpeg",
        "-nostdin",
        "-v",
        "error",
        "-xerror",
        "-err_detect",
        "explode",
        "-i",
        str(path),
        "-map",
        "0:a:0",
        "-c:a",
        "pcm_" + fmt,
        "-f",
        fmt,
        "-",
    ]
    md5 = hashlib.md5()
    sha = hashlib.sha256()
    size = 0
    with (
        tempfile.TemporaryFile() as err,
        subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=err) as proc,
    ):
        for buf in iter(lambda: proc.stdout.read(1024 * 1024), b""):
            md5.update(buf)
            sha.update(buf)
            size += len(buf)
        if proc.wait() or not size:
            err.seek(0)
            raise ValueError("Decode failed " + err.read(400).decode(errors="replace"))
    if check:
        info = audio.info
        if info.total_samples and size != info.total_samples * info.channels * (
            info.bits_per_sample // 8
        ):
            raise ValueError("Decoded length does not match STREAMINFO")
        if info.md5_signature and md5.hexdigest() != f"{info.md5_signature:032x}":
            raise ValueError("Decoded audio does not match STREAMINFO MD5")
    return {
        "pcm_format": fmt,
        "pcm_sha256": sha.hexdigest(),
        "pcm_bytes": size,
        "verified_flac_md5": bool(check and audio.info.md5_signature),
    }


def audit(path, prepared):
    row = {"path": str(path), "issues": []}
    try:
        before = path.stat()
        if path.is_symlink() or not path.is_file():
            raise ValueError("Inspect non-regular file or symlink separately")
        audio = mutagen.File(path)
        easy = mutagen.File(path, easy=True)
        if audio is None or easy is None:
            raise ValueError("Unrecognized format")
        info = audio.info
        fields = [
            "title",
            "artist",
            "albumartist",
            "album",
            "date",
            "genre",
            "tracknumber",
            "discnumber",
            "tracktotal",
            "disctotal",
            "isrc",
            "featuredartist",
        ]
        tags = {key: easy.get(key, []) for key in fields}
        rate = getattr(info, "sample_rate", None)
        seconds = info.length
        if seconds <= 0:
            raise ValueError("Invalid duration")
        with path.open("rb") as f:
            sha = hashlib.file_digest(f, "sha256").hexdigest()
        row.update(
            tags=tags,
            rate=rate,
            bits=getattr(info, "bits_per_sample", None),
            channels=info.channels,
            seconds=round(seconds, 4),
            size=before.st_size,
            kbps=round((getattr(info, "bitrate", 0) or before.st_size * 8 / seconds) / 1000),
            sha256=sha,
            mtime_ns=before.st_mtime_ns,
            dev=before.st_dev,
            ino=before.st_ino,
        )
        row.update(decode(path, audio))
        art = [dict(type=int(kind), **image_info(raw)) for kind, raw in pictures(audio)]
        row["embedded"] = art
        folder = path.parent / "cover.jpg"
        if folder.is_file() and not folder.is_symlink():
            row["folder"] = image_info(folder.read_bytes())
        if prepared:
            for field in fields[:8]:
                if not any(str(v).strip() for v in tags[field]):
                    row["issues"].append("missing " + field)
            if info.channels > 2 or (rate and rate > 48000) or (row["bits"] or 0) > 24:
                row["issues"].append("review audio parameters")
            cover = row.get("folder")
            if not cover or (cover["width"], cover["height"], cover["mode"], cover["baseline"]) != (
                320,
                320,
                "RGB",
                True,
            ):
                row["issues"].append("check cover.jpg")
            if isinstance(audio, (FLAC, MP3, MP4)) and (
                not cover
                or len(art) != 1
                or art[0]["type"] != 3
                or art[0]["sha256"] != cover["sha256"]
            ):
                row["issues"].append("check embedded front cover")
        after = path.stat()
        if any(
            getattr(before, k) != getattr(after, k)
            for k in ("st_size", "st_dev", "st_ino", "st_mtime_ns")
        ):
            raise ValueError("Input changed during inspection")
    except Exception as exc:  # noqa: BLE001 - report this track and continue inspecting the batch
        row["issues"].append(str(exc) or type(exc).__name__)
    return row


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument(
        "--prepared",
        action="store_true",
        help="Check expected tags and exact folder/embedded covers",
    )
    parser.add_argument("--jobs", type=int, default=3)
    args = parser.parse_args()
    if args.jobs < 1:
        parser.error("Jobs must be positive")
    root = args.root.resolve(strict=True)
    if not root.is_dir():
        parser.error("Expected an album or batch directory")
    paths = sorted(p for p in root.rglob("*") if p.is_file() or p.is_symlink())
    audio = [p for p in paths if p.suffix.lower() in AUDIO and not p.name.startswith("._")]
    with concurrent.futures.ThreadPoolExecutor(args.jobs) as pool:
        rows = list(pool.map(lambda p: audit(p, args.prepared), audio))
    other = sorted(str(p) for p in set(paths) - set(audio))
    issues = sum(bool(r["issues"]) for r in rows)
    print(
        json.dumps(
            {"tracks": len(rows), "flagged": issues, "files": rows, "other": other},
            ensure_ascii=False,
            indent=2,
        )
    )
    sys.exit(1 if issues or not rows else 0)


if __name__ == "__main__":
    main()
