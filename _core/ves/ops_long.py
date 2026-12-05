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
    loop = ('-loop', '1', '-framerate', str(c.info['fps']), '-t', f"{c.info['duration']:.3f}", '-i', p['with']) if p['with'].lower().endswith(('.png', '.jpg', '.jpeg', '.webp')) else ('-i', p['with'])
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
    bhi = int(math.ceil(bh)) + 2
    # drawbox treats h=0 as full height, so the bars are black strips slid in with overlay (per-frame y).
    fc = (f"color=c=black:s={W}x{bhi}:r={c.info['fps']}:d={c.info['duration']:.3f}[bar];[bar]split[b1][b2];"
          f"[0:v][b1]overlay=x=0:y='-{bhi}+({hexp})':eval=frame:enable='between(t,{s},{e})'[t];"
          f"[t][b2]overlay=x=0:y='H-({hexp})':eval=frame:shortest=1:enable='between(t,{s},{e})',format=yuv420p[v]")
    return ffmpeg_filter(c.video, c.out, filter_complex=fc, maps=['[v]', '0:a?'])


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
    return ffmpeg_filter(c.video, c.out, filter_complex=fc + ';' + a, extra_in=[host, ('-loop', '1', '-t', f"{c.info['duration']:.3f}", '-i', mp), ('-loop', '1', '-t', f"{c.info['duration']:.3f}", '-i', rp)],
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
    if not os.path.exists(src):
        if abs(c.info['duration'] - float(plan.get('source_duration', -1))) < 0.1:
            src = c.video
        else:
            raise SkillError(f'cuts.json points at {src}, which is gone. Run 045 on the original video, or pass source=...')
    keep = [k for k in plan['keep'] if k[1] - k[0] > 0.05]
    info = probe(src)
    fps = info['fps']
    d = int(p['frames']) / fps
    h = d / 2
    enc = X264 + AAC + ['-r', str(fps), '-ar', '48000', '-ac', '2']

    def cut(s, e, name):
        pp = tmp_path(c.video, name)
        run(['ffmpeg', '-y', '-v', 'error', '-ss', f'{max(0, s):.3f}', '-i', src, '-t', f'{e - max(0, s):.3f}'] + enc + [pp])
        return pp
    # Linear: body pieces are cut once; each join is a short d-long crossfade clip, then everything is concatenated.
    parts = []
    for i, (s, e) in enumerate(keep):
        bs = s + (h if i else 0)
        be = e - (h if i < len(keep) - 1 else 0)
        if be - bs > 0.02:
            parts.append(cut(bs, be, f'dis_{i:04d}.mp4'))
        if i < len(keep) - 1:
            s2 = keep[i + 1][0]
            A = cut(e - h, min(info['duration'], e + h), f'dis_a{i:04d}.mp4')
            B = cut(max(0, s2 - h), s2 + h, f'dis_b{i:04d}.mp4')
            o = tmp_path(c.video, f'dis_x{i:04d}.mp4')
            run(['ffmpeg', '-y', '-v', 'error', '-i', A, '-i', B, '-filter_complex',
                 f'[0:v][1:v]xfade=transition=fade:duration={d - 1 / fps:.4f}:offset=0,format=yuv420p[v];'
                 f'[0:a][1:a]acrossfade=d={d - 1 / fps:.4f}[a]', '-map', '[v]', '-map', '[a]'] + enc + [o])
            parts.append(o)
    from .media import concat_copy
    concat_copy(parts, c.out)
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


MUSCLES = {'lats': ('l_shoulder', 'l_hip'), 'quads': ('l_hip', 'l_knee'), 'hamstrings': ('l_hip', 'l_knee'), 'glutes': ('l_hip', 'r_hip'),
           'chest': ('l_shoulder', 'r_shoulder'), 'shoulders': ('l_shoulder', 'r_shoulder'), 'biceps': ('l_shoulder', 'l_elbow'),
           'triceps': ('r_shoulder', 'r_elbow'), 'calves': ('l_knee', 'l_ankle'), 'forearms': ('l_elbow', 'l_wrist'), 'core': ('l_shoulder', 'r_hip')}
JOINTS = {'knee': ('l_hip', 'l_knee', 'l_ankle'), 'hip': ('l_shoulder', 'l_hip', 'l_knee'), 'elbow': ('l_shoulder', 'l_elbow', 'l_wrist'),
          'shoulder': ('l_hip', 'l_shoulder', 'l_elbow'), 'r_knee': ('r_hip', 'r_knee', 'r_ankle'), 'r_hip': ('r_shoulder', 'r_hip', 'r_knee'),
          'r_elbow': ('r_shoulder', 'r_elbow', 'r_wrist')}


@skill('050', 'broll-gym-exercise-biomechanics-hud', cat='long-form', roll='B-roll', stage=72,
       purpose='Sports-science HUD on exercise footage: tracks the body (MediaPipe pose), draws joint lines and a live joint-angle arc with the '
               'degree value, and glows the target muscle.',
       use='Form breakdowns: squat depth (knee/hip angle), rows (elbow), presses (shoulder); slow-motion demos.',
       skip='Baggy clothes/odd angles where pose tracking fails (check a still), very fast reps at low fps.',
       params={'joint': ('knee', 'knee, hip, elbow, shoulder (r_ prefix = right side)'), 'muscle': ('quads', 'muscle to highlight (lats, quads, glutes, chest, biceps...) or ""'),
               'start': (0.0, 'start (s/word)'), 'end': ('', 'end (default whole clip)'), 'color': ('#00E5FF', 'HUD colour'), 'min_vis': (0.5, 'hide the angle when the joint is less visible than this (0-1)'), 'muscle_color': ('#FF3B30', 'muscle glow')},
       deps=['mediapipe'], triggers=['joint angle', 'form analysis', 'biomechanics', 'muscle highlight'], example='Apply skill 050 with joint=elbow muscle=lats')
def biomech(c, p):
    from .vision import Pose, POSE_IDS, angle
    pose = Pose()
    s = resolve_time(p['start'], c.words, 0.0); e = resolve_time(p['end'], c.words, c.info['duration'])
    W, H, u = c.info['w'], c.info['h'], U(c)
    col, mcol = rgba(p['color']), rgba(p['muscle_color'])
    jn = JOINTS.get(p['joint'], JOINTS['knee'])
    prev = [None]

    def fx(fr, t, tl, d):
        pts = pose.points(fr)
        if pts is None:
            pts = prev[0]
        if pts is None:
            return fr
        if prev[0] is not None:
            pts = [(a[0] * 0.55 + b[0] * 0.45, a[1] * 0.55 + b[1] * 0.45, a[2]) for a, b in zip(pts, prev[0])]
        prev[0] = pts
        P = lambda k: (pts[POSE_IDS[k]][0] * W, pts[POSE_IDS[k]][1] * H)  # noqa: E731
        im = Image.fromarray(fr).convert('RGBA'); ov = gfx.canvas(W, H); dr = ImageDraw.Draw(ov)
        if p['muscle'] in MUSCLES:
            a, b = MUSCLES[p['muscle']]
            (x1, y1), (x2, y2) = P(a), P(b)
            cx, cy = (x1 + x2) / 2, (y1 + y2) / 2; r = math.dist((x1, y1), (x2, y2)) / 2
            gl = gfx.canvas(W, H); ImageDraw.Draw(gl).ellipse([cx - r * 0.45, cy - r * 0.9, cx + r * 0.45, cy + r * 0.9],
                                                               fill=mcol[:3] + (int(110 + 50 * math.sin(tl * 6)),))
            ov.alpha_composite(gl.filter(ImageFilter.GaussianBlur(r * 0.25)))
        A_, B_, C_ = P(jn[0]), P(jn[1]), P(jn[2])
        if min(pts[POSE_IDS[k]][2] for k in jn) < float(p.get('min_vis', 0.5)):
            im.alpha_composite(ov)  # joint not clearly visible: keep the muscle glow only
            return np.asarray(im.convert('RGB'))
        for q in (A_, C_):
            dr.line([B_, q], fill=col, width=int(5 * u))
        for q in (A_, B_, C_):
            dr.ellipse([q[0] - 9 * u, q[1] - 9 * u, q[0] + 9 * u, q[1] + 9 * u], fill=(255, 255, 255, 255), outline=col, width=int(3 * u))
        ang = angle(A_, B_, C_)
        a1 = math.degrees(math.atan2(A_[1] - B_[1], A_[0] - B_[0])); a2 = math.degrees(math.atan2(C_[1] - B_[1], C_[0] - B_[0]))
        if (a2 - a1) % 360 > 180:
            a1, a2 = a2, a1
        R = 60 * u
        dr.arc([B_[0] - R, B_[1] - R, B_[0] + R, B_[1] + R], a1, a2, fill=col, width=int(4 * u))
        lab = gfx.text_img(f'{ang:.0f}°', 'jetbrains-mono', 44 * u, fill='#FFFFFF', stroke=3, stroke_fill='#000')
        gfx.place(ov, lab, B_[0] + R * 1.6, B_[1] - R * 0.6)
        im.alpha_composite(ov)
        return np.asarray(im.convert('RGB'))
    return process_window(c.video, s, e, fx, c.out, 'biomech')


def panel(w, h, r=24, tint=(12, 14, 18, 200), border=(255, 255, 255, 40)):
    return gfx.rounded(w, h, r, tint, outline=border, width=2)


def count_text(v, k):
    """'197K' / '59%' / '4.2s' / 420 -> animated string at progress k."""
    m = re.match(r'^([^\d\-]*)(-?[\d.,]+)(.*)$', str(v))
    if not m:
        return str(v)
    pre, num, suf = m.groups()
    x = float(num.replace(',', '')) * k
    dec = len(num.split('.')[1]) if '.' in num else 0
    s = f'{x:,.{dec}f}' if ',' in num else f'{x:.{dec}f}'
    return pre + s + suf


@skill('051', 'broll-automotive-telemetry-hud', cat='long-form', roll='C-roll', stage=80,
       purpose='Car spec HUD: a speedometer-style arc and stat tiles (HP, torque, 0-100 km/h, battery kWh) that count up over driving B-roll.',
       use='Car reviews, EV range talks, launch/acceleration B-roll.',
       skip='When numbers are uncertain (say "claimed" in the label).',
       params={'stats': ('HP::320|Torque::420 Nm|0-100::4.8 s|Battery::77 kWh', 'label::value pairs joined with |'),
               'speed': (180, 'speedometer needle target (km/h)'), 'start': (1.0, 'start (s/word)'), 'dur': (6.0, 'length (s)'),
               'accent': ('#00E5FF', 'accent colour'), 'corner': ('bottom-left', 'bottom-left or bottom-right')},
       triggers=['car stats', 'telemetry', 'horsepower overlay', 'speedometer'], example='Apply skill 051 with stats=HP::500|0-100::3.2 s speed=240')
def telemetry(c, p):
    s, e = window(c, p, float(p['dur']))
    W, H, u = c.info['w'], c.info['h'], U(c)
    stats = [x.split('::') for x in as_list(p['stats']) if '::' in x]
    acc = p['accent']
    pw, ph = int(min(W * 0.46, 860 * u)), int(330 * u)
    x0 = int(40 * u) if p['corner'] == 'bottom-left' else int(W - pw - 40 * u)
    y0 = int(H - ph - 40 * u)
    region = (x0, y0, pw, ph)
    bg = panel(pw, ph)
    fmono = 'jetbrains-mono'

    def draw(t, d):
        im = Image.new('RGBA', (pw // 2 * 2, ph // 2 * 2), (0, 0, 0, 0))
        a = clamp(t / 0.3) * clamp((d - t) / 0.3)
        gfx.place(im, bg, pw / 2, ph / 2, alpha=a)
        k = ease_out_cubic(clamp((t - 0.2) / 1.6))
        R = ph * 0.36; cx, cy = ph * 0.48, ph * 0.56
        dr = ImageDraw.Draw(im)
        dr.arc([cx - R, cy - R, cx + R, cy + R], 135, 405, fill=(255, 255, 255, int(60 * a)), width=int(10 * u))
        dr.arc([cx - R, cy - R, cx + R, cy + R], 135, 135 + 270 * k * min(1, float(p['speed']) / 300), fill=rgba(acc, a), width=int(10 * u))
        for i in range(0, 11):
            ang = math.radians(135 + 27 * i)
            dr.line([(cx + (R - 22 * u) * math.cos(ang), cy + (R - 22 * u) * math.sin(ang)),
                     (cx + (R - 8 * u) * math.cos(ang), cy + (R - 8 * u) * math.sin(ang))], fill=(255, 255, 255, int(160 * a)), width=2)
        sp = gfx.text_img(f'{int(float(p["speed"]) * k)}', fmono, 64 * u, fill='#FFFFFF')
        gfx.place(im, sp, cx, cy - 6 * u, alpha=a)
        gfx.place(im, gfx.text_img('km/h', BF(c), 22 * u, fill=(255, 255, 255, 170)), cx, cy + 40 * u, alpha=a)
        cols = 2; tw = (pw - ph - 30 * u) / cols; th = (ph - 60 * u) / 2
        for i, (lab, val) in enumerate(stats[:4]):
            kk = ease_out_cubic(clamp((t - 0.3 - i * 0.18) / 0.9))
            tx = ph + 10 * u + (i % cols) * tw; ty = 30 * u + (i // cols) * th
            gfx.place(im, gfx.text_img(lab.upper(), BF(c), 22 * u, fill=acc, tracking=int(2 * u)), tx, ty, alpha=a * clamp(kk * 2), anchor='topleft')
            gfx.place(im, gfx.text_img(count_text(val, kk), 'rajdhani', 58 * u, fill='#FFFFFF'), tx, ty + 30 * u, alpha=a * clamp(kk * 2), anchor='topleft')
        return im
    return composite(c.video, [Layer(s, e, draw, region=region, glass=[(x0, y0, pw, ph, 24)], name='telemetry')], c.out)


@skill('052', 'broll-travel-map-route-animator', cat='long-form', roll='C-roll', stage=80,
       purpose='Animated travel route: a glowing curved line draws from city A to city B with a moving dot and labels, over your own map image '
               '(screenshot) or a clean dark built-in backdrop.',
       use='Travel vlogs, road trips, "we drove from Hyderabad to Goa".',
       skip='When exact geography matters and you have no map image (the built-in backdrop is schematic).',
       params={'from_city': ('HYDERABAD', 'start label'), 'to_city': ('GOA', 'end label'), 'map': ('', 'map image (optional)'),
               'from_xy': ('0.30,0.40', 'start point on the map (0-1, 0-1)'), 'to_xy': ('0.62,0.66', 'end point'), 'start': (0.5, 'start (s/word)'),
               'dur': (4.0, 'length (s)'), 'color': ('#FFB020', 'route colour'), 'distance': ('', 'optional label e.g. "650 km"')},
       triggers=['map route', 'travel map', 'route animation'], example='Apply skill 052 with from_city=DELHI to_city=MANALI distance=540 km')
def map_route(c, p):
    s, e = window(c, p, float(p['dur']), 0.5)
    W, H, u = c.info['w'], c.info['h'], U(c)
    if p['map']:
        base = Image.open(p['map']).convert('RGBA')
        base = base.resize((W, int(base.height * W / base.width))) if base.width / base.height > W / H else base.resize((int(base.width * H / base.height), H))
        bg = Image.new('RGBA', (W, H), (10, 12, 16, 255)); bg.alpha_composite(base, ((W - base.width) // 2, (H - base.height) // 2))
    else:
        bg = Image.new('RGBA', (W, H), (14, 17, 24, 255)); d = ImageDraw.Draw(bg)
        for x in range(0, W, int(60 * u)):
            d.line([(x, 0), (x, H)], fill=(255, 255, 255, 14))
        for y in range(0, H, int(60 * u)):
            d.line([(0, y), (W, y)], fill=(255, 255, 255, 14))
        rnd = random.Random(4)
        for _ in range(9):  # soft land blobs
            cx, cy, r = rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(150, 420) * u
            d.ellipse([cx - r, cy - r * 0.7, cx + r, cy + r * 0.7], fill=(30, 38, 50, 255))
        bg = bg.filter(ImageFilter.GaussianBlur(30 * u))
    fx_, fy_ = [float(v) for v in p['from_xy'].split(',')]; tx_, ty_ = [float(v) for v in p['to_xy'].split(',')]
    A_, B_ = (fx_ * W, fy_ * H), (tx_ * W, ty_ * H)
    mid = ((A_[0] + B_[0]) / 2 - (B_[1] - A_[1]) * 0.25, (A_[1] + B_[1]) / 2 - abs(B_[0] - A_[0]) * 0.25)
    path = gfx.bezier(A_, mid, B_, 120)
    col = p['color']
    la = gfx.text_img(p['from_city'], TF(c), 44 * u, fill='#FFFFFF'); lb = gfx.text_img(p['to_city'], TF(c), 44 * u, fill='#FFFFFF')
    dist = gfx.text_img(p['distance'], 'jetbrains-mono', 32 * u, fill=col) if p['distance'] else None

    def draw(t, d):
        im = bg.copy()
        a = clamp(t / 0.3) * clamp((d - t) / 0.3)
        k = ease_in_out(clamp((t - 0.4) / (d - 1.2)))
        seg = gfx.partial_path(path, k)
        glow = gfx.canvas(W, H)
        gfx.draw_path(glow, seg, col, 14 * u)
        im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(10 * u)))
        gfx.draw_path(im, seg, '#FFFFFF', 5 * u)
        dr = ImageDraw.Draw(im)
        for P_, lab, show in ((A_, la, 1), (B_, lb, clamp((k - 0.95) / 0.05))):
            r = 12 * u
            dr.ellipse([P_[0] - r, P_[1] - r, P_[0] + r, P_[1] + r], fill=rgba(col, show), outline=(255, 255, 255, int(255 * show)), width=3)
            gfx.place(im, lab, P_[0], P_[1] - 48 * u, alpha=show)
        hx, hy = seg[-1]
        pr = 16 * u * (1 + 0.25 * math.sin(t * 10))
        dr.ellipse([hx - pr, hy - pr, hx + pr, hy + pr], fill=(255, 255, 255, 255))
        if dist is not None:
            gfx.place(im, dist, mid[0], mid[1] + 40 * u, alpha=clamp((k - 0.5) * 3))
        im.putalpha(int(255 * a))
        return im
    return composite(c.video, [Layer(s, e, draw, name='map')], c.out)


@skill('053', 'broll-camera-viewfinder-rec-overlay', cat='long-form', roll='C-roll', stage=82,
       purpose='Camera viewfinder look: blinking REC dot, running timecode, focal length, ISO, shutter, battery, corner brackets and a centre cross.',
       use='Behind-the-scenes, vlog intros, "filming this" moments, nostalgic camcorder feel.',
       skip='Clean professional tutorials.',
       params={'start': (0.0, 'start (s/word)'), 'dur': (6.0, 'length (s)'), 'focal': ('24mm', 'focal length label'), 'iso': ('ISO 800', 'ISO label'),
               'shutter': ('1/50', 'shutter label'), 'color': ('#FFFFFF', 'HUD colour')},
       triggers=['viewfinder', 'rec overlay', 'camera hud', 'camcorder'], example='Apply skill 053 with focal=35mm')
def viewfinder(c, p):
    s, e = window(c, p, float(p['dur']), 0.0)
    W, H, u = c.info['w'], c.info['h'], U(c)
    col = rgba(p['color']); m = int(50 * u); L = int(70 * u)
    fm = 'jetbrains-mono'

    def draw(t, d):
        im = gfx.canvas(W, H); dr = ImageDraw.Draw(im)
        for (x, y, sx, sy) in ((m, m, 1, 1), (W - m, m, -1, 1), (m, H - m, 1, -1), (W - m, H - m, -1, -1)):
            dr.line([(x, y), (x + sx * L, y)], fill=col, width=int(4 * u)); dr.line([(x, y), (x, y + sy * L)], fill=col, width=int(4 * u))
        cx, cy = W / 2, H / 2
        dr.line([(cx - 22 * u, cy), (cx + 22 * u, cy)], fill=col, width=2); dr.line([(cx, cy - 22 * u), (cx, cy + 22 * u)], fill=col, width=2)
        if int(t * 2) % 2 == 0:
            dr.ellipse([m + 30 * u, m + 28 * u, m + 58 * u, m + 56 * u], fill=(255, 40, 40, 255))
        gfx.place(im, gfx.text_img('REC', fm, 36 * u, fill=col), m + 70 * u, m + 22 * u, anchor='topleft')
        tc = s + t
        fr = int((tc % 1) * c.info['fps'])
        gfx.place(im, gfx.text_img(f'{int(tc // 3600):02d}:{int(tc % 3600 // 60):02d}:{int(tc % 60):02d}:{fr:02d}', fm, 36 * u, fill=col),
                  W - m - 30 * u, m + 22 * u, anchor='topleft' if False else 'right')
        low = f"{p['focal']}   {p['shutter']}   F2.8   {p['iso']}"
        gfx.place(im, gfx.text_img(low, fm, 30 * u, fill=col), W / 2, H - m - 30 * u)
        bx, by = W - m - 110 * u, H - m - 70 * u
        dr.rectangle([bx, by, bx + 70 * u, by + 32 * u], outline=col, width=3); dr.rectangle([bx + 70 * u, by + 9 * u, bx + 78 * u, by + 23 * u], fill=col)
        dr.rectangle([bx + 6 * u, by + 6 * u, bx + 46 * u, by + 26 * u], fill=col)
        return im
    return composite(c.video, [Layer(s, e, draw, name='viewfinder')], c.out)


def ambience(kind, dur, rate=48000, seed=2):
    rng = np.random.default_rng(seed)
    n = int(dur * rate); t = np.arange(n) / rate
    if kind == 'wind':
        x = rng.standard_normal(n)
        b = np.exp(-np.arange(400) / 80.0); b /= b.sum()
        x = np.convolve(x, b, 'same')
        x *= 0.6 + 0.4 * np.sin(2 * np.pi * 0.11 * t + 1) * np.sin(2 * np.pi * 0.037 * t)
    elif kind == 'city':
        x = np.cumsum(rng.standard_normal(n)); x -= np.convolve(x, np.ones(4800) / 4800, 'same'); x /= np.abs(x).max() + 1e-9
        for _ in range(int(dur / 6) + 1):  # passing cars
            c0 = rng.uniform(0, dur); w = rng.uniform(1.5, 3)
            x += 0.6 * np.exp(-((t - c0) / w) ** 2) * rng.standard_normal(n) * 0.5
    elif kind == 'gym':
        x = rng.standard_normal(n) * 0.04
        for _ in range(int(dur * 0.8) + 1):  # plate clanks: inharmonic metallic partials
            c0 = rng.uniform(0, dur); i0 = int(c0 * rate); L = int(0.6 * rate)
            if i0 + L >= n:
                continue
            tt = np.arange(L) / rate
            hit = sum(np.sin(2 * np.pi * f * tt) * a for f, a in ((523, 1), (1340, .6), (2210, .4), (3460, .25))) * np.exp(-tt * 9)
            x[i0:i0 + L] += hit * rng.uniform(0.2, 0.6)
    elif kind == 'nature':
        x = rng.standard_normal(n); b = np.exp(-np.arange(200) / 40.0); x = np.convolve(x, b / b.sum(), 'same')
        for _ in range(int(dur / 2)):  # birds
            c0 = rng.uniform(0, dur); i0 = int(c0 * rate); L = int(0.25 * rate)
            if i0 + L < n:
                tt = np.arange(L) / rate
                x[i0:i0 + L] += np.sin(2 * np.pi * (3200 + 900 * np.sin(2 * np.pi * 14 * tt)) * tt) * np.exp(-tt * 12) * 0.3
    else:
        raise SkillError('ambience kind: wind, city, gym, nature (or pass a file)')
    return x / (np.abs(x).max() + 1e-9) * 0.8


@skill('054', 'broll-ambient-foley-bed-mixer', cat='long-form', roll='audio', stage=88,
       purpose='Layers a quiet ambience bed under B-roll (gym clanks, city traffic, wind, nature) from your own file or generated in code, '
               'faded in/out per section.',
       use='Silent or music-only B-roll that feels empty; travel and gym sequences.',
       skip='Under dialogue-heavy sections (keep it under B-roll windows).',
       params={'kind': ('gym', 'gym, city, wind, nature, or a path to an audio file'), 'level_db': (-28.0, 'bed level'),
               'windows': ('', 'start-end pairs like 12-20|45-60 (default whole video)'), 'fade': (0.8, 'fade (s)')},
       triggers=['ambience', 'foley', 'room tone', 'background sound'], example='Apply skill 054 with kind=city windows=30-42')
def foley(c, p):
    D = c.info['duration']
    wins = [[float(x) for x in w.split('-')] for w in as_list(p['windows'])] or [[0, D]]
    if os.path.exists(str(p['kind'])):
        src = p['kind']
    else:
        src = tmp_path(c.video, f'amb_{p["kind"]}.wav')
        A._write_wav(src, ambience(p['kind'], D))
    f = float(p['fade'])
    vol = '+'.join(f"clip(min((t-{a})/{f},({b}-t)/{f}),0,1)*between(t,{a},{b})" for a, b in wins)
    fc = (f"[1:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{D:.3f},volume={p['level_db']}dB,volume='{vol}':eval=frame[bed];"
          f"[0:a]aresample=48000,aformat=channel_layouts=stereo[m];[m][bed]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.97[a];[0:v]null[v]")
    return ffmpeg_filter(c.video, c.out, filter_complex=fc, extra_in=[('-stream_loop', '-1', '-i', src)], maps=['[v]', '[a]'], audio='enc')


@skill('055', 'broll-timelapse-hyperlapse-stabilizer', cat='long-form', roll='B-roll', stage=59,
       purpose='Turns long walking/driving clips into smooth hyperlapses: speeds up (x4-x20), heavily stabilises and removes exposure flicker.',
       use='Drives, walks through cities, sunsets, gym setup sequences.',
       skip='Clips with people talking (audio is dropped).',
       params={'speed': (8.0, 'speed-up factor'), 'smooth': (40, 'stabiliser smoothing'), 'deflicker': (True, 'remove brightness flicker')},
       triggers=['hyperlapse', 'timelapse', 'speed up smooth'], example='Apply skill 055 with speed=12')
def hyperlapse(c, p):
    sp = float(p['speed'])
    fast = tmp_path(c.video, 'fast.mp4')
    run(['ffmpeg', '-y', '-i', c.video, '-vf', f"setpts=PTS/{sp},fps={c.info['fps']}" + (',deflicker=size=7' if p['deflicker'] else ''), '-an'] + X264 + [fast])
    trf = tmp_path(c.video, 'hl.trf').replace('\\', '/').replace(':', '\\:')
    run(['ffmpeg', '-y', '-i', fast, '-vf', f"vidstabdetect=shakiness=8:accuracy=15:result='{trf}'", '-f', 'null', '-'])
    run(['ffmpeg', '-y', '-i', fast, '-vf', f"vidstabtransform=input='{trf}':smoothing={int(p['smooth'])}:zoom=5,unsharp=5:5:0.5", '-an'] + X264 + [c.out])
    return c.out


@skill('056', 'broll-product-showcase-spotlight', cat='long-form', roll='B-roll', stage=56,
       purpose='Product hero look: darkens the edges, sharpens and slightly brightens the centre product (supplement tub, gadget, car badge), '
               'with a gentle push-in.',
       use='Product B-roll, sponsor segments, supplement/gear reviews.',
       skip='Wide scenes without a single hero object.',
       params={'x': (0.5, 'product centre x (0-1)'), 'y': (0.5, 'product centre y (0-1)'), 'darken': (0.55, 'edge darkening 0-1'),
               'push': (1.06, 'slow push-in scale (1 = none)'), 'start': (0.0, 'start (s/word)'), 'end': ('', 'end')},
       triggers=['product shot', 'spotlight product', 'hero product'], example='Apply skill 056 with x=0.45 y=0.55')
def product_spot(c, p):
    s = resolve_time(p['start'], c.words, 0.0); e = resolve_time(p['end'], c.words, c.info['duration'])
    W, H = c.info['w'], c.info['h']
    x, y = float(p['x']), float(p['y'])
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.sqrt(((xx - x * W) / (W * 0.42)) ** 2 + ((yy - y * H) / (H * 0.5)) ** 2)
    m = np.clip(1 - (d - 0.55) / 0.7, 0, 1)
    gain = (1 - float(p['darken'])) + float(p['darken']) * m
    gain = (gain * (1 + 0.06 * m))[..., None].astype(np.float32)
    from .vision import cv2
    cv = cv2()

    def fx(fr, t, tl, dur):
        z = 1 + (float(p['push']) - 1) * ease_in_out(tl / max(dur, 1e-3))
        if z > 1.001:
            w2, h2 = int(W / z), int(H / z)
            x0 = int(min(max(x * W - w2 / 2, 0), W - w2)); y0 = int(min(max(y * H - h2 / 2, 0), H - h2))
            fr = cv.resize(fr[y0:y0 + h2, x0:x0 + w2], (W, H), interpolation=cv.INTER_CUBIC)
        bl = cv.GaussianBlur(fr, (0, 0), 2)
        sharp = cv.addWeighted(fr, 1.6, bl, -0.6, 0).astype(np.float32)
        out = sharp * m[..., None] + fr.astype(np.float32) * (1 - m[..., None])
        return np.clip(out * gain, 0, 255).astype(np.uint8)
    return process_window(c.video, s, e, fx, c.out, 'spot')


def _panels(c, p, n, layout):
    clips = as_list(p['clips'])
    clips = ([c.video] + clips)[:n] if len(clips) < n else clips[:n]
    while len(clips) < n:
        clips.append(c.video)
    W, H = c.info['w'], c.info['h']
    g = int(p['gap'])
    pw = (W - g * (n + 1)) // n // 2 * 2
    ph = H - 2 * g
    fc = [f"color=c={p['bg']}:s={W}x{H}:r={c.info['fps']}:d={c.info['duration']:.3f}[bg]"]
    cur = '[bg]'
    ins = []
    for i, f in enumerate(clips):
        off = (i * 1.3) if f == c.video else 0
        ins.append(('-ss', f'{off:.2f}', '-i', f))
        delay = i * float(p['stagger'])
        fc.append(f"[{i + 1}:v]scale={pw}:{ph}:force_original_aspect_ratio=increase,crop={pw}:{ph},setsar=1,fps={c.info['fps']},format=yuva420p,"
                  f"fade=t=in:st=0:d=0.35:alpha=1,setpts=PTS-STARTPTS+{delay}/TB[p{i}]")
        fc.append(f"{cur}[p{i}]overlay={g + i * (pw + g)}:{g}:eof_action=repeat[o{i}]"); cur = f'[o{i}]'
    fc.append(f'{cur}format=yuv420p[v]')
    cmd_in = ins
    return ffmpeg_filter(c.video, c.out, filter_complex=';'.join(fc), extra_in=cmd_in, maps=['[v]', '0:a?'])


@skill('057', 'broll-split-triptych-3-panel', cat='long-form', roll='B-roll', stage=70,
       purpose='Three vertical B-roll panels side by side inside the 16:9 frame, popping in one after another: shows three angles or three '
               'examples at once.',
       use='Montages, "3 ways to...", multi-angle exercise demos, travel highlights.',
       skip='When panels need detail (each is only a third of the width).',
       params={'clips': ('', 'three clips with | (this video fills missing slots)'), 'gap': (12, 'gap px'), 'bg': ('#0E0E12', 'background colour'),
               'stagger': (0.25, 'delay between panels (s)')},
       triggers=['triptych', 'three panel', '3 split'], example='Apply skill 057 with clips=a.mp4|b.mp4|c.mp4')
def triptych(c, p):
    return _panels(c, p, 3, 'h')


@skill('058', 'broll-film-strip-horizontal-scroll', cat='long-form', roll='B-roll', stage=70,
       purpose='Several B-roll clips play inside the frames of a film strip (sprocket holes and all) that scrolls smoothly sideways.',
       use='Recaps, "my week in clips", nostalgic travel/vlog transitions.',
       skip='When any single clip must be seen clearly.',
       params={'clips': ('', 'clips/images with | (3-8)'), 'start': (0.0, 'start (s/word)'), 'dur': (5.0, 'length (s)'), 'speed': (0.18, 'scroll speed (screens per second)')},
       triggers=['film strip', 'film reel', 'scrolling clips'], example='Apply skill 058 with clips=a.mp4|b.mp4|c.mp4|d.mp4')
def film_strip(c, p):
    s, e = window(c, p, float(p['dur']), 0.0)
    W, H, u = c.info['w'], c.info['h'], U(c)
    files = as_list(p['clips']) or [c.video]
    fh = int(H * 0.42); fw = int(fh * 16 / 9)
    thumbs = []
    for f in files:
        if f.lower().endswith(IMG_EXT):
            im = Image.open(f).convert('RGB'); im = im.resize((fw, fh)); thumbs.append([np.asarray(im)])
        else:
            thumbs.append([fr for _, fr in read_frames(f, 0.5, e - s, size=(fw, fh), fps=c.info['fps'])] or [np.zeros((fh, fw, 3), np.uint8)])
    strip_h = int(fh * 1.36)
    hole = int(fh * 0.07)

    def draw(t, d):
        im = gfx.canvas(W, H)
        a = clamp(t / 0.3) * clamp((d - t) / 0.3)
        y0 = (H - strip_h) // 2
        dr = ImageDraw.Draw(im)
        dr.rectangle([0, y0, W, y0 + strip_h], fill=(12, 12, 12, int(245 * a)))
        cell = fw + int(30 * u)
        off = -(t * float(p['speed']) * W) % (cell * len(thumbs))
        x = off - cell * len(thumbs)
        k = 0
        while x < W:
            if x + cell > 0:
                th = thumbs[k % len(thumbs)]
                fr = th[min(int(t * c.info['fps']), len(th) - 1)]
                im.alpha_composite(Image.fromarray(fr).convert('RGBA'), (int(x + 15 * u), y0 + (strip_h - fh) // 2)) if x + 15 * u >= 0 else \
                    gfx.place(im, Image.fromarray(fr).convert('RGBA'), x + 15 * u, y0 + (strip_h - fh) // 2, anchor='topleft')
            for hx in np.arange(x, x + cell, hole * 2):
                for hy in (y0 + hole * 0.5, y0 + strip_h - hole * 1.5):
                    dr.rounded_rectangle([hx + hole * 0.4, hy, hx + hole * 1.4, hy + hole], radius=3, fill=(235, 235, 230, int(255 * a)))
            x += cell; k += 1
        if a < 1:
            im.putalpha(im.split()[-1].point(lambda v: int(v * a)))
        return im
    return composite(c.video, [Layer(s, e, draw, name='filmstrip')], c.out)


def _cut_times(c, p):
    ts = times_list(c, p.get('at'))
    if ts:
        return ts
    err = A.ffmpeg_out(['ffmpeg', '-i', c.video, '-vf', "scale=320:-2,select='gt(scene,0.3)',showinfo", '-an', '-f', 'null', '-'])
    ts = [float(x) for x in re.findall(r'pts_time:([\d.]+)', err)]
    if not ts:
        raise SkillError('No cuts found: pass at=12.5|30.2 (cut times), or join clips first (e.g. 048)')
    return ts


@skill('059', 'broll-zoom-blur-transition', cat='long-form', roll='B-roll', stage=68,
       purpose='Directional zoom-blur transition at a cut: the outgoing shot rushes into the centre with radial blur and the incoming shot '
               'lands out of it.',
       use='Jumping between B-roll locations, energetic chapter changes.',
       skip='Calm/serious sections (use 045 dissolves).',
       params={'at': ('', 'cut times joined with | (default: detected scene cuts)'), 'dur': (0.35, 'transition length (s)'), 'strength': (0.35, 'blur/zoom amount')},
       triggers=['zoom transition', 'zoom blur', 'punch transition'], example='Apply skill 059 with at=12.5|31')
def zoom_blur_tr(c, p):
    from .vision import cv2
    cv = cv2()
    cur = c.video
    ts = _cut_times(c, p)
    d = float(p['dur']); st = float(p['strength'])
    for i, t in enumerate(ts):
        def fx(fr, tt, tl, dd, t=t):
            x = (tt - t) / (d / 2)  # -1 .. 1, 0 at the cut
            k = 1 - abs(x)
            z = 1 + st * k * 1.4
            H_, W_ = fr.shape[:2]
            acc = np.zeros_like(fr, np.float32)
            n = 6
            for j in range(n):
                zz = 1 + (z - 1) * (j + 1) / n * (1 + k)
                w2, h2 = int(W_ / zz), int(H_ / zz)
                x0, y0 = (W_ - w2) // 2, (H_ - h2) // 2
                acc += cv.resize(fr[y0:y0 + h2, x0:x0 + w2], (W_, H_))
            return (acc / n).astype(np.uint8)
        nxt = c.out if i == len(ts) - 1 else tmp_path(c.video, f'zb{i}.mp4')
        process_window(cur, t - d / 2, t + d / 2, fx, nxt, f'zb{i}')
        cur = nxt
    return c.out


@skill('060', 'broll-whip-pan-directional-blur', cat='long-form', roll='B-roll', stage=68,
       purpose='Whip-pan transition: both sides of the cut slide fast sideways with heavy horizontal motion blur, like a fast camera swing.',
       use='Travel/vlog location changes, "meanwhile..." cuts, energetic B-roll sequences.',
       skip='Talking-head jump cuts (looks gimmicky); more than every ~15 s.',
       params={'at': ('', 'cut times joined with | (default: detected scene cuts)'), 'dur': (0.3, 'transition length (s)'), 'direction': ('left', 'left or right')},
       triggers=['whip pan', 'swish transition', 'fast pan'], example='Apply skill 060 with at=20.1 direction=right')
def whip(c, p):
    cur = c.video
    ts = _cut_times(c, p)
    d = float(p['dur']); sg = -1 if p['direction'] == 'left' else 1
    for i, t in enumerate(ts):
        def fx(fr, tt, tl, dd, t=t):
            x = (tt - t) / (d / 2)
            k = 1 - abs(x)
            H_, W_ = fr.shape[:2]
            shift = int(sg * W_ * 0.35 * k * (1 if x < 0 else -1))
            out = np.roll(fr, shift, axis=1).astype(np.float32)
            n = max(1, int(8 * k)); acc = np.zeros_like(out)
            step = int(W_ * 0.03 * k) + 1
            for j in range(n):
                acc += np.roll(out, j * step * sg, axis=1)
            return (acc / n).astype(np.uint8)
        nxt = c.out if i == len(ts) - 1 else tmp_path(c.video, f'wp{i}.mp4')
        process_window(cur, t - d / 2, t + d / 2, fx, nxt, f'wp{i}')
        cur = nxt
    return c.out


# ============================================================ C-roll graphics, data & citations (061-078)

def region_layer(c, s, e, x, y, w, h, draw_local, glass=None, name='g', fps=None):
    """Layer helper: draw_local(t, d, img_w, img_h) -> RGBA image of (w, h) placed at (x, y)."""
    w, h = int(w) // 2 * 2, int(h) // 2 * 2
    x, y = int(max(0, min(x, c.info['w'] - w))), int(max(0, min(y, c.info['h'] - h)))
    return Layer(s, e, lambda t, d: draw_local(t, d, w, h), region=(x, y, w, h),
                 glass=[(x + g[0], y + g[1], g[2], g[3], g[4]) for g in glass] if glass else None, name=name, fps=fps)


def blank(w, h):
    return Image.new('RGBA', (w, h), (0, 0, 0, 0))


def lower_third(c, p, glassy):
    s, e = window(c, p, float(p['dur']), 1.0)
    W, H, u = c.info['w'], c.info['h'], U(c)
    acc = p['accent'] or ACC(c)
    nm = gfx.text_img(p['name'], TF(c, 'montserrat'), 54 * u, fill='#FFFFFF')
    cr = gfx.text_img(p['title'], BF(c, 'inter-semibold'), 32 * u, fill=(235, 235, 240, 230))
    bw = int(max(nm.width, cr.width) + 90 * u); bh = int(150 * u)
    x0, y0 = int(70 * u), int(H - bh - 110 * u)

    def draw(t, d, w, h):
        im = blank(w, h)
        kin = ease_out_cubic(clamp(t / 0.5)); kout = ease_in_out(clamp((d - t) / 0.4))
        k = min(kin, kout)
        if glassy:
            card = gfx.glass_card(bw * k + 1, bh, 22 * u, tint=(20, 20, 26, 120), border=(255, 255, 255, 60))
            gfx.place(im, card, 0, 0, anchor='topleft')
            ImageDraw.Draw(im).rounded_rectangle([0, 0, 8 * u, bh], radius=4, fill=rgba(acc, k))
        else:
            dr = ImageDraw.Draw(im)
            dr.rectangle([0, bh * 0.12, 8 * u, bh * 0.88], fill=rgba(acc, k))
        cx = 34 * u
        nk = ease_out_cubic(clamp((t - 0.15) / 0.45)) * kout
        gfx.place(im, nm, cx - (1 - nk) * 40 * u, bh * 0.36, alpha=nk, anchor='left')
        ck = ease_out_cubic(clamp((t - 0.3) / 0.45)) * kout
        gfx.place(im, cr, cx - (1 - ck) * 40 * u, bh * 0.72, alpha=ck, anchor='left')
        return im
    glass = [(0, 0, bw, bh, 22 * u)] if glassy else None
    return composite(c.video, [region_layer(c, s, e, x0, y0, bw + 20 * u, bh + 10 * u, draw, glass, 'lowerthird')], c.out)


LT = {'name': ('Sangram Deb', 'name line'), 'title': ('Fitness Coach · 8 yrs', 'credential line'), 'start': (1.0, 'start (s/word)'),
      'dur': (5.0, 'length (s)'), 'accent': ('', 'accent colour (default theme / yellow)')}


@skill('061', 'croll-lower-third-clean-editorial', cat='long-form', roll='C-roll', stage=80,
       purpose='Minimal editorial lower third: a thin accent bar, name in bold and credential underneath, sliding in and out cleanly.',
       use='Introducing yourself or a guest, expert credentials, location of an interview.',
       skip='Within the first second (let the viewer settle) or over busy bottom-left areas.',
       params=dict(LT), triggers=['lower third', 'name title', 'introduce guest'], example='Apply skill 061 with name="Dr. Mehta" title="Sports Physio"')
def lt_clean(c, p):
    return lower_third(c, p, False)


@skill('062', 'croll-lower-third-glassmorphism', cat='long-form', roll='C-roll', stage=80,
       purpose='Frosted-glass lower third: the video behind is blurred inside a translucent rounded card with an accent edge, name and credential.',
       use='Modern/tech/fitness channels; over colourful backgrounds where a plain bar gets lost.',
       skip='Over flat dark walls (glass looks like a grey box).',
       params=dict(LT), triggers=['glass lower third', 'frosted name card'], example='Apply skill 062 with accent=#00E5FF')
def lt_glass(c, p):
    return lower_third(c, p, True)


@skill('063', 'croll-pubmed-study-citation-card', cat='long-form', roll='C-roll', stage=80,
       purpose='Animated research citation: a paper card slides in with journal, year, authors, title, and the key finding highlighted with a '
               'marker sweep, so claims are visibly backed by science.',
       use='Science-backed fitness/nutrition videos whenever you cite a study.',
       skip='Never invent citations: only use studies the user provides.',
       params={'journal': ('J Strength Cond Res', 'journal'), 'year': ('2023', 'year'), 'authors': ('Smith et al.', 'authors'),
               'title': ('Effects of protein timing on muscle hypertrophy', 'paper title'), 'finding': ('No significant difference when daily protein is matched', 'key finding (highlighted)'),
               'start': (1.0, 'start (s/word)'), 'dur': (6.0, 'length (s)'), 'side': ('right', 'left or right')},
       triggers=['cite study', 'research card', 'pubmed', 'show the study'], example='Apply skill 063 with journal=Nutrients year=2022 start=word:study')
def citation(c, p):
    s, e = window(c, p, float(p['dur']))
    W, H, u = c.info['w'], c.info['h'], U(c)
    cw, ch = int(min(W * 0.42, 760 * u)), int(430 * u)
    x0 = int(W - cw - 70 * u) if p['side'] == 'right' else int(70 * u); y0 = int(H * 0.16)
    serif = 'playfair'
    top = gfx.text_img(f"{p['journal']} · {p['year']}".upper(), 'inter-bold', 24 * u, fill='#2B6CB0', tracking=int(2 * u))
    ttl = gfx.multiline(gfx.wrap(p['title'], serif, 38 * u, cw - 80 * u), serif, 38 * u, fill='#111111', spacing=1.15)
    au = gfx.text_img(p['authors'], 'inter', 24 * u, fill='#555555')
    fl = gfx.wrap(p['finding'], 'inter-semibold', 28 * u, cw - 80 * u)
    fimgs = [gfx.text_img(l, 'inter-semibold', 28 * u, fill='#111111') for l in fl]

    def draw(t, d, w, h):
        im = blank(w, h)
        k = ease_out_back(clamp(t / 0.5)); ko = clamp((d - t) / 0.35)
        card = gfx.shadow(gfx.rounded(cw, ch, 18 * u, '#FBFAF7'), radius=int(20 * u), offset=(0, int(12 * u)), color=(0, 0, 0, 120))
        pad = (card.width - cw) // 2
        gfx.place(im, card, w / 2 + (1 - k) * (60 * u if p['side'] == 'right' else -60 * u), h / 2, alpha=clamp(t / 0.2) * ko)
        if t > 0.15:
            a = clamp((t - 0.15) / 0.3) * ko
            ox, oy = (w - cw) / 2 + 40 * u, (h - ch) / 2 + 36 * u
            gfx.place(im, top, ox, oy, alpha=a, anchor='topleft')
            gfx.place(im, ttl, ox, oy + 44 * u, alpha=a, anchor='topleft')
            yy = oy + 54 * u + ttl.height
            gfx.place(im, au, ox, yy, alpha=a, anchor='topleft')
            yy += 52 * u
            for j, fi in enumerate(fimgs):
                ks = ease_in_out(clamp((t - 0.9 - j * 0.35) / 0.45))
                if ks > 0:
                    ImageDraw.Draw(im).rectangle([ox - 6 * u, yy + j * 40 * u + 4 * u, ox - 6 * u + (fi.width + 12 * u) * ks, yy + j * 40 * u + 36 * u],
                                                 fill=(255, 230, 0, int(200 * ko)))
                gfx.place(im, fi, ox, yy + j * 40 * u, alpha=a, anchor='topleft')
        return im
    return composite(c.video, [region_layer(c, s, e, x0 - 40 * u, y0 - 40 * u, cw + 80 * u, ch + 100 * u, draw, name='citation')], c.out)


@skill('064', 'croll-article-highlighter-zoom', cat='long-form', roll='C-roll', stage=80,
       purpose='Shows a screenshot of an article/PDF tilting in in 3D, then zooms toward the important line while a yellow marker sweeps across it.',
       use='Quoting news, studies, product pages, tweets.',
       skip='Low-resolution screenshots (text gets blurry when zoomed).',
       params={'image': ('', 'screenshot (required)'), 'line': ('0.42,0.47', 'the line to highlight: top,bottom as fractions of the image height'),
               'start': (1.0, 'start (s/word)'), 'dur': (5.0, 'length (s)'), 'color': ('#FFE600', 'marker colour')},
       inputs='video + image=article.png', triggers=['article zoom', 'highlight text', 'show the article'], example='Apply skill 064 with image=news.png line=0.3,0.35')
def article_zoom(c, p):
    if not p['image']:
        raise SkillError('--set image=screenshot.png')
    s, e = window(c, p, float(p['dur']))
    W, H, u = c.info['w'], c.info['h'], U(c)
    src = Image.open(p['image']).convert('RGBA')
    sc = min(W * 0.7 / src.width, H * 0.85 / src.height)
    art = src.resize((int(src.width * sc), int(src.height * sc)), Image.LANCZOS)
    l0, l1 = [float(v) for v in p['line'].split(',')]
    col = rgba(p['color'])

    def draw(t, d):
        im = gfx.canvas(W, H)
        a = clamp(t / 0.3) * clamp((d - t) / 0.35)
        dim = Image.new('RGBA', (W, H), (0, 0, 0, int(150 * a))); im.alpha_composite(dim)
        k = ease_out_cubic(clamp(t / 0.8))
        page = art.copy()
        hk = ease_in_out(clamp((t - 1.6) / 0.8))
        if hk > 0:
            ov = gfx.canvas(*page.size)
            ImageDraw.Draw(ov).rectangle([page.width * 0.04, page.height * l0, page.width * (0.04 + 0.92 * hk), page.height * l1], fill=col[:3] + (110,))
            page.alpha_composite(ov)
        tilt = (1 - k) * 0.5
        page = gfx.perspective(page, tilt_x=0, tilt_y=tilt) if tilt > 0.01 else page
        zk = ease_in_out(clamp((t - 1.0) / 1.2))
        z = 1 + 0.8 * zk
        cy = H / 2 + (0.5 - (l0 + l1) / 2) * page.height * zk * z
        gfx.place(im, gfx.shadow(page, radius=int(24 * u), offset=(0, int(14 * u)), color=(0, 0, 0, 160)), W / 2, cy + (1 - k) * 120 * u,
                  scale=z * (0.9 + 0.1 * k), alpha=a)
        return im
    return composite(c.video, [Layer(s, e, draw, name='article')], c.out)


def parse_series(v):
    out = []
    for x in as_list(v):
        if '::' in x:
            a, b = x.split('::', 1)
        elif ':' in x:
            a, b = x.split(':', 1)
        else:
            a, b = '', x
        m = re.search(r'-?[\d.]+', b.replace(',', ''))
        out.append((a.strip(), float(m.group(0)) if m else 0.0, b.strip()))
    return out


def chart_card(c, p, kind):
    s, e = window(c, p, float(p['dur']))
    W, H, u = c.info['w'], c.info['h'], U(c)
    cw, ch = int(min(W * 0.46, 840 * u)), int(min(H * 0.62, 600 * u))
    side = p.get('side', 'right')
    x0 = int(W - cw - 60 * u) if side == 'right' else int(60 * u) if side == 'left' else int((W - cw) / 2)
    y0 = int((H - ch) / 2)
    data = parse_series(p['data'])
    acc = p.get('color') or ACC(c, '#34C759')
    ttl = gfx.text_img(p['title'], TF(c), 40 * u, fill='#FFFFFF')
    unit = p.get('unit', '')

    def draw(t, d, w, h):
        im = blank(w, h)
        a = clamp(t / 0.3) * clamp((d - t) / 0.35)
        gfx.place(im, panel(w, h, 28 * u), w / 2, h / 2, alpha=a)
        gfx.place(im, ttl, 40 * u, 30 * u, alpha=a, anchor='topleft')
        dr = ImageDraw.Draw(im)
        top, bot, lft, rgt = 110 * u, h - 70 * u, 50 * u, w - 50 * u
        mx = max([v for _, v, _ in data] + [1e-9])
        if kind == 'bar':
            n = len(data); bw = (rgt - lft) / n * 0.62
            for i, (lab, v, raw) in enumerate(data):
                k = ease_out_back(clamp((t - 0.3 - i * 0.15) / 0.8), 1.2)
                x = lft + (rgt - lft) * (i + 0.5) / n
                bh_ = (bot - top - 40 * u) * v / mx * max(k, 0)
                col = rgba(acc if i == int(np.argmax([d_[1] for d_ in data])) else (255, 255, 255, 190), a)
                dr.rounded_rectangle([x - bw / 2, bot - bh_, x + bw / 2, bot], radius=int(10 * u), fill=col)
                gfx.place(im, gfx.text_img(lab, BF(c), 24 * u, fill=(255, 255, 255, 210)), x, bot + 30 * u, alpha=a)
                gfx.place(im, gfx.text_img(count_text(raw, clamp(k)) + ('' if unit in raw else unit), 'inter-bold', 30 * u, fill='#FFFFFF'),
                          x, bot - bh_ - 26 * u, alpha=a * clamp(k * 2))
        else:  # line
            n = len(data)
            pts = [(lft + (rgt - lft) * i / max(n - 1, 1), bot - (bot - top - 30 * u) * v / mx) for i, (_, v, _) in enumerate(data)]
            for gy in range(4):
                yy = top + (bot - top) * gy / 3
                dr.line([(lft, yy), (rgt, yy)], fill=(255, 255, 255, int(30 * a)), width=1)
            k = ease_in_out(clamp((t - 0.3) / (d * 0.5)))
            dense = []
            for i in range(len(pts) - 1):
                for j in range(12):
                    tt = j / 12
                    dense.append((pts[i][0] + (pts[i + 1][0] - pts[i][0]) * tt, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * ease_in_out(tt)))
            dense.append(pts[-1])
            seg = gfx.partial_path(dense, k)
            if len(seg) > 1:
                area = gfx.canvas(w, h)
                ImageDraw.Draw(area).polygon(seg + [(seg[-1][0], bot), (seg[0][0], bot)], fill=rgba(acc)[:3] + (int(60 * a),))
                im.alpha_composite(area)
                glow = gfx.canvas(w, h); gfx.draw_path(glow, seg, acc, 12 * u); im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(8 * u)))
                gfx.draw_path(im, seg, acc, 6 * u)
                hx, hy = seg[-1]; r = 11 * u
                dr.ellipse([hx - r, hy - r, hx + r, hy + r], fill=(255, 255, 255, int(255 * a)))
                idx = min(int(k * (n - 1) + 0.001), n - 1)
                gfx.place(im, gfx.text_img(count_text(data[-1][2], k), 'inter-bold', 34 * u, fill='#FFFFFF'), hx, hy - 36 * u, alpha=a)
            for i, (lab, _, _) in enumerate(data):
                if lab:
                    gfx.place(im, gfx.text_img(lab, BF(c), 22 * u, fill=(255, 255, 255, 170)), pts[i][0], bot + 28 * u, alpha=a)
        return im
    return composite(c.video, [region_layer(c, s, e, x0, y0, cw, ch, draw, glass=[(0, 0, cw, ch, 28 * u)], name=kind)], c.out)


@skill('065', 'croll-animated-bar-chart-comparison', cat='long-form', roll='C-roll', stage=80,
       purpose='Animated bar chart on a frosted card: bars spring up one by one, values count up, the winner glows in the accent colour.',
       use='Comparing macros, prices, HP, sales, test results.',
       skip='More than ~6 bars (unreadable on phones).',
       params={'data': ('Chicken::31g|Paneer::18g|Eggs::13g|Dal::9g', 'label::value pairs joined with |'), 'title': ('Protein per 100 g', 'card title'),
               'unit': ('', 'unit appended to values'), 'start': (1.0, 'start (s/word)'), 'dur': (6.0, 'length (s)'), 'side': ('right', 'left, right or center'),
               'color': ('', 'winner colour')},
       triggers=['bar chart', 'compare numbers', 'graph comparison'], example='Apply skill 065 with data=Tesla::450|BYD::420 title="Range (km)"')
def bar_chart(c, p):
    return chart_card(c, p, 'bar')


@skill('066', 'croll-animated-line-growth-curve', cat='long-form', roll='C-roll', stage=80,
       purpose='A glowing line graph draws itself across a frosted card with a filled area and a counting end value: progress over time.',
       use='Fat loss, strength progress, subscribers, EV charging curve, price history.',
       skip='Noisy data with many points (simplify to 4-10 points).',
       params={'data': ('W1::82|W4::80|W8::77|W12::74 kg', 'label::value points joined with |'), 'title': ('Bodyweight', 'card title'), 'start': (1.0, 'start'),
               'dur': (6.0, 'length'), 'side': ('right', 'left, right or center'), 'color': ('', 'line colour')},
       triggers=['line graph', 'growth curve', 'progress chart'], example='Apply skill 066 with data=Jan::10|Jun::40|Dec::120 title=Subscribers (K)')
def line_chart(c, p):
    return chart_card(c, p, 'line')


@skill('067', 'croll-donut-macro-pie-chart', cat='long-form', roll='C-roll', stage=80,
       purpose='Animated macro donut: Protein / Carbs / Fats segments sweep in around a ring with grams and %, total kcal counting up in the middle.',
       use='Meal breakdowns, diet plans, food comparisons.',
       skip='More than 4 segments.',
       params={'protein': (40.0, 'grams'), 'carbs': (55.0, 'grams'), 'fats': (15.0, 'grams'), 'title': ('Post-workout meal', 'title'),
               'start': (1.0, 'start'), 'dur': (6.0, 'length'), 'side': ('right', 'left/right/center')},
       triggers=['macros', 'donut chart', 'pie chart', 'calories breakdown'], example='Apply skill 067 with protein=35 carbs=60 fats=12')
def donut(c, p):
    s, e = window(c, p, float(p['dur']))
    W, H, u = c.info['w'], c.info['h'], U(c)
    vals = [('Protein', float(p['protein']), '#FF5A5F', 4), ('Carbs', float(p['carbs']), '#FFC93C', 4), ('Fats', float(p['fats']), '#3DDC97', 9)]
    kcal = sum(v * k for _, v, _, k in vals); tot = sum(v * k for _, v, _, k in vals)
    cw, ch = int(min(W * 0.46, 820 * u)), int(520 * u)
    x0 = int(W - cw - 60 * u) if p['side'] == 'right' else int(60 * u) if p['side'] == 'left' else int((W - cw) / 2)
    y0 = int((H - ch) / 2)
    ttl = gfx.text_img(p['title'], TF(c), 38 * u, fill='#FFFFFF')

    def draw(t, d, w, h):
        im = blank(w, h); a = clamp(t / 0.3) * clamp((d - t) / 0.35)
        gfx.place(im, panel(w, h, 28 * u), w / 2, h / 2, alpha=a)
        gfx.place(im, ttl, 40 * u, 28 * u, alpha=a, anchor='topleft')
        R = h * 0.33; cx, cy = R + 60 * u, h * 0.58
        dr = ImageDraw.Draw(im)
        k = ease_in_out(clamp((t - 0.3) / 1.4))
        ang = -90
        for i, (lab, v, col, kc) in enumerate(vals):
            sweep = 360 * (v * kc / tot) * k
            if sweep > 0.5:
                dr.arc([cx - R, cy - R, cx + R, cy + R], ang, ang + sweep - 1.5, fill=rgba(col, a), width=int(R * 0.32))
            ang += 360 * (v * kc / tot) * k
            ly = h * 0.36 + i * 90 * u
            lk = clamp((t - 0.5 - i * 0.25) / 0.4)
            dr.rounded_rectangle([cx + R + 70 * u, ly, cx + R + 96 * u, ly + 26 * u], radius=6, fill=rgba(col, a * lk))
            gfx.place(im, gfx.text_img(f'{lab}  {count_text(f"{v:g}g", lk)}', 'inter-bold', 32 * u, fill='#FFFFFF'), cx + R + 112 * u, ly - 4 * u,
                      alpha=a * lk, anchor='topleft')
            gfx.place(im, gfx.text_img(f'{100 * v * kc / tot:.0f}% of kcal', 'inter', 22 * u, fill=(255, 255, 255, 160)), cx + R + 112 * u, ly + 36 * u,
                      alpha=a * lk, anchor='topleft')
        gfx.place(im, gfx.text_img(count_text(f'{kcal:.0f}', k), 'inter-extrabold', 52 * u, fill='#FFFFFF'), cx, cy - 10 * u, alpha=a)
        gfx.place(im, gfx.text_img('kcal', 'inter', 24 * u, fill=(255, 255, 255, 170)), cx, cy + 34 * u, alpha=a)
        return im
    return composite(c.video, [region_layer(c, s, e, x0, y0, cw, ch, draw, glass=[(0, 0, cw, ch, 28 * u)], name='donut')], c.out)


@skill('068', 'croll-versus-spec-table', cat='long-form', roll='C-roll', stage=80,
       purpose='Animated two-column comparison table: rows reveal one by one with values for A and B and a green tick on the winner of each row.',
       use='Car vs car, supplement vs supplement, plan A vs plan B, phone comparisons.',
       skip='More than 6 rows (split into two tables).',
       params={'a': ('Whey', 'column A name'), 'b': ('Plant', 'column B name'),
               'rows': ('Protein/scoop::24g::21g::a|Digestion::Okay::Great::b|Price/kg::₹2,400::₹2,900::a', 'label::A::B::winner(a|b|-) joined with |'),
               'start': (1.0, 'start'), 'dur': (7.0, 'length'), 'title': ('', 'optional title')},
       triggers=['versus', 'comparison table', 'spec sheet', 'vs'], example='Apply skill 068 with a=Nexon b=XUV 3XO rows="Range::465km::456km::a"')
def versus(c, p):
    s, e = window(c, p, float(p['dur']))
    W, H, u = c.info['w'], c.info['h'], U(c)
    rows = [r.split('::') + ['-'] * (4 - len(r.split('::'))) for r in as_list(p['rows'])]
    cw = int(min(W * 0.62, 1100 * u)); rh = int(78 * u); head = int(100 * u)
    ch = head + rh * len(rows) + int(30 * u) + (int(60 * u) if p['title'] else 0)
    x0, y0 = int((W - cw) / 2), int((H - ch) / 2)
    hA = gfx.text_img(p['a'].upper(), TF(c), 40 * u, fill='#FFFFFF'); hB = gfx.text_img(p['b'].upper(), TF(c), 40 * u, fill='#FFFFFF')
    tt = gfx.text_img(p['title'], TF(c), 36 * u, fill=ACC(c)) if p['title'] else None
    ok = gfx.check_icon(int(36 * u))

    def draw(t, d, w, h):
        im = blank(w, h); a = clamp(t / 0.3) * clamp((d - t) / 0.35)
        gfx.place(im, panel(w, h, 26 * u), w / 2, h / 2, alpha=a)
        yb = int(60 * u) if tt else 0
        if tt:
            gfx.place(im, tt, w / 2, 40 * u, alpha=a)
        ca, cb = w * 0.55, w * 0.82
        gfx.place(im, hA, ca, yb + head / 2, alpha=a); gfx.place(im, hB, cb, yb + head / 2, alpha=a)
        dr = ImageDraw.Draw(im)
        for i, (lab, va, vb, win) in enumerate(rows):
            k = ease_out_cubic(clamp((t - 0.4 - i * 0.45) / 0.4))
            y = yb + head + i * rh + rh / 2
            if i % 2 == 0:
                dr.rectangle([20 * u, y - rh / 2, w - 20 * u, y + rh / 2], fill=(255, 255, 255, int(14 * a * k)))
            gfx.place(im, gfx.text_img(lab, BF(c), 30 * u, fill=(255, 255, 255, 200)), 50 * u - (1 - k) * 30 * u, y, alpha=a * k, anchor='left')
            for val, cx, me in ((va, ca, 'a'), (vb, cb, 'b')):
                gfx.place(im, gfx.text_img(val, 'inter-bold', 32 * u, fill='#FFFFFF'), cx, y, alpha=a * k)
                if win.strip().lower() == me:
                    kk = spring(clamp((t - 0.7 - i * 0.45) / 0.35), 0.3)
                    gfx.place(im, ok, cx + 95 * u, y, scale=max(kk, 0.01), alpha=a)
        return im
    return composite(c.video, [region_layer(c, s, e, x0, y0, cw, ch, draw, glass=[(0, 0, cw, ch, 26 * u)], name='versus')], c.out)


@skill('069', 'croll-bullet-checklist-reveal', cat='long-form', roll='C-roll', stage=80, words='optional',
       purpose='Numbered points pop in one by one exactly when you say them (word-timed), with a tick when each is done.',
       use='"3 rules", steps, mistakes lists, recap of key points.',
       skip='When points are already on screen as captions.',
       params={'items': ('Eat 1.6 g/kg protein|Train each muscle 2x/week|Sleep 7+ hours', 'points joined with |'),
               'at': ('', 'times or word:xyz per point (default: spread evenly)'), 'start': (1.0, 'start'), 'dur': (8.0, 'length'),
               'title': ('', 'optional title'), 'side': ('left', 'left or right')},
       triggers=['checklist', 'bullet points', 'list on screen', 'numbered points'], example='Apply skill 069 with at=word:first|word:second|word:third')
def checklist(c, p):
    s, e = window(c, p, float(p['dur']))
    items = as_list(p['items'])
    ts = times_list(c, p['at']) or [s + 0.4 + i * (e - s - 1) / max(len(items), 1) for i in range(len(items))]
    W, H, u = c.info['w'], c.info['h'], U(c)
    rh = int(92 * u); cw = int(min(W * 0.44, 820 * u)); head = int(80 * u) if p['title'] else int(20 * u)
    ch = head + rh * len(items) + int(20 * u)
    x0 = int(60 * u) if p['side'] == 'left' else int(W - cw - 60 * u); y0 = int((H - ch) / 2)
    tt = gfx.text_img(p['title'], TF(c), 38 * u, fill=ACC(c)) if p['title'] else None
    lines = [gfx.multiline(gfx.wrap(x, BF(c), 32 * u, cw - 150 * u), BF(c), 32 * u, spacing=1.15) for x in items]

    def draw(t, d, w, h):
        im = blank(w, h); a = clamp(t / 0.3) * clamp((d - t) / 0.35)
        gfx.place(im, panel(w, h, 24 * u), w / 2, h / 2, alpha=a)
        if tt:
            gfx.place(im, tt, 36 * u, 26 * u, alpha=a, anchor='topleft')
        T = s + t
        dr = ImageDraw.Draw(im)
        for i, ln in enumerate(lines):
            k = spring(clamp((T - ts[i]) / 0.35), 0.15)
            if k <= 0:
                continue
            y = head + i * rh + rh / 2
            done = i + 1 < len(ts) and T >= ts[i + 1]
            r = 26 * u; cx = 60 * u
            dr.ellipse([cx - r, y - r, cx + r, y + r], fill=rgba('#34C759' if done else ACC(c), a))
            if done:
                gfx.place(im, gfx.check_icon(int(2 * r), '#34C759'), cx, y, alpha=a)
            else:
                gfx.place(im, gfx.text_img(str(i + 1), 'inter-extrabold', 30 * u, fill='#111111'), cx, y, alpha=a)
            gfx.place(im, ln, 110 * u, y, scale=max(0.01, min(1, k)), alpha=a * clamp(k * 2), anchor='left')
        return im
    return composite(c.video, [region_layer(c, s, e, x0, y0, cw, ch, draw, glass=[(0, 0, cw, ch, 24 * u)], name='checklist')], c.out)


@skill('070', 'croll-persistent-chapter-progress-bar', cat='long-form', roll='C-roll', stage=83,
       purpose='A sleek progress bar along the top or bottom for the whole video, split into chapter segments, filling as the video plays with '
               'the current chapter name shown.',
       use='Long-form (10+ min) with chapters: viewers see where they are and what is next (retention).',
       skip='Short videos; reels.',
       params={'chapters': ('', 'chapters.json or "0:Intro|74:Grip|..." (default <work>/chapters.json)'), 'position': ('top', 'top or bottom'),
               'color': ('', 'fill colour'), 'label': (True, 'show current chapter name')},
       triggers=['progress bar', 'chapter bar', 'timeline bar'], example='Apply skill 070 with position=bottom')
def progress_bar(c, p):
    ch = load_chapters(c, p['chapters'])
    W, H, u = c.info['w'], c.info['h'], U(c)
    D = c.info['duration']
    acc = p['color'] or ACC(c)
    bh = int(10 * u); lh = int(60 * u)
    rh = bh + lh
    y0 = int(18 * u) if p['position'] == 'top' else int(H - rh - 18 * u)
    starts = [t for t, _ in ch] + [D]
    labels = {}

    def draw(t, d, w, h):
        im = blank(w, h); dr = ImageDraw.Draw(im)
        by = 0 if p['position'] == 'top' else h - bh
        m = 30 * u; L = w - 2 * m
        for i in range(len(ch)):
            a0 = m + L * starts[i] / D + (3 if i else 0); a1 = m + L * starts[i + 1] / D - 3
            dr.rounded_rectangle([a0, by, a1, by + bh], radius=bh // 2, fill=(255, 255, 255, 70))
            fill = clamp((t - starts[i]) / max(starts[i + 1] - starts[i], 1e-3))
            if fill > 0:
                dr.rounded_rectangle([a0, by, a0 + (a1 - a0) * fill, by + bh], radius=bh // 2, fill=rgba(acc))
        if p['label']:
            cur = max(i for i in range(len(ch)) if starts[i] <= t + 1e-6) if t >= starts[0] else 0
            if cur not in labels:
                labels[cur] = gfx.shadow(gfx.text_img(f'{cur + 1:02d}  {ch[cur][1].upper()}', BF(c, 'inter-bold'), 26 * u, fill='#FFFFFF'),
                                         radius=4, offset=(0, 2), color=(0, 0, 0, 160))
            ly = by + bh + lh / 2 if p['position'] == 'top' else by - lh / 2
            gfx.place(im, labels[cur], m + labels[cur].width / 2 - 10, ly)
        return im
    return composite(c.video, [region_layer(c, 0, D, 0, y0, W, rh, draw, name='progress', fps=min(10, c.info['fps']))], c.out)


@skill('071', 'croll-key-takeaway-summary-box', cat='long-form', roll='C-roll', stage=80,
       purpose='Frosted-glass "Key takeaways" card at the end of a chapter: title + 2-4 bullets fading in one after another.',
       use='End of each chapter / the outro of educational videos.',
       skip='Mid-sentence; keep it on screen at least 1 s per bullet.',
       params={'items': ('Protein timing matters less than total|Aim for 1.6 g/kg/day|Spread over 3-5 meals', 'bullets with |'),
               'title': ('KEY TAKEAWAYS', 'title'), 'start': ('', 'start (default: 8 s before the end)'), 'dur': (7.0, 'length')},
       triggers=['summary card', 'key takeaways', 'recap box'], example='Apply skill 071 with start=word:recap')
def takeaway(c, p):
    st = resolve_time(p['start'], c.words, max(0, c.info['duration'] - float(p['dur']) - 1))
    s, e = st, min(st + float(p['dur']), c.info['duration'])
    W, H, u = c.info['w'], c.info['h'], U(c)
    items = as_list(p['items'])
    cw = int(min(W * 0.5, 900 * u))
    lines = [gfx.multiline(gfx.wrap('•  ' + x, BF(c), 34 * u, cw - 100 * u), BF(c), 34 * u, spacing=1.2) for x in items]
    ch = int(130 * u + sum(l.height + 26 * u for l in lines) + 30 * u)
    x0, y0 = int((W - cw) / 2), int((H - ch) / 2)
    tt = gfx.text_img(p['title'], TF(c), 40 * u, fill=ACC(c), tracking=int(3 * u))

    def draw(t, d, w, h):
        im = blank(w, h); a = clamp(t / 0.35) * clamp((d - t) / 0.4)
        gfx.place(im, gfx.glass_card(w, h, 30 * u, tint=(16, 16, 22, 120)), w / 2, h / 2, alpha=a)
        gfx.place(im, tt, w / 2, 64 * u, alpha=a)
        y = 130 * u
        for i, ln in enumerate(lines):
            k = ease_out_cubic(clamp((t - 0.5 - i * 0.6) / 0.5))
            gfx.place(im, ln, 50 * u + (1 - k) * 30 * u, y, alpha=a * k, anchor='topleft')
            y += ln.height + 26 * u
        return im
    return composite(c.video, [region_layer(c, s, e, x0, y0, cw, ch, draw, glass=[(0, 0, cw, ch, 30 * u)], name='takeaway')], c.out)


@skill('072', 'croll-quote-callout-frame', cat='long-form', roll='C-roll', stage=80,
       purpose='Stylised quote card: oversized quotation marks, the quote in an elegant serif typed in phrase by phrase, and the attribution.',
       use='Quoting experts, books, comments, your own key line.',
       skip='Long quotes (> 25 words).',
       params={'quote': ('Discipline is choosing between what you want now and what you want most.', 'the quote'), 'by': ('— Abraham Lincoln (attributed)', 'attribution'),
               'start': (1.0, 'start'), 'dur': (6.0, 'length'), 'accent': ('', 'quote-mark colour')},
       triggers=['quote card', 'quote on screen', 'callout quote'], example='Apply skill 072 with quote="..." by="— Andrew Huberman"')
def quote(c, p):
    s, e = window(c, p, float(p['dur']))
    W, H, u = c.info['w'], c.info['h'], U(c)
    acc = p['accent'] or ACC(c)
    cw = int(min(W * 0.62, 1100 * u))
    lines = gfx.wrap(p['quote'], 'playfair-italic', 50 * u, cw - 160 * u)
    limgs = [gfx.text_img(l, 'playfair-italic', 50 * u, fill='#FFFFFF') for l in lines]
    by = gfx.text_img(p['by'], 'inter-semibold', 28 * u, fill=(255, 255, 255, 190))
    ch = int(150 * u + len(limgs) * 66 * u + 90 * u)
    x0, y0 = int((W - cw) / 2), int((H - ch) / 2)
    qm = gfx.text_img('“', 'playfair', 220 * u, fill=acc)

    def draw(t, d, w, h):
        im = blank(w, h); a = clamp(t / 0.3) * clamp((d - t) / 0.4)
        gfx.place(im, panel(w, h, 30 * u, tint=(10, 10, 14, 215)), w / 2, h / 2, alpha=a)
        gfx.place(im, qm, 90 * u, 70 * u, scale=0.6 + 0.4 * ease_out_back(clamp(t / 0.5)), alpha=a)
        for i, li in enumerate(limgs):
            k = ease_out_cubic(clamp((t - 0.3 - i * 0.5) / 0.6))
            gfx.place(im, li, w / 2, 150 * u + i * 66 * u + (1 - k) * 18 * u, alpha=a * k)
        gfx.place(im, by, w - 70 * u - by.width / 2, h - 55 * u, alpha=a * clamp((t - 0.6 - len(limgs) * 0.5) / 0.4))
        return im
    return composite(c.video, [region_layer(c, s, e, x0, y0, cw, ch, draw, name='quote')], c.out)


@skill('073', 'croll-hand-drawn-circle-arrow', cat='long-form', roll='C-roll', stage=81,
       purpose='Marker doodle that draws itself: a rough circle around a detail and/or an arrow pointing at it, in red or yellow, with an optional label.',
       use='Pointing at a detail in a screenshot, product, form fault, number on screen.',
       skip='Pointing at faces (never cover the face).',
       params={'target': ('0.5,0.5,0.2,0.15', 'area to circle: x,y,w,h as fractions (x,y = centre)'), 'mode': ('both', 'circle, arrow or both'),
               'color': ('#FF3B30', 'marker colour'), 'label': ('', 'small label near the arrow tail'), 'start': (1.0, 'start (s/word)'), 'dur': (3.5, 'length')},
       triggers=['circle it', 'draw arrow', 'point at', 'hand drawn circle'], example='Apply skill 073 with target=0.7,0.3,0.15,0.1 color=#FFE600 label=HERE')
def doodle(c, p):
    s, e = window(c, p, float(p['dur']))
    W, H, u = c.info['w'], c.info['h'], U(c)
    x, y, w_, h_ = [float(v) for v in p['target'].split(',')]
    cx, cy, rx, ry = x * W, y * H, w_ * W / 2 * 1.15, h_ * H / 2 * 1.25
    ell = gfx.hand_ellipse(cx, cy, rx, ry)
    tail = (cx - rx * 1.9 if cx > W / 2 else cx + rx * 1.9, cy + ry * 1.7 if cy < H / 2 else cy - ry * 1.7)
    tip = (cx + (tail[0] - cx) * 0.15 + (rx if tail[0] > cx else -rx) * 0.8, cy + (tail[1] - cy) * 0.2 + (ry if tail[1] > cy else -ry) * 0.7)
    arrow = gfx.bezier(tail, ((tail[0] + tip[0]) / 2, min(tail[1], tip[1]) - 60 * u), tip, 40)
    lab = gfx.text_img(p['label'], 'anton', 46 * u, fill=p['color'], stroke=3, stroke_fill='#000') if p['label'] else None
    col = p['color']; lw = 7 * u

    def draw(t, d):
        im = gfx.canvas(W, H)
        a = clamp((d - t) / 0.3)
        if p['mode'] in ('circle', 'both'):
            gfx.draw_path(im, gfx.partial_path(ell, ease_in_out(clamp(t / 0.6))), col, lw)
        if p['mode'] in ('arrow', 'both'):
            k = ease_out_cubic(clamp((t - (0.45 if p['mode'] == 'both' else 0)) / 0.45))
            if k > 0:
                gfx.draw_path(im, gfx.partial_path(arrow, k), col, lw, head=k > 0.98)
            if lab is not None:
                gfx.place(im, lab, tail[0], tail[1] + (40 * u if tail[1] > cy else -40 * u), alpha=clamp((t - 0.8) / 0.3))
        if a < 1:
            im.putalpha(im.split()[-1].point(lambda v: int(v * a)))
        return im
    return composite(c.video, [Layer(s, e, draw, name='doodle')], c.out)


@skill('074', 'croll-countdown-timer-overlay', cat='long-form', roll='C-roll', stage=82,
       purpose='Clean digital countdown (e.g. 60 s rest) with a shrinking progress ring, turning red for the last 3 seconds; optional soft end chime.',
       use='Rest intervals, follow-along workouts, challenges, timed tasks.',
       skip='When the countdown is not real time (edited footage) unless that is fine for the viewer.',
       params={'seconds': (30, 'countdown length'), 'start': (1.0, 'start'), 'corner': ('top-right', 'top-right, top-left, center'),
               'label': ('REST', 'label under the digits'), 'chime': (True, 'soft ding at zero')},
       triggers=['countdown', 'rest timer', 'timer overlay'], example='Apply skill 074 with seconds=60 label=PLANK')
def countdown(c, p):
    s = resolve_time(p['start'], c.words, 1.0); n = int(p['seconds'])
    e = min(s + n + 0.6, c.info['duration'])
    W, H, u = c.info['w'], c.info['h'], U(c)
    R = int(130 * u)
    pos = {'top-right': (W - R * 2 - 60 * u, 50 * u), 'top-left': (60 * u, 50 * u), 'center': ((W - R * 2) / 2, (H - R * 2) / 2)}[p['corner']]
    lab = gfx.text_img(p['label'], 'inter-bold', 24 * u, fill=(255, 255, 255, 200), tracking=int(3 * u))

    def draw(t, d, w, h):
        im = blank(w, h)
        rem = max(0.0, n - t)
        col = '#FF3B30' if rem <= 3 else ACC(c, '#34C759')
        dr = ImageDraw.Draw(im); dr.ellipse([6, 6, w - 6, h - 6], fill=(10, 10, 14, 190))
        gfx.place(im, gfx.ring(w - 20, rem / n, col, width=12 * u), w / 2, h / 2)
        txt = f'{int(math.ceil(rem)) // 60}:{int(math.ceil(rem)) % 60:02d}'
        pulse = 1 + 0.08 * max(0, 1 - (t % 1) / 0.25) if rem <= 3 else 1
        gfx.place(im, gfx.text_img(txt, 'jetbrains-mono', 64 * u, fill='#FFFFFF'), w / 2, h / 2 - 10 * u, scale=pulse)
        gfx.place(im, lab, w / 2, h / 2 + 50 * u)
        return im
    out = composite(c.video, [region_layer(c, s, e, pos[0], pos[1], R * 2, R * 2, draw, name='countdown')],
                    c.out if not p['chime'] else tmp_path(c.video, 'cd.mp4'))
    if p['chime']:
        return A.mix_sfx(out, [(s + n, 'ding')], c.out, sfx_db=-20)
    return out


@skill('075', 'croll-subscribe-bell-reminder-sleek', cat='long-form', roll='C-roll', stage=82, words='optional',
       purpose='Small corner pill with a ringing bell and a "Subscribe" button that flips to "Subscribed" exactly when you say "subscribe".',
       use='Verbal CTAs ("subscribe for part 2"); once or twice per video.',
       skip='In the first 30 s of the video or over important on-screen content.',
       params={'at': ('', 'time or word (default: first time you say "subscribe")'), 'dur': (4.0, 'length'), 'color': ('#FF0033', 'button colour'),
               'corner': ('bottom-right', 'bottom-right or bottom-left')},
       triggers=['subscribe animation', 'subscribe button', 'bell icon'], example='Apply skill 075 with at=word:subscribe')
def subscribe(c, p):
    try:
        s = resolve_time(p['at'] or 'word:subscribe', c.words)
    except SkillError:
        s = max(1.0, c.info['duration'] * 0.15)
    e = min(s + float(p['dur']), c.info['duration'])
    W, H, u = c.info['w'], c.info['h'], U(c)
    bw, bh = int(460 * u), int(104 * u)
    x0 = int(W - bw - 50 * u) if p['corner'] == 'bottom-right' else int(50 * u); y0 = int(H - bh - 60 * u)
    t1 = gfx.text_img('SUBSCRIBE', 'inter-extrabold', 32 * u, fill='#FFFFFF'); t2 = gfx.text_img('SUBSCRIBED', 'inter-extrabold', 32 * u, fill='#DDDDDD')

    def bell(sz, ang):
        im = Image.new('RGBA', (sz, sz), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.pieslice([sz * .18, sz * .12, sz * .82, sz * .9], 180, 360, fill=(255, 255, 255, 255))
        d.rectangle([sz * .18, sz * .5, sz * .82, sz * .72], fill=(255, 255, 255, 255))
        d.rounded_rectangle([sz * .1, sz * .68, sz * .9, sz * .78], radius=4, fill=(255, 255, 255, 255))
        d.ellipse([sz * .42, sz * .78, sz * .58, sz * .94], fill=(255, 255, 255, 255))
        return im.rotate(ang, resample=Image.BICUBIC)

    def draw(t, d, w, h):
        im = blank(w, h); a = ease_out_back(clamp(t / 0.4)) if t < 0.4 else 1
        a = min(a, clamp((d - t) / 0.3))
        gfx.place(im, gfx.rounded(w - 4, h - 4, h / 2, (12, 12, 14, 220)), w / 2, h / 2, alpha=clamp(a))
        flipped = t > 1.2
        btn = gfx.rounded(w * 0.62, h * 0.66, h * 0.33, '#3A3A3C' if flipped else p['color'])
        gfx.place(im, btn, w * 0.62, h / 2, alpha=clamp(a), scale=1 - 0.06 * max(0, 1 - abs(t - 1.2) / 0.12))
        gfx.place(im, t2 if flipped else t1, w * 0.62, h / 2, alpha=clamp(a))
        ang = 18 * math.sin(t * 22) * max(0, 1 - abs(t - 1.5) / 0.6) if t > 0.9 else 0
        gfx.place(im, bell(int(h * 0.6), ang), h * 0.6, h / 2, alpha=clamp(a))
        return im
    return composite(c.video, [region_layer(c, s, e, x0, y0, bw, bh, draw, name='subscribe')], c.out)


@skill('076', 'croll-social-handle-corner-bug', cat='long-form', roll='C-roll', stage=84,
       purpose='Subtle translucent @handle pill in a corner for the whole video (or a window), so clips stay credited when reshared.',
       use='All published videos; especially ones likely to be clipped.',
       skip='When the platform UI already sits in that corner.',
       params={'handle': ('@yourhandle', 'your handle'), 'corner': ('top-right', 'top-right, top-left, bottom-right, bottom-left'), 'opacity': (0.6, '0-1'),
               'start': (0.0, 'start'), 'end': ('', 'end (default: end of video)')},
       triggers=['watermark', 'handle', 'corner bug', 'logo'], example='Apply skill 076 with handle=@sangramfit')
def handle_bug(c, p):
    W, H, u = c.info['w'], c.info['h'], U(c)
    s = resolve_time(p['start'], c.words, 0.0); e = resolve_time(p['end'], c.words, c.info['duration'])
    tx = gfx.text_img(p['handle'], 'inter-semibold', 28 * u, fill='#FFFFFF')
    bw, bh = int(tx.width + 50 * u), int(56 * u)
    m = int(36 * u)
    x0 = W - bw - m if 'right' in p['corner'] else m; y0 = m if 'top' in p['corner'] else H - bh - m
    img = gfx.rounded(bw, bh, bh / 2, (0, 0, 0, 110)); img.alpha_composite(tx, (int((bw - tx.width) / 2), int((bh - tx.height) / 2)))
    op = float(p['opacity'])
    return composite(c.video, [region_layer(c, s, e, x0, y0, bw, bh, lambda t, d, w, h: gfx.place(blank(w, h), img, w / 2, h / 2,
                                                                                                    alpha=op * clamp(t / 0.5) * clamp((d - t) / 0.5)),
                                            name='bug', fps=5)], c.out)


@skill('077', 'croll-timeline-era-scrubber', cat='long-form', roll='C-roll', stage=80,
       purpose='Horizontal timeline from one year to another (e.g. 1990 -> 2026) with ticks; a glowing playhead slides along and labelled events pop up.',
       use='History of a brand/car/fitness trend, "how it changed", personal journeys.',
       skip='Fewer than 2 events.',
       params={'from_year': (1990, 'start year'), 'to_year': (2026, 'end year'), 'events': ('1990::Dial-up|2007::iPhone|2016::Jio|2026::Today', 'year::label joined with |'),
               'start': (1.0, 'start'), 'dur': (7.0, 'length')},
       triggers=['timeline', 'years slider', 'history timeline'], example='Apply skill 077 with from_year=2000 to_year=2025 events=2000::A|2025::B')
def era(c, p):
    s, e = window(c, p, float(p['dur']))
    W, H, u = c.info['w'], c.info['h'], U(c)
    y0, y1 = int(p['from_year']), int(p['to_year'])
    evs = [(int(a), b) for a, b in (x.split('::') for x in as_list(p['events']) if '::' in x)]
    rw, rh = int(W * 0.86), int(260 * u)
    x0, yy0 = int((W - rw) / 2), int(H - rh - 70 * u)
    acc = ACC(c, '#FFB020')

    def draw(t, d, w, h):
        im = blank(w, h); a = clamp(t / 0.3) * clamp((d - t) / 0.35)
        gfx.place(im, panel(w, h, 24 * u, tint=(8, 8, 12, 190)), w / 2, h / 2, alpha=a)
        dr = ImageDraw.Draw(im)
        L, Rr, ly = 60 * u, w - 60 * u, h * 0.62
        dr.line([(L, ly), (Rr, ly)], fill=(255, 255, 255, int(120 * a)), width=int(3 * u))
        step = 1 if y1 - y0 <= 20 else 5 if y1 - y0 <= 60 else 10
        for yr in range(y0, y1 + 1):
            x = L + (Rr - L) * (yr - y0) / max(y1 - y0, 1)
            big = yr % step == 0
            dr.line([(x, ly - (14 if big else 6) * u), (x, ly + (14 if big else 6) * u)], fill=(255, 255, 255, int((160 if big else 70) * a)), width=2)
            if big:
                gfx.place(im, gfx.text_img(str(yr), 'jetbrains-mono', 20 * u, fill=(255, 255, 255, 150)), x, ly + 36 * u, alpha=a)
        k = ease_in_out(clamp((t - 0.4) / (d - 1.2)))
        cur = y0 + (y1 - y0) * k
        px = L + (Rr - L) * k
        glow = blank(w, h); ImageDraw.Draw(glow).ellipse([px - 18 * u, ly - 18 * u, px + 18 * u, ly + 18 * u], fill=rgba(acc))
        im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(10 * u)))
        dr.ellipse([px - 9 * u, ly - 9 * u, px + 9 * u, ly + 9 * u], fill=(255, 255, 255, 255))
        gfx.place(im, gfx.text_img(str(int(cur)), 'inter-extrabold', 56 * u, fill=acc), px, ly - 120 * u, alpha=a)
        for yr, lab in evs:
            if cur >= yr:
                x = L + (Rr - L) * (yr - y0) / max(y1 - y0, 1)
                kk = clamp((cur - yr) / max((y1 - y0) * 0.06, 0.5))
                gfx.place(im, gfx.text_img(lab, BF(c), 26 * u, fill='#FFFFFF'), x, ly - 50 * u, alpha=a * kk)
        return im
    return composite(c.video, [region_layer(c, s, e, x0, yy0, rw, rh, draw, name='era')], c.out)


@skill('078', 'croll-end-screen-outro-layout', cat='long-form', roll='C-roll', stage=84,
       purpose='YouTube end-screen layout for the last 20 s: the video blurs behind a title, two video slots (Next Video, Playlist) and a subscribe '
               'circle, placed where YouTube\'s end-screen elements go, so you can drop the real elements on top in YouTube Studio.',
       use='Every long-form outro.',
       skip='Reels/shorts (no end screens).',
       params={'dur': (20.0, 'length (YouTube max 20 s)'), 'title': ('WATCH NEXT', 'heading'), 'next_img': ('', 'thumbnail for the next video slot (optional)'),
               'playlist_img': ('', 'thumbnail for the playlist slot (optional)'), 'accent': ('', 'accent colour')},
       triggers=['end screen', 'outro', 'watch next'], example='Apply skill 078 with next_img=thumb.jpg')
def end_screen(c, p):
    D = c.info['duration']; d0 = min(float(p['dur']), D)
    s = D - d0
    W, H, u = c.info['w'], c.info['h'], U(c)
    acc = p['accent'] or ACC(c)
    sw, sh = int(W * 0.36), int(W * 0.36 * 9 / 16)
    slots = [(W * 0.08, H * 0.33, 'NEXT VIDEO', p['next_img']), (W * 0.56, H * 0.33, 'PLAYLIST', p['playlist_img'])]
    imgs = []
    for x, y, lab, f in slots:
        if f and os.path.exists(f):
            im = Image.open(f).convert('RGBA').resize((sw, sh))
            m = Image.new('L', (sw, sh), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, sw - 1, sh - 1], radius=int(18 * u), fill=255); im.putalpha(m)
        else:
            im = gfx.rounded(sw, sh, 18 * u, (255, 255, 255, 30), outline=(255, 255, 255, 140), width=3)
            im.alpha_composite(gfx.text_img(lab, 'inter-bold', 34 * u, fill='#FFFFFF'), (int(sw / 2 - 110 * u), int(sh / 2 - 22 * u)))
        imgs.append(gfx.shadow(im, radius=int(20 * u), offset=(0, int(10 * u)), color=(0, 0, 0, 150)))
    ttl = gfx.text_img(p['title'], TF(c), 64 * u, fill='#FFFFFF', tracking=int(6 * u))
    R = int(H * 0.12)

    def draw(t, d):
        im = gfx.canvas(W, H)
        a = clamp(t / 0.6)
        im.alpha_composite(Image.new('RGBA', (W, H), (6, 6, 10, int(120 * a))))
        gfx.place(im, ttl, W / 2, H * 0.17, alpha=a)
        ImageDraw.Draw(im).rectangle([W / 2 - 70 * u, H * 0.23, W / 2 + 70 * u, H * 0.23 + 5 * u], fill=rgba(acc, a))
        for i, ((x, y, lab, _), im2) in enumerate(zip(slots, imgs)):
            k = ease_out_back(clamp((t - 0.3 - i * 0.2) / 0.6), 1.1)
            gfx.place(im, im2, x + sw / 2, y + sh / 2 + (1 - k) * 60 * u, alpha=a * clamp(k))
        k = ease_out_back(clamp((t - 0.8) / 0.6))
        cx, cy = W / 2, H * 0.83
        dr = ImageDraw.Draw(im)
        dr.ellipse([cx - R * k, cy - R * k, cx + R * k, cy + R * k], outline=(255, 255, 255, int(220 * a)), width=int(5 * u))
        gfx.place(im, gfx.text_img('SUBSCRIBE', 'inter-bold', 24 * u, fill='#FFFFFF'), cx, cy + R + 30 * u, alpha=a * clamp(k))
        return im
    return composite(c.video, [Layer(s, D, draw, glass=[(0, 0, W, H, 0)], blur=28, name='endscreen')], c.out)


# ============================================================ Long-form captions, titles & typography (079-090)

@skill('079', 'caption-youtube-clean-srt-generator', cat='long-form', roll='graphics', stage=86, words='required', output='file',
       purpose='Standard closed-caption files (.srt + .vtt): readable 2-line cues, max ~42 characters per line, never overlapping, timed to speech.',
       use='Every YouTube long-form upload (Studio > Subtitles): searchable, viewer can switch them off, no re-render.',
       skip='Platforms without caption upload (burn captions instead: 080).',
       params={'max_chars': (42, 'characters per line'), 'lines': (2, 'lines per cue')},
       triggers=['srt', 'subtitle file', 'closed captions', 'vtt'], example='Apply skill 079 with max_chars=37')
def srt_files(c, p):
    from .captions import srt
    txt = srt(c.words, int(p['max_chars']), int(p['lines']))
    base = os.path.splitext(c.video)[0]
    open(base + '.srt', 'w', encoding='utf-8').write(txt)
    vtt = 'WEBVTT\n\n' + re.sub(r'(\d\d:\d\d:\d\d),(\d\d\d)', r'\1.\2', re.sub(r'^\d+\n', '', txt, flags=re.M))
    open(base + '.vtt', 'w', encoding='utf-8').write(vtt)
    c.log(f'{txt.count("-->")} cues -> {base}.srt / .vtt')
    return base + '.srt'


def ass_burn(c, p, style, **extra):
    from .captions import ass_captions, burn_ass
    opts = {k: v for k, v in p.items() if v not in ('', None)}
    opts.update(extra)
    return burn_ass(c.video, ass_captions(c.video, c.words, style, opts), c.out, f'cap_{style}')


CAP = {'font': ('', 'font (default: theme / Inter Bold; Poppins for Devanagari)'), 'size': (1.0, 'text size multiplier'),
       'y': (92.0, 'caption baseline, % from the top')}


@skill('080', 'caption-youtube-burned-translucent-box', cat='long-form', roll='graphics', stage=85, words='required',
       purpose='Burned-in captions in clean white text inside a ~60% dark rounded box, bottom centre: readable on any background.',
       use='Long-form for platforms without CC upload, or when you want captions always on.',
       skip='When you upload an SRT (079) instead.',
       params=dict(CAP, box_alpha=(0.6, 'box darkness 0-1'), radius=(14, 'box corner radius px')),
       triggers=['burn captions', 'subtitles with box', 'captions with background'], example='Apply skill 080 with box_alpha=0.7')
def cap_box(c, p):
    from .captions import ASS, group_lines, line_times, ass_font_name, c_ass, esc, burn_ass
    W, H = c.info['w'], c.info['h']; u = U(c)
    fnt = p['font'] or BF(c, 'inter-bold')
    size = 50 * u * float(p['size'])
    fam = ass_font_name(fnt)
    a = ASS(W, H)
    a.style('S', fam, size, outline='#000000', outline_w=0, shadow_w=0, mv=int(H * (100 - float(p['y'])) / 100))
    a.style('B', fam, size, primary='#000000', outline_w=0, shadow_w=0, align=7, mv=0)
    f = font(fnt, size)
    lines = group_lines(c.words, 42, 9)
    alpha = int(255 * (1 - float(p['box_alpha'])))
    r = int(p['radius'] * u) or 1
    for L, (s, e) in zip(lines, line_times(lines)):
        txt = ' '.join(w['w'] for w in L)
        tw = f.getlength(txt) * 1.0 + 44 * u; th = size * 1.35
        x0 = (W - tw) / 2; yb = H * float(p['y']) / 100; y0 = yb - th + 6 * u
        x1, y1 = x0 + tw, y0 + th
        path = (f'm {x0 + r:.0f} {y0:.0f} l {x1 - r:.0f} {y0:.0f} b {x1:.0f} {y0:.0f} {x1:.0f} {y0:.0f} {x1:.0f} {y0 + r:.0f} '
                f'l {x1:.0f} {y1 - r:.0f} b {x1:.0f} {y1:.0f} {x1:.0f} {y1:.0f} {x1 - r:.0f} {y1:.0f} l {x0 + r:.0f} {y1:.0f} '
                f'b {x0:.0f} {y1:.0f} {x0:.0f} {y1:.0f} {x0:.0f} {y1 - r:.0f} l {x0:.0f} {y0 + r:.0f} b {x0:.0f} {y0:.0f} {x0:.0f} {y0:.0f} {x0 + r:.0f} {y0:.0f}')
        a.add(s, e, f'{{\\pos(0,0)\\an7\\p1\\c&H000000&\\1a&H{alpha:02X}&\\fad(60,60)}}{path}', 'B', layer=0)
        a.add(s, e, '{\\fad(60,60)}' + esc(txt), 'S', layer=1)
    return burn_ass(c.video, a.text(), c.out, 'cap_box')


@skill('081', 'caption-bilingual-hinglish-dual-stack', cat='long-form', roll='graphics', stage=85, words='required',
       purpose='Two stacked caption lines: top line (English, or Roman Hinglish) and bottom line (Hindi Devanagari / Hinglish) in a second colour. '
               'Give Claude-written translations in cues.json for a true English line.',
       use='Bilingual audiences, Hindi videos you want English viewers to follow.',
       skip='Fast reels (two lines are too much to read).',
       params=dict(CAP, cues=('', 'cues.json [{s,e,top,bottom}] with translations (optional)'), color2=('#FFE08A', 'bottom line colour')),
       triggers=['bilingual captions', 'english and hindi subtitles', 'dual subtitles'], example='Apply skill 081 with cues=cues.json')
def cap_bilingual(c, p):
    cues = json.load(open(p['cues'], encoding='utf-8')) if p['cues'] else None
    return ass_burn(c, p, 'bilingual', cues=cues)


@skill('082', 'caption-speaker-color-coded', cat='long-form', roll='graphics', stage=85, words='required',
       purpose='Each speaker\'s captions in their own subtle colour (and optional name prefix), from the speaker labels of skill 012.',
       use='Podcasts, interviews, two-person conversations.',
       skip='Solo videos.',
       params=dict(CAP, colors=('#FFFFFF|#FFE08A|#9FD8FF|#B8F5C8', 'colours per speaker with |'), names=('', 'names per speaker with | (optional prefix)')),
       triggers=['speaker colors', 'podcast captions', 'who is talking captions'], example='Apply skill 082 with names=Host|Guest')
def cap_speaker(c, p):
    names = {str(i + 1): n for i, n in enumerate(as_list(p['names']))} if p['names'] else None
    return ass_burn(c, p, 'speaker', names=names)


@skill('083', 'caption-keyword-bold-accent', cat='long-form', roll='graphics', stage=85, words='required',
       purpose='Clean captions where key numbers and nouns are coloured in your accent (auto-picked: numbers, your keywords, else the longest word).',
       use='Educational long-form: numbers and key terms pop without being loud.',
       skip='When every line already has a graphic.',
       params=dict(CAP, hl=('#FFD23F', 'accent colour'), keywords=('', 'extra keywords to always highlight, comma-separated')),
       triggers=['highlight keywords', 'accent captions', 'colour numbers in captions'], example='Apply skill 083 with hl=#00E5FF keywords=protein,creatine')
def cap_keyword(c, p):
    return ass_burn(c, p, 'keyword')


def title_layer(c, s, e, draw_fn):
    W, H = c.info['w'], c.info['h']
    return Layer(s, e, draw_fn, glass=[(0, 0, W, H, 0)], blur=26, name='title')


@skill('084', 'title-cinematic-full-screen-opener', cat='long-form', roll='graphics', stage=84,
       purpose='Cinematic opener: the footage blurs and darkens while a wide-tracked uppercase title breathes in (letter spacing tightening), '
               'with a thin rule and a subtitle.',
       use='Video intros after the hook, documentary-style chapters, travel films.',
       skip='Fast reels (use 085/107 hooks).',
       params={'title': ('THE PROTEIN MYTH', 'title'), 'subtitle': ('What 20 studies actually say', 'subtitle ("" = none)'), 'start': (0.0, 'start (s/word)'),
               'dur': (4.0, 'length'), 'font': ('', 'title font (default theme / Montserrat)')},
       triggers=['cinematic title', 'intro title', 'opening title'], example='Apply skill 084 with title="GOA ROAD TRIP" start=3')
def title_cine(c, p):
    s, e = window(c, p, float(p['dur']), 0.0)
    W, H, u = c.info['w'], c.info['h'], U(c)
    fnt = p['font'] or TF(c)
    sub = gfx.text_img(p['subtitle'], 'instrument-serif-italic', 44 * u, fill=(255, 255, 255, 220)) if p['subtitle'] else None
    cache = {}

    def draw(t, d):
        im = gfx.canvas(W, H)
        a = clamp(t / 0.6) * clamp((d - t) / 0.6)
        im.alpha_composite(Image.new('RGBA', (W, H), (0, 0, 0, int(110 * a))))
        k = ease_out_cubic(clamp(t / (d * 0.9)))
        tr = int((40 - 26 * k) * u)
        if tr not in cache:
            cache[tr] = gfx.text_img(p['title'].upper(), fnt, 96 * u, fill='#FFFFFF', tracking=tr)
        ti = cache[tr]
        gfx.place(im, ti, W / 2, H * 0.47, alpha=a, scale=min(1, W * 0.88 / ti.width))
        rw = 160 * u * ease_out_cubic(clamp((t - 0.4) / 0.8))
        ImageDraw.Draw(im).rectangle([W / 2 - rw, H * 0.56, W / 2 + rw, H * 0.56 + 2 * u], fill=(255, 255, 255, int(200 * a)))
        if sub is not None:
            gfx.place(im, sub, W / 2, H * 0.62, alpha=a * clamp((t - 0.7) / 0.6))
        return im
    return composite(c.video, [title_layer(c, s, e, draw)], c.out)


@skill('085', 'title-kinetic-stomp-opener', cat='long-form', roll='graphics', stage=84,
       purpose='Bold word-by-word intro title: each word slams onto the screen on a beat (from the music, or every ~0.35 s) with a scale stomp and '
               'camera shake.',
       use='High-energy intros, hype segments, gym/car videos.',
       skip='Calm or serious topics.',
       params={'text': ('NO MORE FAKE GAINS', 'words of the title'), 'start': (0.0, 'start'), 'music': ('', 'music to sync stomps to (optional)'),
               'interval': (0.35, 'seconds between words if no music'), 'color': ('#FFFFFF', 'text colour'), 'accent': ('#FF3B30', 'last word colour')},
       triggers=['stomp title', 'kinetic intro', 'beat synced title'], example='Apply skill 085 with text="BUILD BIGGER LATS" music=beat.mp3')
def title_stomp(c, p):
    s = resolve_time(p['start'], c.words, 0.0)
    words = p['text'].split()
    if p['music']:
        _, grid = A.beats(p['music'])
        ts = [s + g for g in grid[:len(words)]]
    else:
        ts = [s + i * float(p['interval']) for i in range(len(words))]
    e = ts[-1] + 1.4
    W, H, u = c.info['w'], c.info['h'], U(c)
    imgs = [gfx.text_img(w_.upper(), 'anton', 210 * u, fill=p['accent'] if i == len(words) - 1 else p['color']) for i, w_ in enumerate(words)]
    lines, cur, cw = [], [], 0
    for i, im_ in enumerate(imgs):
        if cur and cw + im_.width > W * 0.86:
            lines.append(cur); cur, cw = [], 0
        cur.append(i); cw += im_.width + 30 * u
    lines.append(cur)
    pos = {}
    lh = 220 * u
    y = H / 2 - lh * (len(lines) - 1) / 2
    for L in lines:
        tw = sum(imgs[i].width for i in L) + 30 * u * (len(L) - 1); x = W / 2 - tw / 2
        for i in L:
            pos[i] = (x + imgs[i].width / 2, y); x += imgs[i].width + 30 * u
        y += lh

    def draw(t, d):
        im = gfx.canvas(W, H)
        T = s + t
        a = clamp((d - t) / 0.3)
        im.alpha_composite(Image.new('RGBA', (W, H), (0, 0, 0, int(150 * a))))
        last = max([i for i in range(len(ts)) if ts[i] <= T], default=-1)
        sh = 0
        if last >= 0:
            q = T - ts[last]; sh = 14 * u * max(0, 1 - q / 0.18) * math.sin(q * 90)
        for i in range(len(words)):
            q = T - ts[i]
            if q < 0:
                continue
            sc = 1 + 0.9 * (1 - ease_out_cubic(clamp(q / 0.12)))
            gfx.place(im, imgs[i], pos[i][0] + sh, pos[i][1] + sh * 0.6, scale=sc, alpha=a * clamp(q / 0.04))
        return im
    out = composite(c.video, [title_layer(c, s, e, draw)], tmp_path(c.video, 'stomp.mp4'))
    return A.mix_sfx(out, [(t, 'stamp') for t in ts], c.out, sfx_db=-22)


@skill('086', 'title-location-time-stamp', cat='long-form', roll='graphics', stage=82,
       purpose='Minimal location/time stamp like "HYDERABAD • 06:00 AM": a thin line draws, then the text types in with wide tracking, bottom-left.',
       use='Vlogs, travel, day-in-the-life, establishing shots.',
       skip='Studio talking heads.',
       params={'text': ('HYDERABAD • 06:00 AM', 'stamp text'), 'start': (0.5, 'start'), 'dur': (3.5, 'length'), 'corner': ('bottom-left', 'bottom-left or top-left')},
       triggers=['location stamp', 'time stamp', 'place name'], example='Apply skill 086 with text="MANALI • 5,200 FT"')
def loc_stamp(c, p):
    s, e = window(c, p, float(p['dur']), 0.5)
    W, H, u = c.info['w'], c.info['h'], U(c)
    txt = p['text']
    rw, rh = int(W * 0.6), int(110 * u)
    x0 = int(70 * u); y0 = int(H - rh - 80 * u) if p['corner'] == 'bottom-left' else int(80 * u)
    cache = {}

    def draw(t, d, w, h):
        im = blank(w, h); a = clamp((d - t) / 0.4)
        lk = ease_out_cubic(clamp(t / 0.4))
        ImageDraw.Draw(im).rectangle([0, h * 0.25, 70 * u * lk, h * 0.25 + 3 * u], fill=(255, 255, 255, int(255 * a)))
        n = int(len(txt) * clamp((t - 0.3) / 0.9))
        if n not in cache:
            cache[n] = gfx.shadow(gfx.text_img(txt[:n] or ' ', 'montserrat', 34 * u, fill='#FFFFFF', tracking=int(8 * u)), radius=4, offset=(0, 2),
                                  color=(0, 0, 0, 150))
        gfx.place(im, cache[n], 0, h * 0.62, alpha=a, anchor='left')
        return im
    return composite(c.video, [region_layer(c, s, e, x0, y0, rw, rh, draw, name='locstamp')], c.out)


@skill('087', 'title-chapter-corner-tag', cat='long-form', roll='graphics', stage=84,
       purpose='A small persistent pill in the top-left corner showing the current chapter name, sliding to the new name at each chapter start.',
       use='Long tutorials/explainers so viewers who skip around know where they are.',
       skip='When 070 already shows chapter names.',
       params={'chapters': ('', 'chapters.json or "0:Intro|74:Grip|..."'), 'corner': ('top-left', 'top-left or top-right'), 'accent': ('', 'number colour')},
       triggers=['chapter tag', 'section label', 'corner chapter'], example='Apply skill 087 with corner=top-right')
def chapter_tag(c, p):
    ch = load_chapters(c, p['chapters'])
    W, H, u = c.info['w'], c.info['h'], U(c)
    acc = p['accent'] or ACC(c)
    pills = []
    for i, (_, ttl) in enumerate(ch):
        n = gfx.text_img(f'{i + 1:02d}', 'inter-extrabold', 26 * u, fill=acc); t_ = gfx.text_img(ttl.upper(), 'inter-bold', 26 * u, fill='#FFFFFF')
        bw, bh = int(n.width + t_.width + 60 * u), int(58 * u)
        im = gfx.rounded(bw, bh, bh / 2, (0, 0, 0, 150)); im.alpha_composite(n, (int(20 * u), int((bh - n.height) / 2)))
        im.alpha_composite(t_, (int(30 * u + n.width), int((bh - t_.height) / 2)))
        pills.append(im)
    rw = int(max(p_.width for p_ in pills) + 20 * u); rh = int(70 * u)
    x0 = int(40 * u) if p['corner'] == 'top-left' else int(W - rw - 40 * u)
    starts = [t for t, _ in ch]

    def draw(t, d, w, h):
        im = blank(w, h)
        i = max([k for k, s_ in enumerate(starts) if s_ <= t], default=0)
        q = t - starts[i]
        k = ease_out_cubic(clamp(q / 0.4))
        gfx.place(im, pills[i], pills[i].width / 2 - (1 - k) * 40 * u, h / 2, alpha=k)
        return im
    return composite(c.video, [region_layer(c, 0, c.info['duration'], x0, int(36 * u), rw, rh, draw, name='chaptag', fps=15)], c.out)


FONT_SYSTEMS = {
    '088': ('modern-editorial', {'title_font': 'montserrat', 'body_font': 'inter', 'accent': '#FFD23F',
                                 'rules': 'Titles Montserrat Bold, tracking +2-6%, max 6 words. Body/captions Inter Regular/SemiBold 40-54 px at 1080p. One accent colour.'}),
    '089': ('automotive-tech', {'title_font': 'rajdhani', 'body_font': 'jetbrains-mono', 'accent': '#00E5FF',
                                'rules': 'Titles Rajdhani Bold uppercase, tight tracking. Numbers/specs JetBrains Mono. Cyan accent, dark glass panels, thin 2 px lines.'}),
    '090': ('luxury-serif-contrast', {'title_font': 'playfair', 'body_font': 'inter', 'accent': '#D4AF37',
                                      'rules': 'Titles Playfair Display (mix roman + italic), generous spacing. Body Inter Light/Regular (Helvetica Neue substitute). Gold accent, lots of negative space.'}),
}


def font_system(c, p, sid):
    name, th = FONT_SYSTEMS[sid]
    th = dict(th)
    if p.get('accent'):
        th['accent'] = p['accent']
    json.dump(th, open(os.path.join(c.work, 'theme.json'), 'w'), indent=1)
    W, H = 1920, 1080
    im = Image.new('RGBA', (W, H), (14, 14, 18, 255))
    gfx.place(im, gfx.text_img(name.replace('-', ' ').upper(), th['title_font'], 110, fill='#FFFFFF', tracking=8), W / 2, 260)
    gfx.place(im, gfx.text_img('Title · ' + th['title_font'], th['title_font'], 64, fill=th['accent']), W / 2, 450)
    gfx.place(im, gfx.text_img('Body text · ' + th['body_font'] + ' · 0123456789', th['body_font'], 48, fill='#DDDDDD'), W / 2, 560)
    for i, line in enumerate(gfx.wrap(th['rules'], th['body_font'], 34, 1500)):
        gfx.place(im, gfx.text_img(line, th['body_font'], 34, fill=(200, 200, 205, 255)), W / 2, 700 + i * 50)
    out = os.path.join(c.work, f'font_system_{name}.png')
    im.convert('RGB').save(out)
    c.log(f'theme.json written to {c.work}: graphics skills now default to {th["title_font"]} / {th["body_font"]}, accent {th["accent"]}')
    return out


FS_PARAMS = {'accent': ('', 'override the accent colour')}


@skill('088', 'font-system-modern-editorial', cat='long-form', roll='graphics', stage=1, output='file',
       purpose='Sets the typography for this video to Montserrat Bold titles + Inter body (clean, modern, editorial): writes theme.json that every '
               'graphics/caption skill then uses, and a specimen PNG.',
       use='Education, fitness, business channels. Run before graphics skills.',
       skip='When a brand font is mandatory (pass font= per skill).',
       params=dict(FS_PARAMS), triggers=['modern fonts', 'editorial typography', 'montserrat inter'], example='Apply skill 088 with accent=#FF5A5F')
def fs_modern(c, p):
    return font_system(c, p, '088')


@skill('089', 'font-system-automotive-tech', cat='long-form', roll='graphics', stage=1, output='file',
       purpose='Sets the typography to Rajdhani Bold titles + JetBrains Mono numbers with a cyan accent (motorsport/tech HUD feel) via theme.json.',
       use='Car reviews, EVs, gadgets, telemetry-heavy videos (pairs with 051).',
       skip='Soft lifestyle content.',
       params=dict(FS_PARAMS), triggers=['tech fonts', 'automotive typography', 'car fonts'], example='Apply skill 089')
def fs_auto(c, p):
    return font_system(c, p, '089')


@skill('090', 'font-system-luxury-serif-contrast', cat='long-form', roll='graphics', stage=1, output='file',
       purpose='Sets the typography to Playfair Display titles + Inter body (Helvetica Neue substitute) with a gold accent: premium, editorial contrast.',
       use='Luxury cars, watches, fashion, travel films, premium brand deals.',
       skip='High-energy gym/hype edits.',
       params=dict(FS_PARAMS), triggers=['luxury fonts', 'serif typography', 'premium look'], example='Apply skill 090 with accent=#C9A227')
def fs_lux(c, p):
    return font_system(c, p, '090')
