---
name: 133-motion-floating-3d-product-card
description: "Skill 133: Your product photo on a floating card that bobs and tilts gently in 3D, with a soft shadow, name and price. Use when the user says skill 133, 'motion-floating-3d-product-card', or asks to product card, floating product, show product."
id: "133"
category: reel
roll_type: motion
dependencies: ["ffmpeg"]
trigger_keywords: ["product card", "floating product", "show product"]
---

# 133 · Motion Floating 3D Product Card

**short-form reel (9:16)** · motion · pipeline stage 79 · output: video

## Purpose & visual effect
Your product photo on a floating card that bobs and tilts gently in 3D, with a soft shadow, name and price.

## When to use
Product mentions, affiliate links, supplements, gear, "what I use".

## When to skip
Low-res or busy product photos (cut them out first).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_133.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `image` | `` | product photo (required; PNG with transparency looks best) |
| `name` | `Whey Isolate` | product name |
| `price` | `₹2,499` | price/subtitle |
| `start` | `1.0` | start (s/word) |
| `dur` | `4.0` | length |
| `x` | `0.5` | centre x |
| `y` | `0.32` | centre y |

## Quick prompt usage
- By number: "Apply skill 133"
- With overrides: "Apply skill 133 with image="
- Example: "Apply skill 133 with image=whey.png name="Gold Whey" price="₹2,999""
- In a recipe: "Edit this video using skills 004, 015, 133" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

