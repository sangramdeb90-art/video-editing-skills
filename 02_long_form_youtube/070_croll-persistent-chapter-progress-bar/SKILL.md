---
name: 070-croll-persistent-chapter-progress-bar
description: "Skill 070: A sleek progress bar along the top or bottom for the whole video, split into chapter segments, filling as the video plays with the current chapter name shown. Use when the user says skill 070, 'croll-persistent-chapter-progress-bar', or asks to progress bar, chapter bar, timeline bar."
id: "070"
category: long-form
roll_type: C-roll
dependencies: ["ffmpeg"]
trigger_keywords: ["progress bar", "chapter bar", "timeline bar"]
---

# 070 · Croll Persistent Chapter Progress Bar

**long-form YouTube (16:9)** · C-roll (graphics/data) · pipeline stage 83 · output: video

## Purpose & visual effect
A sleek progress bar along the top or bottom for the whole video, split into chapter segments, filling as the video plays with the current chapter name shown.

## When to use
Long-form (10+ min) with chapters: viewers see where they are and what is next (retention).

## When to skip
Short videos; reels.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_070.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `chapters` | `` | chapters.json or "0:Intro|74:Grip|..." (default <work>/chapters.json) |
| `position` | `top` | top or bottom |
| `color` | `` | fill colour |
| `label` | `True` | show current chapter name |

## Quick prompt usage
- By number: "Apply skill 070"
- With overrides: "Apply skill 070 with chapters="
- Example: "Apply skill 070 with position=bottom"
- In a recipe: "Edit this video using skills 004, 015, 070" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: YouTube Fitness / Car Deep-Dive (16:9), Long-Form Science-Backed YouTube

