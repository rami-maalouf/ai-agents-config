---
name: raw-footage-ingest
description: Move raw recordings from Rami's DJI Pocket 4 or a specified folder to the Osama SSD or a specified destination. Verify transfers, remove matching DJI proxies, cull obvious filler, and rename and group clips before editing. Use for camera offloads, shoot imports, or organizing raw footage.
---

# Raw footage ingest

## Locate the shoot

- Default source is all camera recordings under `/Volumes/Pocket4/DCIM`, across its DJI subfolders. Include all recording dates unless the user limits the shoot or names files. Apply explicit source, date, media, and destination overrides first. Inventory the selected recordings and their sidecars. Leave camera databases, thumbnails, system folders, and unrelated files alone.
- Default destination root is `/Volumes/Osama/raw-recordings`. Check that the volume is mounted before creating any folder there. Inspect nearby folders to find an existing project or the right parent. Use `vlogs/<project>` for a vlog, `expo/<project>` for Expo shoots, or the existing category that best matches. Honor a supplied folder name or full destination. Otherwise use a concise, lowercase, hyphenated project name grounded in the request and footage. If the default footage spans clearly distinct projects, group it accordingly. Ask when the placement cannot be established, especially before combining unrelated recordings.
- State the selected source, destination, and scope before transfer. If the source is already in the requested project folder, go straight to cleanup or organization. For a transfer-only request, stop after verifying the transfer.

## Transfer originals

Pass the explicit list of selected originals to [transfer.py](scripts/transfer.py). Resolve the script path relative to this skill.

```bash
uv run --no-project python <skill-dir>/scripts/transfer.py --destination "/path/to/project" -- "/path/to/clip.MP4" "/path/to/another.MOV"
```

The helper stages each copy on the destination volume, compares its bytes with the source, and removes source files only after the full batch verifies. Use `--copy` for copy-only requests. It accepts an identical destination file on retry and stops on a conflicting one. Resolve conflicts without overwriting either copy. For more than one project folder, invoke it per destination. Preserve useful non-proxy sidecars with their media when requested or needed for the footage.

## Clean up and organize

- During cleanup, move a DJI `.LRF` proxy to macOS Trash only after checking that the same-stem full-resolution original is readable at the destination and that the durations match. Leave unmatched proxies for review. For explicit instructions to keep proxies, keep them. Trash items individually by selected path so other shoots are unaffected.
- Use the CutRoom digest or local frame sampling and transcription to check picture, audio, and neighboring clips. For a temporary digest, point it at symlinks to the selected originals in a scratch folder. Before discarding a full-resolution clip, establish why the whole recording is expendable, such as an accidental recording or a failed setup plainly covered elsewhere. Keep alternate performances, reactions, transitions, and useful behind-the-scenes footage when their value is uncertain. Move confident rejects to Trash and give Rami clip IDs, timestamps where useful, and a short reason for each unresolved call. Trim inside a clip only when requested. Preserve the untrimmed original outside the working folder and verify the replacement before using it.
- Give retained clips descriptive names based on the person, action, song, or location you can identify. Keep the source sequence prefix and extension, for example `0006-friend-sings-alexander-hamilton-on-bridge.MP4`. Create subfolders for distinct activities when they help browse the footage, for example `singing` and `finishing-lyrics`. Put setup or transition footage with the scene it supports. Honor existing links from active editing projects before changing source paths.
- Verify every expected original is either at its final path, archived for a requested trim, or in Trash by deliberate decision. Report the destination, clip counts, discarded media, and any clips that need a decision. Continue into a CutRoom edit when the user asks for one.
