---
name: 064-croll-article-highlighter-zoom
description: "Skill 064: Shows a screenshot of an article/PDF tilting in in 3D, then zooms toward the important line while a yellow marker sweeps across it. Use when the user says skill 064, 'croll-article-highlighter-zoom', or asks to article zoom, highlight text, show the article."
id: "064"
category: long-form
roll_type: C-roll
dependencies: ["ffmpeg"]
trigger_keywords: ["article zoom", "highlight text", "show the article"]
---

# 064 · Croll Article Highlighter Zoom

**long-form YouTube (16:9)** · C-roll (graphics/data) · pipeline stage 80 · output: video

## Purpose & visual effect
Shows a screenshot of an article/PDF tilting in in 3D, then zooms toward the important line while a yellow marker sweeps across it.

## When to use
Quoting news, studies, product pages, tweets.

## When to skip
Low-resolution screenshots (text gets blurry when zoomed).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_064.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.
Inputs: video + image=article.png

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `image` | `` | screenshot (required) |
| `line` | `0.42,0.47` | the line to highlight: top,bottom as fractions of the image height |
| `start` | `1.0` | start (s/word) |
| `dur` | `5.0` | length (s) |
| `color` | `#FFE600` | marker colour |

## Quick prompt usage
- By number: "Apply skill 064"
- With overrides: "Apply skill 064 with image="
- Example: "Apply skill 064 with image=news.png line=0.3,0.35"
- In a recipe: "Edit this video using skills 004, 015, 064" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

