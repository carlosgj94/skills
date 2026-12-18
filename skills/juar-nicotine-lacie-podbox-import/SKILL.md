---
name: juar-nicotine-lacie-podbox-import
description: Run Juar's personal Nicotine+ album import on his Ubuntu desktop, with his LaCie Rockbox Music library and PodBox iPod Classic as destinations. Use for his usual new-music workflow, including release tags, 320×320 artwork, duplicate checks, and verified transfers and cleanup.
---

# Juar’s Nicotine+ Imports for LaCie and PodBox

This workflow uses Juar’s device identities, folder layout, and audio and cover preferences. Use the actual device identities and paths in the current setup.

For a normal new batch, prepare once, publish to LaCie, copy the verified albums to the iPod, then clear the completed batch from Nicotine+. Follow current instructions if they change this scope. For an inspection request, only inspect.

## Find the active batch and both devices

- Resolve the current Nicotine+ downloads path from Snap settings. The usual path is `~/snap/nicotine-plus/current/.local/share/nicotine/downloads`. Resolve the revision once. Skip incomplete transfers, old revisions, symlinks, and unrelated downloads. Check again for arrivals before finishing.
- Use `lsblk -f` and `findmnt -T` to identify the mounted volumes and verify free space. Past identities are LaCie exFAT UUID `0058-9149` at `/run/media/juar/LaCie/Rockbox Music` and iPod FAT32 UUID `B3A7-0ED3` at `/run/media/juar/IPOD/Music`. Confirm the latter's sibling `.rockbox/rockbox-info.txt` identifies `ipod6g`. Recheck identity before writes and cleanup. Resolve any changed mount by actual device identity. Never create a missing mount point as a destination.
- Work in a fresh private directory under `~/.cache`. Do not store reports or extra copies on LaCie. Ignore the MP3 mirror. Preserve the existing library, iPod paths, ratings, playlists, database, firmware and settings.
- Snapshot the selected files before work, including their relative paths, device, inode, size, nanosecond mtime and SHA-256. Include album sidecars so cleanup can target exactly this batch. Leave originals intact during staging.

## Audit and select recordings

Use the bundled read-only tools with Python 3.11+, Mutagen, Pillow and FFmpeg with Chromaprint. Check the existing interpreter at `~/Documents/ipod-nano3-library-20260927/venv/bin/python`. Substitute the resolved skill directory, interpreter, paths and work directory in these commands.

```bash
"$PY" -B "$SK/scripts/audit.py" "$DL" > "$WORK/input.json"
"$PY" -B "$SK/scripts/compare_audio.py" "$DL" "$LA" > "$WORK/matches.json"
"$PY" -B "$SK/scripts/audit.py" --prepared "$WORK/stage" > "$WORK/prepared.json"
```

- Run the third command after staging. Inspect the JSON even on a nonzero exit. The audit decodes every recognized track, verifies available native FLAC checksums and sample counts, and records PCM hashes. Inspect unrecognized files in `other` and check questionable containers with ffprobe. Distinguish embedded artwork from moving video. Quarantine failures by leaving their source in place.
- Compare incoming recordings both within the batch and against LaCie. Check the iPod separately if the two existing inventories differ. The comparison script suggests matches by tags, ISRC, nonzero FLAC MD5 and 50-second acoustic fingerprints. A missing checksum is unknown. Confirm ambiguous matches with full decodes, aligned audio, duration and release details. Keep live versions, edits, remasters and distinct performances separate. A common title or opening alone cannot justify removal.
- Keep the intact, complete, best-sounding device-friendly copy. Prefer native lossless over a lossy copy and existing known-good files for ties. Verify any duplicate retained on both destinations before clearing its source. For a clear upgrade authorized by the user, preserve the old file locally until its replacement verifies on both devices. Avoid unrelated library changes.

## Prepare each album

1. Check the exact release and all discs against artist or label tracklists, Bandcamp, MusicBrainz or equivalent. Check sequence, durations, titles, artist, album artist, date, genre, totals, guest spellings and accents. Keep a consistent album artist. Include credited guests in the displayed title when useful, distinguish co-billing from features, and preserve meaningful performer, composer, ISRC, MusicBrainz and ReplayGain tags. Skip downloader advertising, lyrics and text files. Report missing tracks and uncertain matches.
2. Compare duration, sample rate, bit depth, channel count, size and bitrate against working LaCie tracks. Typical stereo files are 16- or 24-bit at 44.1 or 48 kHz. Keep good FLAC audio unchanged and avoid re-encoding good MP3. Flag weak lossy sources and suspect upconversions. FLAC bitrate varies with content. No arbitrary per-song size limit. Preserve playable high-quality AAC or Opus when allowed. Convert other lossless codecs to FLAC without upsampling. A lossy source gains no quality in FLAC.
3. For high-rate sources, keep 24-bit precision and resample 96/192 to 48 kHz or 88.2/176.4 to 44.1 kHz with SoXR. Select the intended audio stream. Check duration, sample count, levels and clipping. For example, use the following for 24-bit/96 kHz input, then restore reviewed tags and artwork.

```bash
ffmpeg -nostdin -v error -xerror -n -i "$SOURCE" -map 0:a:0 -map_metadata -1 \
  -af 'aresample=48000:resampler=soxr:precision=28:osf=s32:output_sample_bits=24:dither_method=triangular' \
  -c:a flac -sample_fmt s32 -bits_per_raw_sample 24 -compression_level 7 "$STAGED"
```

4. Inspect both loose and embedded artwork. Prefer the correct high-quality album front. For missing or incorrect art, find the actual release cover online from an artist or label and verify it visually. Use a single 320×320 RGB baseline JPEG, retaining proportions and padding non-square art. Save identical bytes to `cover.jpg` and one embedded front cover per track where supported. Replace oversized pictures and avoid residual multi-megabyte padding. Use Mutagen FLAC picture type 3, 24-bit depth, image/jpeg, and modest padding. Check MP3 APIC and MP4 covr separately.

```bash
ffmpeg -nostdin -v error -n -i "$FRONT" -map 0:v:0 -frames:v 1 \
  -vf 'scale=320:320:force_original_aspect_ratio=decrease:force_divisible_by=2:flags=lanczos,pad=320:320:(ow-iw)/2:(oh-ih)/2,setsar=1' \
  -c:v mjpeg -q:v 2 -pix_fmt yuvj420p -threads 1 -f image2 -update 1 "$ALBUM_DIR/cover.jpg"
```

5. Check every staged file with the prepared audit. Verify tag values and totals against the release. Match PCM hashes for unchanged streams and check new lossless encodes by full decode. Confirm there is exactly one selected copy per recording.

## Copy, verify and clean up

- Use the existing library organization. Default to `Artist - Album/` on LaCie and `Artist/Album/` on the iPod. Keep track numbers in filenames and handle separate discs. Preserve Unicode, remove FAT-forbidden characters from paths only, and check path length, case collisions and existing destinations. Shorten filenames before titles.
- Transfer one album at a time to a unique temporary directory on the destination volume. Use exclusive creation, flush and sync, then read back every file including cover.jpg. Compare byte counts and SHA-256 against staging. Publish verified directories by same-volume rename without overwriting existing folders. For a partial album, verify and add only missing or approved files. Copy to the iPod from verified LaCie files. Reconcile both file lists, check album counts, and count all music files on each volume. Never use a whole-library delete or mirror command.
- Log progress in the local working directory per album. After an interrupted transfer, verify the mounted device and compare files in the exact temporary directory to the manifest. Reuse matching files, resume a partial file only after confirming its prefix, then read back the whole album before publishing.
- For the usual import, clean up the entire verified Nicotine+ batch including superseded high-resolution originals, redundant copies and album sidecars. Match every original to the initial snapshot again immediately before cleanup. Delete only unchanged regular files in completed albums with verified counterparts on both devices. Remove only emptied processed subdirectories. Keep changed files, new arrivals, incomplete albums and unverified originals. If a device is absent, do the safe independent work and preserve the source until the requested copies verify.
- Sync and safely unmount only the iPod after completing its transfer unless asked to leave it mounted. Confirm unmount. Leave LaCie mounted. Remove scratch copies after verification.
- Report new songs and albums, conversions, cover and credit fixes, quality warnings, duplicates, library totals, cleanup and safe-disconnect status. Separate file verification from on-device playback and indexing. For this PodBox version, point to [Settings → Library → Maintenance](https://github.com/anthonyfletcher/podbox/blob/46e6f41d1cfb50f8c6d2fa22a80a9f3408b0c12e/docs/podbox/settings-guide.md#library--maintenance). Use Update Database if tracks are missing and Update Sound Analysis on a charger for the Playlist Engine. Leave the existing database intact.
