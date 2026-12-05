---
name: 087-title-chapter-corner-tag
description: "Skill 087: A small persistent pill in the top-left corner showing the current chapter name, sliding to the new name at each chapter start. Use when the user says skill 087, 'title-chapter-corner-tag', or asks to chapter tag, section label, corner chapter."
id: "087"
category: long-form
roll_type: graphics
dependencies: ["ffmpeg"]
trigger_keywords: ["chapter tag", "section label", "corner chapter"]
---

# 087 · Title Chapter Corner Tag

**long-form YouTube (16:9)** · graphics · pipeline stage 84 · output: video

## Purpose & visual effect
A small persistent pill in the top-left corner showing the current chapter name, sliding to the new name at each chapter start.

## When to use
Long tutorials/explainers so viewers who skip around know where they are.

## When to skip
When 070 already shows chapter names.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_087.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `chapters` | `` | chapters.json or "0:Intro|74:Grip|..." |
| `corner` | `top-left` | top-left or top-right |
| `accent` | `` | number colour |

## Quick prompt usage
- By number: "Apply skill 087"
- With overrides: "Apply skill 087 with chapters="
- Example: "Apply skill 087 with corner=top-right"
- In a recipe: "Edit this video using skills 004, 015, 087" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

