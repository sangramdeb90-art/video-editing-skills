---
name: 123-motion-1990-vs-2026-split-collage
description: "Skill 123: Then-vs-now split: the 'then' photo/clip on top with a faded sepia film look and the 'now' on the bottom in full colour, big year labels counting up, divider wipes in. Use when the user says skill 123, 'motion-1990-vs-2026-split-collage', or asks to then vs now, 1990 vs 2026, old vs new, evolution."
id: "123"
category: reel
roll_type: motion
dependencies: ["ffmpeg"]
trigger_keywords: ["then vs now", "1990 vs 2026", "old vs new", "evolution"]
---

# 123 · Motion 1990 Vs 2026 Split Collage

**short-form reel (9:16)** · motion · pipeline stage 72 · output: video

## Purpose & visual effect
Then-vs-now split: the "then" photo/clip on top with a faded sepia film look and the "now" on the bottom in full colour, big year labels counting up, divider wipes in.

## When to use
Evolution reels: gyms then vs now, prices, phones, cities, your own transformation.

## When to skip
When the two images do not match in subject.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_123.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `then` | `` | old image/clip (required) |
| `now` | `` | new image/clip (default: this video) |
| `then_label` | `1990` | top label |
| `now_label` | `2026` | bottom label |
| `start` | `0.0` | start |
| `dur` | `4.0` | length |

## Quick prompt usage
- By number: "Apply skill 123"
- With overrides: "Apply skill 123 with then="
- Example: "Apply skill 123 with then=old.jpg then_label=2005"
- In a recipe: "Edit this video using skills 004, 015, 123" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Transformation / Photo Comparison Reel

