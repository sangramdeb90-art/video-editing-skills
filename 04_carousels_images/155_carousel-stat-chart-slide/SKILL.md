---
name: 155-carousel-stat-chart-slide
description: "Skill 155: A clean bar-chart slide (title, labelled bars, values, source line) in your theme. Use when the user says skill 155, 'carousel-stat-chart-slide', or asks to chart slide, bar chart carousel, stats slide."
id: "155"
category: carousel
roll_type: carousel
dependencies: ["ffmpeg"]
trigger_keywords: ["chart slide", "bar chart carousel", "stats slide"]
---

# 155 · Carousel Stat Chart Slide

**carousel & image (photos/slides)** · carousel slides · pipeline stage 10 · output: file

## Purpose & visual effect
A clean bar-chart slide (title, labelled bars, values, source line) in your theme.

## When to use
Comparisons inside a carousel: protein per food, prices, results.

## When to skip
More than 7 bars.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_155.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `style` | `dark` | dark, light or accent |
| `handle` | `@yourhandle` | handle shown on every slide ("" = none) |
| `title` | `Protein per 100 g` | title |
| `data` | `Chicken::31|Paneer::18|Eggs::13|Dal::9` | label::value joined with | |
| `unit` | `g` | unit after values |
| `source` | `` | source line (e.g. USDA FoodData Central) |

## Quick prompt usage
- By number: "Apply skill 155"
- With overrides: "Apply skill 155 with style=dark"
- Example: "Apply skill 155 with data="Whey::24|Soy::22|Pea::21""
- In a recipe: "Edit this video using skills 004, 015, 155" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

