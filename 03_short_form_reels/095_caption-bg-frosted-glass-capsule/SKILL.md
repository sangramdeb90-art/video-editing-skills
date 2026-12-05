---
name: 095-caption-bg-frosted-glass-capsule
description: "Skill 095: Each line sits on a frosted-glass capsule that blurs the video behind it, active word in the accent colour. Use when the user says skill 095, 'caption-bg-frosted-glass-capsule', or asks to glass captions, frosted captions, blur box captions."
id: "095"
category: reel
roll_type: captions
dependencies: ["ffmpeg", "Pillow"]
trigger_keywords: ["glass captions", "frosted captions", "blur box captions"]
---

# 095 · Caption Bg Frosted Glass Capsule

**short-form reel (9:16)** · captions · pipeline stage 86 · output: video

## Purpose & visual effect
Each line sits on a frosted-glass capsule that blurs the video behind it, active word in the accent colour.

## When to use
Busy or bright backgrounds, aesthetic/lifestyle reels.

## When to skip
Dark minimal footage (a plain style reads better).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_095.mp4` next to the input (reports/data go in `<video>_work/`). Needs word timings: run skill 009 (or 010/011) first.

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
- By number: "Apply skill 095"
- With overrides: "Apply skill 095 with font="
- Example: "Apply skill 095"
- In a recipe: "Edit this video using skills 004, 015, 095" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

