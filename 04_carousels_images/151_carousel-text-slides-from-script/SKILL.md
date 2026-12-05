---
name: 151-carousel-text-slides-from-script
description: "Skill 151: Turns a script into a finished Instagram carousel: a big hook slide, one idea per slide (title + body), page numbers, progress dots, swipe arrows and a save/follow end slide, as 1080x1350 PNGs in your theme fonts. Use when the user says skill 151, 'carousel-text-slides-from-script', or asks to carousel, instagram carousel, text slides, slides from script."
id: "151"
category: carousel
roll_type: carousel
dependencies: ["ffmpeg"]
trigger_keywords: ["carousel", "instagram carousel", "text slides", "slides from script"]
---

# 151 · Carousel Text Slides From Script

**carousel & image (photos/slides)** · carousel slides · pipeline stage 10 · output: file

## Purpose & visual effect
Turns a script into a finished Instagram carousel: a big hook slide, one idea per slide (title + body), page numbers, progress dots, swipe arrows and a save/follow end slide, as 1080x1350 PNGs in your theme fonts.

## When to use
Educational/tips carousels, repurposing a reel script or a YouTube chapter list.

## When to skip
Photo-led carousels (use 152/159).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_151.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.
Inputs: script.txt / script.md (or text=...)

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `style` | `dark` | dark, light or accent |
| `handle` | `@yourhandle` | handle shown on every slide ("" = none) |
| `text` | `` | script if no .txt input: "Hook||Title|body||Title|body" (blank line or --- between slides in a file) |
| `cta` | `Save this for your next workout` | end slide line ("" = no end slide) |

## Quick prompt usage
- By number: "Apply skill 151"
- With overrides: "Apply skill 151 with style=dark"
- Example: "Apply skill 151 to tips.txt with style=light handle=@sangram.fit"
- In a recipe: "Edit this video using skills 004, 015, 151" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Tips Carousel from a Script

