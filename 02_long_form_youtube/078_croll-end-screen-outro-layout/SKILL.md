---
name: 078-croll-end-screen-outro-layout
description: "Skill 078: YouTube end-screen layout for the last 20 s: the video blurs behind a title, two video slots (Next Video, Playlist) and a subscribe circle, placed where YouTube's end-screen elements go, so you can drop the real elements on top in YouTube Studio. Use when the user says skill 078, 'croll-end-screen-outro-layout', or asks to end screen, outro, watch next."
id: "078"
category: long-form
roll_type: C-roll
dependencies: ["ffmpeg"]
trigger_keywords: ["end screen", "outro", "watch next"]
---

# 078 · Croll End Screen Outro Layout

**long-form YouTube (16:9)** · C-roll (graphics/data) · pipeline stage 84 · output: video

## Purpose & visual effect
YouTube end-screen layout for the last 20 s: the video blurs behind a title, two video slots (Next Video, Playlist) and a subscribe circle, placed where YouTube's end-screen elements go, so you can drop the real elements on top in YouTube Studio.

## When to use
Every long-form outro.

## When to skip
Reels/shorts (no end screens).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_078.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `dur` | `20.0` | length (YouTube max 20 s) |
| `title` | `WATCH NEXT` | heading |
| `next_img` | `` | thumbnail for the next video slot (optional) |
| `playlist_img` | `` | thumbnail for the playlist slot (optional) |
| `accent` | `` | accent colour |

## Quick prompt usage
- By number: "Apply skill 078"
- With overrides: "Apply skill 078 with dur=20.0"
- Example: "Apply skill 078 with next_img=thumb.jpg"
- In a recipe: "Edit this video using skills 004, 015, 078" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

