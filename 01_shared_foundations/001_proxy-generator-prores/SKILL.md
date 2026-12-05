---
name: 001-proxy-generator-prores
description: "Skill 001: Makes a light ProRes Proxy (or H.264) edit copy of a heavy 4K/10-bit file, with the same timeline, plus a proxies.json map back to the master. Use when the user says skill 001, 'proxy-generator-prores', or asks to proxy, make proxies, too slow to edit, relink to 4k."
id: "001"
category: shared
roll_type: A-roll
dependencies: ["ffmpeg"]
trigger_keywords: ["proxy", "make proxies", "too slow to edit", "relink to 4k"]
---

# 001 · Proxy Generator Prores

**shared foundation** · A-roll (the speaker) · pipeline stage 10 · output: file

## Purpose & visual effect
Makes a light ProRes Proxy (or H.264) edit copy of a heavy 4K/10-bit file, with the same timeline, plus a proxies.json map back to the master. With relink=<cuts.json> it re-renders an edit made on the proxy from the 4K master.

## When to use
Any 4K, 10-bit, HEVC or long file that stutters while scrubbing; before running analysis-heavy skills on a laptop.

## When to skip
Already-light 1080p H.264 files, or when the final render is the only step.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_001.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `height` | `720` | proxy height in px (540, 720, 1080) |
| `codec` | `prores` | prores (ProRes 422 Proxy .mov) or h264 (.mp4) |
| `relink` | `` | path to a cuts.json (keep segments) made on the proxy -> render it from the master |

## Quick prompt usage
- By number: "Apply skill 001"
- With overrides: "Apply skill 001 with height=720"
- Example: "Apply skill 001 with height=540"
- In a recipe: "Edit this video using skills 001, 004, 015" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

