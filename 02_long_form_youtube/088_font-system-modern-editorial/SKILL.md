---
name: 088-font-system-modern-editorial
description: "Skill 088: Sets the typography for this video to Montserrat Bold titles + Inter body (clean, modern, editorial): writes theme.json that every graphics/caption skill then uses, and a specimen PNG. Use when the user says skill 088, 'font-system-modern-editorial', or asks to modern fonts, editorial typography, montserrat inter."
id: "088"
category: long-form
roll_type: graphics
dependencies: ["ffmpeg"]
trigger_keywords: ["modern fonts", "editorial typography", "montserrat inter"]
---

# 088 · Font System Modern Editorial

**long-form YouTube (16:9)** · graphics · pipeline stage 1 · output: file

## Purpose & visual effect
Sets the typography for this video to Montserrat Bold titles + Inter body (clean, modern, editorial): writes theme.json that every graphics/caption skill then uses, and a specimen PNG.

## When to use
Education, fitness, business channels. Run before graphics skills.

## When to skip
When a brand font is mandatory (pass font= per skill).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_088.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `accent` | `` | override the accent colour |

## Quick prompt usage
- By number: "Apply skill 088"
- With overrides: "Apply skill 088 with accent="
- Example: "Apply skill 088 with accent=#FF5A5F"
- In a recipe: "Edit this video using skills 004, 015, 088" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

