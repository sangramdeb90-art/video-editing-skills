---
name: 167-image-text-overlay-poster
description: "Skill 167: Turns a photo into a poster/post: gradient for legibility, big headline (theme font), optional sub line and a tag pill, placed top or bottom away from the face. Use when the user says skill 167, 'image-text-overlay-poster', or asks to poster, text on photo, image post, headline on image."
id: "167"
category: carousel
roll_type: image
dependencies: ["ffmpeg"]
trigger_keywords: ["poster", "text on photo", "image post", "headline on image"]
---

# 167 · Image Text Overlay Poster

**carousel & image (photos/slides)** · photo editing · pipeline stage 30 · output: image

## Purpose & visual effect
Turns a photo into a poster/post: gradient for legibility, big headline (theme font), optional sub line and a tag pill, placed top or bottom away from the face.

## When to use
Single-image posts, announcements, event posters, quote-on-photo.

## When to skip
Busy photos with no calm area (use 164 bg first).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_167.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.
Inputs: photo or folder

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `headline` | `NO EXCUSES` | headline |
| `sub` | `` | sub line |
| `tag` | `` | small pill text e.g. NEW VIDEO |
| `position` | `auto` | auto, top or bottom |
| `color` | `` | accent colour |

## Quick prompt usage
- By number: "Apply skill 167"
- With overrides: "Apply skill 167 with headline=NO EXCUSES"
- Example: "Apply skill 167 to gym.jpg with headline="DAY 1" tag="NEW SERIES""
- In a recipe: "Edit this video using skills 004, 015, 167" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

