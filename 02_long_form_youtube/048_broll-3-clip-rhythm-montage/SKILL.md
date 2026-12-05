---
name: 048-broll-3-clip-rhythm-montage
description: "Skill 048: Builds a punchy montage from 3+ B-roll clips cut exactly on the music's beats (beat grid detected from the track). Use when the user says skill 048, 'broll-3-clip-rhythm-montage', or asks to beat montage, cut to the beat, broll montage."
id: "048"
category: long-form
roll_type: B-roll
dependencies: ["ffmpeg"]
trigger_keywords: ["beat montage", "cut to the beat", "broll montage"]
---

# 048 · Broll 3 Clip Rhythm Montage

**long-form YouTube (16:9)** · B-roll (cutaways) · pipeline stage 70 · output: video

## Purpose & visual effect
Builds a punchy montage from 3+ B-roll clips cut exactly on the music's beats (beat grid detected from the track).

## When to use
Intros, transitions between chapters, gym/travel/car sequences.

## When to skip
When there is no music (use 045/059 transitions instead).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_048.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.
Inputs: clips=a.mp4|b.mp4|c.mp4 + music=track.mp3 (the input video is used as the first clip)

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `clips` | `` | B-roll files joined with | (3 or more) |
| `music` | `` | music track (required) |
| `beats` | `2` | beats per shot |
| `dur` | `8.0` | montage length (s) |
| `start` | `0.0` | where to start in the music (s) |

## Quick prompt usage
- By number: "Apply skill 048"
- With overrides: "Apply skill 048 with clips="
- Example: "Apply skill 048 with clips=a.mp4|b.mp4|c.mp4 music=beat.mp3"
- In a recipe: "Edit this video using skills 004, 015, 048" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

