---
name: 152-carousel-from-video-keyframes
description: "Skill 152: Repurposes a reel/YouTube video into a carousel: picks the sharpest frame of each key sentence, crops it 4:5 around the face, and writes the sentence on it (Hinglish works) with a hook cover. Use when the user says skill 152, 'carousel-from-video-keyframes', or asks to video to carousel, repurpose reel, carousel from video."
id: "152"
category: carousel
roll_type: carousel
dependencies: ["ffmpeg"]
trigger_keywords: ["video to carousel", "repurpose reel", "carousel from video"]
---

# 152 · Carousel From Video Keyframes

**carousel & image (photos/slides)** · carousel slides · pipeline stage 10 · output: file

## Purpose & visual effect
Repurposes a reel/YouTube video into a carousel: picks the sharpest frame of each key sentence, crops it 4:5 around the face, and writes the sentence on it (Hinglish works) with a hook cover.

## When to use
Turning every reel into a second post; podcast quote carousels.

## When to skip
Videos without speech (no words.json).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_152.mp4` next to the input (reports/data go in `<video>_work/`). Uses word timings when present (from 009/010/011); works without them.
Inputs: video (+ its words.json from 009/010)

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `style` | `dark` | dark, light or accent |
| `handle` | `@yourhandle` | handle shown on every slide ("" = none) |
| `slides` | `6` | number of slides (excluding the cover) |
| `title` | `` | cover title (default: first sentence) |

## Quick prompt usage
- By number: "Apply skill 152"
- With overrides: "Apply skill 152 with style=dark"
- Example: "Apply skill 152 to reel.mp4 with slides=5 title="5 PROTEIN MYTHS""
- In a recipe: "Edit this video using skills 004, 015, 152" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Reel -> Instagram Carousel

