---
name: 099-caption-hormozi-high-contrast-punch
description: "Skill 099: Hormozi-style: heavy uppercase, 1-3 words at a time, thick black outline, keywords in yellow/green, slight pop on each line. Use when the user says skill 099, 'caption-hormozi-high-contrast-punch', or asks to hormozi captions, alex hormozi, bold captions."
id: "099"
category: reel
roll_type: captions
dependencies: ["ffmpeg", "Pillow", "libass"]
trigger_keywords: ["hormozi captions", "alex hormozi", "bold captions"]
---

# 099 · Caption Hormozi High Contrast Punch

**short-form reel (9:16)** · captions · pipeline stage 86 · output: video

## Purpose & visual effect
Hormozi-style: heavy uppercase, 1-3 words at a time, thick black outline, keywords in yellow/green, slight pop on each line.

## When to use
Business, motivation, advice reels; maximum retention.

## When to skip
Aesthetic/calm content.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_099.mp4` next to the input (reports/data go in `<video>_work/`). Needs word timings: run skill 009 (or 010/011) first.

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
- By number: "Apply skill 099"
- With overrides: "Apply skill 099 with font="
- Example: "Apply skill 099 with hl=#00FF66"
- In a recipe: "Edit this video using skills 004, 015, 099" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Car Review & Telemetry Reel, Long Video -> Shorts

