---
name: 158-carousel-before-after-slide
description: "Skill 158: A before/after transformation slide: two photos stacked or side by side with BEFORE/AFTER labels and an optional caption (e.g. Use when the user says skill 158, 'carousel-before-after-slide', or asks to before after slide, transformation post."
id: "158"
category: carousel
roll_type: carousel
dependencies: ["ffmpeg"]
trigger_keywords: ["before after slide", "transformation post"]
---

# 158 · Carousel Before After Slide

**carousel & image (photos/slides)** · carousel slides · pipeline stage 10 · output: file

## Purpose & visual effect
A before/after transformation slide: two photos stacked or side by side with BEFORE/AFTER labels and an optional caption (e.g. "12 weeks, -8 kg").

## When to use
Client transformations, room/car makeovers, edit before/after.

## When to skip
Photos with very different framing.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_158.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.
Inputs: before.jpg + after=after.jpg

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `style` | `dark` | dark, light or accent |
| `handle` | `@yourhandle` | handle shown on every slide ("" = none) |
| `after` | `` | after photo (required; the input is BEFORE) |
| `layout` | `side` | side or stack |
| `caption` | `` | caption line |
| `labels` | `BEFORE|AFTER` | labels |

## Quick prompt usage
- By number: "Apply skill 158"
- With overrides: "Apply skill 158 with style=dark"
- Example: "Apply skill 158 to before.jpg with after=after.jpg caption="12 weeks""
- In a recipe: "Edit this video using skills 004, 015, 158" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

