---
name: 106-caption-whisper-minimal-lowercase
description: "Skill 106: Small, soft, lowercase captions with gentle fades: the quiet aesthetic look. Use when the user says skill 106, 'caption-whisper-minimal-lowercase', or asks to minimal captions, lowercase captions, aesthetic captions."
id: "106"
category: reel
roll_type: captions
dependencies: ["ffmpeg", "Pillow", "libass"]
trigger_keywords: ["minimal captions", "lowercase captions", "aesthetic captions"]
---

# 106 · Caption Whisper Minimal Lowercase

**short-form reel (9:16)** · captions · pipeline stage 86 · output: video

## Purpose & visual effect
Small, soft, lowercase captions with gentle fades: the quiet aesthetic look.

## When to use
Vlogs, ASMR, aesthetic, "day in my life".

## When to skip
Hooks that must grab attention.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_106.mp4` next to the input (reports/data go in `<video>_work/`). Needs word timings: run skill 009 (or 010/011) first.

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
- By number: "Apply skill 106"
- With overrides: "Apply skill 106 with font="
- Example: "Apply skill 106 with size=0.85"
- In a recipe: "Edit this video using skills 004, 015, 106" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

