---
name: 101-caption-elastic-overshoot-bounce
description: "Skill 101: Each word scales in with an elastic overshoot (120% -> 95% -> 100%) as it is spoken. Use when the user says skill 101, 'caption-elastic-overshoot-bounce', or asks to bounce captions, elastic captions, springy text."
id: "101"
category: reel
roll_type: captions
dependencies: ["ffmpeg", "Pillow", "libass"]
trigger_keywords: ["bounce captions", "elastic captions", "springy text"]
---

# 101 · Caption Elastic Overshoot Bounce

**short-form reel (9:16)** · captions · pipeline stage 86 · output: video

## Purpose & visual effect
Each word scales in with an elastic overshoot (120% -> 95% -> 100%) as it is spoken.

## When to use
Fun, playful, kids, food reels.

## When to skip
Serious/news content.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_101.mp4` next to the input (reports/data go in `<video>_work/`). Needs word timings: run skill 009 (or 010/011) first.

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
- By number: "Apply skill 101"
- With overrides: "Apply skill 101 with font="
- Example: "Apply skill 101"
- In a recipe: "Edit this video using skills 004, 015, 101" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Transformation / Photo Comparison Reel

