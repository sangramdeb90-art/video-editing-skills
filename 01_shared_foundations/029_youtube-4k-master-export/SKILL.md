---
name: 029-youtube-4k-master-export
description: "Skill 029: Final YouTube master: 3840x2160, HEVC 10-bit (or H.264 high bitrate), AAC 320k, faststart, Rec.709 tags; tone-maps HDR to SDR. Use when the user says skill 029, 'youtube-4k-master-export', or asks to export 4k, youtube master, final export."
id: "029"
category: shared
roll_type: A-roll
dependencies: ["ffmpeg"]
trigger_keywords: ["export 4k", "youtube master", "final export"]
---

# 029 · Youtube 4K Master Export

**shared foundation** · A-roll (the speaker) · pipeline stage 99 · output: video

## Purpose & visual effect
Final YouTube master: 3840x2160, HEVC 10-bit (or H.264 high bitrate), AAC 320k, faststart, Rec.709 tags; tone-maps HDR to SDR.

## When to use
Final long-form upload from 4K (or upscaled 1080p for better YouTube bitrate).

## When to skip
Reels (use 030).

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_029.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `codec` | `hevc` | hevc (10-bit, smaller) or h264 |
| `quality` | `18` | CRF (lower = bigger/better) |
| `upscale` | `True` | upscale 1080p to 4K |
| `sdr` | `True` | tone-map HDR to SDR |

## Quick prompt usage
- By number: "Apply skill 029"
- With overrides: "Apply skill 029 with codec=hevc"
- Example: "Apply skill 029 with codec=h264"
- In a recipe: "Edit this video using skills 004, 015, 029" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.
- Part of recipes: Long-Form Science-Backed YouTube, Long-Form Travel & Automotive Vlog, Podcast / Interview (2 people)

