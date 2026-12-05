---
name: 037-aroll-talking-head-vignette-focus
description: "Skill 037: Subtle edge darkening centred on the speaker's face (not the frame centre) to pull the eye to them. Use when the user says skill 037, 'aroll-talking-head-vignette-focus', or asks to vignette, focus on me, darken edges."
id: "037"
category: long-form
roll_type: A-roll
dependencies: ["ffmpeg"]
trigger_keywords: ["vignette", "focus on me", "darken edges"]
---

# 037 · Aroll Talking Head Vignette Focus

**long-form YouTube (16:9)** · A-roll (the speaker) · pipeline stage 56 · output: video

## Purpose & visual effect
Subtle edge darkening centred on the speaker's face (not the frame centre) to pull the eye to them.

## When to use
Busy backgrounds, bright walls, off-centre framing.

## When to skip
Already dark/moody footage (stacking vignettes looks cheap).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_037.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `strength` | `0.35` | 0-1 darkness at the edges |
| `follow` | `True` | centre on the face |

## Quick prompt usage
- By number: "Apply skill 037"
- With overrides: "Apply skill 037 with strength=0.35"
- Example: "Apply skill 037 with strength=0.5"
- In a recipe: "Edit this video using skills 004, 015, 037" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

