---
name: 034-aroll-multicam-wide-tight-switcher
description: "Skill 034: Alternates between a wide and a tight shot per sentence (or per speaker). Use when the user says skill 034, 'aroll-multicam-wide-tight-switcher', or asks to multicam, wide and tight, switch angles, two camera edit."
id: "034"
category: long-form
roll_type: A-roll
dependencies: ["ffmpeg"]
trigger_keywords: ["multicam", "wide and tight", "switch angles", "two camera edit"]
---

# 034 · Aroll Multicam Wide Tight Switcher

**long-form YouTube (16:9)** · A-roll (the speaker) · pipeline stage 62 · output: video

## Purpose & visual effect
Alternates between a wide and a tight shot per sentence (or per speaker). Uses a real second camera (tight=) when you have one, otherwise a sharp face-centred crop of the wide.

## When to use
Single-camera 4K talking heads (fake multicam), podcasts with a close-up camera (after 003 sync).

## When to skip
1080p sources without a second camera (the crop gets soft).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_034.mp4` next to the input (reports/data go in `<video>_work/`). Uses word timings when present (from 009/010/011); works without them.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `tight` | `` | synced close-up camera file (optional) |
| `crop` | `1.35` | virtual tight scale if no tight camera |
| `min_shot` | `2.5` | shortest shot (s) |
| `by_speaker` | `False` | switch on speaker changes (needs 012) |

## Quick prompt usage
- By number: "Apply skill 034"
- With overrides: "Apply skill 034 with tight="
- Example: "Apply skill 034 with tight=cam2_synced.mp4"
- In a recipe: "Edit this video using skills 004, 015, 034" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Podcast / Interview (2 people)

