---
name: 136-motion-progress-bar-hook-timer
description: "Skill 136: A slim progress bar that fills across the reel (top or bottom, inside the safe zone), optionally with a 'wait for it' label: viewers see how close the payoff is and stay. Use when the user says skill 136, 'motion-progress-bar-hook-timer', or asks to progress bar, timer bar, watch till end."
id: "136"
category: reel
roll_type: motion
dependencies: ["ffmpeg"]
trigger_keywords: ["progress bar", "timer bar", "watch till end"]
---

# 136 · Motion Progress Bar Hook Timer

**short-form reel (9:16)** · motion · pipeline stage 81 · output: video

## Purpose & visual effect
A slim progress bar that fills across the reel (top or bottom, inside the safe zone), optionally with a "wait for it" label: viewers see how close the payoff is and stay.

## When to use
Lists, tutorials, "wait till the end" reels, longer reels (30 s+).

## When to skip
Very short reels (<10 s).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_136.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `position` | `top` | top or bottom |
| `color` | `` | bar colour |
| `label` | `` | small label at the start, e.g. "WAIT FOR #1" |
| `end` | `` | when the bar is full (default end of video) |
| `height` | `12` | bar thickness px |

## Quick prompt usage
- By number: "Apply skill 136"
- With overrides: "Apply skill 136 with position=top"
- Example: "Apply skill 136 with label="WAIT FOR #1" position=bottom"
- In a recipe: "Edit this video using skills 004, 015, 136" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

