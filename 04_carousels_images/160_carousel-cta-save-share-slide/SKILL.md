---
name: 160-carousel-cta-save-share-slide
description: "Skill 160: The last slide: your call to action with Save / Share / Follow icons and your handle. Use when the user says skill 160, 'carousel-cta-save-share-slide', or asks to cta slide, end slide, save share follow."
id: "160"
category: carousel
roll_type: carousel
dependencies: ["ffmpeg"]
trigger_keywords: ["cta slide", "end slide", "save share follow"]
---

# 160 · Carousel Cta Save Share Slide

**carousel & image (photos/slides)** · carousel slides · pipeline stage 10 · output: file

## Purpose & visual effect
The last slide: your call to action with Save / Share / Follow icons and your handle.

## When to use
End of every carousel.

## When to skip
Single-image posts.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_160.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `style` | `dark` | dark, light or accent |
| `handle` | `@yourhandle` | handle shown on every slide ("" = none) |
| `line` | `Save this for your next gym day` | CTA line |

## Quick prompt usage
- By number: "Apply skill 160"
- With overrides: "Apply skill 160 with style=dark"
- Example: "Apply skill 160 with line="Send this to your gym buddy""
- In a recipe: "Edit this video using skills 004, 015, 160" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

