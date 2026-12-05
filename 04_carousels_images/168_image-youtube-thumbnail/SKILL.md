---
name: 168-image-youtube-thumbnail
description: "Skill 168: Builds a 1280x720 YouTube thumbnail from a photo/frame: you cut out with a white outline on the right, a glowing coloured background, and 2-4 huge words on the left (3D, high contrast), readable at phone size. Use when the user says skill 168, 'image-youtube-thumbnail', or asks to youtube thumbnail, thumbnail, yt thumbnail."
id: "168"
category: carousel
roll_type: image
dependencies: ["ffmpeg"]
trigger_keywords: ["youtube thumbnail", "thumbnail", "yt thumbnail"]
---

# 168 · Image Youtube Thumbnail

**carousel & image (photos/slides)** · photo editing · pipeline stage 30 · output: image

## Purpose & visual effect
Builds a 1280x720 YouTube thumbnail from a photo/frame: you cut out with a white outline on the right, a glowing coloured background, and 2-4 huge words on the left (3D, high contrast), readable at phone size.

## When to use
Every long-form video (pairs with 150 for reels).

## When to skip
Channels with a fixed thumbnail template.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_168.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.
Inputs: photo or video frame (png/jpg)

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `text` | `PROTEIN MYTH` | 2-4 words |
| `color` | `` | accent / glow colour |
| `bg` | `glow` | glow, blur or an image path |
| `side` | `right` | where you stand: right or left |

## Quick prompt usage
- By number: "Apply skill 168"
- With overrides: "Apply skill 168 with text=PROTEIN MYTH"
- Example: "Apply skill 168 to me.jpg with text="I QUIT SUGAR""
- In a recipe: "Edit this video using skills 004, 015, 168" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: YouTube Thumbnail from a Frame

