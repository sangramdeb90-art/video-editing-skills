---
name: 019-l-cut-audio-trail-builder
description: "Skill 019: L-cuts: the picture changes first while the previous clip's voice carries on (default 0.6 s) over the incoming shot/B-roll. Use when the user says skill 019, 'l-cut-audio-trail-builder', or asks to l cut, audio trail, voice over broll."
id: "019"
category: shared
roll_type: audio
dependencies: ["ffmpeg"]
trigger_keywords: ["l cut", "audio trail", "voice over broll"]
---

# 019 · L Cut Audio Trail Builder

**shared foundation** · audio · pipeline stage 35 · output: video

## Purpose & visual effect
L-cuts: the picture changes first while the previous clip's voice carries on (default 0.6 s) over the incoming shot/B-roll.

## When to use
Cutting to B-roll or a reaction while the sentence finishes; documentary-style flow.

## When to skip
When the next shot must sync to its own first sound.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_019.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.
Inputs: a cuts.json, or clips=..., or edl=...

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `trail` | `0.6` | how long the previous audio continues over the new picture (s) |
| `clips` | `` | files with | |
| `edl` | `` | edit list JSON [{file,in,out}] |

## Quick prompt usage
- By number: "Apply skill 019"
- With overrides: "Apply skill 019 with trail=0.6"
- Example: "Apply skill 019 with trail=0.8"
- In a recipe: "Edit this video using skills 004, 015, 019" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

