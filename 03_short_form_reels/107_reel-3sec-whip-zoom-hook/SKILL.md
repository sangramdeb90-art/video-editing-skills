---
name: 107-reel-3sec-whip-zoom-hook
description: "Skill 107: Opening hook: a fast whip zoom 100% -> 130% on the face, easing back to 105% by 2.5 s, with a whoosh and a bass drop on the hit. Use when the user says skill 107, 'reel-3sec-whip-zoom-hook', or asks to hook zoom, whip zoom, opening zoom, first 3 seconds."
id: "107"
category: reel
roll_type: hook
dependencies: ["ffmpeg"]
trigger_keywords: ["hook zoom", "whip zoom", "opening zoom", "first 3 seconds"]
---

# 107 · Reel 3Sec Whip Zoom Hook

**short-form reel (9:16)** · hook · pipeline stage 62 · output: video

## Purpose & visual effect
Opening hook: a fast whip zoom 100% -> 130% on the face, easing back to 105% by 2.5 s, with a whoosh and a bass drop on the hit.

## When to use
First 3 seconds of every talking reel; pairs with a bold hook caption.

## When to skip
Reels that open on B-roll or text (use 114/117).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_107.mp4` next to the input (reports/data go in `<video>_work/`). Uses word timings when present (from 009/010/011); works without them.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `peak` | `1.3` | peak zoom |
| `settle` | `1.05` | zoom it settles to |
| `hit` | `0.25` | time of the zoom peak (s) |
| `end` | `2.5` | when the hook ends (s) |
| `sfx` | `True` | whoosh + bass drop |
| `sfx_db` | `-18.0` | SFX level dB |

## Quick prompt usage
- By number: "Apply skill 107"
- With overrides: "Apply skill 107 with peak=1.3"
- Example: "Apply skill 107 with peak=1.35"
- In a recipe: "Edit this video using skills 004, 015, 107" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Hinglish Fitness Myth-Busting Reel, High-Retention Instagram Reel, Long Video -> Shorts

