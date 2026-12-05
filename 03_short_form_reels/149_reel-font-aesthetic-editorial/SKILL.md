---
name: 149-reel-font-aesthetic-editorial
description: "Skill 149: Sets the reel typography to aesthetic editorial: Instrument Serif titles + Geist captions, warm beige accent. Use when the user says skill 149, 'reel-font-aesthetic-editorial', or asks to aesthetic font, serif font, editorial font."
id: "149"
category: reel
roll_type: graphics
dependencies: ["ffmpeg"]
trigger_keywords: ["aesthetic font", "serif font", "editorial font"]
---

# 149 · Reel Font Aesthetic Editorial

**short-form reel (9:16)** · graphics · pipeline stage 1 · output: file

## Purpose & visual effect
Sets the reel typography to aesthetic editorial: Instrument Serif titles + Geist captions, warm beige accent.

## When to use
Lifestyle, fashion, wellness, food, travel reels.

## When to skip
Hype content.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_149.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `accent` | `` | override the accent colour |
| `font_file` | `` | your own licensed .ttf/.otf for titles (e.g. ClashDisplay-Bold.otf) |

## Quick prompt usage
- By number: "Apply skill 149"
- With overrides: "Apply skill 149 with accent="
- Example: "Apply skill 149"
- In a recipe: "Edit this video using skills 004, 015, 149" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

