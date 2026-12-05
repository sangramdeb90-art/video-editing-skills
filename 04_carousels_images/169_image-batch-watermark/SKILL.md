---
name: 169-image-batch-watermark
description: "Skill 169: Adds your handle (or logo PNG) to every image in a folder: corner, size and opacity you choose, scaled to each image. Use when the user says skill 169, 'image-batch-watermark', or asks to watermark, add handle, logo on photos."
id: "169"
category: carousel
roll_type: image
dependencies: ["ffmpeg"]
trigger_keywords: ["watermark", "add handle", "logo on photos"]
---

# 169 · Image Batch Watermark

**carousel & image (photos/slides)** · photo editing · pipeline stage 40 · output: image

## Purpose & visual effect
Adds your handle (or logo PNG) to every image in a folder: corner, size and opacity you choose, scaled to each image.

## When to use
Protecting carousels/photos before posting or sharing.

## When to skip
Images already carrying your branding.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_169.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.
Inputs: photo or folder

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `handle` | `@yourhandle` | text watermark |
| `logo` | `` | logo PNG instead of text |
| `corner` | `bottom-right` | corner or center |
| `opacity` | `0.6` | opacity 0-1 |
| `size` | `0.035` | text height as a fraction of the image height |

## Quick prompt usage
- By number: "Apply skill 169"
- With overrides: "Apply skill 169 with handle=@yourhandle"
- Example: "Apply skill 169 to slides/ with handle=@sangram.fit corner=bottom-left"
- In a recipe: "Edit this video using skills 004, 015, 169" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Reel -> Instagram Carousel, Tips Carousel from a Script

