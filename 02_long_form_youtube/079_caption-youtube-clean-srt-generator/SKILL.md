---
name: 079-caption-youtube-clean-srt-generator
description: "Skill 079: Standard closed-caption files (.srt + .vtt): readable 2-line cues, max ~42 characters per line, never overlapping, timed to speech. Use when the user says skill 079, 'caption-youtube-clean-srt-generator', or asks to srt, subtitle file, closed captions, vtt."
id: "079"
category: long-form
roll_type: graphics
dependencies: ["ffmpeg"]
trigger_keywords: ["srt", "subtitle file", "closed captions", "vtt"]
---

# 079 · Caption Youtube Clean Srt Generator

**long-form YouTube (16:9)** · graphics · pipeline stage 86 · output: file

## Purpose & visual effect
Standard closed-caption files (.srt + .vtt): readable 2-line cues, max ~42 characters per line, never overlapping, timed to speech.

## When to use
Every YouTube long-form upload (Studio > Subtitles): searchable, viewer can switch them off, no re-render.

## When to skip
Platforms without caption upload (burn captions instead: 080).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_079.mp4` next to the input (reports/data go in `<video>_work/`). Needs word timings: run skill 009 (or 010/011) first.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `max_chars` | `42` | characters per line |
| `lines` | `2` | lines per cue |

## Quick prompt usage
- By number: "Apply skill 079"
- With overrides: "Apply skill 079 with max_chars=42"
- Example: "Apply skill 079 with max_chars=37"
- In a recipe: "Edit this video using skills 004, 015, 079" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Long-Form Science-Backed YouTube

