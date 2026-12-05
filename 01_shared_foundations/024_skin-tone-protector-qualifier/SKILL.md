---
name: 024-skin-tone-protector-qualifier
description: "Skill 024: Applies any heavy LUT/grade but keeps skin tones natural by blending the original colour back wherever pixels are skin-hued. Use when the user says skill 024, 'skin-tone-protector-qualifier', or asks to protect skin, skin tones, faces look weird after lut."
id: "024"
category: shared
roll_type: color
dependencies: ["ffmpeg"]
trigger_keywords: ["protect skin", "skin tones", "faces look weird after lut"]
---

# 024 · Skin Tone Protector Qualifier

**shared foundation** · colour · pipeline stage 53 · output: video

## Purpose & visual effect
Applies any heavy LUT/grade but keeps skin tones natural by blending the original colour back wherever pixels are skin-hued.

## When to use
Strong creative LUTs that turn faces green/grey/orange.

## When to skip
Black-and-white grades.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_024.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `lut` | `teal-orange` | a .cube file, or a built-in: teal-orange, moody, crush, warm-film |
| `strength` | `0.8` | how much skin is protected (0-1) |

## Quick prompt usage
- By number: "Apply skill 024"
- With overrides: "Apply skill 024 with lut=teal-orange"
- Example: "Apply skill 024 with lut=mylook.cube"
- In a recipe: "Edit this video using skills 004, 015, 024" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

