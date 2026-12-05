---
name: 056-broll-product-showcase-spotlight
description: "Skill 056: Product hero look: darkens the edges, sharpens and slightly brightens the centre product (supplement tub, gadget, car badge), with a gentle push-in. Use when the user says skill 056, 'broll-product-showcase-spotlight', or asks to product shot, spotlight product, hero product."
id: "056"
category: long-form
roll_type: B-roll
dependencies: ["ffmpeg"]
trigger_keywords: ["product shot", "spotlight product", "hero product"]
---

# 056 · Broll Product Showcase Spotlight

**long-form YouTube (16:9)** · B-roll (cutaways) · pipeline stage 56 · output: video

## Purpose & visual effect
Product hero look: darkens the edges, sharpens and slightly brightens the centre product (supplement tub, gadget, car badge), with a gentle push-in.

## When to use
Product B-roll, sponsor segments, supplement/gear reviews.

## When to skip
Wide scenes without a single hero object.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_056.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `x` | `0.5` | product centre x (0-1) |
| `y` | `0.5` | product centre y (0-1) |
| `darken` | `0.55` | edge darkening 0-1 |
| `push` | `1.06` | slow push-in scale (1 = none) |
| `start` | `0.0` | start (s/word) |
| `end` | `` | end |

## Quick prompt usage
- By number: "Apply skill 056"
- With overrides: "Apply skill 056 with x=0.5"
- Example: "Apply skill 056 with x=0.45 y=0.55"
- In a recipe: "Edit this video using skills 004, 015, 056" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

