---
name: 033-aroll-slow-ken-burns-pull
description: "Skill 033: A slow pull-out from ~107% back to 100% on conclusions and wrap-ups: signals 'zooming out to the big picture'. Use when the user says skill 033, 'aroll-slow-ken-burns-pull', or asks to pull out, zoom out slowly, conclusion zoom."
id: "033"
category: long-form
roll_type: A-roll
dependencies: ["ffmpeg"]
trigger_keywords: ["pull out", "zoom out slowly", "conclusion zoom"]
---

# 033 · Aroll Slow Ken Burns Pull

**long-form YouTube (16:9)** · A-roll (the speaker) · pipeline stage 61 · output: video

## Purpose & visual effect
A slow pull-out from ~107% back to 100% on conclusions and wrap-ups: signals "zooming out to the big picture".

## When to use
The last sentence of a section, outros, final takeaways.

## When to skip
In the middle of fast sections.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_033.mp4` next to the input (reports/data go in `<video>_work/`). Uses word timings when present (from 009/010/011); works without them.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `zoom` | `1.07` | start scale |
| `start` | `` | start time/word (default: last 8 s) |
| `end` | `` | end time/word |

## Quick prompt usage
- By number: "Apply skill 033"
- With overrides: "Apply skill 033 with zoom=1.07"
- Example: "Apply skill 033 with start=word:finally"
- In a recipe: "Edit this video using skills 004, 015, 033" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

