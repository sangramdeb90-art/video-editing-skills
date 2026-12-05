---
name: 076-croll-social-handle-corner-bug
description: "Skill 076: Subtle translucent @handle pill in a corner for the whole video (or a window), so clips stay credited when reshared. Use when the user says skill 076, 'croll-social-handle-corner-bug', or asks to watermark, handle, corner bug, logo."
id: "076"
category: long-form
roll_type: C-roll
dependencies: ["ffmpeg"]
trigger_keywords: ["watermark", "handle", "corner bug", "logo"]
---

# 076 · Croll Social Handle Corner Bug

**long-form YouTube (16:9)** · C-roll (graphics/data) · pipeline stage 84 · output: video

## Purpose & visual effect
Subtle translucent @handle pill in a corner for the whole video (or a window), so clips stay credited when reshared.

## When to use
All published videos; especially ones likely to be clipped.

## When to skip
When the platform UI already sits in that corner.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_076.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `handle` | `@yourhandle` | your handle |
| `corner` | `top-right` | top-right, top-left, bottom-right, bottom-left |
| `opacity` | `0.6` | 0-1 |
| `start` | `0.0` | start |
| `end` | `` | end (default: end of video) |

## Quick prompt usage
- By number: "Apply skill 076"
- With overrides: "Apply skill 076 with handle=@yourhandle"
- Example: "Apply skill 076 with handle=@sangramfit"
- In a recipe: "Edit this video using skills 004, 015, 076" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

