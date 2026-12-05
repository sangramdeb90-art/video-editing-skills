---
name: 072-croll-quote-callout-frame
description: "Skill 072: Stylised quote card: oversized quotation marks, the quote in an elegant serif typed in phrase by phrase, and the attribution. Use when the user says skill 072, 'croll-quote-callout-frame', or asks to quote card, quote on screen, callout quote."
id: "072"
category: long-form
roll_type: C-roll
dependencies: ["ffmpeg"]
trigger_keywords: ["quote card", "quote on screen", "callout quote"]
---

# 072 · Croll Quote Callout Frame

**long-form YouTube (16:9)** · C-roll (graphics/data) · pipeline stage 80 · output: video

## Purpose & visual effect
Stylised quote card: oversized quotation marks, the quote in an elegant serif typed in phrase by phrase, and the attribution.

## When to use
Quoting experts, books, comments, your own key line.

## When to skip
Long quotes (> 25 words).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_072.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `quote` | `Discipline is choosing between what you want now and what you want most.` | the quote |
| `by` | `— Abraham Lincoln (attributed)` | attribution |
| `start` | `1.0` | start |
| `dur` | `6.0` | length |
| `accent` | `` | quote-mark colour |

## Quick prompt usage
- By number: "Apply skill 072"
- With overrides: "Apply skill 072 with quote=Discipline is choosing between what you want now and what you want most."
- Example: "Apply skill 072 with quote="..." by="— Andrew Huberman""
- In a recipe: "Edit this video using skills 004, 015, 072" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

