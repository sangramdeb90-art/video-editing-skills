---
name: 051-broll-automotive-telemetry-hud
description: "Skill 051: Car spec HUD: a speedometer-style arc and stat tiles (HP, torque, 0-100 km/h, battery kWh) that count up over driving B-roll. Use when the user says skill 051, 'broll-automotive-telemetry-hud', or asks to car stats, telemetry, horsepower overlay, speedometer."
id: "051"
category: long-form
roll_type: C-roll
dependencies: ["ffmpeg"]
trigger_keywords: ["car stats", "telemetry", "horsepower overlay", "speedometer"]
---

# 051 · Broll Automotive Telemetry Hud

**long-form YouTube (16:9)** · C-roll (graphics/data) · pipeline stage 80 · output: video

## Purpose & visual effect
Car spec HUD: a speedometer-style arc and stat tiles (HP, torque, 0-100 km/h, battery kWh) that count up over driving B-roll.

## When to use
Car reviews, EV range talks, launch/acceleration B-roll.

## When to skip
When numbers are uncertain (say "claimed" in the label).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_051.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `stats` | `HP::320|Torque::420 Nm|0-100::4.8 s|Battery::77 kWh` | label::value pairs joined with | |
| `speed` | `180` | speedometer needle target (km/h) |
| `start` | `1.0` | start (s/word) |
| `dur` | `6.0` | length (s) |
| `accent` | `#00E5FF` | accent colour |
| `corner` | `bottom-left` | bottom-left or bottom-right |

## Quick prompt usage
- By number: "Apply skill 051"
- With overrides: "Apply skill 051 with stats=HP::320|Torque::420 Nm|0-100::4.8 s|Battery::77 kWh"
- Example: "Apply skill 051 with stats=HP::500|0-100::3.2 s speed=240"
- In a recipe: "Edit this video using skills 004, 015, 051" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: YouTube Fitness / Car Deep-Dive (16:9)

