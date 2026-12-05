---
name: 009-whisperx-word-timestamps
description: "Skill 009: Word-level transcript with millisecond timings (words.json, segments.json, transcript.txt) for every other skill. Use when the user says skill 009, 'whisperx-word-timestamps', or asks to transcribe, word timestamps, transcript, subtitles timing."
id: "009"
category: shared
roll_type: audio
dependencies: ["faster-whisper", "whisperx (optional)"]
trigger_keywords: ["transcribe", "word timestamps", "transcript", "subtitles timing"]
---

# 009 · Whisperx Word Timestamps

**shared foundation** · audio · pipeline stage 20 · output: file

## Purpose & visual effect
Word-level transcript with millisecond timings (words.json, segments.json, transcript.txt) for every other skill. Uses whisperX forced alignment when installed (or engine=whisperx), otherwise faster-whisper; resumable on long files.

## When to use
First step for any edit that touches words: captions, filler/retake cuts, keyword-timed graphics, chapters.

## When to skip
Videos with no speech.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_009.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `lang` | `auto` | hi (Hindi/Hinglish), en, or auto |
| `model` | `small` | tiny/base/small/medium/large-v3 (medium+ for Hinglish) |
| `engine` | `auto` | auto, whisperx (installs PyTorch, ~2 GB), faster, mlx |

## Quick prompt usage
- By number: "Apply skill 009"
- With overrides: "Apply skill 009 with lang=auto"
- Example: "Apply skill 009 with lang=hi model=medium"
- In a recipe: "Edit this video using skills 004, 009, 015" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Long-Form Science-Backed YouTube, Podcast / Interview (2 people)

