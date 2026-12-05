---
name: 175-reel-greenscreen-explainer-side-swap
description: "Skill 175: Green-screen explainer without a green screen: your images/screenshots fill the frame and you are cut out (AI segmentation), scaled down and parked at the bottom corner, swapping sides with each new image every few seconds. Use when the user says skill 175, 'reel-greenscreen-explainer-side-swap', or asks to green screen explainer, side swap, images behind me, explain over screenshots."
id: "175"
category: reel
roll_type: layout
dependencies: ["ffmpeg"]
trigger_keywords: ["green screen explainer", "side swap", "images behind me", "explain over screenshots"]
---

# 175 · Reel Greenscreen Explainer Side Swap

**short-form reel (9:16)** · layout · pipeline stage 57 · output: video

## Purpose & visual effect
Green-screen explainer without a green screen: your images/screenshots fill the frame and you are cut out (AI segmentation), scaled down and parked at the bottom corner, swapping sides with each new image every few seconds.

## When to use
Explainers, news, reacting to a screenshot/chart/article, "here is the study" moments.

## When to skip
When you have no visuals to show (use 091 captions on the plain shot).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_175.mp4` next to the input (reports/data go in `<video>_work/`). Uses word timings when present (from 009/010/011); works without them.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `images` | `` | images in order, separated by | (required) |
| `every` | `5.0` | seconds per image |
| `at` | `` | optional start times per image, | separated (seconds or word:xyz); overrides every |
| `scale` | `0.62` | presenter size vs the frame 0.4-0.8 |
| `side` | `right` | first side: right or left (then alternates) |
| `swap` | `True` | alternate sides per image |
| `start` | `0.0` | start |
| `end` | `` | end (default: after the last image) |
| `outline` | `0` | white sticker outline around you in px (0 = none) |
| `edge` | `0.5` | mask edge softness 0-1 |

## Quick prompt usage
- By number: "Apply skill 175"
- With overrides: "Apply skill 175 with images="
- Example: "Apply skill 175 with images=study.png|chart.png|meme.jpg every=5"
- In a recipe: "Edit this video using skills 004, 015, 175" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

