---
name: 173-reel-black-white-mono-grade
description: "Skill 173: Full black-and-white grade for the whole reel: luminance-weighted mono, adjustable contrast and crushed blacks, optional warm/cool tint, film grain and vignette. Use when the user says skill 173, 'reel-black-white-mono-grade', or asks to black and white, b&w, monochrome, mono grade."
id: "173"
category: reel
roll_type: grade
dependencies: ["ffmpeg"]
trigger_keywords: ["black and white", "b&w", "monochrome", "mono grade", "grayscale"]
---

# 173 · Reel Black White Mono Grade

**short-form reel (9:16)** · grade · pipeline stage 52 · output: video

## Purpose & visual effect
Full black-and-white grade for the whole reel: luminance-weighted mono, adjustable contrast and crushed blacks, optional warm/cool tint, film grain and vignette. Captions and graphics added later stay in colour.

## When to use
Moody, motivational, gym and storytelling reels; the base of "B&W footage + yellow/white text" formats.

## When to skip
Food, travel and product reels where colour sells the shot.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_173.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `contrast` | `1.25` | contrast 0.8-1.8 |
| `brightness` | `0.0` | brightness -0.2..0.2 |
| `tone` | `neutral` | neutral, warm (sepia hint) or cool (blue hint) |
| `grain` | `0.12` | film grain 0-0.5 |
| `vignette` | `0.2` | edge darkening 0-0.6 |
| `sharpen` | `0.4` | sharpening 0-1.5 |

## Quick prompt usage
- By number: "Apply skill 173"
- With overrides: "Apply skill 173 with contrast=1.25"
- Example: "Apply skill 173 with contrast=1.4 grain=0.2"
- In a recipe: "Edit this video using skills 004, 015, 173" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Format 1 · Mono Gold Depth (B&W + 3D text behind you)

