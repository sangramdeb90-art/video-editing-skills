---
name: 091-caption-3d-extruded-pop
description: "Skill 091: Chunky 3D extruded words (white face, dark side, thick outline) that spring in word-by-word on the voice; keywords flip to yellow. Use when the user says skill 091, 'caption-3d-extruded-pop', or asks to 3d captions, extruded captions, pop captions."
id: "091"
category: reel
roll_type: captions
dependencies: ["ffmpeg", "Pillow"]
trigger_keywords: ["3d captions", "extruded captions", "pop captions"]
---

# 091 · Caption 3D Extruded Pop

**short-form reel (9:16)** · captions · pipeline stage 86 · output: video

## Purpose & visual effect
Chunky 3D extruded words (white face, dark side, thick outline) that spring in word-by-word on the voice; keywords flip to yellow.

## When to use
Default high-energy reel captions: fitness, Hinglish talking reels, tips.

## When to skip
Calm/luxury content (use 106/149).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_091.mp4` next to the input (reports/data go in `<video>_work/`). Needs word timings: run skill 009 (or 010/011) first.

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
- By number: "Apply skill 091"
- With overrides: "Apply skill 091 with font="
- Example: "Apply skill 091 with hl=#FFCD28 size=1.1"
- In a recipe: "Edit this video using skills 004, 015, 091" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Hinglish Fitness Myth-Busting Reel, High-Retention Instagram Reel, My Hinglish Fitness Reel (clean, voice untouched), Format 1 · Mono Gold Depth (B&W + 3D text behind you)

