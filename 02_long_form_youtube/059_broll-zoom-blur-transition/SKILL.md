---
name: 059-broll-zoom-blur-transition
description: "Skill 059: Directional zoom-blur transition at a cut: the outgoing shot rushes into the centre with radial blur and the incoming shot lands out of it. Use when the user says skill 059, 'broll-zoom-blur-transition', or asks to zoom transition, zoom blur, punch transition."
id: "059"
category: long-form
roll_type: B-roll
dependencies: ["ffmpeg"]
trigger_keywords: ["zoom transition", "zoom blur", "punch transition"]
---

# 059 · Broll Zoom Blur Transition

**long-form YouTube (16:9)** · B-roll (cutaways) · pipeline stage 68 · output: video

## Purpose & visual effect
Directional zoom-blur transition at a cut: the outgoing shot rushes into the centre with radial blur and the incoming shot lands out of it.

## When to use
Jumping between B-roll locations, energetic chapter changes.

## When to skip
Calm/serious sections (use 045 dissolves).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_059.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `at` | `` | cut times joined with | (default: detected scene cuts) |
| `dur` | `0.35` | transition length (s) |
| `strength` | `0.35` | blur/zoom amount |

## Quick prompt usage
- By number: "Apply skill 059"
- With overrides: "Apply skill 059 with at="
- Example: "Apply skill 059 with at=12.5|31"
- In a recipe: "Edit this video using skills 004, 015, 059" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

