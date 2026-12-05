---
name: 092-caption-3d-perspective-tilt-track
description: "Skill 092: Extruded 3D captions on a tilted plane that drifts with the speaker's face, so the words feel placed in the scene. Use when the user says skill 092, 'caption-3d-perspective-tilt-track', or asks to tilted captions, perspective captions, tracking captions."
id: "092"
category: reel
roll_type: captions
dependencies: ["ffmpeg", "Pillow"]
trigger_keywords: ["tilted captions", "perspective captions", "tracking captions"]
---

# 092 · Caption 3D Perspective Tilt Track

**short-form reel (9:16)** · captions · pipeline stage 86 · output: video

## Purpose & visual effect
Extruded 3D captions on a tilted plane that drifts with the speaker's face, so the words feel placed in the scene.

## When to use
Walk-and-talk, handheld selfie reels, when you want depth.

## When to skip
Locked-off tripod shots with a lot of text (harder to read).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_092.mp4` next to the input (reports/data go in `<video>_work/`). Needs word timings: run skill 009 (or 010/011) first.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `font` | `` | font (default per style; theme caption_font if set by 147-149) |
| `size` | `1.0` | text size multiplier |
| `y` | `` | vertical position, % from the top (default: theme caption_y from 105, else ~73%) |
| `hl` | `` | highlight colour (default per style) |
| `keywords` | `` | extra words to highlight, comma separated |
| `max_words` | `` | words per line (default 2-4) |
| `upper` | `` | force UPPERCASE (true/false) |

## Quick prompt usage
- By number: "Apply skill 092"
- With overrides: "Apply skill 092 with font="
- Example: "Apply skill 092"
- In a recipe: "Edit this video using skills 004, 015, 092" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

