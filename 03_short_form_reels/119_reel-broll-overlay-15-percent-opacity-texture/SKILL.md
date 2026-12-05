---
name: 119-reel-broll-overlay-15-percent-opacity-texture
description: "Skill 119: Lays a texture or B-roll clip over the whole reel at ~15% opacity (screen/overlay blend): film dust, paper, light, or your own footage for a layered, premium feel. Use when the user says skill 119, 'reel-broll-overlay-15-percent-opacity-texture', or asks to texture overlay, overlay broll, film dust, low opacity overlay."
id: "119"
category: reel
roll_type: B-roll
dependencies: ["ffmpeg"]
trigger_keywords: ["texture overlay", "overlay broll", "film dust", "low opacity overlay"]
---

# 119 · Reel Broll Overlay 15 Percent Opacity Texture

**short-form reel (9:16)** · B-roll (cutaways) · pipeline stage 58 · output: video

## Purpose & visual effect
Lays a texture or B-roll clip over the whole reel at ~15% opacity (screen/overlay blend): film dust, paper, light, or your own footage for a layered, premium feel. With no file it generates a soft film-dust/grain texture.

## When to use
Aesthetic, motivational, edit-heavy reels.

## When to skip
Clean educational content where clarity matters.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_119.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `texture` | `` | texture/B-roll video or image (default: generated dust) |
| `opacity` | `0.15` | opacity 0-1 |
| `mode` | `screen` | screen, overlay, softlight or multiply |
| `start` | `0.0` | start |
| `end` | `` | end |

## Quick prompt usage
- By number: "Apply skill 119"
- With overrides: "Apply skill 119 with texture="
- Example: "Apply skill 119 with texture=dust.mp4 opacity=0.2"
- In a recipe: "Edit this video using skills 004, 015, 119" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

