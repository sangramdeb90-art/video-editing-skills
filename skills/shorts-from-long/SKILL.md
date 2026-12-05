---
name: shorts-from-long
description: Cut vertical 9:16 shorts/reels out of a long horizontal video, auto-framing the speaker's face, from times the user gives or from highlights.json. Use when the user asks for shorts, reels or clips from a long video.
---

# Shorts from a long video

## Steps
1. Get the moments: from the user ("the bit where I talk about grip"), or plan them with the `chapters` skill (`highlights.json`). Snap start/end to word boundaries in `words.json`; start 0.1 s before the first word, end 0.3 s after the last.
2. Check the framing on one frame first: render a 3-second test (`--start S --end S+3`) and look at it. If the face is cut, use `--x` (0 to 1) or `--track static`.
3. Render:
   - one: `python3 scripts/short.py "<video>" --start 312.4 --end 361.0 --name rows-mistake --words <work>/words.json`
   - all highlights: `python3 scripts/short.py "<video>" --highlights <work>/highlights.json --words <work>/words.json`
   Output: `<video-name>_shorts/<name>.mp4`, 1080x1920, plus `<name>.words.json` with times starting at 0.
4. Captions on the short: `captions-long` with `--style bold-center --y 72` (or `karaoke`), using `<name>.words.json`. For a fully styled fitness reel, hand the short to `hinglish-fitness-reel`.

## Framing rules
- `--track auto` (default) follows the face smoothly if the speaker moves, and holds still if they don't (no "drunk camera").
- Two people in frame: face tracking picks the biggest face. Better to make two shorts or use `--x` per short.
- Screen recordings / slides: use `--no-crop` and let the user decide, or `--x` on the important part.
- Shorts must be under 60 s for YouTube Shorts; Instagram reels up to 90 s work best.
