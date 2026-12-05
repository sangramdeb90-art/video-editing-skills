---
name: 110-reel-split-screen-top-bottom-50-50
description: "Skill 110: Vertical split: the other clip on top, you (face-centred) on the bottom, 50/50, thin divider. Use when the user says skill 110, 'reel-split-screen-top-bottom-50-50', or asks to top bottom split, vertical split, split screen reel."
id: "110"
category: reel
roll_type: layout
dependencies: ["ffmpeg"]
trigger_keywords: ["top bottom split", "vertical split", "split screen reel"]
---

# 110 · Reel Split Screen Top Bottom 50 50

**short-form reel (9:16)** · layout · pipeline stage 63 · output: video

## Purpose & visual effect
Vertical split: the other clip on top, you (face-centred) on the bottom, 50/50, thin divider.

## When to use
Reacting, comparisons, "watch this" reels, gameplay/satisfying + talking.

## When to skip
When the top clip needs full width detail (use 111).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_110.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.
Inputs: video + with=other.mp4

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `with` | `` | other clip or image (required) |
| `me` | `bottom` | where you sit: bottom or top |
| `gap` | `6` | divider px |
| `divider` | `#000000` | divider colour |
| `audio` | `first` | first, second or mix |

## Quick prompt usage
- By number: "Apply skill 110"
- With overrides: "Apply skill 110 with with="
- Example: "Apply skill 110 with with=clip.mp4"
- In a recipe: "Edit this video using skills 004, 015, 110" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

