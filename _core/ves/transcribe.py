"""Speech to word timings. Engines (best available): whisperX (forced alignment) > mlx-whisper (Apple) > faster-whisper."""
import json, os, sys
from .common import ensure_module, work_dir, save_words, SkillError, fmt_ts
from .media import extract_wav


def transcribe(video, lang='auto', model='small', engine='auto', resume=True):
    work = work_dir(video)
    wav = extract_wav(video)
    language = None if lang in ('auto', '', None) else lang
    part = os.path.join(work, 'segments.partial.jsonl')
    segs = []
    if engine in ('auto', 'whisperx'):
        segs = _whisperx(wav, language, model) if engine == 'whisperx' or os.environ.get('VES_WHISPERX') == '1' else None
    if not segs and engine in ('auto', 'mlx'):
        try:
            import mlx_whisper  # noqa
            segs = _mlx(wav, language)
        except ImportError:
            segs = None
    if not segs:
        segs = _faster(wav, language, model, part if resume else None)
    words = [w for s in segs for w in s['words'] if w['w']]
    save_words(words, os.path.join(work, 'words.json'))
    side = os.path.splitext(os.path.abspath(video))[0] + '.words.json'
    if os.path.exists(side):
        save_words(words, side)
    json.dump([{k: s[k] for k in ('s', 'e', 'text')} for s in segs], open(os.path.join(work, 'segments.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    with open(os.path.join(work, 'transcript.txt'), 'w', encoding='utf-8') as f:
        for s in segs:
            f.write(f"[{fmt_ts(s['s'])}] {s['text']}\n")
    if os.path.exists(part):
        os.remove(part)
    return os.path.join(work, 'words.json'), len(words)


def _faster(wav, language, model, part):
    fw = ensure_module('faster_whisper', 'faster-whisper', 'Installing faster-whisper (one time, 1-2 minutes)...')
    if fw is None:
        raise SkillError('Could not install faster-whisper. Run: pip install faster-whisper')
    done, start = [], 0.0
    if part and os.path.exists(part):
        done = [json.loads(l) for l in open(part, encoding='utf-8') if l.strip()]
        if done:
            start = done[-1]['e']
            print(f'Resuming from {fmt_ts(start)}', file=sys.stderr)
    try:
        m = fw.WhisperModel(model, device='auto', compute_type='int8')
    except Exception as e:
        raise SkillError(f'Could not load the whisper model "{model}" (first use downloads it from huggingface.co; check the internet '
                         f'connection): {str(e)[:200]}')
    segs, info = m.transcribe(wav, word_timestamps=True, vad_filter=True, language=language,
                              clip_timestamps=[start] if start else '0', condition_on_previous_text=False)
    out = open(part, 'a', encoding='utf-8') if part else None
    for s in segs:
        rec = {'s': round(s.start, 3), 'e': round(s.end, 3), 'text': s.text.strip(),
               'words': [{'w': w.word.strip(), 's': round(w.start, 3), 'e': round(w.end, 3), 'p': round(w.probability, 2)}
                         for w in (s.words or [])]}
        done.append(rec)
        if out:
            out.write(json.dumps(rec, ensure_ascii=False) + '\n'); out.flush()
        print(f'\r  {fmt_ts(s.end)} / {fmt_ts(info.duration)}', end='', file=sys.stderr, flush=True)
    print('', file=sys.stderr)
    if out:
        out.close()
    return done


def _mlx(wav, language):
    import mlx_whisper
    r = mlx_whisper.transcribe(wav, path_or_hf_repo='mlx-community/whisper-large-v3-turbo', word_timestamps=True, language=language)
    return [{'s': s['start'], 'e': s['end'], 'text': s['text'].strip(),
             'words': [{'w': w['word'].strip(), 's': round(w['start'], 3), 'e': round(w['end'], 3)} for w in s.get('words', [])]}
            for s in r['segments']]


def _whisperx(wav, language, model):
    wx = ensure_module('whisperx', 'whisperx', 'Installing whisperX (one time, several minutes, ~2 GB with PyTorch)...')
    if wx is None:
        print('  whisperX unavailable, falling back to faster-whisper', file=sys.stderr)
        return None
    device = 'cuda' if _has_cuda() else 'cpu'
    audio = wx.load_audio(wav)
    m = wx.load_model(model, device, compute_type='float16' if device == 'cuda' else 'int8', language=language)
    r = m.transcribe(audio, batch_size=8)
    lang = r.get('language', language or 'en')
    try:
        am, meta = wx.load_align_model(language_code=lang, device=device)
        r = wx.align(r['segments'], am, meta, audio, device, return_char_alignments=False)
    except Exception as e:
        print(f'  no alignment model for "{lang}" ({e}); using whisper word times', file=sys.stderr)
    segs = []
    for s in r['segments']:
        ws = [{'w': w['word'].strip(), 's': round(w.get('start', s['start']), 3), 'e': round(w.get('end', s['end']), 3)}
              for w in s.get('words', [])]
        segs.append({'s': s['start'], 'e': s['end'], 'text': s['text'].strip(), 'words': ws})
    return segs


def _has_cuda():
    try:
        import torch
        return torch.cuda.is_available()
    except Exception:
        return False


def diarize_simple(video, words, speakers=2):
    """No-token fallback diarization: cluster per-sentence voice timbre (MFCC-like) into N speakers."""
    import numpy as np
    from .media import load_audio
    from .audio import sentences
    x = load_audio(extract_wav(video), 16000)
    feats, sents = [], sentences(words)
    for s in sents:
        a, b = int(s[0]['s'] * 16000), int(s[-1]['e'] * 16000)
        seg = x[a:b]
        if len(seg) < 1600:
            seg = np.pad(seg, (0, 1600 - len(seg)))
        frames = seg[:len(seg) // 400 * 400].reshape(-1, 400) * np.hanning(400)
        spec = np.log(np.abs(np.fft.rfft(frames, axis=1)) + 1e-6)
        bands = np.array_split(spec, 24, axis=1)
        mel = np.stack([b.mean(axis=1) for b in bands], axis=1)
        cep = np.fft.irfft(mel, axis=1)[:, 1:13]
        feats.append(np.concatenate([cep.mean(0), cep.std(0)]))
    F = np.array(feats); F = (F - F.mean(0)) / (F.std(0) + 1e-9)
    rng = np.random.default_rng(0)
    cent = F[rng.choice(len(F), speakers, replace=False)] if len(F) >= speakers else F
    for _ in range(30):
        lab = np.argmin(((F[:, None] - cent[None]) ** 2).sum(-1), axis=1)
        cent = np.array([F[lab == k].mean(0) if (lab == k).any() else cent[k] for k in range(len(cent))])
    # speaker 1 = whoever talks first
    order = {}
    for l in lab:
        order.setdefault(int(l), len(order))
    out = []
    for s, l in zip(sents, lab):
        for w in s:
            n = dict(w); n['spk'] = order[int(l)] + 1; out.append(n)
    return out
