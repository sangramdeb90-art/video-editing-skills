#!/usr/bin/env python3
"""Word-level transcript of a long video, from the local file.

usage: python transcribe.py <video-or-audio> [--lang hi|en|auto] [--model small] [--out <dir>]

Reads <name>_work/audio.wav when long-video-prep made one (much faster than decoding the video).
Writes into the work folder:
  words.json        [{"w": "word", "s": 1.23, "e": 1.51}, ...]   (s/e in seconds of the ORIGINAL video)
  segments.json     [{"s":..,"e":..,"text":..}, ...]             sentence-ish lines
  transcript.txt    "[00:01:23] text" per segment, easy to read and to plan chapters from
Progress is saved as it goes, so a stopped run continues where it left off.

Engines: mlx-whisper on Apple Silicon if installed, otherwise faster-whisper (installed into a
.venv next to this script on first use).
"""
import argparse, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
VENV = os.path.join(HERE, '..', '.venv')


def ensure_engine():
    try:
        import mlx_whisper  # noqa
        return 'mlx'
    except ImportError:
        pass
    try:
        import faster_whisper  # noqa
        return 'faster'
    except ImportError:
        pass
    py = os.path.join(VENV, 'bin', 'python') if os.name != 'nt' else os.path.join(VENV, 'Scripts', 'python.exe')
    if os.path.abspath(sys.executable) != os.path.abspath(py):
        if not os.path.exists(py):
            print('Installing the transcriber into this skill folder (one time, 1-2 minutes)...', flush=True)
            subprocess.run([sys.executable, '-m', 'venv', VENV], check=True)
            subprocess.run([py, '-m', 'pip', 'install', '-q', 'faster-whisper'], check=True)
        os.execv(py, [py] + sys.argv)
    sys.exit('Could not load faster-whisper')


def ts(t):
    t = int(t)
    return f'{t // 3600:02d}:{t % 3600 // 60:02d}:{t % 60:02d}'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('src')
    ap.add_argument('--lang', default='auto', help='hi for Hindi/Hinglish, en for English, auto to detect')
    ap.add_argument('--model', default=os.environ.get('WHISPER_MODEL', 'small'),
                    help='tiny/base/small/medium/large-v3. small is a good laptop default; medium+ for Hinglish accuracy')
    ap.add_argument('--out')
    a = ap.parse_args()

    engine = ensure_engine()
    base = os.path.splitext(a.src)[0]
    work = a.out or (base if base.endswith('_work') else base + '_work')
    os.makedirs(work, exist_ok=True)
    audio = os.path.join(work, 'audio.wav')
    if not os.path.exists(audio):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', a.src, '-vn', '-ac', '1', '-ar', '16000', audio], check=True)

    part = os.path.join(work, 'segments.partial.jsonl')
    done, start_at = [], 0.0
    if os.path.exists(part):
        done = [json.loads(l) for l in open(part) if l.strip()]
        if done:
            start_at = done[-1]['e']
            print(f'Resuming from {ts(start_at)} ({len(done)} lines already done)')

    lang = None if a.lang == 'auto' else a.lang
    out = open(part, 'a')

    if engine == 'mlx':
        import mlx_whisper
        r = mlx_whisper.transcribe(audio, path_or_hf_repo='mlx-community/whisper-large-v3-turbo',
                                   word_timestamps=True, language=lang, clip_timestamps=[start_at])
        segs = [{'s': s['start'], 'e': s['end'], 'text': s['text'].strip(),
                 'words': [{'w': w['word'].strip(), 's': round(w['start'], 2), 'e': round(w['end'], 2)} for w in s.get('words', [])]}
                for s in r['segments']]
        for s in segs:
            out.write(json.dumps(s, ensure_ascii=False) + '\n')
        done += segs
    else:
        from faster_whisper import WhisperModel
        model = WhisperModel(a.model, device='auto', compute_type='int8')
        segs, info = model.transcribe(audio, word_timestamps=True, vad_filter=True, language=lang,
                                      clip_timestamps=[start_at] if start_at else '0',
                                      condition_on_previous_text=False)
        total = info.duration
        for s in segs:
            rec = {'s': round(s.start, 2), 'e': round(s.end, 2), 'text': s.text.strip(),
                   'words': [{'w': w.word.strip(), 's': round(w.start, 2), 'e': round(w.end, 2)} for w in (s.words or [])]}
            out.write(json.dumps(rec, ensure_ascii=False) + '\n'); out.flush()
            done.append(rec)
            print(f'\r  {ts(s.end)} / {ts(total)}  ({100 * s.end / max(total, 1):.0f}%)', end='', flush=True)
        print()
    out.close()

    words = [w for s in done for w in s['words'] if w['w']]
    json.dump(words, open(os.path.join(work, 'words.json'), 'w'), ensure_ascii=False, indent=0)
    json.dump([{k: s[k] for k in ('s', 'e', 'text')} for s in done], open(os.path.join(work, 'segments.json'), 'w'),
              ensure_ascii=False, indent=1)
    with open(os.path.join(work, 'transcript.txt'), 'w') as f:
        for s in done:
            f.write(f"[{ts(s['s'])}] {s['text']}\n")
    os.remove(part)
    print(f'Saved {len(words)} words, {len(done)} lines to {work}')


if __name__ == '__main__':
    main()
