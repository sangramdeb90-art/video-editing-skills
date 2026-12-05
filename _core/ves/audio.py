"""Audio analysis + synthesis: silence, loudness, onsets/beats, sync offsets, fillers, retakes, generated SFX."""
import json, math, os, re, difflib
import numpy as np
from .common import ffmpeg_out, run, SkillError, norm_word, tmp_path
from .media import load_audio, extract_wav


def silences(video, noise_db=-35, min_len=0.5):
    wav = extract_wav(video)
    err = ffmpeg_out(['ffmpeg', '-i', wav, '-af', f'silencedetect=noise={noise_db}dB:d={min_len}', '-f', 'null', '-'])
    st = [float(x) for x in re.findall(r'silence_start: (-?[\d.]+)', err)]
    en = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', err)]
    from .common import probe
    total = probe(video)['duration']
    return [(max(0, s), en[i] if i < len(en) else total) for i, s in enumerate(st)]


def loudness(path):
    err = ffmpeg_out(['ffmpeg', '-i', path, '-vn', '-af', 'loudnorm=I=-14:TP=-1:LRA=11:print_format=json', '-f', 'null', '-'])
    m = re.search(r'\{[^{}]*"input_i"[^{}]*\}', err, re.S)
    if not m:
        raise SkillError('Could not measure loudness (no audio?)')
    return {k: float(v) for k, v in json.loads(m.group(0)).items() if k.startswith('input_') or k == 'target_offset'}


def envelope(x, rate, hop=0.01):
    n = int(rate * hop)
    k = len(x) // n
    return np.sqrt((x[:k * n].reshape(k, n) ** 2).mean(axis=1) + 1e-12)


def onsets(path, rate=22050, hop=0.01, sensitivity=1.5):
    """Spectral-flux onsets (drum hits, snaps). Returns (times, strengths)."""
    x = load_audio(path, rate)
    n = 1024; h = int(rate * hop)
    frames = max(0, (len(x) - n) // h)
    if frames < 3:
        return [], []
    win = np.hanning(n)
    spec = np.abs(np.fft.rfft(np.stack([x[i * h:i * h + n] * win for i in range(frames)]), axis=1))
    spec = np.log1p(spec)
    flux = np.maximum(0, np.diff(spec, axis=0)).sum(axis=1)
    flux = (flux - flux.mean()) / (flux.std() + 1e-9)
    w = int(0.1 / hop)
    peaks = []
    for i in range(1, len(flux) - 1):
        lo, hi = max(0, i - w), min(len(flux), i + w + 1)
        if flux[i] == flux[lo:hi].max() and flux[i] > sensitivity:
            peaks.append(i)
    return [(p + 1) * hop for p in peaks], [float(flux[p]) for p in peaks]


def beats(path, rate=22050):
    """Beat grid: estimated tempo + beat times (onset autocorrelation, no extra packages)."""
    t, s = onsets(path, rate, sensitivity=0.8)
    if len(t) < 4:
        return 0, t
    hop = 0.01
    env = np.zeros(int(max(t) / hop) + 2)
    for ti, si in zip(t, s):
        env[int(ti / hop)] = si
    ac = np.correlate(env, env, 'full')[len(env) - 1:]
    lo, hi = int(60 / 180 / hop), int(60 / 70 / hop)
    lag = lo + int(np.argmax(ac[lo:hi])) if hi < len(ac) else lo
    period = lag * hop
    # phase: the offset that hits the most onset energy
    best, phase = -1, 0
    for ph in np.arange(0, period, hop):
        sc = sum(si for ti, si in zip(t, s) if min(abs((ti - ph) % period), period - abs((ti - ph) % period)) < 0.035)
        if sc > best:
            best, phase = sc, ph
    grid = list(np.arange(phase, max(t) + period, period))
    return round(60 / period, 1), [round(g, 3) for g in grid]


def sync_offset(ref, other, rate=8000, max_offset=120):
    """Seconds to delay `other` so its audio lines up with `ref` (cross-correlation of loudness envelopes)."""
    a = envelope(load_audio(ref, rate), rate, 0.005)
    b = envelope(load_audio(other, rate), rate, 0.005)
    a = (a - a.mean()) / (a.std() + 1e-9); b = (b - b.mean()) / (b.std() + 1e-9)
    n = 1 << int(math.ceil(math.log2(len(a) + len(b))))
    c = np.fft.irfft(np.fft.rfft(a, n) * np.conj(np.fft.rfft(b, n)), n)
    lags = np.concatenate([np.arange(0, n // 2), np.arange(-n // 2, 0)])
    m = np.abs(lags) * 0.005 <= max_offset
    i = int(np.argmax(np.where(m, c, -np.inf)))
    conf = float(c[i] / (np.sqrt((a ** 2).sum() * (b ** 2).sum()) + 1e-9))
    return lags[i] * 0.005, conf


FILLERS_EN = {'um', 'umm', 'uh', 'uhh', 'erm', 'er', 'ah', 'hmm', 'mm', 'uhm'}
FILLERS_HI = {'matlab', 'basically', 'actually', 'like', 'toh', 'na', 'haan'}  # soft: only removed when asked


def find_fillers(words, extra=(), soft=False, stutter=True):
    """Return list of (s, e, word, reason)."""
    hard = FILLERS_EN | {norm_word(x) for x in extra}
    softs = FILLERS_HI if soft else set()
    out = []
    for i, w in enumerate(words):
        n = norm_word(w['w'])
        if not n:
            continue
        if n in hard:
            out.append((w['s'], w['e'], w['w'], 'filler'))
        elif n in softs and i + 1 < len(words) and words[i + 1]['s'] - w['e'] > 0.15:
            out.append((w['s'], w['e'], w['w'], 'soft filler'))
        elif stutter and i + 1 < len(words):
            nxt = norm_word(words[i + 1]['w'])
            # "I I think", "the- the", partial "pro- protein"
            if nxt and (n == nxt or (len(n) >= 2 and nxt.startswith(n) and len(n) < len(nxt) and w['w'].endswith('-'))):
                out.append((w['s'], words[i + 1]['s'], w['w'], 'stutter'))
    return out


def sentences(words, gap=0.7):
    out, cur = [], []
    for i, w in enumerate(words):
        if cur and (w['s'] - cur[-1]['e'] > gap):
            out.append(cur); cur = []
        cur.append(w)
        if re.search(r'[.!?।]$', w['w']):
            out.append(cur); cur = []
    if cur:
        out.append(cur)
    return out


def find_retakes(words, min_words=3, similarity=0.6, lookahead=4):
    """Repeated sentence starts -> the earlier attempt(s) are removed, the LAST take is kept.
    Returns list of (s, e, text_removed, text_kept)."""
    sents = sentences(words)
    out = []
    for i, s in enumerate(sents):
        a = [norm_word(w['w']) for w in s]
        if len(a) < 2:
            continue
        for j in range(i + 1, min(len(sents), i + 1 + lookahead)):
            b = [norm_word(w['w']) for w in sents[j]]
            k = min(len(a), len(b), 8)
            if k < min(min_words, len(a)):
                continue
            head = difflib.SequenceMatcher(None, a[:k], b[:k]).ratio()
            if head >= similarity and (len(a) <= len(b) + 2):
                out.append((s[0]['s'], sents[j][0]['s'], ' '.join(w['w'] for w in s), ' '.join(w['w'] for w in sents[j])))
                break
    # drop overlaps
    res, last = [], -1
    for r in sorted(out):
        if r[0] >= last:
            res.append(r); last = r[1]
    return res


# ---------------------------------------------------------------- generated SFX (original, no samples needed)

def _write_wav(path, x, rate=48000):
    x = np.clip(x, -1, 1)
    st = np.stack([x, x], axis=1) if x.ndim == 1 else x
    pcm = (st * 32767).astype('<i2').tobytes()
    import wave
    with wave.open(path, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(rate); w.writeframes(pcm)
    return path


def synth(kind, dur=None, rate=48000, seed=1):
    x = _synth(kind, dur, rate, seed)
    return x / (np.abs(x).max() + 1e-9) * 0.9


def _synth(kind, dur=None, rate=48000, seed=1):
    rng = np.random.default_rng(seed)
    if kind == 'whoosh':
        d = dur or 0.45; n = int(d * rate); t = np.arange(n) / rate
        noise = rng.standard_normal(n)
        # sweep a resonant band-pass through the noise
        out = np.zeros(n); y1 = y2 = 0.0
        for i in range(n):
            f = 300 + 3500 * (t[i] / d) ** 1.5
            w0 = 2 * math.pi * f / rate; alpha = math.sin(w0) / (2 * 2.5)
            b0, a1, a2 = alpha, -2 * math.cos(w0), 1 - alpha
            y = (b0 * noise[i] - a1 * y1 - a2 * y2) / (1 + alpha)
            y2, y1 = y1, y; out[i] = y
        env = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 1.6
        return out * env / (np.abs(out).max() + 1e-9) * 0.9
    if kind == 'pop':
        d = dur or 0.12; n = int(d * rate); t = np.arange(n) / rate
        f = 900 * np.exp(-t * 30) + 300
        return np.sin(2 * np.pi * np.cumsum(f) / rate) * np.exp(-t * 38) * 0.9
    if kind == 'click':
        d = dur or 0.03; n = int(d * rate); t = np.arange(n) / rate
        return rng.standard_normal(n) * np.exp(-t * 400) * 0.6 + np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 300) * 0.4
    if kind == 'riser':
        d = dur or 1.5; n = int(d * rate); t = np.arange(n) / rate
        f = 150 * (2 ** (3.5 * t / d))
        tone = np.sin(2 * np.pi * np.cumsum(f) / rate) * 0.4 + rng.standard_normal(n) * 0.25 * (t / d)
        return tone * (t / d) ** 2
    if kind == 'boom':
        d = dur or 1.4; n = int(d * rate); t = np.arange(n) / rate
        f = 55 * np.exp(-t * 2.5) + 32
        body = np.sin(2 * np.pi * np.cumsum(f) / rate) * np.exp(-t * 2.6)
        hit = rng.standard_normal(n) * np.exp(-t * 60) * 0.35
        return np.tanh((body + hit) * 1.6) * 0.95
    if kind == 'shutter':
        d = dur or 0.18; n = int(d * rate); t = np.arange(n) / rate
        c1 = rng.standard_normal(n) * np.exp(-t * 180)
        c2 = np.zeros(n); k = int(0.07 * rate); c2[k:] = rng.standard_normal(n - k) * np.exp(-(t[k:] - 0.07) * 220)
        return (c1 + c2 * 0.8) * 0.7
    if kind == 'bleep':
        d = dur or 0.4; n = int(d * rate); t = np.arange(n) / rate
        return np.sin(2 * np.pi * 1000 * t) * 0.5
    if kind == 'ding':
        d = dur or 0.8; n = int(d * rate); t = np.arange(n) / rate
        return (np.sin(2 * np.pi * 1318 * t) + 0.5 * np.sin(2 * np.pi * 2637 * t)) * np.exp(-t * 5) * 0.4
    if kind == 'stamp':
        d = dur or 0.5; n = int(d * rate); t = np.arange(n) / rate
        return np.tanh((np.sin(2 * np.pi * 70 * t) * np.exp(-t * 12) + rng.standard_normal(n) * np.exp(-t * 45) * 0.6) * 2) * 0.9
    if kind == 'glitch':
        d = dur or 0.15; n = int(d * rate)
        x = np.sign(np.sin(2 * np.pi * rng.uniform(200, 900) * np.arange(n) / rate)) * 0.3
        return x * (rng.random(n) > 0.3)
    raise SkillError(f'Unknown sound "{kind}"')


def sfx_file(video, kind, dur=None, seed=1):
    p = tmp_path(video, f'sfx_{kind}_{seed}_{dur or 0}.wav')
    if not os.path.exists(p):
        _write_wav(p, synth(kind, dur, seed=seed))
    return p


def mix_sfx(video, events, out, sfx_db=-24.0, user_dir=None):
    """events: [(time, kind)] -> mix generated (or user-supplied <user_dir>/<kind>.wav) sounds under the original audio."""
    from .media import ffmpeg_filter
    from .common import probe
    if not events:
        raise SkillError('No sound events to place')
    ins, fc = [], []
    for i, (t, kind) in enumerate(events):
        f = None
        if user_dir:
            for ext in ('.wav', '.mp3', '.m4a', '.aiff'):
                c = os.path.join(user_dir, kind + ext)
                if os.path.exists(c):
                    f = c; break
        f = f or sfx_file(video, kind, seed=i + 1)
        ins.append(f)
        ms = int(max(t, 0) * 1000)
        fc.append(f'[{i + 1}:a]aresample=48000,aformat=channel_layouts=stereo,volume={sfx_db}dB,adelay={ms}|{ms}[s{i}]')
    n = len(events)
    base = '[0:a]aresample=48000,aformat=channel_layouts=stereo[base]' if probe(video).get('has_audio') else \
        f'anullsrc=r=48000:cl=stereo,atrim=0:{probe(video)["duration"]:.3f}[base]'
    fc.insert(0, base)
    fc.append('[base]' + ''.join(f'[s{i}]' for i in range(n)) + f'amix=inputs={n + 1}:duration=first:normalize=0,alimiter=limit=0.97[a]')
    fc.append('[0:v]null[v]')
    return ffmpeg_filter(video, out, filter_complex=';'.join(fc), extra_in=ins, maps=['[v]', '[a]'], audio='enc')
