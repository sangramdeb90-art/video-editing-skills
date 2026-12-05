---
name: 120-reel-red-rec-border-urgency-frame
description: "Skill 120: Urgency frame: a pulsing red border, a blinking REC dot, a running timecode and an optional 'LIVE'/'BREAKING' tag. Use when the user says skill 120, 'reel-red-rec-border-urgency-frame', or asks to red border, rec frame, urgency, breaking."
id: "120"
category: reel
roll_type: graphics
dependencies: ["ffmpeg"]
trigger_keywords: ["red border", "rec frame", "urgency", "breaking"]
---

# 120 · Reel Red Rec Border Urgency Frame

**short-form reel (9:16)** · graphics · pipeline stage 80 · output: video

## Purpose & visual effect
Urgency frame: a pulsing red border, a blinking REC dot, a running timecode and an optional "LIVE"/"BREAKING" tag.

## When to use
Urgent news, "stop doing this", exposés, behind-the-scenes, rants.

## When to skip
Calm/aesthetic content.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_120.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `start` | `0.0` | start |
| `end` | `` | end (default whole video) |
| `tag` | `REC` | tag text |
| `color` | `#FF2D2D` | border colour |
| `width` | `14` | border px |

## Quick prompt usage
- By number: "Apply skill 120"
- With overrides: "Apply skill 120 with start=0.0"
- Example: "Apply skill 120 with tag="BREAKING""
- In a recipe: "Edit this video using skills 004, 015, 120" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

