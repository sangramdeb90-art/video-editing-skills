---
name: 084-title-cinematic-full-screen-opener
description: "Skill 084: Cinematic opener: the footage blurs and darkens while a wide-tracked uppercase title breathes in (letter spacing tightening), with a thin rule and a subtitle. Use when the user says skill 084, 'title-cinematic-full-screen-opener', or asks to cinematic title, intro title, opening title."
id: "084"
category: long-form
roll_type: graphics
dependencies: ["ffmpeg"]
trigger_keywords: ["cinematic title", "intro title", "opening title"]
---

# 084 · Title Cinematic Full Screen Opener

**long-form YouTube (16:9)** · graphics · pipeline stage 84 · output: video

## Purpose & visual effect
Cinematic opener: the footage blurs and darkens while a wide-tracked uppercase title breathes in (letter spacing tightening), with a thin rule and a subtitle.

## When to use
Video intros after the hook, documentary-style chapters, travel films.

## When to skip
Fast reels (use 085/107 hooks).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_084.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `title` | `THE PROTEIN MYTH` | title |
| `subtitle` | `What 20 studies actually say` | subtitle ("" = none) |
| `start` | `0.0` | start (s/word) |
| `dur` | `4.0` | length |
| `font` | `` | title font (default theme / Montserrat) |

## Quick prompt usage
- By number: "Apply skill 084"
- With overrides: "Apply skill 084 with title=THE PROTEIN MYTH"
- Example: "Apply skill 084 with title="GOA ROAD TRIP" start=3"
- In a recipe: "Edit this video using skills 004, 015, 084" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: YouTube Fitness / Car Deep-Dive (16:9), Long-Form Science-Backed YouTube

