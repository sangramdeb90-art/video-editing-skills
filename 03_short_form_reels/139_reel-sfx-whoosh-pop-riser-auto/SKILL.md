---
name: 139-reel-sfx-whoosh-pop-riser-auto
description: "Skill 139: Auto sound design: whooshes on every cut/transition, soft pops on emphasised keywords, and a riser into the hook payoff, all at a quiet level under your voice (your own sfx/<name>.wav files are used if present). Use when the user says skill 139, 'reel-sfx-whoosh-pop-riser-auto', or asks to sound effects, auto sfx, whoosh, add sfx."
id: "139"
category: reel
roll_type: sound
dependencies: ["ffmpeg"]
trigger_keywords: ["sound effects", "auto sfx", "whoosh", "add sfx"]
---

# 139 · Reel Sfx Whoosh Pop Riser Auto

**short-form reel (9:16)** · sound · pipeline stage 91 · output: video

## Purpose & visual effect
Auto sound design: whooshes on every cut/transition, soft pops on emphasised keywords, and a riser into the hook payoff, all at a quiet level under your voice (your own sfx/<name>.wav files are used if present).

## When to use
Every edited reel, last before loudness (015).

## When to skip
Calm/ASMR content (or set pops=false).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_139.mp4` next to the input (reports/data go in `<video>_work/`). Uses word timings when present (from 009/010/011); works without them.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `cuts` | `auto` | auto (detect), none, or times joined with | |
| `pops` | `True` | pop on keywords |
| `max_pops` | `8` | max pops |
| `riser_to` | `` | time/word the riser builds into (e.g. the reveal) |
| `level_db` | `-24.0` | SFX level dB |

## Quick prompt usage
- By number: "Apply skill 139"
- With overrides: "Apply skill 139 with cuts=auto"
- Example: "Apply skill 139 with riser_to=word:secret level_db=-22"
- In a recipe: "Edit this video using skills 004, 015, 139" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Hinglish Fitness Myth-Busting Reel, High-Retention Instagram Reel, My Hinglish Fitness Reel (clean, voice untouched), Car Review & Telemetry Reel, Transformation / Photo Comparison Reel, Format 1 · Mono Gold Depth (B&W + 3D text behind you)

