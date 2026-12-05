---
name: 012-speaker-diarization-splitter
description: "Skill 012: Labels who speaks when (Host vs Guest) on every word ('spk': 1/2) and writes speakers.json with each person's talk time and segments. Use when the user says skill 012, 'speaker-diarization-splitter', or asks to who is speaking, diarization, host and guest, label speakers."
id: "012"
category: shared
roll_type: audio
dependencies: ["ffmpeg"]
trigger_keywords: ["who is speaking", "diarization", "host and guest", "label speakers"]
---

# 012 · Speaker Diarization Splitter

**shared foundation** · audio · pipeline stage 22 · output: file

## Purpose & visual effect
Labels who speaks when (Host vs Guest) on every word ("spk": 1/2) and writes speakers.json with each person's talk time and segments. Uses pyannote via whisperX when HF_TOKEN is set; otherwise a built-in voice-timbre clustering.

## When to use
Podcasts, interviews, two-person reels; before speaker-coloured captions (082) or wide/tight switching (034).

## When to skip
Solo videos.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_012.mp4` next to the input (reports/data go in `<video>_work/`). Needs word timings: run skill 009 (or 010/011) first.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `speakers` | `2` | number of people |
| `names` | `Host|Guest` | names in order of who speaks first, joined with | |

## Quick prompt usage
- By number: "Apply skill 012"
- With overrides: "Apply skill 012 with speakers=2"
- Example: "Apply skill 012 with names=Sangram|Coach"
- In a recipe: "Edit this video using skills 004, 012, 015" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Podcast / Interview (2 people)

