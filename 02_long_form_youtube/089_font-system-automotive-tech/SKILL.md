---
name: 089-font-system-automotive-tech
description: "Skill 089: Sets the typography to Rajdhani Bold titles + JetBrains Mono numbers with a cyan accent (motorsport/tech HUD feel) via theme.json. Use when the user says skill 089, 'font-system-automotive-tech', or asks to tech fonts, automotive typography, car fonts."
id: "089"
category: long-form
roll_type: graphics
dependencies: ["ffmpeg"]
trigger_keywords: ["tech fonts", "automotive typography", "car fonts"]
---

# 089 · Font System Automotive Tech

**long-form YouTube (16:9)** · graphics · pipeline stage 1 · output: file

## Purpose & visual effect
Sets the typography to Rajdhani Bold titles + JetBrains Mono numbers with a cyan accent (motorsport/tech HUD feel) via theme.json.

## When to use
Car reviews, EVs, gadgets, telemetry-heavy videos (pairs with 051).

## When to skip
Soft lifestyle content.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_089.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `accent` | `` | override the accent colour |

## Quick prompt usage
- By number: "Apply skill 089"
- With overrides: "Apply skill 089 with accent="
- Example: "Apply skill 089"
- In a recipe: "Edit this video using skills 004, 015, 089" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

