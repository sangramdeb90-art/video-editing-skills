---
name: 081-caption-bilingual-hinglish-dual-stack
description: "Skill 081: Two stacked caption lines: top line (English, or Roman Hinglish) and bottom line (Hindi Devanagari / Hinglish) in a second colour. Use when the user says skill 081, 'caption-bilingual-hinglish-dual-stack', or asks to bilingual captions, english and hindi subtitles, dual subtitles."
id: "081"
category: long-form
roll_type: graphics
dependencies: ["ffmpeg"]
trigger_keywords: ["bilingual captions", "english and hindi subtitles", "dual subtitles"]
---

# 081 · Caption Bilingual Hinglish Dual Stack

**long-form YouTube (16:9)** · graphics · pipeline stage 85 · output: video

## Purpose & visual effect
Two stacked caption lines: top line (English, or Roman Hinglish) and bottom line (Hindi Devanagari / Hinglish) in a second colour. Give Claude-written translations in cues.json for a true English line.

## When to use
Bilingual audiences, Hindi videos you want English viewers to follow.

## When to skip
Fast reels (two lines are too much to read).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_081.mp4` next to the input (reports/data go in `<video>_work/`). Needs word timings: run skill 009 (or 010/011) first.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `font` | `` | font (default: theme / Inter Bold; Poppins for Devanagari) |
| `size` | `1.0` | text size multiplier |
| `y` | `92.0` | caption baseline, % from the top |
| `cues` | `` | cues.json [{s,e,top,bottom}] with translations (optional) |
| `color2` | `#FFE08A` | bottom line colour |

## Quick prompt usage
- By number: "Apply skill 081"
- With overrides: "Apply skill 081 with font="
- Example: "Apply skill 081 with cues=cues.json"
- In a recipe: "Edit this video using skills 004, 015, 081" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

