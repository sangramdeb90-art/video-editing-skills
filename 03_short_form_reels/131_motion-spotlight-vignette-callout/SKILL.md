---
name: 131-motion-spotlight-vignette-callout
description: "Skill 131: Dims everything by ~65% except a soft circle that follows your face (or a fixed point), with an optional label: 'look here'. Use when the user says skill 131, 'motion-spotlight-vignette-callout', or asks to spotlight, dim background, focus circle, callout."
id: "131"
category: reel
roll_type: motion
dependencies: ["ffmpeg"]
trigger_keywords: ["spotlight", "dim background", "focus circle", "callout"]
---

# 131 · Motion Spotlight Vignette Callout

**short-form reel (9:16)** · motion · pipeline stage 77 · output: video

## Purpose & visual effect
Dims everything by ~65% except a soft circle that follows your face (or a fixed point), with an optional label: "look here".

## When to use
Pointing at yourself/an object, reveals, "this guy..." moments.

## When to skip
Long stretches.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_131.mp4` next to the input (reports/data go in `<video>_work/`). Uses word timings when present (from 009/010/011); works without them.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `start` | `` | start (s/word, required) |
| `dur` | `2.5` | length |
| `end` | `` | end |
| `dim` | `0.65` | darkness 0-1 |
| `target` | `face` | face or x,y (0-1) |
| `radius` | `0.28` | circle radius (fraction of width) |
| `label` | `` | optional label |

## Quick prompt usage
- By number: "Apply skill 131"
- With overrides: "Apply skill 131 with start="
- Example: "Apply skill 131 with start=word:this target=0.7,0.6"
- In a recipe: "Edit this video using skills 004, 015, 131" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

