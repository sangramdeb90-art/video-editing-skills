---
name: 147-reel-font-bold-viral-impact
description: "Skill 147: Sets the reel typography to the bold viral look: Anton/Montserrat Black titles and captions, yellow accent (Clash Display if you pass your own font_file). Use when the user says skill 147, 'reel-font-bold-viral-impact', or asks to bold fonts, viral font, impact font."
id: "147"
category: reel
roll_type: graphics
dependencies: ["ffmpeg"]
trigger_keywords: ["bold fonts", "viral font", "impact font"]
---

# 147 · Reel Font Bold Viral Impact

**short-form reel (9:16)** · graphics · pipeline stage 1 · output: file

## Purpose & visual effect
Sets the reel typography to the bold viral look: Anton/Montserrat Black titles and captions, yellow accent (Clash Display if you pass your own font_file). Writes theme.json for all graphics/caption skills.

## When to use
Motivation, gym, business, hype reels. Run first.

## When to skip
Aesthetic/luxury content.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_147.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `accent` | `` | override the accent colour |
| `font_file` | `` | your own licensed .ttf/.otf for titles (e.g. ClashDisplay-Bold.otf) |

## Quick prompt usage
- By number: "Apply skill 147"
- With overrides: "Apply skill 147 with accent="
- Example: "Apply skill 147 with font_file=~/Fonts/ClashDisplay-Bold.otf"
- In a recipe: "Edit this video using skills 004, 015, 147" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Format 1 · Mono Gold Depth (B&W + 3D text behind you)

