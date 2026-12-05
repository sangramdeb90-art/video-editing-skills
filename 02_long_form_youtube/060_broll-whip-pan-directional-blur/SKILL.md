---
name: 060-broll-whip-pan-directional-blur
description: "Skill 060: Whip-pan transition: both sides of the cut slide fast sideways with heavy horizontal motion blur, like a fast camera swing. Use when the user says skill 060, 'broll-whip-pan-directional-blur', or asks to whip pan, swish transition, fast pan."
id: "060"
category: long-form
roll_type: B-roll
dependencies: ["ffmpeg"]
trigger_keywords: ["whip pan", "swish transition", "fast pan"]
---

# 060 · Broll Whip Pan Directional Blur

**long-form YouTube (16:9)** · B-roll (cutaways) · pipeline stage 68 · output: video

## Purpose & visual effect
Whip-pan transition: both sides of the cut slide fast sideways with heavy horizontal motion blur, like a fast camera swing.

## When to use
Travel/vlog location changes, "meanwhile..." cuts, energetic B-roll sequences.

## When to skip
Talking-head jump cuts (looks gimmicky); more than every ~15 s.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_060.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `at` | `` | cut times joined with | (default: detected scene cuts) |
| `dur` | `0.3` | transition length (s) |
| `direction` | `left` | left or right |

## Quick prompt usage
- By number: "Apply skill 060"
- With overrides: "Apply skill 060 with at="
- Example: "Apply skill 060 with at=20.1 direction=right"
- In a recipe: "Edit this video using skills 004, 015, 060" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

