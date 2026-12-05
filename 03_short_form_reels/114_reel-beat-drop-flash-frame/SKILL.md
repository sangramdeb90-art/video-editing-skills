---
name: 114-reel-beat-drop-flash-frame
description: "Skill 114: White flash frames (1-3 frames, fast decay) with a micro zoom bump on beats or on the drop. Use when the user says skill 114, 'reel-beat-drop-flash-frame', or asks to flash on beat, beat drop flash, white flash."
id: "114"
category: reel
roll_type: motion
dependencies: ["ffmpeg"]
trigger_keywords: ["flash on beat", "beat drop flash", "white flash"]
---

# 114 · Reel Beat Drop Flash Frame

**short-form reel (9:16)** · motion · pipeline stage 76 · output: video

## Purpose & visual effect
White flash frames (1-3 frames, fast decay) with a micro zoom bump on beats or on the drop.

## When to use
Music-driven edits, transitions, montage drops.

## When to skip
Talking-head sections (distracting), photosensitive audiences (keep it sparse).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_114.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `at` | `` | times joined with | (default: beats of music= or of this video's audio) |
| `music` | `` | track to detect beats from |
| `every` | `4` | flash every Nth beat |
| `strength` | `0.7` | flash brightness 0-1 |
| `decay` | `0.12` | fade-out time (s) |
| `max` | `40` | max flashes |

## Quick prompt usage
- By number: "Apply skill 114"
- With overrides: "Apply skill 114 with at="
- Example: "Apply skill 114 with music=track.mp3 every=2"
- In a recipe: "Edit this video using skills 004, 015, 114" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Transformation / Photo Comparison Reel

