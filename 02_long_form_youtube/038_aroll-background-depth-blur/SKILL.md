---
name: 038-aroll-background-depth-blur
description: "Skill 038: Synthetic shallow depth of field: the background behind the speaker goes soft (bokeh-like) while they stay sharp, using an AI person mask (MediaPipe). Use when the user says skill 038, 'aroll-background-depth-blur', or asks to blur background, bokeh, portrait mode, depth of field."
id: "038"
category: long-form
roll_type: A-roll
dependencies: ["mediapipe", "opencv-python"]
trigger_keywords: ["blur background", "bokeh", "portrait mode", "depth of field"]
---

# 038 · Aroll Background Depth Blur

**long-form YouTube (16:9)** · A-roll (the speaker) · pipeline stage 57 · output: video

## Purpose & visual effect
Synthetic shallow depth of field: the background behind the speaker goes soft (bokeh-like) while they stay sharp, using an AI person mask (MediaPipe).

## When to use
Phone footage with distracting backgrounds; making a home setup look like a big-sensor camera.

## When to skip
Very long videos on slow computers (runs per frame; use start/end for sections), hair/fast motion edges if the mask flickers.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_038.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `blur` | `14` | background blur radius |
| `start` | `` | start (s/word); default whole video |
| `end` | `` | end |
| `feather` | `6` | mask edge softness px |

## Quick prompt usage
- By number: "Apply skill 038"
- With overrides: "Apply skill 038 with blur=14"
- Example: "Apply skill 038 with blur=20"
- In a recipe: "Edit this video using skills 004, 015, 038" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

