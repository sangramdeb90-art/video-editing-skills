---
name: 020-room-reverb-remover
description: "Skill 020: Reduces the echo tail of bare indoor rooms: downward expander shortens reverb between words, plus de-boom and noise floor cleanup. Use when the user says skill 020, 'room-reverb-remover', or asks to remove echo, de-reverb, room echo, sounds echoey."
id: "020"
category: shared
roll_type: audio
dependencies: ["ffmpeg"]
trigger_keywords: ["remove echo", "de-reverb", "room echo", "sounds echoey"]
---

# 020 · Room Reverb Remover

**shared foundation** · audio · pipeline stage 40 · output: video

## Purpose & visual effect
Reduces the echo tail of bare indoor rooms: downward expander shortens reverb between words, plus de-boom and noise floor cleanup. (Not a miracle: very echoey audio needs a better mic position.)

## When to use
Empty rooms, tiled bathrooms, gym halls recorded on a camera mic.

## When to skip
Treated rooms or lav mics close to the mouth.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_020.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `amount` | `0.6` | 0-1 strength |
| `room_hz` | `300` | boomy room frequency to cut |

## Quick prompt usage
- By number: "Apply skill 020"
- With overrides: "Apply skill 020 with amount=0.6"
- Example: "Apply skill 020 with amount=0.8"
- In a recipe: "Edit this video using skills 004, 015, 020" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

