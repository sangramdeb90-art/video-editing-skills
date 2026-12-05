---
name: 126-motion-ios-notification-dm-popup
description: "Skill 126: An iOS-style notification banner (frosted glass, app icon, sender, message) drops in from the top with a ding, then slides away. Use when the user says skill 126, 'motion-ios-notification-dm-popup', or asks to notification, imessage popup, dm popup, ios banner."
id: "126"
category: reel
roll_type: motion
dependencies: ["ffmpeg"]
trigger_keywords: ["notification", "imessage popup", "dm popup", "ios banner"]
---

# 126 · Motion Ios Notification Dm Popup

**short-form reel (9:16)** · motion · pipeline stage 79 · output: video

## Purpose & visual effect
An iOS-style notification banner (frosted glass, app icon, sender, message) drops in from the top with a ding, then slides away.

## When to use
"When your coach texts you...", DMs, reminders, story beats.

## When to skip
Real people's names/messages without consent.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_126.mp4` next to the input (reports/data go in `<video>_work/`). Uses word timings when present (from 009/010/011); works without them.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `app` | `MESSAGES` | app name |
| `sender` | `Coach` | sender / title |
| `text` | `Bro you skipped leg day again 👀` | message |
| `start` | `1.0` | start (s/word) |
| `dur` | `3.0` | length |
| `icon_color` | `#34C759` | app icon colour |
| `sfx` | `True` | ding |

## Quick prompt usage
- By number: "Apply skill 126"
- With overrides: "Apply skill 126 with app=MESSAGES"
- Example: "Apply skill 126 with sender="Mom" text="Khana kha liya?""
- In a recipe: "Edit this video using skills 004, 015, 126" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

