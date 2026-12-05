---
name: 111-reel-split-screen-70-30-reaction
description: "Skill 111: Reaction layout: the content clip fills the top 70%, your face-tracked reaction sits in the bottom 30%. Use when the user says skill 111, 'reel-split-screen-70-30-reaction', or asks to reaction layout, 70 30, react to clip."
id: "111"
category: reel
roll_type: layout
dependencies: ["ffmpeg"]
trigger_keywords: ["reaction layout", "70 30", "react to clip"]
---

# 111 · Reel Split Screen 70 30 Reaction

**short-form reel (9:16)** · layout · pipeline stage 63 · output: video

## Purpose & visual effect
Reaction layout: the content clip fills the top 70%, your face-tracked reaction sits in the bottom 30%.

## When to use
Reaction reels, commentary on a clip, duet-style.

## When to skip
When your face is the main content.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_111.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.
Inputs: video (your reaction) + with=content.mp4

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `with` | `` | content clip/image (required) |
| `gap` | `6` | divider px |
| `divider` | `#000000` | divider colour |
| `audio` | `mix` | first (you), second (content) or mix |

## Quick prompt usage
- By number: "Apply skill 111"
- With overrides: "Apply skill 111 with with="
- Example: "Apply skill 111 with with=clip.mp4 audio=mix"
- In a recipe: "Edit this video using skills 004, 015, 111" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

