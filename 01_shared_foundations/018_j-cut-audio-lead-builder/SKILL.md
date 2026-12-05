---
name: 018-j-cut-audio-lead-builder
description: "Skill 018: J-cuts: at every edit the NEXT clip's audio starts earlier (default 0.4 s) while the previous picture is still on screen, so cuts feel motivated and smooth. Use when the user says skill 018, 'j-cut-audio-lead-builder', or asks to j cut, audio lead, pre-lap."
id: "018"
category: shared
roll_type: audio
dependencies: ["ffmpeg"]
trigger_keywords: ["j cut", "audio lead", "pre-lap"]
---

# 018 · J Cut Audio Lead Builder

**shared foundation** · audio · pipeline stage 35 · output: video

## Purpose & visual effect
J-cuts: at every edit the NEXT clip's audio starts earlier (default 0.4 s) while the previous picture is still on screen, so cuts feel motivated and smooth.

## When to use
Interviews, vlogs, scene changes, after 004/006 cuts (uses their cuts.json automatically).

## When to skip
Fast meme pacing where hard cuts are the style.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_018.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.
Inputs: a cuts.json from 004/005/006, or clips=a.mp4|b.mp4, or edl=edit.json

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `lead` | `0.4` | how early the next audio comes in (s) |
| `clips` | `` | files to join with | |
| `edl` | `` | edit list JSON [{file,in,out}] |

## Quick prompt usage
- By number: "Apply skill 018"
- With overrides: "Apply skill 018 with lead=0.4"
- Example: "Apply skill 018 with lead=0.5"
- In a recipe: "Edit this video using skills 004, 015, 018" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

