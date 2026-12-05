---
name: 153-carousel-seamless-panorama-split
description: "Skill 153: Splits one wide photo (or a designed panorama) into N 1080x1350 slides that join seamlessly when swiped. Use when the user says skill 153, 'carousel-seamless-panorama-split', or asks to panorama carousel, seamless carousel, split image."
id: "153"
category: carousel
roll_type: carousel
dependencies: ["ffmpeg"]
trigger_keywords: ["panorama carousel", "seamless carousel", "split image"]
---

# 153 · Carousel Seamless Panorama Split

**carousel & image (photos/slides)** · carousel slides · pipeline stage 10 · output: file

## Purpose & visual effect
Splits one wide photo (or a designed panorama) into N 1080x1350 slides that join seamlessly when swiped.

## When to use
Landscapes, gym floor panoramas, timelines, "swipe to see the whole thing" posts.

## When to skip
Portrait photos.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_153.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.
Inputs: a wide image

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `slides` | `3` | number of slides |
| `fit` | `cover` | cover (crop to fill) or contain (pad with blurred bg) |

## Quick prompt usage
- By number: "Apply skill 153"
- With overrides: "Apply skill 153 with slides=3"
- Example: "Apply skill 153 to pano.jpg with slides=4"
- In a recipe: "Edit this video using skills 004, 015, 153" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

