---
name: 148-reel-font-clean-tech-modern
description: "Skill 148: Sets the reel typography to clean tech: Plus Jakarta Sans titles + Inter ExtraBold captions, blue accent. Use when the user says skill 148, 'reel-font-clean-tech-modern', or asks to clean font, tech font, modern font."
id: "148"
category: reel
roll_type: graphics
dependencies: ["ffmpeg"]
trigger_keywords: ["clean font", "tech font", "modern font"]
---

# 148 · Reel Font Clean Tech Modern

**short-form reel (9:16)** · graphics · pipeline stage 1 · output: file

## Purpose & visual effect
Sets the reel typography to clean tech: Plus Jakarta Sans titles + Inter ExtraBold captions, blue accent.

## When to use
Tech, finance, productivity, SaaS, education reels.

## When to skip
Hype/gym (use 147).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_148.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `accent` | `` | override the accent colour |
| `font_file` | `` | your own licensed .ttf/.otf for titles (e.g. ClashDisplay-Bold.otf) |

## Quick prompt usage
- By number: "Apply skill 148"
- With overrides: "Apply skill 148 with accent="
- Example: "Apply skill 148 with accent=#22C55E"
- In a recipe: "Edit this video using skills 004, 015, 148" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

