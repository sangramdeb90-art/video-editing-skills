---
name: long-video-prep
description: Get a long local video (10 to 60+ minutes, too big to upload) ready for editing. Probes it, makes a light proxy and a 16 kHz audio track in a work folder. Use first whenever the user points at a long video file on their computer, or says the video is too big to upload.
---

# Long video prep

Long videos (a 20-minute 4K file is often 5 to 15 GB) are never uploaded. Everything runs on the user's own computer, on the file where it sits. This skill makes the small working files every other skill in this repo reads.

## Run
`python3 scripts/prep.py "<video>"` (absolute path, quoted). It writes `<video-name>_work/` next to the video:

| File | Used by |
|---|---|
| `probe.json` | everything: duration, size, fps, orientation, HDR flag |
| `audio.wav` | `transcribe`, `silence-trim`, `loudness` |
| `proxy.mp4` | quick check frames and previews (same timeline as the original, so every time stamp matches) |

Only `--probe` when you just need the facts. `--no-proxy` when disk space is tight.

## Rules
- Never modify, move or re-encode the original. All outputs go next to it.
- Read `probe.json` before planning: duration tells you how long renders take (roughly 0.5 to 1.5x real time at 1080p on a laptop), `hdr: true` means the final export needs `--sdr`, `orientation` decides between long-form (horizontal) and reel (vertical) styles.
- Check free disk space before a render: the output is usually 1 to 2 GB per 20 minutes at 1080p.
- Tell the user up front when a step will take more than a few minutes.

## Typical long-form pipeline (the other skills)
1. `long-video-prep` (this)
2. `transcribe`: words with timings for the whole video
3. `silence-trim`: tighten pauses and remove dead air, remaps the word timings
4. `chapters`: chapter list, title ideas, highlight picks
5. `captions-long`: SRT for YouTube, or burned-in styled captions
6. `loudness`: bring the voice to a steady level without squashing it
7. `export-presets`: final encode (YouTube 1080p/4K, archive)
8. `shorts-from-long`: vertical clips from the best moments
