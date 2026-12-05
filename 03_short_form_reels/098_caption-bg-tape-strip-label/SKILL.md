---
name: 098-caption-bg-tape-strip-label
description: "Skill 098: Keywords printed on a slightly rotated strip of yellow tape (label-maker look); other words plain uppercase. Use when the user says skill 098, 'caption-bg-tape-strip-label', or asks to tape captions, label captions, sticker captions."
id: "098"
category: reel
roll_type: captions
dependencies: ["ffmpeg", "Pillow"]
trigger_keywords: ["tape captions", "label captions", "sticker captions"]
---

# 098 · Caption Bg Tape Strip Label

**short-form reel (9:16)** · captions · pipeline stage 86 · output: video

## Purpose & visual effect
Keywords printed on a slightly rotated strip of yellow tape (label-maker look); other words plain uppercase.

## When to use
DIY, hacks, lists, "rules" reels.

## When to skip
Emotional/storytelling content.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_098.mp4` next to the input (reports/data go in `<video>_work/`). Needs word timings: run skill 009 (or 010/011) first.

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
- By number: "Apply skill 098"
- With overrides: "Apply skill 098 with font="
- Example: "Apply skill 098 with hl=#FFD60A"
- In a recipe: "Edit this video using skills 004, 015, 098" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

