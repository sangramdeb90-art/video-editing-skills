---
name: 005-filler-word-remover
description: "Skill 005: Finds 'um', 'uh', 'erm', stutters ('I I think') and false starts in the transcript and cuts them out with tiny crossfades. Use when the user says skill 005, 'filler-word-remover', or asks to remove ums, filler words, stutters, false starts."
id: "005"
category: shared
roll_type: audio
dependencies: ["ffmpeg"]
trigger_keywords: ["remove ums", "filler words", "stutters", "false starts"]
---

# 005 · Filler Word Remover

**shared foundation** · audio · pipeline stage 31 · output: video

## Purpose & visual effect
Finds "um", "uh", "erm", stutters ("I I think") and false starts in the transcript and cuts them out with tiny crossfades.

## When to use
Talking videos where fillers slow the pace; after 009/010 word timestamps.

## When to skip
Casual vlogs where fillers are part of the personality; when word timings are rough (check a few first).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_005.mp4` next to the input (reports/data go in `<video>_work/`). Needs word timings: run skill 009 (or 010/011) first.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `extra` | `` | more filler words to remove, joined with | |
| `soft` | `False` | also remove soft Hinglish fillers (matlab, basically, toh) when followed by a pause |
| `pad_ms` | `30` | extra margin around each cut (ms) |
| `dry_run` | `False` | only list what would be cut |

## Quick prompt usage
- By number: "Apply skill 005"
- With overrides: "Apply skill 005 with extra="
- Example: "Apply skill 005 with soft=true"
- In a recipe: "Edit this video using skills 004, 005, 015" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Long-Form Science-Backed YouTube

