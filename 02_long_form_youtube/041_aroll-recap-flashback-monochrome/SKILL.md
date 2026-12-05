---
name: 041-aroll-recap-flashback-monochrome
description: "Skill 041: Black-and-white + vignette + light grain (and an optional 'REWIND' tag) while you reference an earlier moment or video. Use when the user says skill 041, 'aroll-recap-flashback-monochrome', or asks to flashback, black and white, recap, throwback."
id: "041"
category: long-form
roll_type: A-roll
dependencies: ["ffmpeg"]
trigger_keywords: ["flashback", "black and white", "recap", "throwback"]
---

# 041 · Aroll Recap Flashback Monochrome

**long-form YouTube (16:9)** · A-roll (the speaker) · pipeline stage 56 · output: video

## Purpose & visual effect
Black-and-white + vignette + light grain (and an optional "REWIND" tag) while you reference an earlier moment or video.

## When to use
"Remember when...", callbacks, quoting an older video, story flashbacks.

## When to skip
Long stretches (more than ~10 s gets tiring).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_041.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `start` | `` | start (s/word, required) |
| `end` | `` | end |
| `dur` | `5.0` | length if no end |
| `label` | `REWIND` | tag text ("" = none) |

## Quick prompt usage
- By number: "Apply skill 041"
- With overrides: "Apply skill 041 with start="
- Example: "Apply skill 041 with start=word:remember dur=6"
- In a recipe: "Edit this video using skills 004, 015, 041" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

