---
name: 080-caption-youtube-burned-translucent-box
description: "Skill 080: Burned-in captions in clean white text inside a ~60% dark rounded box, bottom centre: readable on any background. Use when the user says skill 080, 'caption-youtube-burned-translucent-box', or asks to burn captions, subtitles with box, captions with background."
id: "080"
category: long-form
roll_type: graphics
dependencies: ["ffmpeg"]
trigger_keywords: ["burn captions", "subtitles with box", "captions with background"]
---

# 080 · Caption Youtube Burned Translucent Box

**long-form YouTube (16:9)** · graphics · pipeline stage 85 · output: video

## Purpose & visual effect
Burned-in captions in clean white text inside a ~60% dark rounded box, bottom centre: readable on any background.

## When to use
Long-form for platforms without CC upload, or when you want captions always on.

## When to skip
When you upload an SRT (079) instead.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_080.mp4` next to the input (reports/data go in `<video>_work/`). Needs word timings: run skill 009 (or 010/011) first.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `font` | `` | font (default: theme / Inter Bold; Poppins for Devanagari) |
| `size` | `1.0` | text size multiplier |
| `y` | `92.0` | caption baseline, % from the top |
| `box_alpha` | `0.6` | box darkness 0-1 |
| `radius` | `14` | box corner radius px |

## Quick prompt usage
- By number: "Apply skill 080"
- With overrides: "Apply skill 080 with font="
- Example: "Apply skill 080 with box_alpha=0.7"
- In a recipe: "Edit this video using skills 004, 015, 080" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: YouTube Fitness / Car Deep-Dive (16:9)

