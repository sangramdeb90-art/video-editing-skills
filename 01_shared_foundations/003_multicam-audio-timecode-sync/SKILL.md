---
name: 003-multicam-audio-timecode-sync
description: "Skill 003: Lines up clips from several cameras (e.g. Use when the user says skill 003, 'multicam-audio-timecode-sync', or asks to sync cameras, multicam, align audio, sync clips."
id: "003"
category: shared
roll_type: A-roll
dependencies: ["ffmpeg"]
trigger_keywords: ["sync cameras", "multicam", "align audio", "sync clips"]
---

# 003 · Multicam Audio Timecode Sync

**shared foundation** · A-roll (the speaker) · pipeline stage 10 · output: file

## Purpose & visual effect
Lines up clips from several cameras (e.g. Sony A7C, ZV-E10, DJI Osmo Pocket 3) by matching their audio waveforms, then writes trimmed/padded copies that all start at the same moment as the main camera.

## When to use
Multi-camera talking videos/podcasts where every camera recorded scratch audio.

## When to skip
A camera recorded no audio (sync by a clap frame manually), or clips are from different takes.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_003.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.
Inputs: main camera video + clips=other1.mp4|other2.mp4

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `clips` | `` | other camera files, joined with | |
| `max_offset` | `120.0` | search window in seconds |
| `render` | `True` | write synced copies (otherwise only sync.json) |

## Quick prompt usage
- By number: "Apply skill 003"
- With overrides: "Apply skill 003 with clips="
- Example: "Apply skill 003 with clips=zve10.mp4|osmo.mp4"
- In a recipe: "Edit this video using skills 003, 004, 015" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: YouTube Fitness / Car Deep-Dive (16:9), Podcast / Interview (2 people)

