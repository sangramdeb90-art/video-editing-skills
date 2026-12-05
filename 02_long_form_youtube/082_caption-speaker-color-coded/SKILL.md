---
name: 082-caption-speaker-color-coded
description: "Skill 082: Each speaker's captions in their own subtle colour (and optional name prefix), from the speaker labels of skill 012. Use when the user says skill 082, 'caption-speaker-color-coded', or asks to speaker colors, podcast captions, who is talking captions."
id: "082"
category: long-form
roll_type: graphics
dependencies: ["ffmpeg"]
trigger_keywords: ["speaker colors", "podcast captions", "who is talking captions"]
---

# 082 · Caption Speaker Color Coded

**long-form YouTube (16:9)** · graphics · pipeline stage 85 · output: video

## Purpose & visual effect
Each speaker's captions in their own subtle colour (and optional name prefix), from the speaker labels of skill 012.

## When to use
Podcasts, interviews, two-person conversations.

## When to skip
Solo videos.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_082.mp4` next to the input (reports/data go in `<video>_work/`). Needs word timings: run skill 009 (or 010/011) first.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `font` | `` | font (default: theme / Inter Bold; Poppins for Devanagari) |
| `size` | `1.0` | text size multiplier |
| `y` | `92.0` | caption baseline, % from the top |
| `colors` | `#FFFFFF|#FFE08A|#9FD8FF|#B8F5C8` | colours per speaker with | |
| `names` | `` | names per speaker with | (optional prefix) |

## Quick prompt usage
- By number: "Apply skill 082"
- With overrides: "Apply skill 082 with font="
- Example: "Apply skill 082 with names=Host|Guest"
- In a recipe: "Edit this video using skills 004, 015, 082" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Podcast / Interview (2 people)

