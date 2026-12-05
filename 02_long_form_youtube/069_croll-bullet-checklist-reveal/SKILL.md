---
name: 069-croll-bullet-checklist-reveal
description: "Skill 069: Numbered points pop in one by one exactly when you say them (word-timed), with a tick when each is done. Use when the user says skill 069, 'croll-bullet-checklist-reveal', or asks to checklist, bullet points, list on screen, numbered points."
id: "069"
category: long-form
roll_type: C-roll
dependencies: ["ffmpeg"]
trigger_keywords: ["checklist", "bullet points", "list on screen", "numbered points"]
---

# 069 · Croll Bullet Checklist Reveal

**long-form YouTube (16:9)** · C-roll (graphics/data) · pipeline stage 80 · output: video

## Purpose & visual effect
Numbered points pop in one by one exactly when you say them (word-timed), with a tick when each is done.

## When to use
"3 rules", steps, mistakes lists, recap of key points.

## When to skip
When points are already on screen as captions.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_069.mp4` next to the input (reports/data go in `<video>_work/`). Uses word timings when present (from 009/010/011); works without them.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `items` | `Eat 1.6 g/kg protein|Train each muscle 2x/week|Sleep 7+ hours` | points joined with | |
| `at` | `` | times or word:xyz per point (default: spread evenly) |
| `start` | `1.0` | start |
| `dur` | `8.0` | length |
| `title` | `` | optional title |
| `side` | `left` | left or right |

## Quick prompt usage
- By number: "Apply skill 069"
- With overrides: "Apply skill 069 with items=Eat 1.6 g/kg protein|Train each muscle 2x/week|Sleep 7+ hours"
- Example: "Apply skill 069 with at=word:first|word:second|word:third"
- In a recipe: "Edit this video using skills 004, 015, 069" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Long-Form Science-Backed YouTube

