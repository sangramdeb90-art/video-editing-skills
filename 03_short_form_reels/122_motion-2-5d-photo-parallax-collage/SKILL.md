---
name: 122-motion-2-5d-photo-parallax-collage
description: "Skill 122: Turns still photos into 2.5D parallax shots: the person/subject is cut out and drifts forward while the background moves slower and zooms, one photo after another (full screen), like a documentary. Use when the user says skill 122, 'motion-2-5d-photo-parallax-collage', or asks to parallax, 2.5d photo, photo animation, ken burns photos."
id: "122"
category: reel
roll_type: motion
dependencies: ["ffmpeg"]
trigger_keywords: ["parallax", "2.5d photo", "photo animation", "ken burns photos"]
---

# 122 · Motion 2 5D Photo Parallax Collage

**short-form reel (9:16)** · motion · pipeline stage 72 · output: video

## Purpose & visual effect
Turns still photos into 2.5D parallax shots: the person/subject is cut out and drifts forward while the background moves slower and zooms, one photo after another (full screen), like a documentary.

## When to use
Throwback photos, travel stills, transformation pics, product photos.

## When to skip
Low-res photos (<1000 px).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_122.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `images` | `` | photos joined with | (required) |
| `start` | `0.0` | start |
| `each` | `2.0` | seconds per photo |
| `depth` | `0.06` | parallax amount |

## Quick prompt usage
- By number: "Apply skill 122"
- With overrides: "Apply skill 122 with images="
- Example: "Apply skill 122 with images=a.jpg|b.jpg|c.jpg each=1.8"
- In a recipe: "Edit this video using skills 004, 015, 122" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: High-Retention Instagram Reel

