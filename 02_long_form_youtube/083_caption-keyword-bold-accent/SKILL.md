---
name: 083-caption-keyword-bold-accent
description: "Skill 083: Clean captions where key numbers and nouns are coloured in your accent (auto-picked: numbers, your keywords, else the longest word). Use when the user says skill 083, 'caption-keyword-bold-accent', or asks to highlight keywords, accent captions, colour numbers in captions."
id: "083"
category: long-form
roll_type: graphics
dependencies: ["ffmpeg"]
trigger_keywords: ["highlight keywords", "accent captions", "colour numbers in captions"]
---

# 083 · Caption Keyword Bold Accent

**long-form YouTube (16:9)** · graphics · pipeline stage 85 · output: video

## Purpose & visual effect
Clean captions where key numbers and nouns are coloured in your accent (auto-picked: numbers, your keywords, else the longest word).

## When to use
Educational long-form: numbers and key terms pop without being loud.

## When to skip
When every line already has a graphic.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_083.mp4` next to the input (reports/data go in `<video>_work/`). Needs word timings: run skill 009 (or 010/011) first.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `font` | `` | font (default: theme / Inter Bold; Poppins for Devanagari) |
| `size` | `1.0` | text size multiplier |
| `y` | `92.0` | caption baseline, % from the top |
| `hl` | `#FFD23F` | accent colour |
| `keywords` | `` | extra keywords to always highlight, comma-separated |

## Quick prompt usage
- By number: "Apply skill 083"
- With overrides: "Apply skill 083 with font="
- Example: "Apply skill 083 with hl=#00E5FF keywords=protein,creatine"
- In a recipe: "Edit this video using skills 004, 015, 083" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

