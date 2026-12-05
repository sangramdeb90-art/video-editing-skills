---
name: 090-font-system-luxury-serif-contrast
description: "Skill 090: Sets the typography to Playfair Display titles + Inter body (Helvetica Neue substitute) with a gold accent: premium, editorial contrast. Use when the user says skill 090, 'font-system-luxury-serif-contrast', or asks to luxury fonts, serif typography, premium look."
id: "090"
category: long-form
roll_type: graphics
dependencies: ["ffmpeg"]
trigger_keywords: ["luxury fonts", "serif typography", "premium look"]
---

# 090 · Font System Luxury Serif Contrast

**long-form YouTube (16:9)** · graphics · pipeline stage 1 · output: file

## Purpose & visual effect
Sets the typography to Playfair Display titles + Inter body (Helvetica Neue substitute) with a gold accent: premium, editorial contrast.

## When to use
Luxury cars, watches, fashion, travel films, premium brand deals.

## When to skip
High-energy gym/hype edits.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_090.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `accent` | `` | override the accent colour |

## Quick prompt usage
- By number: "Apply skill 090"
- With overrides: "Apply skill 090 with accent="
- Example: "Apply skill 090 with accent=#C9A227"
- In a recipe: "Edit this video using skills 004, 015, 090" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

