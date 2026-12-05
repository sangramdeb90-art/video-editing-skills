---
name: 032-aroll-slow-ken-burns-push
description: "Skill 032: A slow, smooth push from 100% to ~107% during deep explanations, so long takes never feel static. Use when the user says skill 032, 'aroll-slow-ken-burns-push', or asks to slow push, ken burns, slow zoom in."
id: "032"
category: long-form
roll_type: A-roll
dependencies: ["ffmpeg"]
trigger_keywords: ["slow push", "ken burns", "slow zoom in"]
---

# 032 · Aroll Slow Ken Burns Push

**long-form YouTube (16:9)** · A-roll (the speaker) · pipeline stage 61 · output: video

## Purpose & visual effect
A slow, smooth push from 100% to ~107% during deep explanations, so long takes never feel static.

## When to use
Explanations longer than ~6 s, emotional or serious moments.

## When to skip
Over already-moving footage (gimbal walks) or when punch-ins (031) cover the same lines.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_032.mp4` next to the input (reports/data go in `<video>_work/`). Uses word timings when present (from 009/010/011); works without them.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `zoom` | `1.07` | end scale |
| `min_len` | `6.0` | only sentences/takes longer than this (s) |
| `start` | `` | explicit start (s or word:xyz) |
| `end` | `` | explicit end |

## Quick prompt usage
- By number: "Apply skill 032"
- With overrides: "Apply skill 032 with zoom=1.07"
- Example: "Apply skill 032 with zoom=1.1"
- In a recipe: "Edit this video using skills 004, 015, 032" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: YouTube Fitness / Car Deep-Dive (16:9), Long-Form Science-Backed YouTube

