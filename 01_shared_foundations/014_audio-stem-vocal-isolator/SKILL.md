---
name: 014-audio-stem-vocal-isolator
description: "Skill 014: Cleans the voice: removes AC/mains hum (50 Hz + harmonics), rumble and steady gym/street noise. Use when the user says skill 014, 'audio-stem-vocal-isolator', or asks to remove background noise, ac hum, isolate voice, gym noise."
id: "014"
category: shared
roll_type: audio
dependencies: ["ffmpeg", "demucs (optional)"]
trigger_keywords: ["remove background noise", "ac hum", "isolate voice", "gym noise"]
---

# 014 · Audio Stem Vocal Isolator

**shared foundation** · audio · pipeline stage 40 · output: video

## Purpose & visual effect
Cleans the voice: removes AC/mains hum (50 Hz + harmonics), rumble and steady gym/street noise. mode=demucs separates the vocal stem with an AI model (installs PyTorch) for music or crowd-heavy backgrounds.

## When to use
Noisy gyms, fans/AC, traffic; music bleeding into the mic (demucs).

## When to skip
Clean studio audio (denoising always costs some naturalness); the user prefers the original voice untouched unless noise is a problem.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_014.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `mode` | `ffmpeg` | ffmpeg (fast, filters) or demucs (AI stem separation, slow first run) |
| `strength` | `12.0` | noise reduction in dB for ffmpeg mode (6 = gentle, 20 = strong) |
| `hum_hz` | `50` | mains hum: 50 (India/EU) or 60 (US); 0 = off |

## Quick prompt usage
- By number: "Apply skill 014"
- With overrides: "Apply skill 014 with mode=ffmpeg"
- Example: "Apply skill 014 with strength=8"
- In a recipe: "Edit this video using skills 004, 014, 015" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

