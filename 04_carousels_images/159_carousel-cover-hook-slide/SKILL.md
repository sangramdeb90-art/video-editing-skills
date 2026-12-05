---
name: 159-carousel-cover-hook-slide
description: "Skill 159: The first slide that stops the scroll: your photo (face-aware 4:5 crop), dark gradient and a huge 3D hook title in the safe area. Use when the user says skill 159, 'carousel-cover-hook-slide', or asks to carousel cover, hook slide, first slide."
id: "159"
category: carousel
roll_type: carousel
dependencies: ["ffmpeg"]
trigger_keywords: ["carousel cover", "hook slide", "first slide"]
---

# 159 · Carousel Cover Hook Slide

**carousel & image (photos/slides)** · carousel slides · pipeline stage 10 · output: image

## Purpose & visual effect
The first slide that stops the scroll: your photo (face-aware 4:5 crop), dark gradient and a huge 3D hook title in the safe area.

## When to use
Cover of any carousel; also works as a single post.

## When to skip
Text-only carousels (151 makes its own hook).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_159.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.
Inputs: a photo

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `title` | `5 PROTEIN MYTHS` | hook title |
| `sub` | `` | small line above the title |
| `color` | `` | accent colour |

## Quick prompt usage
- By number: "Apply skill 159"
- With overrides: "Apply skill 159 with title=5 PROTEIN MYTHS"
- Example: "Apply skill 159 to me.jpg with title="STOP DOING THIS""
- In a recipe: "Edit this video using skills 004, 015, 159" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

