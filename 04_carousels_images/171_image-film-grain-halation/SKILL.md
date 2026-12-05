---
name: 171-image-film-grain-halation
description: "Skill 171: Film look for photos: red-orange halation around highlights, soft bloom, fine grain and a faint vignette. Use when the user says skill 171, 'image-film-grain-halation', or asks to film look photo, grain, halation photo, analog."
id: "171"
category: carousel
roll_type: image
dependencies: ["ffmpeg"]
trigger_keywords: ["film look photo", "grain", "halation photo", "analog"]
---

# 171 · Image Film Grain Halation

**carousel & image (photos/slides)** · photo editing · pipeline stage 27 · output: image

## Purpose & visual effect
Film look for photos: red-orange halation around highlights, soft bloom, fine grain and a faint vignette.

## When to use
Aesthetic posts, travel photos, matching the reel 144/025 look.

## When to skip
Product/catalogue photos.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_171.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.
Inputs: photo or folder

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `grain` | `14` | grain amount |
| `halation` | `0.4` | halation 0-1 |
| `vignette` | `0.25` | vignette 0-1 |

## Quick prompt usage
- By number: "Apply skill 171"
- With overrides: "Apply skill 171 with grain=14"
- Example: "Apply skill 171 to photos/ with grain=20"
- In a recipe: "Edit this video using skills 004, 015, 171" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

