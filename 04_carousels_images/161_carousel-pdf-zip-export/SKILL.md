---
name: 161-carousel-pdf-zip-export
description: "Skill 161: Exports a folder of slides as a LinkedIn-ready PDF carousel and a ZIP for Instagram, sorted by name, all resized to 1080x1350. Use when the user says skill 161, 'carousel-pdf-zip-export', or asks to carousel pdf, linkedin carousel, export slides."
id: "161"
category: carousel
roll_type: export
dependencies: ["ffmpeg"]
trigger_keywords: ["carousel pdf", "linkedin carousel", "export slides"]
---

# 161 · Carousel Pdf Zip Export

**carousel & image (photos/slides)** · export · pipeline stage 99 · output: file

## Purpose & visual effect
Exports a folder of slides as a LinkedIn-ready PDF carousel and a ZIP for Instagram, sorted by name, all resized to 1080x1350.

## When to use
After 151-160, to post the same carousel on LinkedIn and Instagram.

## When to skip
—

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_161.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.
Inputs: a folder of slide images

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `pdf` | `True` | make a PDF |
| `zip` | `True` | make a ZIP |
| `size` | `1080x1350` | slide size WxH |

## Quick prompt usage
- By number: "Apply skill 161"
- With overrides: "Apply skill 161 with pdf=True"
- Example: "Apply skill 161 to video_151_slides/"
- In a recipe: "Edit this video using skills 004, 015, 161" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Reel -> Instagram Carousel, Tips Carousel from a Script

