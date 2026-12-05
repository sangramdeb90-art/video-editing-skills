---
name: 117-reel-zoom-through-portal-transition
description: "Skill 117: Zoom-through transition: the outgoing shot rushes into a point (a door, a dark area, the lens) with radial blur and the next shot bursts out of it. Use when the user says skill 117, 'reel-zoom-through-portal-transition', or asks to zoom transition, portal transition, zoom through."
id: "117"
category: reel
roll_type: transition
dependencies: ["ffmpeg"]
trigger_keywords: ["zoom transition", "portal transition", "zoom through"]
---

# 117 · Reel Zoom Through Portal Transition

**short-form reel (9:16)** · transition · pipeline stage 68 · output: video

## Purpose & visual effect
Zoom-through transition: the outgoing shot rushes into a point (a door, a dark area, the lens) with radial blur and the next shot bursts out of it.

## When to use
Location changes, "let me show you" moments, outfit/scene transitions.

## When to skip
Calm content.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_117.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `at` | `` | cut times joined with | (default: detected cuts) |
| `clips` | `` | or: clips to join with this transition (a.mp4|b.mp4) |
| `x` | `0.5` | portal point x (0-1) |
| `y` | `0.45` | portal point y (0-1) |
| `dur` | `0.5` | transition length |
| `sfx` | `True` | whoosh |

## Quick prompt usage
- By number: "Apply skill 117"
- With overrides: "Apply skill 117 with at="
- Example: "Apply skill 117 with at=6.4 x=0.5 y=0.4"
- In a recipe: "Edit this video using skills 004, 015, 117" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

