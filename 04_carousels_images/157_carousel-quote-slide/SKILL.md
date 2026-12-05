---
name: 157-carousel-quote-slide
description: "Skill 157: An elegant quote slide: big serif quotation mark, the quote in Instrument Serif/Playfair, author line. Use when the user says skill 157, 'carousel-quote-slide', or asks to quote slide, quote post, quote card."
id: "157"
category: carousel
roll_type: carousel
dependencies: ["ffmpeg"]
trigger_keywords: ["quote slide", "quote post", "quote card"]
---

# 157 · Carousel Quote Slide

**carousel & image (photos/slides)** · carousel slides · pipeline stage 10 · output: file

## Purpose & visual effect
An elegant quote slide: big serif quotation mark, the quote in Instrument Serif/Playfair, author line.

## When to use
Quote posts, podcast pull-quotes, a reflective last slide.

## When to skip
Quotes longer than ~40 words.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_157.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `style` | `light` | dark, light or accent |
| `handle` | `@yourhandle` | handle shown on every slide ("" = none) |
| `quote` | `Discipline is choosing between what you want now and what you want most.` | quote |
| `by` | `— attributed to Abraham Lincoln` | author line |

## Quick prompt usage
- By number: "Apply skill 157"
- With overrides: "Apply skill 157 with style=light"
- Example: "Apply skill 157 with quote="..." by="— Coach Sangram""
- In a recipe: "Edit this video using skills 004, 015, 157" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

