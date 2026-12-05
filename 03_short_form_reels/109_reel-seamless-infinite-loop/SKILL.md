---
name: 109-reel-seamless-infinite-loop
description: "Skill 109: Makes the reel loop invisibly: the last moments cross-fade (picture and sound) into the opening frames, so the replay has no visible jump and watch time counts loops. Use when the user says skill 109, 'reel-seamless-infinite-loop', or asks to loop, seamless loop, infinite loop."
id: "109"
category: reel
roll_type: structure
dependencies: ["ffmpeg"]
trigger_keywords: ["loop", "seamless loop", "infinite loop"]
---

# 109 · Reel Seamless Infinite Loop

**short-form reel (9:16)** · structure · pipeline stage 97 · output: video

## Purpose & visual effect
Makes the reel loop invisibly: the last moments cross-fade (picture and sound) into the opening frames, so the replay has no visible jump and watch time counts loops.

## When to use
Satisfying clips, B-roll edits, reels whose last line leads back into the first.

## When to skip
Reels ending on a CTA/end card.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_109.mp4` next to the input (reports/data go in `<video>_work/`). Uses word timings when present (from 009/010/011); works without them.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `blend` | `0.5` | cross-fade length (s) |

## Quick prompt usage
- By number: "Apply skill 109"
- With overrides: "Apply skill 109 with blend=0.5"
- Example: "Apply skill 109 with blend=0.4"
- In a recipe: "Edit this video using skills 004, 015, 109" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

