---
name: 035-aroll-split-screen-50-50
description: "Skill 035: Two clips side by side, each half face-centred, with a thin divider: comparisons, reactions, two cameras. Use when the user says skill 035, 'aroll-split-screen-50-50', or asks to split screen, side by side, compare two clips."
id: "035"
category: long-form
roll_type: A-roll
dependencies: ["ffmpeg"]
trigger_keywords: ["split screen", "side by side", "compare two clips"]
---

# 035 · Aroll Split Screen 50 50

**long-form YouTube (16:9)** · A-roll (the speaker) · pipeline stage 63 · output: video

## Purpose & visual effect
Two clips side by side, each half face-centred, with a thin divider: comparisons, reactions, two cameras.

## When to use
Before/after, you vs reference clip, two speakers in different places.

## When to skip
When either clip has key detail at the edges (it gets cropped).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_035.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.
Inputs: video + with=other.mp4

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `with` | `` | second video (required) |
| `gap` | `8` | divider width px |
| `divider` | `#FFFFFF` | divider colour |
| `audio` | `first` | first, second or mix |

## Quick prompt usage
- By number: "Apply skill 035"
- With overrides: "Apply skill 035 with with="
- Example: "Apply skill 035 with with=reference.mp4"
- In a recipe: "Edit this video using skills 004, 015, 035" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

