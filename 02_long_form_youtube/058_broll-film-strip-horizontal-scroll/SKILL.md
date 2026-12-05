---
name: 058-broll-film-strip-horizontal-scroll
description: "Skill 058: Several B-roll clips play inside the frames of a film strip (sprocket holes and all) that scrolls smoothly sideways. Use when the user says skill 058, 'broll-film-strip-horizontal-scroll', or asks to film strip, film reel, scrolling clips."
id: "058"
category: long-form
roll_type: B-roll
dependencies: ["ffmpeg"]
trigger_keywords: ["film strip", "film reel", "scrolling clips"]
---

# 058 · Broll Film Strip Horizontal Scroll

**long-form YouTube (16:9)** · B-roll (cutaways) · pipeline stage 70 · output: video

## Purpose & visual effect
Several B-roll clips play inside the frames of a film strip (sprocket holes and all) that scrolls smoothly sideways.

## When to use
Recaps, "my week in clips", nostalgic travel/vlog transitions.

## When to skip
When any single clip must be seen clearly.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_058.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `clips` | `` | clips/images with | (3-8) |
| `start` | `0.0` | start (s/word) |
| `dur` | `5.0` | length (s) |
| `speed` | `0.18` | scroll speed (screens per second) |

## Quick prompt usage
- By number: "Apply skill 058"
- With overrides: "Apply skill 058 with clips="
- Example: "Apply skill 058 with clips=a.mp4|b.mp4|c.mp4|d.mp4"
- In a recipe: "Edit this video using skills 004, 015, 058" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

