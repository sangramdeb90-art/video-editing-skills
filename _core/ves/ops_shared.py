"""Skills 001-030: shared foundations (ingest, transcription, audio, colour, framing, export)."""
import json, math, os, re, shutil
import numpy as np
from .registry import skill
from .common import (run, probe, SkillError, tmp_path, save_words, remap_words, as_list, as_bool, fmt_ts, rgba,
                     norm_word, ffmpeg_out, resolve_time, work_dir)
from .media import (ffmpeg_filter, audio_only, render_keep, keep_from_removed, merge_ranges, read_frames, X264, AAC,
                    FrameWriter, extract_wav)
from . import audio as A, luts

# ============================================================ Ingestion, sync & cleanup (001-008)


@skill('001', 'proxy-generator-prores', cat='shared', roll='A-roll', stage=10, output='file',
       purpose='Makes a light ProRes Proxy (or H.264) edit copy of a heavy 4K/10-bit file, with the same timeline, plus a '
               'proxies.json map back to the master. With relink=<cuts.json> it re-renders an edit made on the proxy from the 4K master.',
       use='Any 4K, 10-bit, HEVC or long file that stutters while scrubbing; before running analysis-heavy skills on a laptop.',
       skip='Already-light 1080p H.264 files, or when the final render is the only step.',
       params={'height': (720, 'proxy height in px (540, 720, 1080)'), 'codec': ('prores', 'prores (ProRes 422 Proxy .mov) or h264 (.mp4)'),
               'relink': ('', 'path to a cuts.json (keep segments) made on the proxy -> render it from the master')},
       triggers=['proxy', 'make proxies', 'too slow to edit', 'relink to 4k'],
       example='Apply skill 001 with height=540')
def proxy(c, p):
    if p['relink']:
        plan = json.load(open(p['relink']))
        keep = plan.get('keep') or plan
        return render_keep(c.video, keep, c.out.replace('.mp4', '_master_relinked.mp4'))
    d = os.path.join(c.work, 'proxies'); os.makedirs(d, exist_ok=True)
    name = os.path.splitext(os.path.basename(c.video))[0]
    h = int(p['height'])
    vf = f"scale=-2:{h}" if not c.info.get('vertical') else f"scale={h}:-2"
    if c.info.get('hdr'):
        vf = 'zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,' + vf
    if p['codec'] == 'prores':
        out = os.path.join(d, name + '_proxy.mov')
        enc = ['-c:v', 'prores_ks', '-profile:v', '0', '-pix_fmt', 'yuv422p10le', '-c:a', 'pcm_s16le']
    else:
        out = os.path.join(d, name + '_proxy.mp4')
        enc = ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '23', '-g', '15', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k']
    run(['ffmpeg', '-y', '-i', c.video, '-vf', vf, '-map', '0:v:0', '-map', '0:a?'] + enc + ['-timecode', '00:00:00:00', out])
    mp = os.path.join(c.work, 'proxies.json')
    m = json.load(open(mp)) if os.path.exists(mp) else {}
    m[os.path.abspath(out)] = c.video
    json.dump(m, open(mp, 'w'), indent=1)
    return out


@skill('002', 'frame-rate-normalizer', cat='shared', roll='A-roll', stage=10,
       purpose='Converts variable-frame-rate phone footage to a constant 24/25/30/60 fps so audio stays in sync and cuts land on frames.',
       use='Phone/screen recordings (probe shows VFR), mixing cameras with different rates, before any frame-accurate editing.',
       skip='Camera footage that is already constant frame rate at the project rate.',
       params={'fps': (30, 'target frame rate: 24, 25, 30, 50 or 60'),
               'method': ('dup', 'dup (drop/duplicate frames, clean), blend (frame blending), mci (motion-interpolated, slow)')},
       triggers=['vfr', 'variable frame rate', 'audio drifting', 'convert to 30fps', 'normalize frame rate'],
       example='Apply skill 002 with fps=60')
def fps_norm(c, p):
    f = float(p['fps'])
    vf = {'dup': f'fps={f}', 'blend': f'framerate=fps={f}', 'mci': f'minterpolate=fps={f}:mi_mode=mci:mc_mode=aobmc:vsbmc=1'}[p['method']]
    run(['ffmpeg', '-y', '-i', c.video, '-vf', vf, '-fps_mode', 'cfr', '-r', str(f)] + X264 +
        (AAC + ['-af', 'aresample=async=1:first_pts=0'] if c.info.get('has_audio') else []) + ['-movflags', '+faststart', c.out])
    if c.words:
        c.words_out(c.words)
    return c.out


@skill('003', 'multicam-audio-timecode-sync', cat='shared', roll='A-roll', stage=10, output='file',
       purpose='Lines up clips from several cameras (e.g. Sony A7C, ZV-E10, DJI Osmo Pocket 3) by matching their audio waveforms, '
               'then writes trimmed/padded copies that all start at the same moment as the main camera.',
       use='Multi-camera talking videos/podcasts where every camera recorded scratch audio.',
       skip='A camera recorded no audio (sync by a clap frame manually), or clips are from different takes.',
       params={'clips': ('', 'other camera files, joined with |'), 'max_offset': (120.0, 'search window in seconds'),
               'render': (True, 'write synced copies (otherwise only sync.json)')},
       inputs='main camera video + clips=other1.mp4|other2.mp4', triggers=['sync cameras', 'multicam', 'align audio', 'sync clips'],
       example='Apply skill 003 with clips=zve10.mp4|osmo.mp4')
def multicam_sync(c, p):
    clips = as_list(p['clips'])
    if not clips:
        raise SkillError('Give the other camera files: --set clips=cam2.mp4|cam3.mp4')
    res = {'reference': c.video, 'clips': []}
    total = c.info['duration']
    for f in clips:
        off, conf = A.sync_offset(c.video, f, max_offset=float(p['max_offset']))
        r = {'file': os.path.abspath(f), 'offset_s': round(off, 3), 'confidence': round(conf, 3),
             'meaning': f'delay this clip by {off:.3f}s' if off >= 0 else f'cut the first {-off:.3f}s of this clip'}
        if conf < 0.2:
            r['warning'] = 'low confidence: check this one by eye'
        if p['render']:
            out = os.path.splitext(os.path.abspath(f))[0] + '_synced.mp4'
            pi = probe(f)
            if off >= 0:
                vf = f'tpad=start_duration={off:.3f}:color=black'
                af = f'adelay={int(off * 1000)}|{int(off * 1000)}'
                run(['ffmpeg', '-y', '-i', f, '-vf', vf] + (['-af', af] if pi.get('has_audio') else []) + ['-t', f'{total:.3f}'] + X264 + AAC + [out])
            else:
                run(['ffmpeg', '-y', '-ss', f'{-off:.3f}', '-i', f, '-t', f'{total:.3f}'] + X264 + AAC + [out])
            r['synced'] = out
        res['clips'].append(r)
    p_out = os.path.join(c.work, 'sync.json')
    json.dump(res, open(p_out, 'w'), indent=1)
    for r in res['clips']:
        c.log(f"{os.path.basename(r['file'])}: {r['meaning']} (confidence {r['confidence']})")
    return p_out


def _cut_and_remap(c, removed, label):
    total = c.info['duration']
    keep = keep_from_removed(removed, total)
    kept = sum(e - s for s, e in keep)
    rep = {'source': c.video, 'source_duration': round(total, 2), 'new_duration': round(kept, 2), 'removed_s': round(total - kept, 2),
           'cuts': len(removed), 'keep': keep, 'removed': merge_ranges(removed)}
    json.dump(rep, open(os.path.join(c.work, f'cuts_{label}.json'), 'w'), indent=1)
    json.dump(rep, open(os.path.join(c.work, 'cuts.json'), 'w'), indent=1)
    c.log(f'{label}: {fmt_ts(total)} -> {fmt_ts(kept)} ({len(removed)} cuts, {total - kept:.1f}s removed)')
    if c.p.get('dry_run'):
        return os.path.join(c.work, f'cuts_{label}.json')
    out = render_keep(c.video, keep, c.out)
    if c.words:
        c.words_out(remap_words(c.words, keep))
    return out


@skill('004', 'breath-and-silence-trimmer', cat='shared', roll='audio', stage=30, words='optional',
       purpose='Cuts dead air and long breaths, leaving a set amount of breathing room (padding) at every cut; never cuts inside a word. '
               'Word timings are re-mapped to the new timeline.',
       use='Every talking video. Long-form: keep 250-350 ms; reels: 120-200 ms.',
       skip='Music videos, cinematic pieces where silence is intentional, or interviews where pauses carry emotion.',
       params={'min_gap': (0.5, 'only pauses longer than this (s) are touched'), 'pad_ms': (150, 'silence kept on each side of a cut (ms)'),
               'noise_db': (-35.0, 'silence threshold in dB; raise to -30 in noisy gyms'), 'dry_run': (False, 'only write the cut plan')},
       triggers=['remove silence', 'cut pauses', 'tighten', 'dead air', 'jump cut'],
       example='Apply skill 004 with pad_ms=120 (reel pace)')
def silence_trim(c, p):
    pad = float(p['pad_ms']) / 1000
    removed = []
    total = c.info['duration']
    for s, e in A.silences(c.video, float(p['noise_db']), float(p['min_gap'])):
        a = s + (pad if s > 0.05 else 0)
        b = e - (pad if e < total - 0.05 else 0)
        if b - a > 0.05:
            removed.append([a, b])
    if c.words:  # never cut into a word
        removed = [[max(a, max([w['e'] for w in c.words if w['e'] <= a + 0.02], default=a)),
                    min(b, min([w['s'] for w in c.words if w['s'] >= b - 0.02], default=b))] for a, b in removed]
    return _cut_and_remap(c, removed, 'silence')


@skill('005', 'filler-word-remover', cat='shared', roll='audio', stage=31, words='required',
       purpose='Finds "um", "uh", "erm", stutters ("I I think") and false starts in the transcript and cuts them out with tiny crossfades.',
       use='Talking videos where fillers slow the pace; after 009/010 word timestamps.',
       skip='Casual vlogs where fillers are part of the personality; when word timings are rough (check a few first).',
       params={'extra': ('', 'more filler words to remove, joined with |'), 'soft': (False, 'also remove soft Hinglish fillers (matlab, basically, toh) when followed by a pause'),
               'pad_ms': (30, 'extra margin around each cut (ms)'), 'dry_run': (False, 'only list what would be cut')},
       triggers=['remove ums', 'filler words', 'stutters', 'false starts'],
       example='Apply skill 005 with soft=true')
def filler_remove(c, p):
    pad = float(p['pad_ms']) / 1000
    hits = A.find_fillers(c.words, as_list(p['extra']), soft=p['soft'])
    for s, e, w, why in hits:
        c.log(f'  {fmt_ts(s, True)}  {why}: {w}')
    return _cut_and_remap(c, [[s - pad, e + pad] for s, e, _, _ in hits], 'fillers')


@skill('006', 'retake-duplicate-line-detector', cat='shared', roll='audio', stage=32, words='required',
       purpose='Spots sentences you started, stopped and said again, and keeps only the LAST (usually cleanest) take. Writes a '
               'retakes.json report you can review or edit before cutting.',
       use='Unscripted long-form, any recording where you re-say lines.',
       skip='Deliberate repetition (chants, emphasis, "3 sets, 3 sets!").',
       params={'similarity': (0.6, 'how alike the starts must be (0-1)'), 'min_words': (3, 'shortest repeated start that counts'),
               'dry_run': (False, 'only write retakes.json')},
       triggers=['retakes', 'remove mistakes', 'keep best take', 'repeated lines'],
       example='Apply skill 006 with dry_run=true, then 006 again')
def retakes(c, p):
    r = A.find_retakes(c.words, int(p['min_words']), float(p['similarity']))
    json.dump([{'s': s, 'e': e, 'removed': a, 'kept': b} for s, e, a, b in r], open(os.path.join(c.work, 'retakes.json'), 'w',
              encoding='utf-8'), ensure_ascii=False, indent=1)
    for s, e, a, b in r:
        c.log(f'  {fmt_ts(s)}-{fmt_ts(e)} cut "{a[:50]}"  keep "{b[:50]}"')
    return _cut_and_remap(c, [[s - 0.05, e - 0.08] for s, e, _, _ in r], 'retakes')


@skill('007', 'scene-cut-detector', cat='shared', roll='A-roll', stage=11, output='file',
       purpose='Finds hard camera cuts in raw footage (scene-change score) and splits it into one file per shot, or writes scenes.json.',
       use='Long raw dumps, screen-recorded edits, downloaded references you want shot-by-shot.',
       skip='Single continuous takes (nothing to split).',
       params={'threshold': (0.32, 'scene-change sensitivity (0.2 = more cuts, 0.5 = fewer)'), 'min_len': (0.8, 'shortest shot (s)'),
               'split': (True, 'write one file per shot')},
       triggers=['split scenes', 'detect cuts', 'shot list'], example='Apply skill 007 with threshold=0.25')
def scene_detect(c, p):
    err = ffmpeg_out(['ffmpeg', '-i', c.video, '-vf', f"scale=320:-2,select='gt(scene,{p['threshold']})',showinfo", '-an', '-f', 'null', '-'])
    cuts = [float(x) for x in re.findall(r'pts_time:([\d.]+)', err)]
    bounds, last = [0.0], 0.0
    for t in cuts:
        if t - last >= float(p['min_len']):
            bounds.append(t); last = t
    bounds.append(c.info['duration'])
    shots = [[round(a, 3), round(b, 3)] for a, b in zip(bounds, bounds[1:]) if b - a > 0.1]
    sp = os.path.join(c.work, 'scenes.json')
    json.dump(shots, open(sp, 'w'), indent=1)
    c.log(f'{len(shots)} shots')
    if p['split']:
        d = os.path.splitext(c.video)[0] + '_shots'; os.makedirs(d, exist_ok=True)
        for i, (a, b) in enumerate(shots, 1):
            run(['ffmpeg', '-y', '-ss', f'{a:.3f}', '-i', c.video, '-t', f'{b - a:.3f}'] + X264 + (AAC if c.info.get('has_audio') else []) +
                [os.path.join(d, f'shot_{i:03d}.mp4')])
        return d
    return sp


@skill('008', 'dead-frame-blur-filter', cat='shared', roll='A-roll', stage=12,
       purpose='Removes accidental pocket/floor shots, lens-cap black, and badly out-of-focus stretches by scoring sharpness and '
               'brightness every 0.25 s.',
       use='Raw vlog/B-roll dumps from phones and action cams, gimbal footage with fumbles at the start/end.',
       skip='Intentionally dark or soft-focus shots (night, dreamy B-roll): raise the thresholds or skip.',
       params={'blur': (0.18, 'cut where sharpness < this x the clip median'), 'dark': (18.0, 'cut where mean brightness (0-255) is below this'),
               'min_len': (0.5, 'only cut bad stretches longer than this (s)'), 'dry_run': (False, 'only list bad ranges')},
       deps=['ffmpeg', 'opencv-python'], triggers=['remove blurry', 'pocket shots', 'out of focus', 'dead frames'],
       example='Apply skill 008 with blur=0.25')
def dead_frames(c, p):
    from .vision import sharpness
    ts, sh, br = [], [], []
    for t, g in read_frames(c.video, 0, None, size=(320, int(320 * c.info['h'] / c.info['w']) // 2 * 2), fps=4, pix='gray'):
        ts.append(t); sh.append(sharpness(g)); br.append(float(g.mean()))
    med = float(np.median(sh)) if sh else 0
    bad = [(sh[i] < float(p['blur']) * med) or (br[i] < float(p['dark'])) or (float(np.std(g)) < 4 if False else False) for i in range(len(ts))]
    ranges, start = [], None
    for i, b in enumerate(bad + [False]):
        if b and start is None:
            start = ts[i]
        if not b and start is not None:
            end = ts[i] if i < len(ts) else c.info['duration']
            if end - start >= float(p['min_len']):
                ranges.append([start, end])
            start = None
    for a, b in ranges:
        c.log(f'  bad {fmt_ts(a, True)}-{fmt_ts(b, True)}')
    if c.words:
        c.words = c.words
    return _cut_and_remap(c, ranges, 'deadframes')


# ============================================================ Transcription & language (009-013)


@skill('009', 'whisperx-word-timestamps', cat='shared', roll='audio', stage=20, output='file',
       purpose='Word-level transcript with millisecond timings (words.json, segments.json, transcript.txt) for every other skill. '
               'Uses whisperX forced alignment when installed (or engine=whisperx), otherwise faster-whisper; resumable on long files.',
       use='First step for any edit that touches words: captions, filler/retake cuts, keyword-timed graphics, chapters.',
       skip='Videos with no speech.',
       params={'lang': ('auto', 'hi (Hindi/Hinglish), en, or auto'), 'model': ('small', 'tiny/base/small/medium/large-v3 (medium+ for Hinglish)'),
               'engine': ('auto', 'auto, whisperx (installs PyTorch, ~2 GB), faster, mlx')},
       deps=['faster-whisper', 'whisperx (optional)'], triggers=['transcribe', 'word timestamps', 'transcript', 'subtitles timing'],
       example='Apply skill 009 with lang=hi model=medium')
def words_ts(c, p):
    from .transcribe import transcribe
    path, n = transcribe(c.video, p['lang'], p['model'], p['engine'])
    c.log(f'{n} words -> {path}')
    return path


def _save_active_words(c, words, label):
    """Overwrite the words file this video uses (backup kept), plus a labelled copy."""
    dst = c.words_path or os.path.join(c.work, 'words.json')
    if os.path.exists(dst) and not os.path.exists(dst + '.bak'):
        shutil.copy(dst, dst + '.bak')
    save_words(words, dst)
    save_words(words, os.path.join(c.work, f'words.{label}.json'))
    return dst


def _ensure_words(c, lang='hi', model='medium'):
    if c.words:
        return c.words
    from .transcribe import transcribe
    path, _ = transcribe(c.video, lang, model)
    c.words_path = path
    c.words = json.load(open(path, encoding='utf-8'))
    return c.words


@skill('010', 'hinglish-transliterator-sync', cat='shared', roll='audio', stage=21, words='optional', output='file',
       purpose='Turns Hindi/Hinglish word timings into clean Roman-script Hinglish ("ye exercise aapke lats ko hit karti hai"), '
               'keeping English fitness/tech terms in proper English and every timing unchanged.',
       use='Hinglish reels/long-form for viewers who read Roman Hinglish (most Instagram audiences).',
       skip='When you want Devanagari on screen (use 011) or pure English videos.',
       params={'model': ('medium', 'whisper model if a transcript is still needed'), 'terms': ('', 'extra spellings word=Replacement joined with |')},
       triggers=['hinglish captions', 'roman hindi', 'transliterate'], example='Apply skill 010 with terms=lats=LATS|rdl=RDL')
def hinglish(c, p):
    from .translit import roman_word
    words = _ensure_words(c, 'hi', p['model'])
    extra = dict(x.split('=', 1) for x in as_list(p['terms']) if '=' in x)
    out = []
    for w in words:
        n = dict(w)
        r = roman_word(w['w'])
        n['w'] = extra.get(norm_word(r), extra.get(r, r))
        n['orig'] = w['w']
        out.append(n)
    return _save_active_words(c, out, 'hinglish')


@skill('011', 'hindi-devanagari-caption-sync', cat='shared', roll='audio', stage=21, words='optional', output='file',
       purpose='Native Devanagari word timings: Hindi words in Devanagari, English words in English ("ये exercise आपके lats को hit करती है").',
       use='Hindi-first audiences; when the brief says Hindi in Devanagari, English in English.',
       skip='Roman-script audiences (use 010).',
       params={'model': ('medium', 'whisper model if a transcript is still needed')},
       triggers=['devanagari', 'hindi captions', 'hindi script'], example='Apply skill 011')
def devanagari(c, p):
    from .translit import english_terms_to_latin
    words = _ensure_words(c, 'hi', p['model'])
    out = [dict(w, w=english_terms_to_latin(w.get('orig', w['w']))) for w in words]
    latin = sum(1 for w in out if re.search(r'[a-zA-Z]', w['w']) and not re.search(r'[ऀ-ॿ]', w['w']))
    if latin > len(out) * 0.7:
        c.log('NOTE: most words are in Latin script. Re-run skill 009 with lang=hi so whisper writes Devanagari.')
    return _save_active_words(c, out, 'devanagari')


@skill('012', 'speaker-diarization-splitter', cat='shared', roll='audio', stage=22, words='required', output='file',
       purpose='Labels who speaks when (Host vs Guest) on every word ("spk": 1/2) and writes speakers.json with each person\'s talk time '
               'and segments. Uses pyannote via whisperX when HF_TOKEN is set; otherwise a built-in voice-timbre clustering.',
       use='Podcasts, interviews, two-person reels; before speaker-coloured captions (082) or wide/tight switching (034).',
       skip='Solo videos.',
       params={'speakers': (2, 'number of people'), 'names': ('Host|Guest', 'names in order of who speaks first, joined with |')},
       triggers=['who is speaking', 'diarization', 'host and guest', 'label speakers'], example='Apply skill 012 with names=Sangram|Coach')
def diarize(c, p):
    from .transcribe import diarize_simple
    words = None
    if os.environ.get('HF_TOKEN'):
        try:
            import whisperx
            from whisperx.diarize import DiarizationPipeline
            dp = DiarizationPipeline(use_auth_token=os.environ['HF_TOKEN'])
            segs = dp(extract_wav(c.video), num_speakers=int(p['speakers']))
            words = []
            for w in c.words:
                m = segs[(segs['start'] <= w['s']) & (segs['end'] >= w['s'])]
                lab = m['speaker'].iloc[0] if len(m) else 'SPEAKER_00'
                words.append(dict(w, spk=int(lab.split('_')[-1]) + 1))
        except Exception as e:
            c.log(f'pyannote unavailable ({e}); using built-in clustering')
    words = words or diarize_simple(c.video, c.words, int(p['speakers']))
    names = as_list(p['names'])
    summ = {}
    for w in words:
        k = names[w['spk'] - 1] if w['spk'] - 1 < len(names) else f'Speaker {w["spk"]}'
        summ.setdefault(k, 0.0); summ[k] += w['e'] - w['s']
    dst = _save_active_words(c, words, 'speakers')
    json.dump({'names': names, 'talk_time_s': {k: round(v, 1) for k, v in summ.items()}}, open(os.path.join(c.work, 'speakers.json'), 'w'), indent=1)
    c.log(f'talk time: {summ}')
    return dst


PROFANITY = {'fuck', 'fucking', 'fucked', 'shit', 'bitch', 'bastard', 'asshole', 'dick', 'motherfucker', 'bullshit',
             'chutiya', 'chutiye', 'bhenchod', 'behenchod', 'madarchod', 'gandu', 'bc', 'mc', 'bsdk', 'harami', 'kamina', 'saala', 'saale'}


@skill('013', 'transcript-profanity-censor-bleep', cat='shared', roll='audio', stage=33, words='required',
       purpose='Finds swear words (English + common Hindi/Hinglish) in the transcript and bleeps or mutes them; optionally blurs the mouth '
               'while the word is said.',
       use='Brand deals, YouTube monetisation, family-friendly cuts.',
       skip='Uncensored versions; always review the list (the tool can miss creative spellings).',
       params={'mode': ('bleep', 'bleep or mute'), 'extra': ('', 'more words joined with |'), 'blur_mouth': (False, 'blur the lower face during each word'),
               'pad_ms': (40, 'margin around each word (ms)')},
       triggers=['bleep', 'censor', 'beep swear words', 'family friendly'], example='Apply skill 013 with mode=mute blur_mouth=true')
def bleep(c, p):
    bad = PROFANITY | {norm_word(x) for x in as_list(p['extra'])}
    pad = float(p['pad_ms']) / 1000
    hits = [(max(0, w['s'] - pad), w['e'] + pad) for w in c.words if norm_word(w['w']) in bad]
    if not hits:
        c.log('No flagged words found.'); shutil.copy(c.video, c.out); return c.out
    for s, e in hits:
        c.log(f'  {fmt_ts(s, True)} flagged')
    mute = '+'.join(f'between(t,{s:.3f},{e:.3f})' for s, e in hits)
    fc = [f"[0:a]volume=enable='{mute}':volume=0[m]"]
    if p['mode'] == 'bleep':
        fc.append(f"sine=f=1000:r=48000:d={c.info['duration']:.3f},volume=0.35,volume=enable='not({mute})':volume=0[b]")
        fc.append('[m][b]amix=inputs=2:duration=first:normalize=0[a]')
    else:
        fc.append('[m]anull[a]')
    if p['blur_mouth']:
        from .vision import track_faces, face_at
        ts, tr, _ = track_faces(c.video, 0, None, 0.2)
        parts, cur = [], '[0:v]'
        for i, (s, e) in enumerate(hits):
            f = face_at(ts, tr, (s + e) / 2)
            W, H = c.info['w'], c.info['h']
            bw, bh = int(f[2] * W * 0.9) // 2 * 2, int(f[3] * H * 0.45) // 2 * 2
            x, y = int(f[0] * W - bw / 2), int(f[1] * H + f[3] * H * 0.05)
            parts.append(f'{cur}split[v{i}a][v{i}b];[v{i}b]crop={bw}:{bh}:{x}:{y},boxblur=18[bl{i}];'
                         f"[v{i}a][bl{i}]overlay={x}:{y}:enable='between(t,{s:.3f},{e:.3f})'[v{i}]")
            cur = f'[v{i}]'
        fc += parts; fc.append(f'{cur}null[v]')
    else:
        fc.append('[0:v]null[v]')
    return ffmpeg_filter(c.video, c.out, filter_complex=';'.join(fc), maps=['[v]', '[a]'], audio='enc')


# ============================================================ Audio mastering & sound design (014-020)


@skill('014', 'audio-stem-vocal-isolator', cat='shared', roll='audio', stage=40,
       purpose='Cleans the voice: removes AC/mains hum (50 Hz + harmonics), rumble and steady gym/street noise. mode=demucs separates the '
               'vocal stem with an AI model (installs PyTorch) for music or crowd-heavy backgrounds.',
       use='Noisy gyms, fans/AC, traffic; music bleeding into the mic (demucs).',
       skip='Clean studio audio (denoising always costs some naturalness); the user prefers the original voice untouched unless noise is a problem.',
       params={'mode': ('ffmpeg', 'ffmpeg (fast, filters) or demucs (AI stem separation, slow first run)'),
               'strength': (12.0, 'noise reduction in dB for ffmpeg mode (6 = gentle, 20 = strong)'), 'hum_hz': (50, 'mains hum: 50 (India/EU) or 60 (US); 0 = off')},
       deps=['ffmpeg', 'demucs (optional)'], triggers=['remove background noise', 'ac hum', 'isolate voice', 'gym noise'],
       example='Apply skill 014 with strength=8')
def vocal_isolate(c, p):
    if p['mode'] == 'demucs':
        from .common import ensure_module
        if ensure_module('demucs', 'demucs', 'Installing Demucs (one time, several minutes)...') is None:
            raise SkillError('Demucs could not be installed; use mode=ffmpeg')
        wav = extract_wav(c.video, tmp_path(c.video, 'full44.wav'), rate=44100, mono=False)
        import subprocess, sys
        od = tmp_path(c.video, 'demucs')
        subprocess.run([sys.executable, '-m', 'demucs', '--two-stems=vocals', '-o', od, wav], check=True)
        voc = next(os.path.join(r, f) for r, _, fs in os.walk(od) for f in fs if f == 'vocals.wav')
        run(['ffmpeg', '-y', '-i', c.video, '-i', voc, '-map', '0:v?', '-map', '1:a', '-c:v', 'copy'] + AAC + [c.out])
        return c.out
    chain = ['highpass=f=75']
    hz = int(p['hum_hz'])
    if hz:
        chain += [f'bandreject=f={hz * k}:width_type=q:w=20' for k in (1, 2, 3, 4)]
    chain += [f'afftdn=nr={float(p["strength"])}:nf=-42:tn=1', 'lowpass=f=15000']
    return audio_only(c.video, c.out, ','.join(chain))


@skill('015', 'loudness-normalizer-lufs', cat='shared', roll='audio', stage=95,
       purpose='Brings the mix to platform loudness (-14 LUFS YouTube, -11 LUFS reels) with a true-peak limiter at -1 dBTP. '
               'mode=natural keeps the voice\'s own dynamics (one gain + limiter); mode=even evens out loud/quiet parts.',
       use='Last audio step before export, every video.',
       skip='Never skip; just choose natural unless levels jump around.',
       params={'target': (0.0, 'LUFS target; 0 = auto (-14 horizontal, -11 vertical)'), 'mode': ('natural', 'natural or even'),
               'tp': (-1.0, 'true-peak ceiling (dBTP)')},
       triggers=['loudness', 'too quiet', 'normalize audio', 'lufs'], example='Apply skill 015 with target=-14')
def loudness(c, p):
    target = float(p['target']) or (-11.0 if c.info.get('vertical') else -14.0)
    m = A.loudness(c.video)
    lim = 10 ** (float(p['tp']) / 20)
    if p['mode'] == 'natural':
        af = f"volume={target - m['input_i']:.2f}dB,alimiter=limit={lim:.3f}:attack=3:release=60:level=disabled"
    else:
        af = (f"loudnorm=I={target}:TP={p['tp']}:LRA=9:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
              f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    out = audio_only(c.video, c.out, af + ',aresample=48000')
    after = A.loudness(out)
    c.log(f"{m['input_i']:.1f} -> {after['input_i']:.1f} LUFS, peak {after['input_tp']:.1f} dBTP")
    return out


@skill('016', 'voice-eq-warmth-presence', cat='shared', roll='audio', stage=41,
       purpose='Broadcast vocal EQ: high-pass at 80 Hz, +warmth around 200 Hz, -mud at 400 Hz, +clarity at 4 kHz, gentle de-ess. '
               'No compression by default (keeps the voice natural).',
       use='Lavalier/phone mics that sound thin or boxy; voice-overs.',
       skip='Already-processed audio; music.',
       params={'warmth_db': (2.0, 'boost at 200 Hz'), 'mud_db': (-2.0, 'cut at 400 Hz'), 'presence_db': (3.0, 'boost at 4 kHz'),
               'deess': (True, 'tame harsh s/sh'), 'compress': (False, 'add a gentle 2:1 compressor')},
       triggers=['voice eq', 'make voice warmer', 'clear voice', 'broadcast voice'], example='Apply skill 016 with presence_db=4')
def voice_eq(c, p):
    ch = ['highpass=f=80:poles=2', f"equalizer=f=200:t=q:w=1.0:g={p['warmth_db']}", f"equalizer=f=400:t=q:w=1.2:g={p['mud_db']}",
          f"equalizer=f=4000:t=q:w=1.0:g={p['presence_db']}"]
    if p['deess']:
        ch.append('deesser=i=0.4:m=0.5:f=0.5')
    if p['compress']:
        ch.append('acompressor=threshold=-20dB:ratio=2:attack=15:release=150:makeup=2')
    ch.append('alimiter=limit=0.97:level=disabled')
    return audio_only(c.video, c.out, ','.join(ch))


@skill('017', 'audio-ducking-auto-sidechain', cat='shared', roll='audio', stage=90,
       purpose='Adds a music bed that automatically dips under your voice (sidechain) and swells back in the gaps.',
       use='Any video with background music.',
       skip='When music must stay at a fixed level (dance, montage without voice).',
       params={'music': ('', 'music file (required)'), 'music_db': (-16.0, 'music level when nobody talks'),
               'duck_db': (10.0, 'how far the music dips under speech'), 'attack_ms': (60, 'dip speed'), 'release_ms': (400, 'swell-back speed'),
               'fade': (1.5, 'music fade in/out (s)'), 'loop': (True, 'loop the music if shorter than the video')},
       inputs='video + music=track.mp3', triggers=['add music', 'duck music', 'sidechain', 'background music'],
       example='Apply skill 017 with music=bed.mp3 duck_db=12')
def ducking(c, p):
    if not p['music']:
        raise SkillError('Give a music file: --set music=track.mp3')
    D = c.info['duration']
    thr = 10 ** (-float(p['duck_db']) / 20 * 1.6)
    ratio = max(2.0, float(p['duck_db']) / 2)
    loop = ['-stream_loop', '-1'] if p['loop'] else []
    fc = (f"[1:a]aresample=48000,aformat=channel_layouts=stereo,volume={p['music_db']}dB,atrim=0:{D:.3f},"
          f"afade=t=in:d={p['fade']},afade=t=out:st={max(0, D - float(p['fade'])):.3f}:d={p['fade']}[mus];"
          f"[0:a]aresample=48000,aformat=channel_layouts=stereo,asplit=2[voice][sc];"
          f"[mus][sc]sidechaincompress=threshold={thr:.4f}:ratio={ratio}:attack={p['attack_ms']}:release={p['release_ms']}:makeup=1[duck];"
          f"[voice][duck]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.97[a];[0:v]null[v]")
    return ffmpeg_filter(c.video, c.out, filter_complex=fc, extra_in=[tuple(loop + ['-i', p['music']])], maps=['[v]', '[a]'], audio='enc')


def _edl(c, p):
    if p.get('edl'):
        return json.load(open(p['edl']))
    clips = as_list(p.get('clips'))
    if clips:
        return [{'file': f, 'in': 0.0, 'out': probe(f)['duration']} for f in clips]
    cp = os.path.join(c.work, 'cuts.json')
    if os.path.exists(cp):
        plan = json.load(open(cp))
        return [{'file': plan['source'], 'in': s, 'out': e} for s, e in plan['keep']]
    raise SkillError('Needs an edit: --set clips=a.mp4|b.mp4, --set edl=edit.json, or a cuts.json from skill 004/005/006')


def _render_split_edit(c, edl, v_shift, a_shift):
    """Render an EDL where the video (or audio) edit points move earlier by v_shift / a_shift seconds (J/L cuts)."""
    n = len(edl)
    ins, fc, vs, as_ = [], [], [], []
    files = []
    for seg in edl:
        if seg['file'] not in files:
            files.append(seg['file'])
    for i, seg in enumerate(edl):
        fi = files.index(seg['file'])
        dur_src = probe(seg['file'])['duration']
        vin = seg['in'] - (v_shift if i > 0 else 0); vout = seg['out'] - (v_shift if i < n - 1 else 0)
        ain = seg['in'] - (a_shift if i > 0 else 0); aout = seg['out'] - (a_shift if i < n - 1 else 0)
        if vin < 0 or ain < 0:
            c.log(f'  clip {i + 1}: not enough handle before its in-point; shortening the overlap')
        vin, ain = max(0, vin), max(0, ain)
        vout, aout = min(dur_src, vout), min(dur_src, aout)
        fc.append(f'[{fi}:v]trim={vin:.3f}:{vout:.3f},setpts=PTS-STARTPTS,scale={c.info["w"]}:{c.info["h"]},setsar=1,fps={c.info["fps"]}[v{i}]')
        fc.append(f'[{fi}:a]atrim={ain:.3f}:{aout:.3f},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,'
                  f'afade=t=in:d=0.02,afade=t=out:st={max(0, aout - ain - 0.02):.3f}:d=0.02[a{i}]')
        vs.append(f'[v{i}]'); as_.append(f'[a{i}]')
    fc.append(''.join(vs) + f'concat=n={n}:v=1:a=0[v]')
    fc.append(''.join(as_) + f'concat=n={n}:v=0:a=1[a]')
    cmd = ['ffmpeg', '-y']
    for f in files:
        cmd += ['-i', f]
    fcp = tmp_path(c.video, 'jl.txt'); open(fcp, 'w').write(';\n'.join(fc))
    run(cmd + ['-filter_complex_script', fcp, '-map', '[v]', '-map', '[a]'] + X264 + AAC + ['-movflags', '+faststart', c.out])
    return c.out


@skill('018', 'j-cut-audio-lead-builder', cat='shared', roll='audio', stage=35,
       purpose='J-cuts: at every edit the NEXT clip\'s audio starts earlier (default 0.4 s) while the previous picture is still on screen, '
               'so cuts feel motivated and smooth.',
       use='Interviews, vlogs, scene changes, after 004/006 cuts (uses their cuts.json automatically).',
       skip='Fast meme pacing where hard cuts are the style.',
       params={'lead': (0.4, 'how early the next audio comes in (s)'), 'clips': ('', 'files to join with |'), 'edl': ('', 'edit list JSON [{file,in,out}]')},
       inputs='a cuts.json from 004/005/006, or clips=a.mp4|b.mp4, or edl=edit.json', triggers=['j cut', 'audio lead', 'pre-lap'],
       example='Apply skill 018 with lead=0.5')
def jcut(c, p):
    return _render_split_edit(c, _edl(c, p), 0.0, float(p['lead']))


@skill('019', 'l-cut-audio-trail-builder', cat='shared', roll='audio', stage=35,
       purpose='L-cuts: the picture changes first while the previous clip\'s voice carries on (default 0.6 s) over the incoming shot/B-roll.',
       use='Cutting to B-roll or a reaction while the sentence finishes; documentary-style flow.',
       skip='When the next shot must sync to its own first sound.',
       params={'trail': (0.6, 'how long the previous audio continues over the new picture (s)'), 'clips': ('', 'files with |'),
               'edl': ('', 'edit list JSON [{file,in,out}]')},
       inputs='a cuts.json, or clips=..., or edl=...', triggers=['l cut', 'audio trail', 'voice over broll'], example='Apply skill 019 with trail=0.8')
def lcut(c, p):
    return _render_split_edit(c, _edl(c, p), float(p['trail']), 0.0)


@skill('020', 'room-reverb-remover', cat='shared', roll='audio', stage=40,
       purpose='Reduces the echo tail of bare indoor rooms: downward expander shortens reverb between words, plus de-boom and noise '
               'floor cleanup. (Not a miracle: very echoey audio needs a better mic position.)',
       use='Empty rooms, tiled bathrooms, gym halls recorded on a camera mic.',
       skip='Treated rooms or lav mics close to the mouth.',
       params={'amount': (0.6, '0-1 strength'), 'room_hz': (300, 'boomy room frequency to cut')},
       triggers=['remove echo', 'de-reverb', 'room echo', 'sounds echoey'], example='Apply skill 020 with amount=0.8')
def dereverb(c, p):
    a = float(p['amount'])
    ch = ['highpass=f=90', f"equalizer=f={p['room_hz']}:t=q:w=1.4:g={-3 * a:.1f}",
          f'agate=threshold={0.02 + 0.03 * a:.3f}:ratio={1.5 + 2.5 * a:.1f}:attack=5:release={120 - 70 * a:.0f}:range={0.25 - 0.15 * a:.2f}:knee=4',
          f'afftdn=nr={6 + 8 * a:.0f}:nf=-45', 'equalizer=f=3500:t=q:w=1:g=1.5', 'alimiter=limit=0.97:level=disabled']
    return audio_only(c.video, c.out, ','.join(ch))


# ============================================================ Colour (021-026)

def _lut_pass(c, lut, extra_vf='', amount=1.0):
    q = lut.replace('\\', '/').replace(':', '\\:')
    if amount >= 0.999:
        vf = f"lut3d='{q}':interp=tetrahedral" + (',' + extra_vf if extra_vf else '')
        return ffmpeg_filter(c.video, c.out, vf=vf)
    fc = f"[0:v]split[o][g];[g]lut3d='{q}':interp=tetrahedral[gr];[o][gr]blend=all_expr='A*(1-{amount})+B*{amount}'" + \
         (f',{extra_vf}' if extra_vf else '') + ',format=yuv420p[v]'
    return ffmpeg_filter(c.video, c.out, filter_complex=fc)


@skill('021', 'log-to-rec709-converter', cat='shared', roll='color', stage=50,
       purpose='Converts flat log footage (Sony S-Log3, DJI D-Log M) to natural Rec.709 contrast and colour. Uses the camera maker\'s '
               'official .cube if you pass lut=, otherwise a built-in maths conversion.',
       use='Any log footage, before every other grade.',
       skip='Standard/HLG/Cine-like profiles (already Rec.709-ish).',
       params={'profile': ('slog3', 'slog3 or dlogm'), 'lut': ('', 'official conversion .cube (recommended when you have it)'),
               'exposure': (0.0, 'exposure fix in stops (+0.5 for underexposed log)'), 'saturation': (1.0, 'colour amount')},
       deps=['ffmpeg'], triggers=['slog3', 'dlog', 'log footage', 'rec709', 'flat footage'], example='Apply skill 021 with profile=dlogm exposure=0.3')
def log709(c, p):
    lut = p['lut'] or (luts.slog3_to_709 if p['profile'] == 'slog3' else luts.dlogm_to_709)(float(p['exposure']), float(p['saturation']))
    return _lut_pass(c, lut)


def load_cube(path):
    size, rows = None, []
    for line in open(path):
        s = line.strip()
        if s.startswith('LUT_3D_SIZE'):
            size = int(s.split()[1])
        elif s and (s[0].isdigit() or s[0] in '-.'):
            rows.append([float(x) for x in s.split()[:3]])
    return size, np.array(rows)


def protect_skin_lut(lut_path, strength=0.8, name='protected'):
    size, rows = load_cube(lut_path)
    r = np.linspace(0, 1, size)
    b, g, rr = np.meshgrid(r, r, r, indexing='ij')
    grid = np.stack([rr, g, b], -1).reshape(-1, 3)
    w = luts.skin_weight(grid)[:, None] * strength
    out = rows * (1 - w) + grid * w
    old_n = luts.N; luts.N = size
    p = luts._write(f'{name}_{os.path.basename(lut_path)[:-5]}_{strength:.2f}', out)
    luts.N = old_n
    return p


@skill('022', 'cinematic-teal-orange-lut', cat='shared', roll='color', stage=52,
       purpose='Cinematic teal shadows + warm orange highlights with gentle S-curve contrast, while skin stays natural.',
       use='Lifestyle, travel, car and cinematic B-roll; YouTube intros.',
       skip='Brand colours that must stay exact; already heavily graded footage.',
       params={'amount': (0.8, '0-1 intensity'), 'protect_skin': (True, 'keep faces natural')},
       triggers=['teal orange', 'cinematic grade', 'film look'], example='Apply skill 022 with amount=0.6')
def teal_orange(c, p):
    return _lut_pass(c, luts.teal_orange(1.0, p['protect_skin']), amount=float(p['amount']))


@skill('023', 'moody-dark-gym-contrast-grade', cat='shared', roll='color', stage=52,
       purpose='Moody gym grade: deep blacks, crisp highlights, desaturated background while skin keeps its colour; optional vignette.',
       use='Gym, training, motivational and night content.',
       skip='Bright lifestyle/food content; underexposed footage (fix exposure first).',
       params={'amount': (0.85, '0-1 intensity'), 'vignette': (0.25, '0 = none, 0.5 = strong')},
       triggers=['moody', 'dark gym look', 'gritty grade'], example='Apply skill 023 with vignette=0.4')
def moody(c, p):
    v = float(p['vignette'])
    return _lut_pass(c, luts.moody_gym(1.0), extra_vf=f'vignette=angle={0.3 + v:.2f}' if v > 0 else '', amount=float(p['amount']))


@skill('024', 'skin-tone-protector-qualifier', cat='shared', roll='color', stage=53,
       purpose='Applies any heavy LUT/grade but keeps skin tones natural by blending the original colour back wherever pixels are skin-hued.',
       use='Strong creative LUTs that turn faces green/grey/orange.',
       skip='Black-and-white grades.',
       params={'lut': ('teal-orange', 'a .cube file, or a built-in: teal-orange, moody, crush, warm-film'), 'strength': (0.8, 'how much skin is protected (0-1)')},
       triggers=['protect skin', 'skin tones', 'faces look weird after lut'], example='Apply skill 024 with lut=mylook.cube')
def skin_protect(c, p):
    builtin = {'teal-orange': lambda: luts.teal_orange(1.0, False), 'moody': luts.moody_gym, 'crush': luts.crush, 'warm-film': luts.warm_film}
    base = builtin[p['lut']]() if p['lut'] in builtin else p['lut']
    if not os.path.exists(base):
        raise SkillError(f'LUT not found: {base}')
    return _lut_pass(c, protect_skin_lut(base, float(p['strength'])))


@skill('025', 'film-grain-35mm-halation', cat='shared', roll='color', stage=58,
       purpose='Organic 35 mm look: fine moving grain plus warm red-orange halation bloom around bright highlights.',
       use='Cinematic vlogs, travel, storytelling intros; to hide banding in skies.',
       skip='Text-heavy screen recordings; very compressed delivery where grain turns to mush.',
       params={'grain': (7, 'grain strength (0-20)'), 'halation': (0.35, '0-1 bloom strength'), 'threshold': (0.78, 'how bright a pixel must be to bloom')},
       triggers=['film grain', '35mm', 'halation', 'filmic'], example='Apply skill 025 with grain=10 halation=0.5')
def grain_halation(c, p):
    thr = int(float(p['threshold']) * 255)
    h = float(p['halation'])
    fc = (f"[0:v]format=gbrp,split[base][hl];[hl]lutrgb=r='if(gt(val,{thr}),val,0)':g='if(gt(val,{thr}),val*0.6,0)':b='if(gt(val,{thr}),val*0.2,0)',"
          f"gblur=sigma={max(8, c.info['h'] / 60):.0f}[glow];[base][glow]blend=all_mode=screen:all_opacity={h:.2f},"
          f"noise=alls={int(p['grain'])}:allf=t+u,format=yuv420p[v]")
    return ffmpeg_filter(c.video, c.out, filter_complex=fc)


def _mean_rgb(video, n=12):
    info = probe(video)
    vals = []
    step = max(info['duration'] / n, 0.2)
    for t, f in read_frames(video, 0, None, size=(160, int(160 * info['h'] / info['w']) // 2 * 2), fps=1 / step):
        px = f.reshape(-1, 3).astype(float)
        l = px.mean(1)
        m = (l > 40) & (l < 220)  # ignore clipped/black
        vals.append(px[m].mean(0) if m.any() else px.mean(0))
    return np.mean(vals, axis=0)


@skill('026', 'auto-white-balance-matcher', cat='shared', roll='color', stage=51,
       purpose='Matches colour temperature/tint between cameras (Sony vs DJI vs phone): measures the average colour of a reference clip '
               'and shifts this clip to match. Without a reference it neutralises the cast (grey-world).',
       use='Multicam shoots, mixed indoor lighting, warm/cool shifts between clips.',
       skip='Sunset/neon scenes where the cast is the mood.',
       params={'ref': ('', 'reference clip to match (empty = neutralise)'), 'amount': (0.8, '0-1 how far to correct')},
       triggers=['match colors', 'white balance', 'too yellow', 'too blue', 'match cameras'], example='Apply skill 026 with ref=sony_main.mp4')
def wb_match(c, p):
    src = _mean_rgb(c.video)
    tgt = _mean_rgb(p['ref']) if p['ref'] else np.full(3, src.mean())
    a = float(p['amount'])
    gains = 1 + (tgt / np.maximum(src, 1) - 1) * a
    gains = gains / gains.mean() * (tgt.mean() / max(src.mean(), 1)) ** a if p['ref'] else gains / gains.mean()
    c.log(f'gains r={gains[0]:.3f} g={gains[1]:.3f} b={gains[2]:.3f}')
    return ffmpeg_filter(c.video, c.out, vf=f'colorchannelmixer=rr={gains[0]:.4f}:gg={gains[1]:.4f}:bb={gains[2]:.4f}')


# ============================================================ Smart framing & export (027-030)

ASPECTS = {'9:16': (9, 16), '1:1': (1, 1), '4:5': (4, 5), '16:9': (16, 9), '4:3': (4, 3)}


def reframe_crop(c, aspect='9:16', out_w=1080, smooth=0.12, start=0.0, dur=None, out=None, fixed_x=None):
    from .vision import track_faces
    W, H = c.info['w'], c.info['h']
    aw, ah = ASPECTS[aspect]
    if W / H > aw / ah:
        cw, ch = int(H * aw / ah) // 2 * 2, H
    else:
        cw, ch = W, int(W * ah / aw) // 2 * 2
    step = 0.1
    if fixed_x is None:
        ts, tr, raw = track_faces(c.video, start, dur, step)
        xs = [t[0] if t else 0.5 for t in tr]
        ys = [t[4] if t else 0.35 for t in tr]
    else:
        ts, xs, ys = [0], [fixed_x], [0.35]
    # gimbal-like: dead zone + eased follow
    out_x, out_y, cx, cy = [], [], xs[0], ys[0]
    for x, y in zip(xs, ys):
        if abs(x - cx) > 0.03:
            cx += (x - cx) * smooth
        if abs(y - cy) > 0.03:
            cy += (y - cy) * smooth
        out_x.append(cx); out_y.append(cy)
    def clampx(x):
        return int(min(max(x * W - cw / 2, 0), W - cw))
    def clampy(y):  # eyes on the upper third
        return int(min(max(y * H - ch / 3, 0), H - ch))
    cmd = tmp_path(c.video, 'crop.cmd')
    with open(cmd, 'w') as f:
        for i, (x, y) in enumerate(zip(out_x, out_y)):
            f.write(f'{i * step:.2f} crop x {clampx(x)}, crop y {clampy(y)};\n')
    oh = int(round(out_w * ah / aw)) // 2 * 2
    q = cmd.replace('\\', '/').replace(':', '\\:')
    vf = f"sendcmd=f='{q}',crop={cw}:{ch}:{clampx(out_x[0])}:{clampy(out_y[0])},scale={out_w}:{oh}:flags=lanczos,setsar=1"
    return ffmpeg_filter(c.video, out or c.out, vf=vf, ss=start if start else None, t=dur)


@skill('027', 'face-tracking-smart-reframe', cat='shared', roll='A-roll', stage=60,
       purpose='Reframes 16:9 to 9:16 / 1:1 / 4:5 with a smooth, gimbal-like crop that follows the speaker\'s face (dead zone so it never '
               'jitters, eyes kept on the upper third).',
       use='Turning YouTube footage into reels/shorts; any crop where the speaker moves.',
       skip='Two people far apart (use a split screen 110/111), screen recordings.',
       params={'aspect': ('9:16', '9:16, 1:1, 4:5, 16:9'), 'width': (1080, 'output width'), 'smooth': (0.12, 'follow speed (0.05 = lazy, 0.3 = snappy)'),
               'x': (-1.0, 'fixed horizontal position 0-1 instead of tracking (-1 = track)')},
       deps=['ffmpeg', 'opencv-python'], triggers=['reframe', 'vertical crop', 'make it 9:16', 'follow my face'], example='Apply skill 027 with aspect=4:5')
def reframe(c, p):
    out = reframe_crop(c, p['aspect'], int(p['width']), float(p['smooth']), fixed_x=None if float(p['x']) < 0 else float(p['x']))
    if c.words:
        c.words_out(c.words)
    return out


@skill('028', 'horizon-leveler-stabilizer', cat='shared', roll='B-roll', stage=59,
       purpose='Stabilises shaky walking/handheld footage (two-pass vid.stab, or deshake) and straightens a tilted horizon by detecting '
               'the dominant near-horizontal lines.',
       use='Walking vlogs, handheld B-roll, tilted car/travel shots.',
       skip='Intentional handheld energy; locked-off tripod shots.',
       params={'stabilize': (True, 'remove shake'), 'level': (True, 'auto-straighten horizon'), 'angle': (0.0, 'manual rotation in degrees (overrides auto)'),
               'smooth': (15, 'stabiliser smoothing in frames (higher = floatier)'), 'zoom': (3, 'extra zoom % to hide moving borders')},
       deps=['ffmpeg (vidstab)', 'opencv-python'], triggers=['stabilize', 'shaky', 'straighten horizon', 'tilted'], example='Apply skill 028 with smooth=25')
def stabilize(c, p):
    ang = float(p['angle'])
    if p['level'] and not ang:
        from .vision import cv2
        cv = cv2(); angs = []
        for t, g in read_frames(c.video, 0, None, size=(480, int(480 * c.info['h'] / c.info['w']) // 2 * 2), fps=1, pix='gray'):
            e = cv.Canny(g, 60, 160)
            lines = cv.HoughLinesP(e, 1, np.pi / 360, 60, minLineLength=g.shape[1] // 4, maxLineGap=10)
            for x1, y1, x2, y2 in (np.asarray(lines).reshape(-1, 4) if lines is not None else []):
                a = math.degrees(math.atan2(y2 - y1, x2 - x1))
                if abs(a) < 12:
                    angs.append(a)
        ang = -float(np.median(angs)) if len(angs) >= 5 else 0.0
        c.log(f'horizon correction: {ang:.2f} deg ({len(angs)} lines)')
    vf = []
    if p['stabilize']:
        trf = tmp_path(c.video, 'transforms.trf').replace('\\', '/').replace(':', '\\:')
        try:
            run(['ffmpeg', '-y', '-i', c.video, '-vf', f"vidstabdetect=shakiness=6:accuracy=12:result='{trf}'", '-f', 'null', '-'])
            vf.append(f"vidstabtransform=input='{trf}':smoothing={int(p['smooth'])}:zoom={int(p['zoom'])}:optzoom=0,unsharp=5:5:0.6")
        except SkillError:
            vf.append('deshake=rx=32:ry=32')
    if abs(ang) > 0.05:
        r = math.radians(ang)
        z = abs(math.cos(r)) + abs(math.sin(r)) * max(c.info['w'], c.info['h']) / min(c.info['w'], c.info['h'])
        vf.append(f"rotate={r:.5f}:fillcolor=black,scale=iw*{z:.4f}:-2,crop={c.info['w']}:{c.info['h']}")
    if not vf:
        shutil.copy(c.video, c.out); return c.out
    return ffmpeg_filter(c.video, c.out, vf=','.join(vf))


@skill('029', 'youtube-4k-master-export', cat='shared', roll='A-roll', stage=99,
       purpose='Final YouTube master: 3840x2160, HEVC 10-bit (or H.264 high bitrate), AAC 320k, faststart, Rec.709 tags; tone-maps HDR to SDR.',
       use='Final long-form upload from 4K (or upscaled 1080p for better YouTube bitrate).',
       skip='Reels (use 030).',
       params={'codec': ('hevc', 'hevc (10-bit, smaller) or h264'), 'quality': (18, 'CRF (lower = bigger/better)'), 'upscale': (True, 'upscale 1080p to 4K'),
               'sdr': (True, 'tone-map HDR to SDR')},
       triggers=['export 4k', 'youtube master', 'final export'], example='Apply skill 029 with codec=h264')
def export_4k(c, p):
    vf = []
    if c.info.get('hdr') and p['sdr']:
        vf.append('zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv')
    tw, th = (3840, 2160) if not c.info.get('vertical') else (2160, 3840)
    if c.info['w'] < tw and p['upscale'] or c.info['w'] > tw:
        vf.append(f'scale={tw}:{th}:force_original_aspect_ratio=decrease:flags=lanczos,pad={tw}:{th}:(ow-iw)/2:(oh-ih)/2')
    if p['codec'] == 'hevc':
        enc = ['-c:v', 'libx265', '-preset', 'slow', '-crf', str(p['quality']), '-pix_fmt', 'yuv420p10le', '-tag:v', 'hvc1',
               '-x265-params', 'log-level=error']
    else:
        enc = ['-c:v', 'libx264', '-preset', 'slow', '-crf', str(p['quality']), '-pix_fmt', 'yuv420p', '-profile:v', 'high']
    vf.append('setsar=1')
    run(['ffmpeg', '-y', '-i', c.video, '-vf', ','.join(vf)] + enc +
        ['-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709'] +
        (AAC if c.info.get('has_audio') else []) + ['-movflags', '+faststart', c.out])
    c.log(f'{os.path.getsize(c.out) / 1e6:.0f} MB')
    return c.out


@skill('030', 'social-1080p-60fps-export', cat='shared', roll='A-roll', stage=99,
       purpose='Instagram/Shorts delivery: 1080x1920 (or 1920x1080) 60 fps, H.264 ~19 Mbps capped, light sharpening and AAC 320k so the app\'s '
               're-compression keeps it crisp (a 30 s reel lands around 70 MB).',
       use='Final reel / short upload.',
       skip='Long-form YouTube (use 029).',
       params={'fps': (60, '60 or 30'), 'bitrate': ('19M', 'video bitrate'), 'sharpen': (0.4, 'unsharp amount (0 = off)'), 'sdr': (True, 'tone-map HDR')},
       triggers=['export reel', 'instagram export', 'shorts export', '60fps'], example='Apply skill 030 with fps=30')
def export_social(c, p):
    vf = []
    if c.info.get('hdr') and p['sdr']:
        vf.append('zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv')
    tw, th = (1080, 1920) if c.info.get('vertical') else (1920, 1080)
    vf.append(f'scale={tw}:{th}:force_original_aspect_ratio=decrease:flags=lanczos,pad={tw}:{th}:(ow-iw)/2:(oh-ih)/2,setsar=1')
    if float(p['sharpen']) > 0:
        vf.append(f"unsharp=5:5:{float(p['sharpen']):.2f}")
    vf.append(f"fps={p['fps']}")
    br = p['bitrate']
    run(['ffmpeg', '-y', '-i', c.video, '-vf', ','.join(vf), '-c:v', 'libx264', '-preset', 'slow', '-profile:v', 'high', '-b:v', br,
         '-maxrate', br, '-bufsize', str(int(float(br.rstrip('Mk')) * 2)) + br[-1], '-pix_fmt', 'yuv420p', '-g', str(int(p['fps']) * 2)] +
        (AAC if c.info.get('has_audio') else []) + ['-movflags', '+faststart', c.out])
    c.log(f'{os.path.getsize(c.out) / 1e6:.1f} MB')
    return c.out
