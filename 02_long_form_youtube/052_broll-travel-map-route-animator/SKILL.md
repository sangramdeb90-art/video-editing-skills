---
name: 052-broll-travel-map-route-animator
description: "Skill 052: Animated travel route: a glowing curved line draws from city A to city B with a moving dot and labels, over your own map image (screenshot) or a clean dark built-in backdrop. Use when the user says skill 052, 'broll-travel-map-route-animator', or asks to map route, travel map, route animation."
id: "052"
category: long-form
roll_type: C-roll
dependencies: ["ffmpeg"]
trigger_keywords: ["map route", "travel map", "route animation"]
---

# 052 · Broll Travel Map Route Animator

**long-form YouTube (16:9)** · C-roll (graphics/data) · pipeline stage 80 · output: video

## Purpose & visual effect
Animated travel route: a glowing curved line draws from city A to city B with a moving dot and labels, over your own map image (screenshot) or a clean dark built-in backdrop.

## When to use
Travel vlogs, road trips, "we drove from Hyderabad to Goa".

## When to skip
When exact geography matters and you have no map image (the built-in backdrop is schematic).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_052.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `from_city` | `HYDERABAD` | start label |
| `to_city` | `GOA` | end label |
| `map` | `` | map image (optional) |
| `from_xy` | `0.30,0.40` | start point on the map (0-1, 0-1) |
| `to_xy` | `0.62,0.66` | end point |
| `start` | `0.5` | start (s/word) |
| `dur` | `4.0` | length (s) |
| `color` | `#FFB020` | route colour |
| `distance` | `` | optional label e.g. "650 km" |

## Quick prompt usage
- By number: "Apply skill 052"
- With overrides: "Apply skill 052 with from_city=HYDERABAD"
- Example: "Apply skill 052 with from_city=DELHI to_city=MANALI distance=540 km"
- In a recipe: "Edit this video using skills 004, 015, 052" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Long-Form Travel & Automotive Vlog

