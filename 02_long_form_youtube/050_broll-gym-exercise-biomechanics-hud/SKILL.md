---
name: 050-broll-gym-exercise-biomechanics-hud
description: "Skill 050: Sports-science HUD on exercise footage: tracks the body (MediaPipe pose), draws joint lines and a live joint-angle arc with the degree value, and glows the target muscle. Use when the user says skill 050, 'broll-gym-exercise-biomechanics-hud', or asks to joint angle, form analysis, biomechanics, muscle highlight."
id: "050"
category: long-form
roll_type: B-roll
dependencies: ["mediapipe"]
trigger_keywords: ["joint angle", "form analysis", "biomechanics", "muscle highlight"]
---

# 050 · Broll Gym Exercise Biomechanics Hud

**long-form YouTube (16:9)** · B-roll (cutaways) · pipeline stage 72 · output: video

## Purpose & visual effect
Sports-science HUD on exercise footage: tracks the body (MediaPipe pose), draws joint lines and a live joint-angle arc with the degree value, and glows the target muscle.

## When to use
Form breakdowns: squat depth (knee/hip angle), rows (elbow), presses (shoulder); slow-motion demos.

## When to skip
Baggy clothes/odd angles where pose tracking fails (check a still), very fast reps at low fps.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_050.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `joint` | `knee` | knee, hip, elbow, shoulder (r_ prefix = right side) |
| `muscle` | `quads` | muscle to highlight (lats, quads, glutes, chest, biceps...) or "" |
| `start` | `0.0` | start (s/word) |
| `end` | `` | end (default whole clip) |
| `color` | `#00E5FF` | HUD colour |
| `min_vis` | `0.5` | hide the angle when the joint is less visible than this (0-1) |
| `muscle_color` | `#FF3B30` | muscle glow |

## Quick prompt usage
- By number: "Apply skill 050"
- With overrides: "Apply skill 050 with joint=knee"
- Example: "Apply skill 050 with joint=elbow muscle=lats"
- In a recipe: "Edit this video using skills 004, 015, 050" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

