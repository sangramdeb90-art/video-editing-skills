---
name: 154-carousel-myth-vs-fact-slides
description: "Skill 154: Myth-busting carousel: hook slide, then a red MYTH slide followed by a green FACT slide for each pair, and an end slide. Use when the user says skill 154, 'carousel-myth-vs-fact-slides', or asks to myth vs fact carousel, myth busting carousel."
id: "154"
category: carousel
roll_type: carousel
dependencies: ["ffmpeg"]
trigger_keywords: ["myth vs fact carousel", "myth busting carousel"]
---

# 154 · Carousel Myth Vs Fact Slides

**carousel & image (photos/slides)** · carousel slides · pipeline stage 10 · output: file

## Purpose & visual effect
Myth-busting carousel: hook slide, then a red MYTH slide followed by a green FACT slide for each pair, and an end slide.

## When to use
Fitness, nutrition, money myths: one of the best-saving carousel formats.

## When to skip
More than ~4 pairs (keep it to 10 slides).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_154.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `style` | `dark` | dark, light or accent |
| `handle` | `@yourhandle` | handle shown on every slide ("" = none) |
| `title` | `5 PROTEIN MYTHS` | hook title |
| `pairs` | `Protein damages kidneys::Not in healthy people at 1.6-2.2 g/kg|You need protein right after training::Daily total matters far more` | myth::fact pairs joined with | |
| `cta` | `Follow for more myth-busting` | end slide line |

## Quick prompt usage
- By number: "Apply skill 154"
- With overrides: "Apply skill 154 with style=dark"
- Example: "Apply skill 154 with title="3 FAT LOSS MYTHS" pairs="...""
- In a recipe: "Edit this video using skills 004, 015, 154" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

