---
name: 061-croll-lower-third-clean-editorial
description: "Skill 061: Minimal editorial lower third: a thin accent bar, name in bold and credential underneath, sliding in and out cleanly. Use when the user says skill 061, 'croll-lower-third-clean-editorial', or asks to lower third, name title, introduce guest."
id: "061"
category: long-form
roll_type: C-roll
dependencies: ["ffmpeg"]
trigger_keywords: ["lower third", "name title", "introduce guest"]
---

# 061 · Croll Lower Third Clean Editorial

**long-form YouTube (16:9)** · C-roll (graphics/data) · pipeline stage 80 · output: video

## Purpose & visual effect
Minimal editorial lower third: a thin accent bar, name in bold and credential underneath, sliding in and out cleanly.

## When to use
Introducing yourself or a guest, expert credentials, location of an interview.

## When to skip
Within the first second (let the viewer settle) or over busy bottom-left areas.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_061.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `name` | `Sangram Deb` | name line |
| `title` | `Fitness Coach · 8 yrs` | credential line |
| `start` | `1.0` | start (s/word) |
| `dur` | `5.0` | length (s) |
| `accent` | `` | accent colour (default theme / yellow) |

## Quick prompt usage
- By number: "Apply skill 061"
- With overrides: "Apply skill 061 with name=Sangram Deb"
- Example: "Apply skill 061 with name="Dr. Mehta" title="Sports Physio""
- In a recipe: "Edit this video using skills 004, 015, 061" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Podcast / Interview (2 people)

