---
name: 013-transcript-profanity-censor-bleep
description: "Skill 013: Finds swear words (English + common Hindi/Hinglish) in the transcript and bleeps or mutes them; optionally blurs the mouth while the word is said. Use when the user says skill 013, 'transcript-profanity-censor-bleep', or asks to bleep, censor, beep swear words, family friendly."
id: "013"
category: shared
roll_type: audio
dependencies: ["ffmpeg"]
trigger_keywords: ["bleep", "censor", "beep swear words", "family friendly"]
---

# 013 · Transcript Profanity Censor Bleep

**shared foundation** · audio · pipeline stage 33 · output: video

## Purpose & visual effect
Finds swear words (English + common Hindi/Hinglish) in the transcript and bleeps or mutes them; optionally blurs the mouth while the word is said.

## When to use
Brand deals, YouTube monetisation, family-friendly cuts.

## When to skip
Uncensored versions; always review the list (the tool can miss creative spellings).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_013.mp4` next to the input (reports/data go in `<video>_work/`). Needs word timings: run skill 009 (or 010/011) first.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `mode` | `bleep` | bleep or mute |
| `extra` | `` | more words joined with | |
| `blur_mouth` | `False` | blur the lower face during each word |
| `pad_ms` | `40` | margin around each word (ms) |

## Quick prompt usage
- By number: "Apply skill 013"
- With overrides: "Apply skill 013 with mode=bleep"
- Example: "Apply skill 013 with mode=mute blur_mouth=true"
- In a recipe: "Edit this video using skills 004, 013, 015" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

