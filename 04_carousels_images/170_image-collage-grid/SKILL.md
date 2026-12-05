---
name: 170-image-collage-grid
description: "Skill 170: Makes a clean photo collage from a folder: auto grid (2x2, 2x3, 3x3) or a big-left mosaic, rounded tiles, even gaps, 1080x1350. Use when the user says skill 170, 'image-collage-grid', or asks to collage, photo grid, photo dump, mosaic."
id: "170"
category: carousel
roll_type: image
dependencies: ["ffmpeg"]
trigger_keywords: ["collage", "photo grid", "photo dump", "mosaic"]
---

# 170 · Image Collage Grid

**carousel & image (photos/slides)** · photo editing · pipeline stage 30 · output: image

## Purpose & visual effect
Makes a clean photo collage from a folder: auto grid (2x2, 2x3, 3x3) or a big-left mosaic, rounded tiles, even gaps, 1080x1350.

## When to use
Photo dumps, progress collages, "my week" posts, meal grids.

## When to skip
More than 9 photos (split into slides).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_170.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.
Inputs: a folder of photos

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `layout` | `auto` | auto, grid or mosaic |
| `gap` | `14` | gap px |
| `radius` | `22` | tile corner radius |
| `bg` | `#0E0E12` | background |
| `size` | `1080x1350` | output WxH |

## Quick prompt usage
- By number: "Apply skill 170"
- With overrides: "Apply skill 170 with layout=auto"
- Example: "Apply skill 170 to week_photos/ with layout=mosaic"
- In a recipe: "Edit this video using skills 004, 015, 170" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

