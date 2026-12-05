---
name: 046-broll-semantic-keyword-matcher
description: "Skill 046: Reads the transcript and drops matching B-roll from your folder over the spoken nouns ('deadlift', 'protein', 'battery'): files are matched by name tags (or broll.json), each cutaway lasts ~2.5 s, never overlapping, while your voice continues. Use when the user says skill 046, 'broll-semantic-keyword-matcher', or asks to add broll, cover with broll, b-roll on keywords."
id: "046"
category: long-form
roll_type: B-roll
dependencies: ["ffmpeg"]
trigger_keywords: ["add broll", "cover with broll", "b-roll on keywords"]
---

# 046 · Broll Semantic Keyword Matcher

**long-form YouTube (16:9)** · B-roll (cutaways) · pipeline stage 70 · output: video

## Purpose & visual effect
Reads the transcript and drops matching B-roll from your folder over the spoken nouns ("deadlift", "protein", "battery"): files are matched by name tags (or broll.json), each cutaway lasts ~2.5 s, never overlapping, while your voice continues.

## When to use
Long-form talking videos with a B-roll library named by topic.

## When to skip
When you need exact creative placement (place clips by hand with 059/060 transitions).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_046.mp4` next to the input (reports/data go in `<video>_work/`). Needs word timings: run skill 009 (or 010/011) first.
Inputs: video + folder=broll/ (files named like deadlift_close.mp4, protein_scoop.jpg)

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `folder` | `` | B-roll folder (required) |
| `dur` | `2.5` | cutaway length (s) |
| `gap` | `6.0` | minimum seconds between cutaways |
| `max` | `40` | maximum cutaways |
| `fade` | `0.15` | fade in/out (s) |

## Quick prompt usage
- By number: "Apply skill 046"
- With overrides: "Apply skill 046 with folder="
- Example: "Apply skill 046 with folder=~/Videos/broll dur=3"
- In a recipe: "Edit this video using skills 004, 015, 046" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: YouTube Fitness / Car Deep-Dive (16:9)

