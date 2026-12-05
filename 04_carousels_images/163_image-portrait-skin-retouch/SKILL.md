---
name: 163-image-portrait-skin-retouch
description: "Skill 163: Natural skin retouch: finds faces, builds a skin mask, smooths skin with an edge-preserving filter (keeps pores and edges), evens tone slightly and brightens the eyes area. Use when the user says skill 163, 'image-portrait-skin-retouch', or asks to skin retouch, smooth skin, retouch face, beauty."
id: "163"
category: carousel
roll_type: image
dependencies: ["ffmpeg"]
trigger_keywords: ["skin retouch", "smooth skin", "retouch face", "beauty"]
---

# 163 · Image Portrait Skin Retouch

**carousel & image (photos/slides)** · photo editing · pipeline stage 22 · output: image

## Purpose & visual effect
Natural skin retouch: finds faces, builds a skin mask, smooths skin with an edge-preserving filter (keeps pores and edges), evens tone slightly and brightens the eyes area. No plastic look at the default strength.

## When to use
Portraits, thumbnails, profile photos, carousel covers.

## When to skip
Body/physique photos where texture matters.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_163.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.
Inputs: photo or folder

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `strength` | `0.5` | smoothing 0-1 |
| `even` | `0.3` | tone evening 0-1 |

## Quick prompt usage
- By number: "Apply skill 163"
- With overrides: "Apply skill 163 with strength=0.5"
- Example: "Apply skill 163 to me.jpg with strength=0.4"
- In a recipe: "Edit this video using skills 004, 015, 163" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Photo Post (enhance, grade, crop, export), YouTube Thumbnail from a Frame

