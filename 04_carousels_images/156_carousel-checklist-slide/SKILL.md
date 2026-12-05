---
name: 156-carousel-checklist-slide
description: "Skill 156: A checklist slide: title and up to 7 items with green ticks (or red crosses for a 'don't' list). Use when the user says skill 156, 'carousel-checklist-slide', or asks to checklist slide, list slide, tick list."
id: "156"
category: carousel
roll_type: carousel
dependencies: ["ffmpeg"]
trigger_keywords: ["checklist slide", "list slide", "tick list"]
---

# 156 · Carousel Checklist Slide

**carousel & image (photos/slides)** · carousel slides · pipeline stage 10 · output: file

## Purpose & visual effect
A checklist slide: title and up to 7 items with green ticks (or red crosses for a "don't" list).

## When to use
Routines, packing lists, rules, "do this / not this".

## When to skip
Long paragraphs (one line per item).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_156.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `style` | `dark` | dark, light or accent |
| `handle` | `@yourhandle` | handle shown on every slide ("" = none) |
| `title` | `Daily non-negotiables` | title |
| `items` | `1.6 g/kg protein|8k steps|7+ hours sleep|3L water` | items joined with | |
| `mark` | `check` | check or cross |

## Quick prompt usage
- By number: "Apply skill 156"
- With overrides: "Apply skill 156 with style=dark"
- Example: "Apply skill 156 with title="Don't do this" mark=cross"
- In a recipe: "Edit this video using skills 004, 015, 156" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

