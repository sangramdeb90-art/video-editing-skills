---
name: 172-image-batch-export-web
description: "Skill 172: Exports photos at the right size for each platform (Instagram 1080x1350, story, LinkedIn, X, YouTube, web), sRGB JPEG with EXIF/location stripped, under a size limit. Use when the user says skill 172, 'image-batch-export-web', or asks to export for instagram, resize photos, compress images, strip exif."
id: "172"
category: carousel
roll_type: export
dependencies: ["ffmpeg"]
trigger_keywords: ["export for instagram", "resize photos", "compress images", "strip exif"]
---

# 172 · Image Batch Export Web

**carousel & image (photos/slides)** · export · pipeline stage 99 · output: image

## Purpose & visual effect
Exports photos at the right size for each platform (Instagram 1080x1350, story, LinkedIn, X, YouTube, web), sRGB JPEG with EXIF/location stripped, under a size limit.

## When to use
Last step before uploading anything.

## When to skip
Print work (needs full resolution).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_172.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.
Inputs: photo or folder

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `platform` | `instagram` | instagram, story, linkedin, twitter, youtube or web |
| `quality` | `88` | JPEG quality |
| `max_kb` | `1500` | try to stay under this file size (KB) |
| `fit` | `cover` | cover (crop) or contain (pad) |

## Quick prompt usage
- By number: "Apply skill 172"
- With overrides: "Apply skill 172 with platform=instagram"
- Example: "Apply skill 172 to photos/ with platform=linkedin"
- In a recipe: "Edit this video using skills 004, 015, 172" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Photo Post (enhance, grade, crop, export)

