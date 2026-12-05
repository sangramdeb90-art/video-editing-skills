---
name: 121-motion-kinetic-typography-wall
description: "Skill 121: A wall of big stacked words filling the screen (mixed sizes, alternate weights/colours) that builds line by line in sync with the voice, over a dimmed background. Use when the user says skill 121, 'motion-kinetic-typography-wall', or asks to kinetic typography, text wall, word wall."
id: "121"
category: reel
roll_type: motion
dependencies: ["ffmpeg"]
trigger_keywords: ["kinetic typography", "text wall", "word wall"]
---

# 121 · Motion Kinetic Typography Wall

**short-form reel (9:16)** · motion · pipeline stage 78 · output: video

## Purpose & visual effect
A wall of big stacked words filling the screen (mixed sizes, alternate weights/colours) that builds line by line in sync with the voice, over a dimmed background.

## When to use
The hook line, a quote, the key message of the reel.

## When to skip
Long stretches (>5 s) or when your face must stay visible.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_121.mp4` next to the input (reports/data go in `<video>_work/`). Uses word timings when present (from 009/010/011); works without them.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `text` | `` | text (default: the spoken words in the window) |
| `start` | `` | start (s/word, required) |
| `end` | `` | end |
| `dur` | `3.5` | length if no end |
| `dim` | `0.75` | background darkness 0-1 |
| `accent` | `` | accent colour |

## Quick prompt usage
- By number: "Apply skill 121"
- With overrides: "Apply skill 121 with text="
- Example: "Apply skill 121 with start=word:stop dur=3"
- In a recipe: "Edit this video using skills 004, 015, 121" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

