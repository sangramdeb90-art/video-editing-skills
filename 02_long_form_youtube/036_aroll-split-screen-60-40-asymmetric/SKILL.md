---
name: 036-aroll-split-screen-60-40-asymmetric
description: "Skill 036: Reference video/chart on the larger 60% side, you (face-centred) on the 40% side: explainer layout. Use when the user says skill 036, 'aroll-split-screen-60-40-asymmetric', or asks to 60 40 split, reaction layout, explainer split."
id: "036"
category: long-form
roll_type: A-roll
dependencies: ["ffmpeg"]
trigger_keywords: ["60 40 split", "reaction layout", "explainer split"]
---

# 036 · Aroll Split Screen 60 40 Asymmetric

**long-form YouTube (16:9)** · A-roll (the speaker) · pipeline stage 63 · output: video

## Purpose & visual effect
Reference video/chart on the larger 60% side, you (face-centred) on the 40% side: explainer layout.

## When to use
Reacting to a clip, walking through a chart, showing a product while talking.

## When to skip
When the reference needs full screen to be readable (use a full cutaway).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_036.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.
Inputs: video + with=reference.mp4

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `with` | `` | reference video/image (required) |
| `side` | `left` | which side the reference sits on |
| `gap` | `8` | divider px |
| `divider` | `#111111` | divider colour |
| `audio` | `first` | first, second or mix |

## Quick prompt usage
- By number: "Apply skill 036"
- With overrides: "Apply skill 036 with with="
- Example: "Apply skill 036 with with=chart.mp4 side=right"
- In a recipe: "Edit this video using skills 004, 015, 036" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

