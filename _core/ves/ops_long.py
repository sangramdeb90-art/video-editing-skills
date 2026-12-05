"""Skills 031-090: long-form YouTube (16:9) A-roll pacing, B-roll, C-roll graphics, captions and titles."""
import json, math, os, random, re, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from .registry import skill
from .common import (run, probe, SkillError, tmp_path, as_list, as_bool, fmt_ts, rgba, darker, lighter, clamp, lerp, ease_out_cubic,
                     ease_in_out, ease_out_back, spring, resolve_time, norm_word, save_words, theme, font, pick_font, words_between)
from .media import (ffmpeg_filter, Layer, composite, process_window, read_frames, X264, AAC, FrameWriter, render_keep, extract_wav,
                    frame_at, concat_files)
from . import gfx, audio as A
from .camera import apply_zoom
from .audio import sentences

TF = lambda c, d='montserrat': theme(c.work).get('title_font') or d   # noqa: E731
BF = lambda c, d='inter-semibold': theme(c.work).get('body_font') or d  # noqa: E731
ACC = lambda c, d='#FFD23F': theme(c.work).get('accent') or d  # noqa: E731


def U(c):
    """Layout unit: 1.0 at 1080 px short side."""
    return min(c.info['w'], c.info['h']) / 1080


def window(c, p, default_dur=4.0, default_start=1.0):
    s = resolve_time(p.get('start'), c.words, default_start)
    if s is None:
        s = default_start
    e = resolve_time(p.get('end'), c.words, None)
    if e is None:
        e = s + float(p.get('dur', default_dur) or default_dur)
    return max(0.0, s), min(e, c.info['duration'])


def times_list(c, v, default=None):
    out = []
    for x in as_list(v):
        out.append(resolve_time(x, c.words))
    return out or (default or [])


def sents(c, min_dur=0.0):
    if not c.words:
        return []
    return [(s[0]['s'], s[-1]['e'], ' '.join(w['w'] for w in s)) for s in sentences(c.words) if s[-1]['e'] - s[0]['s'] >= min_dur]


# ============================================================ A-roll pacing & camera movement (031-045)

@skill('031', 'aroll-jump-cut-punch-in', cat='long-form', roll='A-roll', stage=61, words='optional',
       purpose='Hard punch-ins (108-115%) on key sentences, centred on the face, cutting back to the wide on the next sentence. Hides '
               'jump cuts and adds rhythm.',
       use='Talking-head long-form after silence/retake cuts; every 2nd or 3rd sentence, or on the sentences you name.',
       skip='Footage that is already tight on the face (zooming further looks soft); 1080p sources need <= 112%.',
       params={'zoom': (1.12, 'punch-in scale (1.08-1.15)'), 'every': (2, 'punch every Nth sentence'), 'at': ('', 'explicit times/words joined with | (overrides every)'),
               'hold': (0.0, 'with at=: seconds to hold each punch (0 = to the end of the sentence)')},
       triggers=['punch in', 'jump cut zoom', 'zoom on key lines'], example='Apply skill 031 with zoom=1.15 every=3')
def punch_in(c, p):
    z = float(p['zoom'])
    win = []
    if p['at']:
        for t in times_list(c, p['at']):
            end = t + float(p['hold']) if float(p['hold']) else next((e for s, e, _ in sents(c) if s <= t + 0.05 <= e), t + 3)
            win.append((t, end, z, z, 'linear'))
    else:
        ss = sents(c, 1.0) or [(t, t + 4, '') for t in np.arange(4, c.info['duration'], 8)]
        for i, (s, e, _) in enumerate(ss):
            if i % int(p['every']) == int(p['every']) - 1:
                win.append((s - 0.03, e + 0.15, z, z, 'linear'))
    c.log(f'{len(win)} punch-ins')
    return apply_zoom(c, win)


@skill('032', 'aroll-slow-ken-burns-push', cat='long-form', roll='A-roll', stage=61, words='optional',
       purpose='A slow, smooth push from 100% to ~107% during deep explanations, so long takes never feel static.',
       use='Explanations longer than ~6 s, emotional or serious moments.',
       skip='Over already-moving footage (gimbal walks) or when punch-ins (031) cover the same lines.',
       params={'zoom': (1.07, 'end scale'), 'min_len': (6.0, 'only sentences/takes longer than this (s)'), 'start': ('', 'explicit start (s or word:xyz)'),
               'end': ('', 'explicit end')},
       triggers=['slow push', 'ken burns', 'slow zoom in'], example='Apply skill 032 with zoom=1.1')
def push(c, p):
    z = float(p['zoom'])
    if p['start']:
        s, e = window(c, p, 8)
        win = [(s, e, 1.0, z, 'ease-in-out')]
    else:
        ss = sents(c, float(p['min_len'])) or [(0, c.info['duration'], '')]
        win = [(s, e, 1.0, z, 'ease-in-out') for s, e, _ in ss]
    return apply_zoom(c, win)


@skill('033', 'aroll-slow-ken-burns-pull', cat='long-form', roll='A-roll', stage=61, words='optional',
       purpose='A slow pull-out from ~107% back to 100% on conclusions and wrap-ups: signals "zooming out to the big picture".',
       use='The last sentence of a section, outros, final takeaways.',
       skip='In the middle of fast sections.',
       params={'zoom': (1.07, 'start scale'), 'start': ('', 'start time/word (default: last 8 s)'), 'end': ('', 'end time/word')},
       triggers=['pull out', 'zoom out slowly', 'conclusion zoom'], example='Apply skill 033 with start=word:finally')
def pull(c, p):
    D = c.info['duration']
    s = resolve_time(p['start'], c.words, max(0, D - 8))
    e = resolve_time(p['end'], c.words, D)
    return apply_zoom(c, [(s, e, float(p['zoom']), 1.0, 'ease-in-out')])


@skill('034', 'aroll-multicam-wide-tight-switcher', cat='long-form', roll='A-roll', stage=62, words='optional',
       purpose='Alternates between a wide and a tight shot per sentence (or per speaker). Uses a real second camera (tight=) when you have '
               'one, otherwise a sharp face-centred crop of the wide.',
       use='Single-camera 4K talking heads (fake multicam), podcasts with a close-up camera (after 003 sync).',
       skip='1080p sources without a second camera (the crop gets soft).',
       params={'tight': ('', 'synced close-up camera file (optional)'), 'crop': (1.35, 'virtual tight scale if no tight camera'),
               'min_shot': (2.5, 'shortest shot (s)'), 'by_speaker': (False, 'switch on speaker changes (needs 012)')},
       triggers=['multicam', 'wide and tight', 'switch angles', 'two camera edit'], example='Apply skill 034 with tight=cam2_synced.mp4')
def wide_tight(c, p):
    ss = sents(c) or [(t, t + 5, '') for t in np.arange(0, c.info['duration'], 5)]
    cuts, last, tight, prev_spk = [], -99, False, None
    for i, (s, e, _) in enumerate(ss):
        spk = None
        if p['by_speaker']:
            ws = words_between(c.words, s, e)
            spk = ws[0].get('spk') if ws else None
            want = (spk or 1) % 2 == 0
        else:
            want = not tight
        if want != tight and s - last >= float(p['min_shot']):
            cuts.append((max(0, s - 0.05), want)); tight = want; last = s
    wins, cur_s = [], None
    for t, on in cuts:
        if on:
            cur_s = t
        elif cur_s is not None:
            wins.append((cur_s, t)); cur_s = None
    if cur_s is not None:
        wins.append((cur_s, c.info['duration']))
    c.log(f'{len(wins)} tight shots')
    if p['tight']:
        en = '+'.join(f'between(t,{a:.3f},{b:.3f})' for a, b in wins) or '0'
        fc = (f"[1:v]scale={c.info['w']}:{c.info['h']}:force_original_aspect_ratio=increase,crop={c.info['w']}:{c.info['h']}[t];"
              f"[0:v][t]overlay=0:0:enable='{en}',format=yuv420p[v]")
        return ffmpeg_filter(c.video, c.out, filter_complex=fc, extra_in=[p['tight']])
    z = float(p['crop'])
    return apply_zoom(c, [(a, b, z, z, 'linear') for a, b in wins])


def _fit(video, W, H, focus=0.5):
    return f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}:(iw-{W})*{focus}:(ih-{H})/2,setsar=1"


@skill('035', 'aroll-split-screen-50-50', cat='long-form', roll='A-roll', stage=63,
       purpose='Two clips side by side, each half face-centred, with a thin divider: comparisons, reactions, two cameras.',
       use='Before/after, you vs reference clip, two speakers in different places.',
       skip='When either clip has key detail at the edges (it gets cropped).',
       params={'with': ('', 'second video (required)'), 'gap': (8, 'divider width px'), 'divider': ('#FFFFFF', 'divider colour'),
               'audio': ('first', 'first, second or mix')},
       inputs='video + with=other.mp4', triggers=['split screen', 'side by side', 'compare two clips'], example='Apply skill 035 with with=reference.mp4')
def split_5050(c, p):
    return _split(c, p, 0.5)


def _split(c, p, frac):
    if not p['with']:
        raise SkillError('Give the second clip: --set with=other.mp4')
    W, H = c.info['w'], c.info['h']
    g = int(p['gap'])
    w1 = int(W * frac) // 2 * 2 - g // 2 * 2
    w2 = W - w1 - g
    a = {'first': '[0:a]anull[a]', 'second': '[1:a]anull[a]', 'mix': '[0:a][1:a]amix=inputs=2:duration=first[a]'}[p.get('audio', 'first')]
    fc = (f"[0:v]{_fit(c.video, w1, H)}[l];[1:v]{_fit(p['with'], w2, H)}[r];"
          f"color=c={p.get('divider', '#FFFFFF')}:s={W}x{H}:r={c.info['fps']}:d={c.info['duration']:.3f}[bg];"
          f"[bg][l]overlay=0:0:shortest=1[t];[t][r]overlay={w1 + g}:0:shortest=1,format=yuv420p[v];{a}")
    return ffmpeg_filter(c.video, c.out, filter_complex=fc, extra_in=[p['with']], maps=['[v]', '[a]'], audio='enc')


@skill('036', 'aroll-split-screen-60-40-asymmetric', cat='long-form', roll='A-roll', stage=63,
       purpose='Reference video/chart on the larger 60% side, you (face-centred) on the 40% side: explainer layout.',
       use='Reacting to a clip, walking through a chart, showing a product while talking.',
       skip='When the reference needs full screen to be readable (use a full cutaway).',
       params={'with': ('', 'reference video/image (required)'), 'side': ('left', 'which side the reference sits on'),
               'gap': (8, 'divider px'), 'divider': ('#111111', 'divider colour'), 'audio': ('first', 'first, second or mix')},
       inputs='video + with=reference.mp4', triggers=['60 40 split', 'reaction layout', 'explainer split'], example='Apply skill 036 with with=chart.mp4 side=right')
def split_6040(c, p):
    if not p['with']:
        raise SkillError('Give the reference: --set with=ref.mp4')
    W, H = c.info['w'], c.info['h']
    g = int(p['gap']); wr = int(W * 0.6) // 2 * 2; ws = W - wr - g
    ref_x, me_x = (0, wr + g) if p['side'] == 'left' else (ws + g, 0)
    a = {'first': '[0:a]anull[a]', 'second': '[1:a]anull[a]', 'mix': '[0:a][1:a]amix=inputs=2:duration=first[a]'}[p['audio']]
    loop = ('-loop', '1', '-i', p['with']) if p['with'].lower().endswith(('.png', '.jpg', '.jpeg', '.webp')) else ('-i', p['with'])
    fc = (f"[1:v]scale={wr}:{H}:force_original_aspect_ratio=decrease,pad={wr}:{H}:(ow-iw)/2:(oh-ih)/2:color=0x101014,setsar=1[r];"
          f"[0:v]{_fit(c.video, ws, H)}[m];color=c={p['divider']}:s={W}x{H}:r={c.info['fps']}:d={c.info['duration']:.3f}[bg];"
          f"[bg][r]overlay={ref_x}:0:shortest=0:eof_action=repeat[t];[t][m]overlay={me_x}:0:shortest=1,format=yuv420p[v];{a}")
    return ffmpeg_filter(c.video, c.out, filter_complex=fc, extra_in=[loop], maps=['[v]', '[a]'], audio='enc')


@skill('037', 'aroll-talking-head-vignette-focus', cat='long-form', roll='A-roll', stage=56,
       purpose='Subtle edge darkening centred on the speaker\'s face (not the frame centre) to pull the eye to them.',
       use='Busy backgrounds, bright walls, off-centre framing.',
       skip='Already dark/moody footage (stacking vignettes looks cheap).',
       params={'strength': (0.35, '0-1 darkness at the edges'), 'follow': (True, 'centre on the face')},
       triggers=['vignette', 'focus on me', 'darken edges'], example='Apply skill 037 with strength=0.5')
def vignette_focus(c, p):
    a = 0.25 + float(p['strength']) * 0.55
    x0 = y0 = None
    if p['follow']:
        from .vision import track_faces
        ts, tr, _ = track_faces(c.video, 0, None, 1.0)
        f = [x for x in tr if x]
        if f:
            x0, y0 = float(np.median([x[0] for x in f])), float(np.median([x[1] for x in f]))
    vf = f'vignette=angle={a:.3f}' + (f":x0=w*{x0:.3f}:y0=h*{y0:.3f}" if x0 is not None else '')
    return ffmpeg_filter(c.video, c.out, vf=vf)


@skill('038', 'aroll-background-depth-blur', cat='long-form', roll='A-roll', stage=57,
       purpose='Synthetic shallow depth of field: the background behind the speaker goes soft (bokeh-like) while they stay sharp, '
               'using an AI person mask (MediaPipe).',
       use='Phone footage with distracting backgrounds; making a home setup look like a big-sensor camera.',
       skip='Very long videos on slow computers (runs per frame; use start/end for sections), hair/fast motion edges if the mask flickers.',
       params={'blur': (14, 'background blur radius'), 'start': ('', 'start (s/word); default whole video'), 'end': ('', 'end'),
               'feather': (6, 'mask edge softness px')},
       deps=['mediapipe', 'opencv-python'], triggers=['blur background', 'bokeh', 'portrait mode', 'depth of field'], example='Apply skill 038 with blur=20')
def depth_blur(c, p):
    from .vision import Segmenter, cv2
    cv = cv2(); seg = Segmenter()
    s = resolve_time(p['start'], c.words, 0.0); e = resolve_time(p['end'], c.words, c.info['duration'])
    k = int(p['blur']) * 2 + 1; fe = int(p['feather']) * 2 + 1

    def fx(fr, t, tl, dur):
        m = seg.mask(fr)
        m = cv.GaussianBlur(m, (fe, fe), 0)[..., None]
        small = cv.resize(fr, (fr.shape[1] // 4, fr.shape[0] // 4))
        bg = cv.resize(cv.GaussianBlur(small, (k // 2 * 2 + 1, k // 2 * 2 + 1), 0), (fr.shape[1], fr.shape[0]))
        return (fr * m + bg * (1 - m)).astype(np.uint8)
    return process_window(c.video, s, e, fx, c.out, 'depthblur')


@skill('039', 'aroll-anamorphic-cinematic-bars', cat='long-form', roll='A-roll', stage=64,
       purpose='Animated 2.39:1 letterbox bars that slide in for cinematic intros/outros or story moments and slide out after.',
       use='Cold opens, B-roll montages, emotional beats, outros.',
       skip='Talking sections where the top of the head would be cut.',
       params={'start': (0.0, 'bars slide in at (s/word)'), 'end': ('', 'bars slide out at (default start+8)'), 'ratio': (2.39, 'target aspect'),
               'slide': (0.6, 'slide time (s)')},
       triggers=['cinematic bars', 'letterbox', 'black bars', '2.39'], example='Apply skill 039 with start=0 end=12')
def bars(c, p):
    W, H = c.info['w'], c.info['h']
    s = resolve_time(p['start'], c.words, 0.0); e = resolve_time(p['end'], c.words, s + 8)
    bh = max(0, (H - W / float(p['ratio'])) / 2)
    sl = float(p['slide'])
    k = f"(clip((t-{s})/{sl},0,1)*clip(({e}-t)/{sl},0,1))"
    hexp = f"{bh:.1f}*(3*pow({k},2)-2*pow({k},3))"
    vf = (f"drawbox=x=0:y=0:w=iw:h='{hexp}':color=black:t=fill:enable='between(t,{s},{e})',"
          f"drawbox=x=0:y='ih-({hexp})':w=iw:h='{hexp}':color=black:t=fill:enable='between(t,{s},{e})'")
    return ffmpeg_filter(c.video, c.out, vf=vf)


@skill('040', 'aroll-chapter-intro-bumper', cat='long-form', roll='C-roll', stage=80, words='optional',
       purpose='Full-screen chapter card at each chapter start: the live video blurs behind a big chapter number and title that slide in, '
               'while your audio keeps playing.',
       use='Long-form with clear sections (5-12 chapters); after you have chapters.json.',
       skip='Short videos (<6 min) or fast-paced content where a card stalls momentum.',
       params={'chapters': ('', 'chapters.json path or "0:Intro|74:Grip width|..." (default <work>/chapters.json)'), 'dur': (2.6, 'card length (s)'),
               'font': ('', 'title font (default theme/Montserrat)'), 'accent': ('', 'accent colour'), 'skip_first': (True, 'no card for chapter 1')},
       triggers=['chapter cards', 'section intro', 'chapter title'], example='Apply skill 040 with chapters=0:Intro|95:Why rows fail|260:The fix')
def chapter_bumper(c, p):
    ch = load_chapters(c, p['chapters'])
    if p['skip_first']:
        ch = ch[1:]
    W, H, u = c.info['w'], c.info['h'], U(c)
    acc = p['accent'] or ACC(c); fnt = p['font'] or TF(c)
    layers = []
    for i, (t, title) in enumerate(ch):
        n = i + (2 if p['skip_first'] else 1)
        num = gfx.text_img(f'{n:02d}', fnt, 150 * u, fill=acc)
        ttl = gfx.multiline(gfx.wrap(title.upper(), fnt, 96 * u, W * 0.75), fnt, 96 * u, align='center', spacing=1.1)
        lab = gfx.text_img('CHAPTER', BF(c), 30 * u, fill=(255, 255, 255, 200), tracking=int(10 * u))
        dur = float(p['dur'])

        def draw(tl, d, num=num, ttl=ttl, lab=lab):
            im = gfx.canvas(W, H)
            a = clamp(tl / 0.25) * clamp((d - tl) / 0.3)
            dim = Image.new('RGBA', (W, H), (8, 8, 12, int(110 * a))); im.alpha_composite(dim)
            k = ease_out_cubic(clamp((tl - 0.1) / 0.45))
            gfx.place(im, lab, W / 2, H * 0.30, alpha=a * k)
            gfx.place(im, num, W / 2 - (1 - k) * 80 * u, H * 0.40, alpha=a * k)
            k2 = ease_out_cubic(clamp((tl - 0.25) / 0.5))
            gfx.place(im, ttl, W / 2 + (1 - k2) * 120 * u, H * 0.58, alpha=a * k2)
            ImageDraw.Draw(im).rectangle([W / 2 - 60 * u * k, H * 0.47, W / 2 + 60 * u * k, H * 0.47 + 5 * u], fill=rgba(acc, a))
            return im
        layers.append(Layer(t, min(t + dur, c.info['duration']), draw, glass=[(0, 0, W, H, 0)], blur=30, name=f'bumper{n}'))
    if not layers:
        raise SkillError('No chapters found (pass chapters=...)')
    return composite(c.video, layers, c.out)


def load_chapters(c, spec):
    if spec and os.path.exists(str(spec)):
        data = json.load(open(spec))
    elif spec:
        data = [{'s': resolve_time(x.split(':', 1)[0], c.words), 'title': x.split(':', 1)[1]} for x in as_list(spec)]
    else:
        pth = os.path.join(c.work, 'chapters.json')
        if not os.path.exists(pth):
            raise SkillError('No chapters: pass chapters=... or write <work>/chapters.json [{"s":0,"title":"Intro"},...]')
        data = json.load(open(pth))
    return [(float(d['s']), d['title']) for d in sorted(data, key=lambda d: float(d['s']))]


@skill('041', 'aroll-recap-flashback-monochrome', cat='long-form', roll='A-roll', stage=56,
       purpose='Black-and-white + vignette + light grain (and an optional "REWIND" tag) while you reference an earlier moment or video.',
       use='"Remember when...", callbacks, quoting an older video, story flashbacks.',
       skip='Long stretches (more than ~10 s gets tiring).',
       params={'start': ('', 'start (s/word, required)'), 'end': ('', 'end'), 'dur': (5.0, 'length if no end'), 'label': ('REWIND', 'tag text ("" = none)')},
       triggers=['flashback', 'black and white', 'recap', 'throwback'], example='Apply skill 041 with start=word:remember dur=6')
def flashback(c, p):
    s, e = window(c, p, float(p['dur']))
    en = f"enable='between(t,{s:.3f},{e:.3f})'"
    vf = f"hue=s=0:{en},vignette=angle=0.75:{en},noise=alls=10:allf=t:{en},eq=contrast=1.08:{en}"
    if not p['label']:
        return ffmpeg_filter(c.video, c.out, vf=vf)
    u = U(c); W, H = c.info['w'], c.info['h']
    tag = gfx.text_img('◀◀ ' + p['label'], 'jetbrains-mono', 40 * u, fill='#FFFFFF')
    L = Layer(s, e, lambda t, d: gfx.place(gfx.canvas(W, H), tag, 60 * u + tag.width / 2, 60 * u + tag.height / 2,
                                           alpha=(1 if int(t * 2) % 2 == 0 else 0.35)), name='rewind')
    return composite(c.video, [L], c.out, pre_vf=vf)


def _pip(c, p, shape):
    host = p['host']
    if not host:
        raise SkillError('Give the host/webcam clip: --set host=webcam.mp4 (this video is the main screen)')
    W, H, u = c.info['w'], c.info['h'], U(c)
    size = int(float(p['size']) * H) // 2 * 2
    m = int(40 * u)
    pos = p['corner']
    x = m if 'left' in pos else W - size - m if shape == 'circle' else W - int(size * 16 / 9) - m
    pw = size if shape == 'circle' else int(size * 16 / 9) // 2 * 2
    y = H - size - m if 'bottom' in pos else m
    mask = Image.new('L', (pw, size), 0)
    d = ImageDraw.Draw(mask)
    if shape == 'circle':
        d.ellipse([0, 0, pw - 1, size - 1], fill=255)
    else:
        d.rounded_rectangle([0, 0, pw - 1, size - 1], radius=int(size * 0.08), fill=255)
    mp = tmp_path(c.video, f'pip_{shape}.png'); mask.save(mp)
    ring = Image.new('RGBA', (pw + 16, size + 16), (0, 0, 0, 0))
    rd = ImageDraw.Draw(ring)
    col = rgba(p['border'])
    if shape == 'circle':
        rd.ellipse([2, 2, pw + 13, size + 13], outline=col, width=int(6 * u) or 2)
    else:
        rd.rounded_rectangle([2, 2, pw + 13, size + 13], radius=int(size * 0.08) + 6, outline=col, width=int(4 * u) or 2)
    ring = gfx.shadow(ring, radius=int(18 * u), offset=(0, int(10 * u)), color=(0, 0, 0, 150))
    rp = tmp_path(c.video, f'pip_{shape}_ring.png'); ring.save(rp)
    pad = (ring.width - pw) // 2
    fc = (f"[1:v]scale={pw}:{size}:force_original_aspect_ratio=increase,crop={pw}:{size},format=rgba[h];[2:v]format=gray[m];"
          f"[h][m]alphamerge[hm];[0:v][3:v]overlay={x - pad}:{y - (ring.height - size) // 2}[b];[b][hm]overlay={x}:{y}:shortest=1,format=yuv420p[v]")
    a = '[0:a][1:a]amix=inputs=2:duration=first[a]' if p['audio'] == 'mix' else ('[1:a]anull[a]' if p['audio'] == 'host' else '[0:a]anull[a]')
    return ffmpeg_filter(c.video, c.out, filter_complex=fc + ';' + a, extra_in=[host, ('-loop', '1', '-i', mp), ('-loop', '1', '-i', rp)],
                         maps=['[v]', '[a]'], audio='enc')


PIP_PARAMS = {'host': ('', 'webcam/host clip shown in the bubble (required)'), 'size': (0.28, 'bubble height as a fraction of the frame'),
              'corner': ('bottom-right', 'bottom-right, bottom-left, top-right, top-left'), 'border': ('#FFFFFF', 'ring colour'),
              'audio': ('host', 'host, main or mix')}


@skill('042', 'aroll-picture-in-picture-circle', cat='long-form', roll='A-roll', stage=63,
       purpose='Your webcam in a circular bubble with a ring and soft shadow in a corner, over a screen recording or B-roll.',
       use='Tutorials, screen walk-throughs, reacting to footage.',
       skip='When the corner hides important UI (move it with corner=).',
       params=dict(PIP_PARAMS), inputs='main screen video + host=webcam.mp4', triggers=['picture in picture', 'webcam bubble', 'face cam circle'],
       example='Apply skill 042 with host=cam.mp4 corner=bottom-left')
def pip_circle(c, p):
    return _pip(c, p, 'circle')


@skill('043', 'aroll-picture-in-picture-rounded-rect', cat='long-form', roll='A-roll', stage=63,
       purpose='Your camera in a 16:9 rounded-corner frame with a drop shadow in a corner, over the main video.',
       use='Same as 042 when you want more of your body/hands visible.',
       skip='Small phone screens where a 16:9 PiP gets tiny (use 110/111 split in reels).',
       params=dict(PIP_PARAMS), inputs='main video + host=camera.mp4', triggers=['pip', 'rounded pip', 'picture in picture box'],
       example='Apply skill 043 with host=cam.mp4 size=0.3')
def pip_rect(c, p):
    return _pip(c, p, 'rect')


@skill('044', 'aroll-emphasis-freeze-zoom', cat='long-form', roll='A-roll', stage=65, words='optional',
       purpose='A 0.8 s freeze on a reaction with a quick zoom toward the face (and a white flash tick), for comedic or shocking beats. '
               'Audio keeps running.',
       use='Funny reactions, "wait, what?" moments, surprising numbers.',
       skip='More than 2-3 times per video.',
       params={'at': ('', 'times or word:xyz joined with | (required)'), 'dur': (0.8, 'freeze length (s)'), 'zoom': (1.3, 'zoom reached'),
               'flash': (True, 'quick white flash at the start')},
       triggers=['freeze frame', 'reaction zoom', 'comedic zoom'], example='Apply skill 044 with at=word:wait')
def freeze_zoom(c, p):
    from .vision import FaceFinder
    ff = FaceFinder()
    out, cur = c.out, c.video
    ts = times_list(c, p['at'])
    if not ts:
        raise SkillError('Say when: --set at=12.4 or at=word:wait')
    tmp_in = cur
    for k, t in enumerate(ts):
        fr = frame_at(cur, t)
        f = ff.find(fr) or (0.5, 0.4, 0.2, 0.2, 0.35)
        Hh, Ww = fr.shape[:2]
        z = float(p['zoom']); dur = float(p['dur'])
        base = Image.fromarray(fr)

        def fx(_, tt, tl, d, base=base, f=f, z=z):
            k2 = ease_out_cubic(clamp(tl / (d * 0.6)))
            s = 1 + (z - 1) * k2
            w2, h2 = int(Ww / s), int(Hh / s)
            x = int(min(max(f[0] * Ww - w2 / 2, 0), Ww - w2)); y = int(min(max(f[1] * Hh - h2 / 2, 0), Hh - h2))
            im = base.crop((x, y, x + w2, y + h2)).resize((Ww, Hh), Image.BICUBIC)
            if p['flash'] and tl < 0.07:
                im = Image.blend(im, Image.new('RGB', im.size, (255, 255, 255)), 0.7 * (1 - tl / 0.07))
            return np.asarray(im)
        nxt = out if k == len(ts) - 1 else tmp_path(c.video, f'freeze{k}.mp4')
        process_window(cur, t, t + dur, fx, nxt, f'freeze{k}')
        cur = nxt
    return out


@skill('045', 'aroll-smooth-cross-dissolve-pacing', cat='long-form', roll='A-roll', stage=36,
       purpose='Replaces hard jump cuts with soft 6-frame dissolves (cuts from 004/005/006 cuts.json, or scene cuts), for calm storytelling.',
       use='Slow, emotional or documentary sections; podcasts where jump cuts feel harsh.',
       skip='Energetic edits (jump cuts are the style there).',
       params={'frames': (6, 'dissolve length in frames'), 'source': ('', 'original video the cuts.json refers to (default: from cuts.json)')},
       inputs='a cuts.json from 004/005/006 (made on the original video)', triggers=['dissolve', 'soft cuts', 'crossfade cuts'],
       example='Apply skill 045 with frames=8')
def dissolve_cuts(c, p):
    cp = os.path.join(c.work, 'cuts.json')
    if not os.path.exists(cp):
        raise SkillError('Needs a cuts.json: run 004/005/006 first (on the original video), then run 045 on the original.')
    plan = json.load(open(cp))
    src = p['source'] or plan['source']
    keep = plan['keep']
    fps = probe(src)['fps']
    d = int(p['frames']) / fps
    pieces = []
    for i, (s, e) in enumerate(keep):
        pp = tmp_path(c.video, f'dis_{i:04d}.mp4')
        s2 = max(0, s - (d / 2 if i else 0)); e2 = min(probe(src)['duration'], e + (d / 2 if i < len(keep) - 1 else 0))
        run(['ffmpeg', '-y', '-ss', f'{s2:.3f}', '-i', src, '-t', f'{e2 - s2:.3f}'] + X264 + AAC + ['-r', str(fps), pp])
        pieces.append(pp)
    cur = pieces[0]
    for i, nxt in enumerate(pieces[1:], 1):
        off = probe(cur)['duration'] - d
        o = tmp_path(c.video, f'dis_join_{i:04d}.mp4')
        run(['ffmpeg', '-y', '-i', cur, '-i', nxt, '-filter_complex',
             f'[0:v][1:v]xfade=transition=fade:duration={d:.3f}:offset={off:.3f},format=yuv420p[v];[0:a][1:a]acrossfade=d={d:.3f}[a]',
             '-map', '[v]', '-map', '[a]'] + X264 + AAC + [o])
        cur = o
    shutil.copy(cur, c.out)
    return c.out


# ============================================================ B-roll visuals & overlays (046-060)

VIDEO_EXT = ('.mp4', '.mov', '.m4v', '.mkv', '.webm')
IMG_EXT = ('.jpg', '.jpeg', '.png', '.webp')


def broll_library(folder):
    """Files in a folder, with tags from the file name (gym_deadlift_slowmo.mp4 -> gym, deadlift, slowmo) or broll.json."""
    if not folder or not os.path.isdir(folder):
        raise SkillError('Give a B-roll folder: --set folder=/path/to/broll')
    tags = {}
    jp = os.path.join(folder, 'broll.json')
    if os.path.exists(jp):
        tags = {os.path.join(folder, k): [norm_word(t) for t in v] for k, v in json.load(open(jp)).items()}
    out = []
    for f in sorted(os.listdir(folder)):
        p = os.path.join(folder, f)
        if f.lower().endswith(VIDEO_EXT + IMG_EXT):
            t = tags.get(p) or [norm_word(x) for x in re.split(r'[_\-\s.]+', os.path.splitext(f)[0]) if len(x) > 2]
            out.append((p, set(t)))
    return out


@skill('046', 'broll-semantic-keyword-matcher', cat='long-form', roll='B-roll', stage=70, words='required',
       purpose='Reads the transcript and drops matching B-roll from your folder over the spoken nouns ("deadlift", "protein", "battery"): '
               'files are matched by name tags (or broll.json), each cutaway lasts ~2.5 s, never overlapping, while your voice continues.',
       use='Long-form talking videos with a B-roll library named by topic.',
       skip='When you need exact creative placement (place clips by hand with 059/060 transitions).',
       params={'folder': ('', 'B-roll folder (required)'), 'dur': (2.5, 'cutaway length (s)'), 'gap': (6.0, 'minimum seconds between cutaways'),
               'max': (40, 'maximum cutaways'), 'fade': (0.15, 'fade in/out (s)')},
       inputs='video + folder=broll/ (files named like deadlift_close.mp4, protein_scoop.jpg)', deps=['ffmpeg'],
       triggers=['add broll', 'cover with broll', 'b-roll on keywords'], example='Apply skill 046 with folder=~/Videos/broll dur=3')
def broll_match(c, p):
    lib = broll_library(p['folder'])
    used, last, picks = set(), -99, []
    for w in c.words:
        n = norm_word(w['w'])
        if len(n) < 3 or w['s'] - last < float(p['gap']):
            continue
        for f, tags in lib:
            if f in used:
                continue
            if n in tags or any(t.startswith(n) or n.startswith(t) for t in tags if len(t) > 3 and len(n) > 3):
                picks.append((w['s'], f, w['w'])); used.add(f); last = w['s']; break
        if len(picks) >= int(p['max']):
            break
    if not picks:
        raise SkillError('No transcript words matched any B-roll file name. Name files by topic, e.g. protein_shake.mp4')
    for t, f, w in picks:
        c.log(f'  {fmt_ts(t)} "{w}" -> {os.path.basename(f)}')
    return overlay_clips(c, [(t, min(t + float(p['dur']), c.info['duration']), f) for t, f, _ in picks], fade=float(p['fade']))


def overlay_clips(c, items, fade=0.15, out=None, rect=None):
    """Lay clips/images full-frame (or into rect x,y,w,h) over the video at [s,e]; main audio continues."""
    W, H = c.info['w'], c.info['h']
    x, y, w, h = rect or (0, 0, W, H)
    ins, fc, cur = [], [], '[0:v]'
    for i, (s, e, f) in enumerate(items):
        d = e - s
        if f.lower().endswith(IMG_EXT):
            ins.append(('-loop', '1', '-t', f'{d:.3f}', '-i', f))
            kb = f",zoompan=z='1+0.0006*on':d=1:s={w}x{h}:fps={c.info['fps']}"
        else:
            ins.append(('-i', f)); kb = ''
        fc.append(f"[{i + 1}:v]trim=0:{d:.3f},setpts=PTS-STARTPTS,scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}{kb},"
                  f"fps={c.info['fps']},format=yuva420p,fade=t=in:d={fade}:alpha=1,fade=t=out:st={max(0, d - fade):.3f}:d={fade}:alpha=1,"
                  f"setpts=PTS+{s:.3f}/TB[b{i}]")
        fc.append(f"{cur}[b{i}]overlay={x}:{y}:eof_action=pass[o{i}]"); cur = f'[o{i}]'
    fc.append(f'{cur}format=yuv420p[v]')
    return ffmpeg_filter(c.video, out or c.out, filter_complex=';'.join(fc), extra_in=ins)


def retime(c, src, out, speed_fn, dur_out, fps, blend=True):
    """Resample a clip with a time-varying speed: out frame k shows source time T(k) (frame blending between neighbours)."""
    info = probe(src)
    frames = [f for _, f in read_frames(src, 0, None)]
    n_src = len(frames)
    fw = FrameWriter(out, info['w'], info['h'], fps)
    T = 0.0
    for k in range(int(dur_out * fps)):
        idx = T * info['fps']
        i0 = int(min(idx, n_src - 1)); i1 = min(i0 + 1, n_src - 1); a = idx - int(idx)
        f = frames[i0] if not blend or a < 0.02 else (frames[i0] * (1 - a) + frames[i1] * a).astype(np.uint8)
        fw.write(f)
        T += speed_fn(k / fps) / fps
        if T * info['fps'] >= n_src - 1:
            break
    return fw.close()


@skill('047', 'broll-speed-ramp-optical-flow', cat='long-form', roll='B-roll', stage=66,
       purpose='Speed ramp on a B-roll clip: 100% -> 40% slow motion -> 100%, with smooth eased transitions. quality=flow adds motion-'
               'interpolated in-between frames (slower to render, smoother slow-mo).',
       use='Action B-roll: a lift, a car pass, a jump, a pour.',
       skip='Footage shot at 24/25 fps with fast motion if you can\'t use flow (stutters); talking clips with audio.',
       params={'low': (0.4, 'slowest speed (0.4 = 40%)'), 'at': (0.35, 'where the slow part centres (0-1 of the clip)'), 'width': (0.35, 'how long the slow part lasts (0-1)'),
               'quality': ('blend', 'blend (fast) or flow (motion-interpolated)'), 'mute': (True, 'drop the clip\'s own audio')},
       triggers=['speed ramp', 'slow motion', 'slowmo', 'velocity'], example='Apply skill 047 with low=0.3 quality=flow')
def speed_ramp(c, p):
    src = c.video
    fps = c.info['fps']
    if p['quality'] == 'flow':
        src = tmp_path(c.video, 'flow.mp4')
        run(['ffmpeg', '-y', '-i', c.video, '-vf', f"minterpolate=fps={fps * 2.5}:mi_mode=mci:mc_mode=aobmc:vsbmc=1"] + X264 + ['-an', src])
    D = c.info['duration']; low = float(p['low']); ctr = float(p['at']) * D; wd = float(p['width']) * D

    def speed(t_out):
        # approximate: speed as a function of source position (good enough for symmetrical ramps)
        x = (speed.T - ctr) / (wd / 2)
        return 1 - (1 - low) * math.exp(-x * x * 2.2)
    speed.T = 0.0

    def sp(t):
        v = speed(t); speed.T += v / fps; return v
    tmp = tmp_path(c.video, 'ramp.mp4')
    retime(c, src, tmp, sp, D / low, fps, blend=True)
    if p['mute'] or not c.info.get('has_audio'):
        shutil.copy(tmp, c.out)
    else:
        run(['ffmpeg', '-y', '-i', tmp, '-i', c.video, '-map', '0:v', '-map', '1:a', '-c:v', 'copy'] + AAC + ['-shortest', c.out])
    return c.out


@skill('048', 'broll-3-clip-rhythm-montage', cat='long-form', roll='B-roll', stage=70,
       purpose='Builds a punchy montage from 3+ B-roll clips cut exactly on the music\'s beats (beat grid detected from the track).',
       use='Intros, transitions between chapters, gym/travel/car sequences.',
       skip='When there is no music (use 045/059 transitions instead).',
       params={'clips': ('', 'B-roll files joined with | (3 or more)'), 'music': ('', 'music track (required)'), 'beats': (2, 'beats per shot'),
               'dur': (8.0, 'montage length (s)'), 'start': (0.0, 'where to start in the music (s)')},
       inputs='clips=a.mp4|b.mp4|c.mp4 + music=track.mp3 (the input video is used as the first clip)', triggers=['beat montage', 'cut to the beat', 'broll montage'],
       example='Apply skill 048 with clips=a.mp4|b.mp4|c.mp4 music=beat.mp3')
def beat_montage(c, p):
    clips = [c.video] + as_list(p['clips'])
    if len(clips) < 3 or not p['music']:
        raise SkillError('Needs clips=a|b (plus this video) and music=track')
    tempo, grid = A.beats(p['music'])
    s0 = float(p['start']); D = float(p['dur'])
    grid = [g for g in grid if s0 <= g <= s0 + D + 0.01] or list(np.arange(s0, s0 + D, 0.5))
    bounds = grid[::int(p['beats'])]
    if bounds[0] > s0:
        bounds.insert(0, s0)
    bounds.append(s0 + D)
    c.log(f'tempo {tempo} bpm, {len(bounds) - 1} shots')
    W, H, fps = c.info['w'], c.info['h'], c.info['fps']
    ins, fc, labels = [], [], []
    for i, (a, b) in enumerate(zip(bounds, bounds[1:])):
        f = clips[i % len(clips)]
        pd = probe(f)['duration']
        off = (i // len(clips)) * 1.7 % max(pd - (b - a), 0.01)
        ins.append(('-ss', f'{off:.3f}', '-t', f'{b - a:.3f}', '-i', f))
        fc.append(f"[{i + 1}:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps={fps},setsar=1,trim=0:{b - a:.3f},setpts=PTS-STARTPTS[s{i}]")
        labels.append(f'[s{i}]')
    n = len(labels)
    fc.append(''.join(labels) + f'concat=n={n}:v=1:a=0,format=yuv420p[v]')
    fc.append(f"[{n + 1}:a]atrim={s0}:{s0 + D},asetpts=PTS-STARTPTS,afade=t=out:st={D - 0.4}:d=0.4[a]")
    cmd = ['ffmpeg', '-y', '-f', 'lavfi', '-i', 'nullsrc=s=16x16:d=0.1']
    for x in ins:
        cmd += list(x)
    cmd += ['-i', p['music'], '-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]'] + X264 + AAC + ['-t', f'{D:.3f}', c.out]
    run(cmd)
    return c.out


def two_videos(c, other, start, end, fn, out, name):
    """process_window over this video while also reading `other` frame-for-frame (scaled to match)."""
    W, H = c.info['w'], c.info['h']
    gen = read_frames(other, 0, end - start + 1, size=(W, H)) if not other.lower().endswith(IMG_EXT) else None
    still = np.asarray(Image.open(other).convert('RGB').resize((W, H))) if gen is None else None
    last = [still]

    def fx(fr, t, tl, d):
        if gen is not None:
            try:
                last[0] = next(gen)[1]
            except StopIteration:
                pass
        return fn(fr, last[0] if last[0] is not None else fr, tl, d)
    return process_window(c.video, start, end, fx, out, name)


@skill('049', 'broll-before-after-wipe-slider', cat='long-form', roll='B-roll', stage=67,
       purpose='Animated before/after comparison: a vertical wipe line with a handle sweeps across, revealing the AFTER clip/photo over the BEFORE, '
               'with labels.',
       use='Transformations, colour grade reveals, renovations, car detailing, skin/hair results.',
       skip='When the two shots are not aligned (use a split 035/123 instead).',
       params={'after': ('', 'after clip/photo (required; this video is BEFORE)'), 'start': (0.5, 'start (s)'), 'dur': (4.0, 'length (s)'),
               'labels': ('BEFORE|AFTER', 'labels with |'), 'color': ('#FFFFFF', 'line colour')},
       triggers=['before after', 'wipe comparison', 'slider reveal'], example='Apply skill 049 with after=after.jpg')
def wipe_slider(c, p):
    if not p['after']:
        raise SkillError('--set after=after.mp4|jpg')
    s, e = window(c, p, float(p['dur']), 0.5)
    W, H, u = c.info['w'], c.info['h'], U(c)
    lb = as_list(p['labels']) + ['', '']
    tb = gfx.text_img(lb[0], BF(c, 'inter-bold'), 40 * u, fill='#FFFFFF', stroke=2, stroke_fill='#000')
    ta = gfx.text_img(lb[1], BF(c, 'inter-bold'), 40 * u, fill='#FFFFFF', stroke=2, stroke_fill='#000')
    col = rgba(p['color'])

    def fn(before, after, tl, d):
        k = ease_in_out(clamp((tl - 0.3) / (d - 0.8)))
        x = int(W * (1 - k)) if k < 1 else 0
        out = before.copy(); out[:, x:] = after[:, x:]
        im = Image.fromarray(out).convert('RGBA')
        dr = ImageDraw.Draw(im)
        dr.rectangle([x - 2 * u, 0, x + 2 * u, H], fill=col)
        r = 34 * u
        dr.ellipse([x - r, H / 2 - r, x + r, H / 2 + r], fill=col)
        dr.polygon([(x - r * .55, H / 2), (x - r * .15, H / 2 - r * .35), (x - r * .15, H / 2 + r * .35)], fill=(0, 0, 0, 200))
        dr.polygon([(x + r * .55, H / 2), (x + r * .15, H / 2 - r * .35), (x + r * .15, H / 2 + r * .35)], fill=(0, 0, 0, 200))
        gfx.place(im, tb, 40 * u + tb.width / 2, 50 * u + tb.height / 2)
        gfx.place(im, ta, W - 40 * u - ta.width / 2, 50 * u + ta.height / 2, alpha=clamp(k * 3))
        return np.asarray(im.convert('RGB'))
    return two_videos(c, p['after'], s, e, fn, c.out, 'wipe')
