---
name: 062-croll-lower-third-glassmorphism
description: "Skill 062: Frosted-glass lower third: the video behind is blurred inside a translucent rounded card with an accent edge, name and credential. Use when the user says skill 062, 'croll-lower-third-glassmorphism', or asks to glass lower third, frosted name card."
id: "062"
category: long-form
roll_type: C-roll
dependencies: ["ffmpeg"]
trigger_keywords: ["glass lower third", "frosted name card"]
---

# 062 · Croll Lower Third Glassmorphism

**long-form YouTube (16:9)** · C-roll (graphics/data) · pipeline stage 80 · output: video

## Purpose & visual effect
Frosted-glass lower third: the video behind is blurred inside a translucent rounded card with an accent edge, name and credential.

## When to use
Modern/tech/fitness channels; over colourful backgrounds where a plain bar gets lost.

## When to skip
Over flat dark walls (glass looks like a grey box).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_062.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `name` | `Sangram Deb` | name line |
| `title` | `Fitness Coach · 8 yrs` | credential line |
| `start` | `1.0` | start (s/word) |
| `dur` | `5.0` | length (s) |
| `accent` | `` | accent colour (default theme / yellow) |

## Quick prompt usage
- By number: "Apply skill 062"
- With overrides: "Apply skill 062 with name=Sangram Deb"
- Example: "Apply skill 062 with accent=#00E5FF"
- In a recipe: "Edit this video using skills 004, 015, 062" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

