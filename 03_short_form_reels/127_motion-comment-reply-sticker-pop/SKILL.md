---
name: 127-motion-comment-reply-sticker-pop
description: "Skill 127: Instagram-style 'Replying to @user's comment' sticker (white bubble, avatar, comment text) that pops in with a spring and stays. Use when the user says skill 127, 'motion-comment-reply-sticker-pop', or asks to reply to comment, comment sticker, answering comment."
id: "127"
category: reel
roll_type: motion
dependencies: ["ffmpeg"]
trigger_keywords: ["reply to comment", "comment sticker", "answering comment"]
---

# 127 · Motion Comment Reply Sticker Pop

**short-form reel (9:16)** · motion · pipeline stage 79 · output: video

## Purpose & visual effect
Instagram-style "Replying to @user's comment" sticker (white bubble, avatar, comment text) that pops in with a spring and stays.

## When to use
Reels that answer a viewer comment/question.

## When to skip
Fake comments presented as real.

## Run it
All paths are relative to this skill folder; use absolute paths for the video. Never ask the user to run commands; run them yourself.
```bash
python3 scripts/run.py "<video>"                                  # defaults
python3 scripts/run.py "<video>" --set key=value --set key2=value  # overrides
python3 scripts/run.py "<video>" --preview 4-10 --still 2          # fast check on 6 s, saves a PNG at 2 s
```
Output: `<video>_127.mp4` next to the input (reports/data go in `<video>_work/`). Does not need a transcript.

## Parameters & defaults
| Parameter | Default | What it does |
|---|---|---|
| `user` | `fitfan_21` | commenter handle (no @) |
| `comment` | `Bhai protein powder safe hai kya?` | comment text |
| `start` | `0.0` | start |
| `dur` | `4.0` | length (0 = whole video) |
| `y` | `0.2` | centre height 0-1 |

## Quick prompt usage
- By number: "Apply skill 127"
- With overrides: "Apply skill 127 with user=fitfan_21"
- Example: "Apply skill 127 with user=rahul.lifts comment="Creatine safe?""
- In a recipe: "Edit this video using skills 004, 015, 127" (the runner orders them by pipeline stage)

## Check before delivering
- Run with `--preview` on the busiest 5-8 s first and look at the `--still` frame: nothing covers a face, text is readable, nothing is cut off.
- Watch/listen to the full output once; it drafts, the user approves.

