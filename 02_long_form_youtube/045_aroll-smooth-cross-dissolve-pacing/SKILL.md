---
name: 045-aroll-smooth-cross-dissolve-pacing
description: "Skill 045: Replaces hard jump cuts with soft 6-frame dissolves (cuts from 004/005/006 cuts.json, or scene cuts), for calm storytelling. Use when the user says skill 045, 'aroll-smooth-cross-dissolve-pacing', or asks to dissolve, soft cuts, crossfade cuts."
id: "045"
category: long-form
roll_type: A-roll
dependencies: ["ffmpeg"]
trigger_keywords: ["dissolve", "soft cuts", "crossfade cuts"]
---

# 045 · Aroll Smooth Cross Dissolve Pacing

**long-form YouTube (16:9)** · A-roll (the speaker) · pipeline stage 36 · output: video

## Purpose & visual effect
Replaces hard jump cuts with soft 6-frame dissolves (cuts from 004/005/006 cuts.json, or scene cuts), for calm storytelling.

## When to use
Slow, emotional or documentary sections; podcasts where jump cuts feel harsh.

## When to skip
Energetic edits (jump cuts are the style there).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_045.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.
Inputs: a cuts.json from 004/005/006 (made on the original video)

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `frames` | `6` | dissolve length in frames |
| `source` | `` | original video the cuts.json refers to (default: from cuts.json) |

## Quick prompt usage
- By number: "Apply skill 045"
- With overrides: "Apply skill 045 with frames=6"
- Example: "Apply skill 045 with frames=8"
- In a recipe: "Edit this video using skills 004, 015, 045" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

