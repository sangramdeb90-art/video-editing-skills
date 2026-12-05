---
name: 025-film-grain-35mm-halation
description: "Skill 025: Organic 35 mm look: fine moving grain plus warm red-orange halation bloom around bright highlights. Use when the user says skill 025, 'film-grain-35mm-halation', or asks to film grain, 35mm, halation, filmic."
id: "025"
category: shared
roll_type: color
dependencies: ["ffmpeg"]
trigger_keywords: ["film grain", "35mm", "halation", "filmic"]
---

# 025 · Film Grain 35Mm Halation

**shared foundation** · colour · pipeline stage 58 · output: video

## Purpose & visual effect
Organic 35 mm look: fine moving grain plus warm red-orange halation bloom around bright highlights.

## When to use
Cinematic vlogs, travel, storytelling intros; to hide banding in skies.

## When to skip
Text-heavy screen recordings; very compressed delivery where grain turns to mush.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_025.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `grain` | `7` | grain strength (0-20) |
| `halation` | `0.35` | 0-1 bloom strength |
| `threshold` | `0.78` | how bright a pixel must be to bloom |

## Quick prompt usage
- By number: "Apply skill 025"
- With overrides: "Apply skill 025 with grain=7"
- Example: "Apply skill 025 with grain=10 halation=0.5"
- In a recipe: "Edit this video using skills 004, 015, 025" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Long-Form Travel & Automotive Vlog

