---
name: 085-title-kinetic-stomp-opener
description: "Skill 085: Bold word-by-word intro title: each word slams onto the screen on a beat (from the music, or every ~0.35 s) with a scale stomp and camera shake. Use when the user says skill 085, 'title-kinetic-stomp-opener', or asks to stomp title, kinetic intro, beat synced title."
id: "085"
category: long-form
roll_type: graphics
dependencies: ["ffmpeg"]
trigger_keywords: ["stomp title", "kinetic intro", "beat synced title"]
---

# 085 · Title Kinetic Stomp Opener

**long-form YouTube (16:9)** · graphics · pipeline stage 84 · output: video

## Purpose & visual effect
Bold word-by-word intro title: each word slams onto the screen on a beat (from the music, or every ~0.35 s) with a scale stomp and camera shake.

## When to use
High-energy intros, hype segments, gym/car videos.

## When to skip
Calm or serious topics.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_085.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `text` | `NO MORE FAKE GAINS` | words of the title |
| `start` | `0.0` | start |
| `music` | `` | music to sync stomps to (optional) |
| `interval` | `0.35` | seconds between words if no music |
| `color` | `#FFFFFF` | text colour |
| `accent` | `#FF3B30` | last word colour |

## Quick prompt usage
- By number: "Apply skill 085"
- With overrides: "Apply skill 085 with text=NO MORE FAKE GAINS"
- Example: "Apply skill 085 with text="BUILD BIGGER LATS" music=beat.mp3"
- In a recipe: "Edit this video using skills 004, 015, 085" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

