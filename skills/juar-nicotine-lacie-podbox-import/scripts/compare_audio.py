#!/usr/bin/env python3
"""Read-only cross-library duplicate candidates. Never moves or discards files."""

import argparse
import concurrent.futures
import json
import subprocess
import unicodedata
from pathlib import Path

import mutagen

AUDIO = {
    ".flac",
    ".mp3",
    ".ogg",
    ".oga",
    ".wav",
    ".mp4",
    ".m4a",
    ".aif",
    ".aiff",
    ".opus",
    ".alac",
    ".wma",
    ".ape",
    ".wv",
    ".aac",
    ".mpc",
}


def norm(s):
    return "".join(x for x in unicodedata.normalize("NFKD", s.casefold()) if x.isalnum())


def inspect(path):
    t = mutagen.File(path, easy=True)
    if t is None or t.info.length <= 0:
        raise ValueError(f"No decodable duration in {path}")
    md5 = getattr(t.info, "md5_signature", 0)

    def tag(k):
        a = t.get(k, [])
        return str(a[0]) if a else ""

    return {
        "path": str(path),
        "artist": tag("artist"),
        "album": tag("album"),
        "title": tag("title"),
        "isrc": tag("isrc"),
        "seconds": round(t.info.length, 3),
        "md5": f"{md5:032x}" if md5 else None,
        "rate": getattr(t.info, "sample_rate", None),
        "bits": getattr(t.info, "bits_per_sample", None),
        "channels": t.info.channels,
        "size": path.stat().st_size,
    }


def fingerprint(row):
    # Chromaprint is for identifying candidates across encodings and tag changes.
    cmd = [
        "ffmpeg",
        "-nostdin",
        "-v",
        "error",
        "-xerror",
        "-threads",
        "1",
        "-i",
        row["path"],
        "-map",
        "0:a:0",
        "-t",
        "50",
        "-ac",
        "1",
        "-ar",
        "11025",
        "-f",
        "chromaprint",
        "-fp_format",
        "raw",
        "-",
    ]
    result = subprocess.run(cmd, capture_output=True, timeout=100, check=False)
    if result.returncode:
        raise ValueError((row["path"], result.stderr[:400]))
    return result.stdout


def likeness(a, b):
    # A shift of +/-~2s tolerates different lead-ins. Short or silent clips need review.
    if min(len(a), len(b)) < 128:
        return None
    best = 0
    for shift in range(-64, 65, 4):
        ai = max(shift, 0)
        bi = max(-shift, 0)
        n = min(len(a) - ai, len(b) - bi)
        if n < 128:
            continue
        x = int.from_bytes(a[ai : ai + n], "little") ^ int.from_bytes(b[bi : bi + n], "little")
        best = max(best, 1 - x.bit_count() / (n * 8))
    return round(best, 3)


def collect(root):
    root = root.resolve(strict=True)
    if not root.is_dir():
        raise ValueError(root)
    return [
        inspect(f)
        for f in sorted(root.rglob("*"))
        if f.suffix.lower() in AUDIO
        and not f.name.startswith("._")
        and f.is_file()
        and not f.is_symlink()
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("incoming", type=Path)
    parser.add_argument("library", type=Path)
    parser.add_argument("--jobs", type=int, default=3)
    args = parser.parse_args()
    if args.jobs < 1:
        parser.error("Jobs must be positive")
    new = collect(args.incoming)
    old = collect(args.library)
    if not new:
        raise ValueError("Incoming folder contains no recognised audio")
    pairs = []
    required = set()
    rows = new + old
    for i, a in enumerate(new):
        for j in range(i + 1, len(rows)):
            b = rows[j]
            why = []
            if (
                a["md5"]
                and a["md5"] == b["md5"]
                and all(a[k] == b[k] for k in ("rate", "bits", "channels"))
            ):
                why.append("FLAC audio MD5")
            if a["isrc"] and norm(a["isrc"]) == norm(b["isrc"]):
                why.append("ISRC")
            if (
                a["title"]
                and a["artist"]
                and all(norm(a[k]) == norm(b[k]) for k in ("title", "artist"))
            ):
                why.append("artist + title")
            if why or abs(a["seconds"] - b["seconds"]) <= max(4, a["seconds"] * 0.025):
                pairs.append((i, j, why))
                required.update([i, j])
    ids = sorted(required)
    with concurrent.futures.ThreadPoolExecutor(args.jobs) as pool:
        fps = dict(zip(ids, pool.map(fingerprint, [rows[i] for i in ids])))
    hits = []
    for i, j, why in pairs:
        score = likeness(fps[i], fps[j])
        if score and score >= 0.72:
            why.append("acoustic")
        if why:
            hits.append(
                {"a": rows[i]["path"], "b": rows[j]["path"], "reasons": why, "similarity": score}
            )
    print(
        json.dumps(
            {
                "incoming": len(new),
                "library": len(old),
                "fingerprints": len(fps),
                "compared_pairs": len(pairs),
                "candidates": hits,
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
