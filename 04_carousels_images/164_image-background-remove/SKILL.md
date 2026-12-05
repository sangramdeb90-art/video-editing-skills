---
name: 164-image-background-remove
description: "Skill 164: Removes the background around people (AI segmentation) -> transparent PNG, or puts them on a new background (colour, image, blur, gradient) with an optional white sticker outline. Use when the user says skill 164, 'image-background-remove', or asks to remove background, cutout, transparent png, sticker."
id: "164"
category: carousel
roll_type: image
dependencies: ["ffmpeg"]
trigger_keywords: ["remove background", "cutout", "transparent png", "sticker"]
---

# 164 · Image Background Remove

**carousel & image (photos/slides)** · photo editing · pipeline stage 24 · output: image

## Purpose & visual effect
Removes the background around people (AI segmentation) -> transparent PNG, or puts them on a new background (colour, image, blur, gradient) with an optional white sticker outline.

## When to use
Thumbnails, product-with-you shots, carousel cut-outs, stickers.

## When to skip
Objects without people (the model is person-only).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_164.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.
Inputs: photo or folder

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `bg` | `none` | none (transparent), #colour, image path, blur or gradient |
| `outline` | `0` | white sticker outline px (0 = none) |
| `feather` | `2` | edge softness px |

## Quick prompt usage
- By number: "Apply skill 164"
- With overrides: "Apply skill 164 with bg=none"
- Example: "Apply skill 164 to me.jpg with outline=14"
- In a recipe: "Edit this video using skills 004, 015, 164" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

