---
name: silence-trim
description: Tighten pauses, remove dead air and cut retakes or flubs from a long talking video, working on the local file. Plans first (shows how much time is saved), then renders. Use when the user says cut the silences, tighten it up, remove retakes / mistakes, make it shorter, or jump-cut.
---

# Silence trim (jump cuts for long-form)

## Steps
1. Needs `<video>_work/audio.wav` (from `long-video-prep`) and ideally `words.json` (from `transcribe`).
2. **Plan:** `python3 scripts/trim.py plan "<video>"`. Prints e.g. `21:14.0 -> 17:02.5`. Defaults suit a calm talking video:
   - `--min-gap 0.7` only pauses longer than 0.7 s are touched
   - `--keep-gap 0.3` 0.3 s of breathing room stays at every cut (0.2 for a punchier, reel-like pace; 0.4+ for teaching/explaining)
   - `--noise -35` raise to `-30` if a fan/AC/gym noise means nothing is detected as silence
3. **Retakes and flubs (the big win on long videos).** Read `transcript.txt` and look for: a sentence started, stopped and said again; "sorry", "ek second", "let me redo that", "cut this"; long off-topic tangents the user wants out. Write `<work>/cuts_extra.json`:
   ```json
   {"remove": [[83.2, 97.9, "first take of the intro"], [412.0, 415.6, "phone buzz"]]}
   ```
   Use `words.json` times: start at the first word of the bad take, end at the first word of the good take. Keep the LAST take unless the user says otherwise. Run plan again with `--extra <work>/cuts_extra.json`. List the retake cuts for the user (time + what was said) so they can veto any.
4. **Render:** `python3 scripts/trim.py render "<video>"` -> `<video-name>_trimmed.mp4` (CRF 18, high quality, for further editing). Resumable.
5. All later steps (captions, chapters, shorts) use `<work>/words.trimmed.json`, already remapped to the new timeline. Rename/copy it to `words.json` in a new work folder for the trimmed file, or pass it explicitly.

## Rules
- Never cut inside a word: cuts land only in detected silence or at word boundaries from words.json.
- Don't over-tighten teaching content. If the user hasn't said the pace, use the defaults and offer 0.2 s as an option.
- Check 3 or 4 cut points on the proxy or output (ffmpeg a 4 s clip around each) if the speaker moves a lot: jump cuts on a moving speaker can look jarring; suggest `--keep-gap 0.4` or covering them with punch-ins (see `export-presets` notes).
