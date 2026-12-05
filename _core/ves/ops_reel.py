"""Skills 091-150: short-form vertical reels (9:16) captions, hooks, layouts, motion graphics, sound, grades, fonts and covers."""
import json, math, os, re, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps
from .registry import skill
from .common import (run, probe, SkillError, tmp_path, as_list, as_bool, rgba, darker, lighter, clamp, lerp, ease_out_cubic,
                     ease_in_out, ease_out_back, spring, resolve_time, save_words, theme, words_between)
from .media import (ffmpeg_filter, Layer, composite, process_window, read_frames, frame_at, X264, AAC, FrameWriter, concat_files)
from . import gfx, audio as A
from .camera import apply_zoom, zoom_expr, focus_expr
from .ops_long import (U, window, times_list, region_layer, blank, panel, count_text, two_videos, _cut_times, _fit, IMG_EXT,
                       FONT_SYSTEMS, font_system)

TF = lambda c, d='anton': theme(c.work).get('title_font') or d   # noqa: E731
BF = lambda c, d='poppins': theme(c.work).get('body_font') or d  # noqa: E731
ACC = lambda c, d='#FFD23F': theme(c.work).get('accent') or d  # noqa: E731

# Instagram / TikTok UI overlap on a 1080x1920 reel (fractions of the frame): keep text out of these.
SAFE = {'top': 0.12, 'bottom': 0.20, 'right': 0.13, 'left': 0.04}


def _is_emoji(ch):
    o = ord(ch)
    return o >= 0x1F000 or 0x2600 <= o <= 0x27BF


def _text_with_emoji(text, fnt, size, fill):
    """Text image where emoji characters are drawn in colour (skipped if no emoji font)."""
    parts, cur = [], ''
    for ch in text:
        if _is_emoji(ch) or ch == '\ufe0f':
            if cur:
                parts.append(gfx.text_img(cur, fnt, size, fill=fill)); cur = ''
            if ch != '\ufe0f':
                em = gfx.emoji_img(ch, int(size * 1.05))
                if em is not None:
                    parts.append(em)
        else:
            cur += ch
    if cur:
        parts.append(gfx.text_img(cur, fnt, size, fill=fill))
    w = sum(p.width for p in parts) + 4 * len(parts); h = max(p.height for p in parts)
    out = Image.new('RGBA', (int(w), int(h)), (0, 0, 0, 0)); x = 0
    for p in parts:
        out.alpha_composite(p, (int(x), int((h - p.height) / 2))); x += p.width + 4
    return out


def _sfx_then(c, tmp, events, sfx_db=-20.0, enabled=True):
    """Finish a video skill: optionally mix SFX events into tmp -> c.out."""
    if enabled and events:
        return A.mix_sfx(tmp, events, c.out, sfx_db=sfx_db, user_dir=os.path.join(c.work, 'sfx'))
    shutil.move(tmp, c.out)
    return c.out


def _vis_frac(c):
    return c.info['h'] > c.info['w']


# ============================================================ Reel captions (091-106)

CAP = {'font': ('', 'font (default per style; theme caption_font if set by 147-149)'), 'size': (1.0, 'text size multiplier'),
       'y': ('', 'vertical position, % from the top (default: theme caption_y from 105, else ~73%)'),
       'hl': ('', 'highlight colour (default per style)'), 'keywords': ('', 'extra words to highlight, comma separated'),
       'max_words': ('', 'words per line (default 2-4)'), 'upper': ('', 'force UPPERCASE (true/false)')}


def _cap_opts(c, p):
    th = theme(c.work)
    o = {k: v for k, v in p.items() if v not in ('', None)}
    if 'font' not in o and th.get('caption_font'):
        o['font'] = th['caption_font']
    if 'y' not in o and th.get('caption_y'):
        o['y'] = th['caption_y']
    if 'upper' in o:
        o['upper'] = as_bool(o['upper'])
    return o


def pil_caps(c, p, style):
    from .captions import PilCaptions
    if not c.words:
        raise SkillError('Captions need words: run 009 (or 010 for Hinglish) first')
    layers = PilCaptions(c.video, c.words, style, _cap_opts(c, p)).layers()
    c.log(f'{len(layers)} caption lines')
    return composite(c.video, layers, c.out)


def ass_caps(c, p, style):
    from .captions import ass_captions, burn_ass
    if not c.words:
        raise SkillError('Captions need words: run 009 (or 010 for Hinglish) first')
    return burn_ass(c.video, ass_captions(c.video, c.words, style, _cap_opts(c, p)), c.out, f'cap_{style}')


def _cap_skill(id_, slug, style, engine, purpose, use, skip, triggers, example, extra=None):
    params = dict(CAP, **(extra or {}))

    @skill(id_, slug, cat='reel', roll='captions', stage=86, words='required', purpose=purpose, use=use, skip=skip,
           params=params, triggers=triggers, example=example, deps=['ffmpeg', 'Pillow'] + (['libass'] if engine == 'ass' else []))
    def fn(c, p):
        return (pil_caps if engine == 'pil' else ass_caps)(c, p, style)
    fn.__name__ = 'cap_' + style.replace('-', '_')
    return fn


_cap_skill('091', 'caption-3d-extruded-pop', 'extrude', 'pil',
           'Chunky 3D extruded words (white face, dark side, thick outline) that spring in word-by-word on the voice; keywords flip to yellow.',
           'Default high-energy reel captions: fitness, Hinglish talking reels, tips.', 'Calm/luxury content (use 106/149).',
           ['3d captions', 'extruded captions', 'pop captions'], 'Apply skill 091 with hl=#FFCD28 size=1.1')
_cap_skill('092', 'caption-3d-perspective-tilt-track', 'tilt', 'pil',
           'Extruded 3D captions on a tilted plane that drifts with the speaker\'s face, so the words feel placed in the scene.',
           'Walk-and-talk, handheld selfie reels, when you want depth.', 'Locked-off tripod shots with a lot of text (harder to read).',
           ['tilted captions', 'perspective captions', 'tracking captions'], 'Apply skill 092')
_cap_skill('093', 'caption-3d-metallic-gold-bevel', 'metallic', 'pil',
           'Big 1-2 word metallic gold captions with bevel, sheen sweep and depth: premium "money" look.',
           'Luxury, money, car and achievement reels; short punchy lines.', 'Long sentences (metallic needs 1-2 words per line).',
           ['gold captions', 'metallic text', 'luxury captions'], 'Apply skill 093 with hl=#E5C07B')
_cap_skill('094', 'caption-bg-jumping-pill-highlight', 'pill', 'pil',
           'White words with a coloured rounded pill that jumps to whichever word is being spoken.',
           'Clean creator style, education, tips, podcasts clips.', 'Very fast speech (>4 words/s the pill jitters: raise max_words).',
           ['pill captions', 'highlight box', 'active word box'], 'Apply skill 094 with hl=#7C3AED')
_cap_skill('095', 'caption-bg-frosted-glass-capsule', 'glass', 'pil',
           'Each line sits on a frosted-glass capsule that blurs the video behind it, active word in the accent colour.',
           'Busy or bright backgrounds, aesthetic/lifestyle reels.', 'Dark minimal footage (a plain style reads better).',
           ['glass captions', 'frosted captions', 'blur box captions'], 'Apply skill 095')
_cap_skill('096', 'caption-bg-neon-glow-aura', 'neon', 'pil',
           'Uppercase words with a neon glow aura in the accent colour on the active word.',
           'Night shots, gym, gaming, music, dark footage.', 'Bright daylight footage (glow disappears).',
           ['neon captions', 'glow captions'], 'Apply skill 096 with hl=#39FF14')
_cap_skill('097', 'caption-bg-brush-stroke-paint', 'brush', 'pil',
           'Keywords get a hand-painted brush stroke swiped behind them as they are spoken.',
           'Lifestyle, food, travel, creative reels.', 'Corporate/serious topics.',
           ['brush captions', 'paint stroke', 'marker highlight'], 'Apply skill 097 with hl=#FFE600')
_cap_skill('098', 'caption-bg-tape-strip-label', 'tape', 'pil',
           'Keywords printed on a slightly rotated strip of yellow tape (label-maker look); other words plain uppercase.',
           'DIY, hacks, lists, "rules" reels.', 'Emotional/storytelling content.',
           ['tape captions', 'label captions', 'sticker captions'], 'Apply skill 098 with hl=#FFD60A')
_cap_skill('099', 'caption-hormozi-high-contrast-punch', 'hormozi', 'ass',
           'Hormozi-style: heavy uppercase, 1-3 words at a time, thick black outline, keywords in yellow/green, slight pop on each line.',
           'Business, motivation, advice reels; maximum retention.', 'Aesthetic/calm content.',
           ['hormozi captions', 'alex hormozi', 'bold captions'], 'Apply skill 099 with hl=#00FF66')
_cap_skill('100', 'caption-karaoke-smooth-color-wipe', 'karaoke', 'ass',
           'Karaoke wipe: each word fills from white to the accent colour exactly as it is spoken (libass \\kf).',
           'Songs, rhythmic speech, slow explainer reels.', 'Very fast talkers (fill is too quick to see).',
           ['karaoke captions', 'color fill captions', 'wipe captions'], 'Apply skill 100 with hl=#FF4FD8')
_cap_skill('101', 'caption-elastic-overshoot-bounce', 'bounce', 'ass',
           'Each word scales in with an elastic overshoot (120% -> 95% -> 100%) as it is spoken.',
           'Fun, playful, kids, food reels.', 'Serious/news content.',
           ['bounce captions', 'elastic captions', 'springy text'], 'Apply skill 101')
_cap_skill('102', 'caption-typewriter-snap-reveal', 'typewriter', 'ass',
           'Letters snap on one by one with a block cursor, timed to each word.',
           'Story-time, tech, mystery, "here is what happened" reels.', 'Fast hooks (reveal is slower to read).',
           ['typewriter captions', 'typing text'], 'Apply skill 102')
_cap_skill('103', 'caption-dual-font-serif-emphasis', 'dual-font', 'ass',
           'Clean sans words with keywords swapped to an italic serif (Instrument Serif) for an editorial emphasis.',
           'Aesthetic, fashion, wellness, premium creator reels.', 'Hype content (use 091/099).',
           ['serif emphasis', 'two font captions', 'editorial captions'], 'Apply skill 103 with keywords=protein,sleep')
_cap_skill('104', 'caption-3d-emoji-pop-injector', 'emoji', 'pil',
           '3D extruded captions that pop a matching emoji above keywords (fire, money, protein, gym, sleep...).',
           'Casual, Gen-Z, food, fitness reels.', 'Serious/corporate topics.',
           ['emoji captions', 'captions with emoji'], 'Apply skill 104')
_cap_skill('106', 'caption-whisper-minimal-lowercase', 'whisper', 'ass',
           'Small, soft, lowercase captions with gentle fades: the quiet aesthetic look.',
           'Vlogs, ASMR, aesthetic, "day in my life".', 'Hooks that must grab attention.',
           ['minimal captions', 'lowercase captions', 'aesthetic captions'], 'Apply skill 106 with size=0.85')


@skill('105', 'caption-instagram-safe-zone-guard', cat='reel', roll='captions', stage=2, output='file', words='optional',
       purpose='Finds the best caption height for this reel: inside Instagram/TikTok safe zones (top bar, bottom caption/handle, right-side buttons) '
               'and away from the face. Saves it to theme.json so every caption/graphic skill uses it, and writes a guide PNG.',
       use='Every reel, before the caption skills (it runs first automatically in a recipe).',
       skip='16:9 videos.',
       params={'band': ('auto', 'auto, upper, middle or lower'), 'at': ('', 'frame time for the guide image (default middle)')},
       triggers=['safe zone', 'instagram safe area', 'caption position', 'ui overlap'], example='Apply skill 105')
def safe_zone(c, p):
    from .vision import track_faces
    W, H = c.info['w'], c.info['h']
    ts, tr, _ = track_faces(c.video, 0, None, 1.0)
    faces = [f for f in tr if f]
    fy0 = min(f[1] - f[3] / 2 for f in faces) if faces else 0.18
    fy1 = max(f[1] + f[3] / 2 for f in faces) if faces else 0.42
    lo, hi = SAFE['top'] + 0.03, 1 - SAFE['bottom'] - 0.03
    cands = {'upper': 0.24, 'middle': 0.52, 'lower': 0.70}
    if p['band'] != 'auto':
        y = cands.get(p['band'], 0.70)
    else:
        # lowest band (most natural) that does not overlap the face (+ margin)
        y = next((v for v in (0.72, 0.66, 0.60, 0.30, 0.24) if not (fy0 - 0.06 <= v <= fy1 + 0.06)), 0.72)
    y = clamp(y, lo, hi)
    th_path = os.path.join(c.work, 'theme.json')
    th = theme(c.work)
    th.update({'caption_y': round(y * 100, 1), 'safe': SAFE})
    json.dump(th, open(th_path, 'w'), indent=1)
    t = resolve_time(p['at'], c.words, c.info['duration'] / 2)
    im = Image.fromarray(frame_at(c.video, t)).convert('RGBA')
    ov = gfx.canvas(W, H); d = ImageDraw.Draw(ov)
    red = (255, 40, 60, 90)
    d.rectangle([0, 0, W, H * SAFE['top']], fill=red)
    d.rectangle([0, H * (1 - SAFE['bottom']), W, H], fill=red)
    d.rectangle([W * (1 - SAFE['right']), H * 0.45, W, H * (1 - SAFE['bottom'])], fill=red)
    if faces:
        d.rectangle([W * 0.2, H * fy0, W * 0.8, H * fy1], outline=(255, 210, 0, 230), width=6)
    d.rectangle([W * 0.06, H * y - 70, W * (1 - SAFE['right']), H * y + 70], outline=(40, 255, 120, 255), width=8)
    gfx.place(ov, gfx.text_img('CAPTIONS HERE', 'anton', 64, fill='#28FF78', stroke=4), W / 2, H * y)
    im.alpha_composite(ov)
    out = os.path.join(c.work, 'safe_zone_guide.png')
    im.convert('RGB').save(out)
    c.log(f'caption_y = {y * 100:.1f}% (face {fy0 * 100:.0f}-{fy1 * 100:.0f}%) saved to theme.json')
    return out


# ============================================================ Reel structure, hooks & layouts (107-120)

@skill('107', 'reel-3sec-whip-zoom-hook', cat='reel', roll='hook', stage=62, words='optional',
       purpose='Opening hook: a fast whip zoom 100% -> 130% on the face, easing back to 105% by 2.5 s, with a whoosh and a bass drop on the hit.',
       use='First 3 seconds of every talking reel; pairs with a bold hook caption.',
       skip='Reels that open on B-roll or text (use 114/117).',
       params={'peak': (1.30, 'peak zoom'), 'settle': (1.05, 'zoom it settles to'), 'hit': (0.25, 'time of the zoom peak (s)'),
               'end': (2.5, 'when the hook ends (s)'), 'sfx': (True, 'whoosh + bass drop'), 'sfx_db': (-18.0, 'SFX level dB')},
       triggers=['hook zoom', 'whip zoom', 'opening zoom', 'first 3 seconds'], example='Apply skill 107 with peak=1.35')
def whip_hook(c, p):
    pk, st, hit, end = float(p['peak']), float(p['settle']), float(p['hit']), float(p['end'])
    win = [(0, hit, 1.0, pk, 'ease-out'), (hit + 1e-3, end, pk, st, 'ease-in-out'), (end + 1e-3, end + 0.35, st, 1.0, 'ease-in-out')]
    tmp = tmp_path(c.video, 'hook.mp4')
    apply_zoom(c, win, out=tmp, extra_vf=f"tmix=frames=3:weights='1 2 1':enable='between(t,0,{hit + 0.08:.2f})'")
    return _sfx_then(c, tmp, [(0.0, 'whoosh'), (hit, 'boom')], float(p['sfx_db']), as_bool(p['sfx']))


@skill('108', 'reel-pattern-interrupt-4sec-engine', cat='reel', roll='hook', stage=63, words='optional',
       purpose='Changes the frame every ~4 s (hard punch-in / punch-out cuts between 100-122%, snapped to sentence starts) with a soft pop, so '
               'the viewer\'s attention resets.',
       use='Talking reels longer than ~12 s with few cuts.', skip='Reels already full of B-roll and graphics.',
       params={'every': (4.0, 'seconds between interrupts'), 'zooms': ('1.0|1.15|1.07|1.22', 'zoom levels cycled'), 'sfx': (True, 'pop on each change'),
               'sfx_db': (-26.0, 'SFX level')},
       triggers=['pattern interrupt', 'keep attention', 'reset attention', 'every 4 seconds'], example='Apply skill 108 with every=3')
def pattern_interrupt(c, p):
    D = c.info['duration']; ev = float(p['every'])
    starts = sorted({round(w['s'], 2) for w in c.words}) if c.words else []
    ts, t = [], ev
    while t < D - 1.0:
        near = [s for s in starts if abs(s - t) < ev * 0.35]
        ts.append(min(near, key=lambda s: abs(s - t)) if near else t)
        t = ts[-1] + ev
    zs = [float(z) for z in as_list(p['zooms'])]
    bounds = [0.0] + ts + [D]
    win = []
    for i, (a, b) in enumerate(zip(bounds, bounds[1:])):
        z = zs[i % len(zs)]
        if abs(z - 1) > 1e-3:
            win.append((a + 1e-3, b - 1e-3, z, z, 'linear'))
    c.log(f'{len(ts)} interrupts')
    tmp = tmp_path(c.video, 'pi.mp4')
    apply_zoom(c, win, out=tmp)
    return _sfx_then(c, tmp, [(t, 'pop') for t in ts], float(p['sfx_db']), as_bool(p['sfx']))


@skill('109', 'reel-seamless-infinite-loop', cat='reel', roll='structure', stage=97, words='optional',
       purpose='Makes the reel loop invisibly: the last moments cross-fade (picture and sound) into the opening frames, so the replay has no '
               'visible jump and watch time counts loops.',
       use='Satisfying clips, B-roll edits, reels whose last line leads back into the first.',
       skip='Reels ending on a CTA/end card.',
       params={'blend': (0.5, 'cross-fade length (s)')},
       triggers=['loop', 'seamless loop', 'infinite loop'], example='Apply skill 109 with blend=0.4')
def seamless_loop(c, p):
    D = c.info['duration']; d = float(p['blend'])
    if D < 4 * d:
        raise SkillError('Video too short to loop with that blend')
    fc = (f"[0:v]split[v1][v2];[v1]trim={d:.3f}:{D:.3f},setpts=PTS-STARTPTS[a];[v2]trim=0:{d:.3f},setpts=PTS-STARTPTS[b];"
          f"[a][b]xfade=transition=fade:duration={d:.3f}:offset={D - 2 * d:.3f},format=yuv420p[v]")
    maps = ['[v]']
    if c.info.get('has_audio'):
        fc += (f";[0:a]asplit[x1][x2];[x1]atrim={d:.3f}:{D:.3f},asetpts=PTS-STARTPTS[aa];[x2]atrim=0:{d:.3f},asetpts=PTS-STARTPTS[ab];"
               f"[aa][ab]acrossfade=d={d:.3f}[a]")
        maps.append('[a]')
    r = ffmpeg_filter(c.video, c.out, filter_complex=fc, maps=maps, audio='enc')
    if c.words:
        c.words_out([dict(w, s=round(w['s'] - d, 3), e=round(w['e'] - d, 3)) for w in c.words if w['s'] >= d])
    return r


def _stack(c, p, top_frac, top_src, bottom_src, focus_bottom='face'):
    W, H = c.info['w'], c.info['h']
    g = int(p.get('gap', 6))
    h1 = int(H * top_frac) // 2 * 2; h2 = (H - h1 - g) // 2 * 2
    other = p['with']
    img = other.lower().endswith(IMG_EXT)
    inp = ('-loop', '1', '-framerate', str(c.info['fps']), '-t', f"{c.info['duration']:.3f}", '-i', other) if img else ('-i', other)

    def fit(idx, src, w, h):
        if src == c.video and focus_bottom == 'face':
            from .vision import track_faces
            ts, tr, _ = track_faces(c.video, 0, None, 0.25)
            fy = focus_expr([(t, f[1]) for t, f in zip(ts, tr) if f], 0.4)
            fx = focus_expr([(t, f[0]) for t, f in zip(ts, tr) if f], 0.5)
            return (f"[{idx}:v]scale={w}:{h}:force_original_aspect_ratio=increase,"
                    f"crop={w}:{h}:x='clip(iw*({fx})-{w}/2,0,iw-{w})':y='clip(ih*({fy})-{h}/2,0,ih-{h})',setsar=1")
        return f"[{idx}:v]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},setsar=1"
    ti, bi = (1, 0) if top_src == 'with' else (0, 1)
    fc = (f"{fit(ti, other if ti == 1 else c.video, W, h1)}[t];{fit(bi, other if bi == 1 else c.video, W, h2)}[b];"
          f"color=c={p.get('divider', '#000000')}:s={W}x{H}:r={c.info['fps']}:d={c.info['duration']:.3f}[bg];"
          f"[bg][t]overlay=0:0:eof_action=repeat[x];[x][b]overlay=0:{h1 + g}:eof_action=repeat,format=yuv420p[v]")
    a = {'first': '[0:a]anull[a]', 'second': '[1:a]anull[a]', 'mix': '[0:a][1:a]amix=inputs=2:duration=first[a]'}[p.get('audio', 'first')]
    if img and p.get('audio') != 'first':
        a = '[0:a]anull[a]'
    return ffmpeg_filter(c.video, c.out, filter_complex=fc + ';' + a, extra_in=[inp], maps=['[v]', '[a]'], audio='enc')


@skill('110', 'reel-split-screen-top-bottom-50-50', cat='reel', roll='layout', stage=63,
       purpose='Vertical split: the other clip on top, you (face-centred) on the bottom, 50/50, thin divider.',
       use='Reacting, comparisons, "watch this" reels, gameplay/satisfying + talking.',
       skip='When the top clip needs full width detail (use 111).',
       params={'with': ('', 'other clip or image (required)'), 'me': ('bottom', 'where you sit: bottom or top'), 'gap': (6, 'divider px'),
               'divider': ('#000000', 'divider colour'), 'audio': ('first', 'first, second or mix')},
       inputs='video + with=other.mp4', triggers=['top bottom split', 'vertical split', 'split screen reel'], example='Apply skill 110 with with=clip.mp4')
def split_tb(c, p):
    if not p['with']:
        raise SkillError('Give the other clip: --set with=clip.mp4')
    return _stack(c, p, 0.5, 'with' if p['me'] == 'bottom' else 'me', 'me')


@skill('111', 'reel-split-screen-70-30-reaction', cat='reel', roll='layout', stage=63,
       purpose='Reaction layout: the content clip fills the top 70%, your face-tracked reaction sits in the bottom 30%.',
       use='Reaction reels, commentary on a clip, duet-style.', skip='When your face is the main content.',
       params={'with': ('', 'content clip/image (required)'), 'gap': (6, 'divider px'), 'divider': ('#000000', 'divider colour'),
               'audio': ('mix', 'first (you), second (content) or mix')},
       inputs='video (your reaction) + with=content.mp4', triggers=['reaction layout', '70 30', 'react to clip'], example='Apply skill 111 with with=clip.mp4 audio=mix')
def split_7030(c, p):
    if not p['with']:
        raise SkillError('Give the content clip: --set with=clip.mp4')
    return _stack(c, p, 0.70, 'with', 'me')


def _bg_source(c, spec):
    """Background for cut-outs: path (image/video), #colour, blur or gradient."""
    W, H = c.info['w'], c.info['h']
    if spec and os.path.exists(spec):
        if spec.lower().endswith(IMG_EXT):
            im = ImageOps.fit(Image.open(spec).convert('RGB'), (W, H))
            arr = np.asarray(im)
            return lambda fr, t: arr
        gen = read_frames(spec, 0, None, size=(W, H)); last = [None]

        def nxt(fr, t):
            try:
                last[0] = next(gen)[1]
            except StopIteration:
                pass
            return last[0] if last[0] is not None else fr
        return nxt
    if spec and spec.startswith('#'):
        arr = np.full((H, W, 3), rgba(spec)[:3], np.uint8)
        return lambda fr, t: arr
    if spec == 'gradient':
        g = np.linspace(0, 1, H)[:, None, None]
        arr = (np.array([255, 80, 120]) * (1 - g) + np.array([60, 40, 160]) * g).astype(np.uint8) * np.ones((1, W, 1), np.uint8)
        return lambda fr, t: arr
    from .vision import cv2
    cv = cv2()
    return lambda fr, t: cv.GaussianBlur(cv.resize(fr, (W // 8, H // 8)), (0, 0), 3).repeat(8, 0).repeat(8, 1)[:H, :W] // 2 + 20


@skill('112', 'reel-green-screen-subject-cutout', cat='reel', roll='layout', stage=57,
       purpose='Cuts you out of the background (AI person segmentation, no green screen needed; or a real chroma key) and places you over a new '
               'background: image, video, colour, gradient or a dark blur.',
       use='Talking over a screenshot/article/video, studio look from a messy room, news-style reels.',
       skip='Fast motion/hair-heavy shots with the AI mode (edges shimmer); use mode=chroma with a real green screen.',
       params={'bg': ('blur', 'background: image/video path, #colour, gradient or blur'), 'mode': ('ai', 'ai or chroma'),
               'key': ('#00FF00', 'chroma colour (mode=chroma)'), 'start': (0.0, 'start'), 'end': ('', 'end (default whole video)'),
               'edge': (0.6, 'edge softness 0-1')},
       triggers=['green screen', 'remove background', 'cutout', 'background replace'], example='Apply skill 112 with bg=screenshot.png')
def cutout(c, p):
    W, H = c.info['w'], c.info['h']
    s = resolve_time(p['start'], c.words, 0.0); e = resolve_time(p['end'], c.words, c.info['duration'])
    if p['mode'] == 'chroma':
        r, g, b = rgba(p['key'])[:3]
        bgp = p['bg'] if p['bg'] and os.path.exists(p['bg']) else None
        if not bgp:
            raise SkillError('chroma mode needs bg=image/video')
        inp = ('-loop', '1', '-t', f"{c.info['duration']:.3f}", '-i', bgp) if bgp.lower().endswith(IMG_EXT) else ('-stream_loop', '-1', '-i', bgp)
        fc = (f"[1:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1[bg];"
              f"[0:v]chromakey=0x{r:02X}{g:02X}{b:02X}:0.12:0.08,despill=green[fg];[bg][fg]overlay=shortest=1,format=yuv420p[v]")
        return ffmpeg_filter(c.video, c.out, filter_complex=fc, extra_in=[inp], maps=['[v]', '0:a?'])
    from .vision import Segmenter, cv2
    seg = Segmenter(); cv = cv2()
    bgf = _bg_source(c, p['bg'])
    k = int(3 + float(p['edge']) * 12) | 1

    def fx(fr, t, tl, d):
        m = seg.mask(fr)
        m = cv.GaussianBlur(m.astype(np.float32), (k, k), 0)[..., None]
        bg = bgf(fr, t)
        return (fr * m + bg * (1 - m)).astype(np.uint8)
    return process_window(c.video, s, e, fx, c.out, 'cutout')


def _sticker(frame, seg, outline=14, color=(255, 255, 255)):
    """Person cut-out of a frame with a thick white sticker outline -> RGBA."""
    from .vision import cv2
    cv = cv2()
    m = (seg.mask(frame) > 0.5).astype(np.uint8) * 255
    ker = cv.getStructuringElement(cv.MORPH_ELLIPSE, (outline * 2 + 1, outline * 2 + 1))
    big = cv.dilate(m, ker)
    H, W = m.shape
    out = np.zeros((H, W, 4), np.uint8)
    out[big > 0, :3] = color; out[..., 3] = big
    sel = m > 0
    out[sel, :3] = frame[sel]
    return Image.fromarray(out, 'RGBA')


@skill('113', 'reel-freeze-frame-white-outline-pop', cat='reel', roll='motion', stage=74, words='optional',
       purpose='Freeze-frame moment: the picture freezes, the background darkens and blurs, and you pop forward as a white-outlined sticker '
               '(with a shutter sound), while your voice keeps going.',
       use='Punchlines, "this is me after...", introducing yourself, reaction beats.', skip='More than 2-3 times per reel.',
       params={'at': ('', 'time or word (required)'), 'dur': (1.2, 'freeze length (s)'), 'outline': (14, 'outline px'), 'label': ('', 'optional text above'),
               'sfx': (True, 'shutter sound')},
       triggers=['freeze frame', 'sticker pop', 'white outline'], example='Apply skill 113 with at=word:me dur=1.5 label="ME IN 2019"')
def freeze_pop(c, p):
    from .vision import Segmenter
    W, H, u = c.info['w'], c.info['h'], U(c)
    t0 = resolve_time(p['at'], c.words, None)
    if t0 is None:
        raise SkillError('Give at=time or at=word:xyz')
    d = float(p['dur'])
    fr = frame_at(c.video, t0)
    st = _sticker(fr, Segmenter(), int(p['outline']))
    bg = Image.fromarray(fr).convert('RGBA').filter(ImageFilter.GaussianBlur(18))
    bg.alpha_composite(Image.new('RGBA', (W, H), (0, 0, 0, 120)))
    lab = gfx.extrude(p['label'].upper(), TF(c), 110 * u, face=ACC(c), side=darker(ACC(c), 0.5)) if p['label'] else None
    shadow = gfx.shadow(st, radius=int(30 * u), offset=(0, int(24 * u)), color=(0, 0, 0, 180))

    def draw(t, dd):
        im = bg.copy()
        k = spring(clamp(t / 0.45))
        sc = 1 + 0.08 * k
        gfx.place(im, shadow, W / 2, H / 2, scale=sc, rotate=-2 * k)
        if lab is not None:
            gfx.place(im, lab, W / 2, H * 0.2, scale=ease_out_back(clamp((t - 0.1) / 0.35)))
        a = 1 - clamp((t - (dd - 0.12)) / 0.12)
        if a < 1:
            im.putalpha(im.split()[-1].point(lambda v: int(v * a)))
        return im
    tmp = tmp_path(c.video, 'freeze.mp4')
    composite(c.video, [Layer(t0, t0 + d, draw, name='freeze', opaque=True)], tmp)
    return _sfx_then(c, tmp, [(t0, 'shutter')], -16, as_bool(p['sfx']))


def _beat_times(c, p, key='music'):
    if p.get('at'):
        return times_list(c, p['at'])
    src = p.get(key) or c.video
    _, grid = A.beats(src)
    if not len(grid):
        raise SkillError('No beats found: pass at=1.2|2.4|... or music=track.mp3')
    return [float(g) for g in grid]


@skill('114', 'reel-beat-drop-flash-frame', cat='reel', roll='motion', stage=76,
       purpose='White flash frames (1-3 frames, fast decay) with a micro zoom bump on beats or on the drop.',
       use='Music-driven edits, transitions, montage drops.', skip='Talking-head sections (distracting), photosensitive audiences (keep it sparse).',
       params={'at': ('', 'times joined with | (default: beats of music= or of this video\'s audio)'), 'music': ('', 'track to detect beats from'),
               'every': (4, 'flash every Nth beat'), 'strength': (0.7, 'flash brightness 0-1'), 'decay': (0.12, 'fade-out time (s)'), 'max': (40, 'max flashes')},
       triggers=['flash on beat', 'beat drop flash', 'white flash'], example='Apply skill 114 with music=track.mp3 every=2')
def beat_flash(c, p):
    ts = _beat_times(c, p)
    if not p['at']:
        ts = ts[::max(1, int(p['every']))]
    ts = [t for t in ts if t < c.info['duration']][:int(p['max'])]
    k = 4.6 / float(p['decay']); s = float(p['strength'])
    terms = '+'.join(f"gte(t,{t:.3f})*exp(-(t-{t:.3f})*{k:.1f})" for t in ts)
    b = f"min(1,{s}*({terms}))"
    win = [(t, t + 0.25, 1.04, 1.0, 'ease-out') for t in ts]
    c.log(f'{len(ts)} flashes')
    return apply_zoom(c, win, focus=(0.5, 0.5), extra_vf=f"eq=brightness='{b}':contrast='1-0.6*{b}':saturation='1-0.8*{b}':eval=frame")


@skill('115', 'reel-impact-camera-shake', cat='reel', roll='motion', stage=76, words='optional',
       purpose='Short decaying camera shake (and a 4% zoom) on impacts: a slammed plate, a punchline, a bass hit.',
       use='Impacts, emphasis words, drops.', skip='Calm content; more than once every few seconds.',
       params={'at': ('', 'times/words joined with | (required)'), 'amount': (18, 'shake in px at 1080p'), 'dur': (0.35, 'shake length (s)'), 'freq': (38, 'shake speed')},
       triggers=['camera shake', 'impact shake', 'screen shake'], example='Apply skill 115 with at=word:boom|7.2')
def shake(c, p):
    ts = times_list(c, p['at'])
    if not ts:
        raise SkillError('Give at=time|word:xyz')
    W, H = c.info['w'], c.info['h']
    amp = float(p['amount']) * U(c); d = float(p['dur']); f = float(p['freq']); k = 5 / d
    env = '+'.join(f"between(t,{t:.3f},{t + d:.3f})*exp(-(t-{t:.3f})*{k:.2f})" for t in ts)
    z = 1.06
    zw = int(W * z) // 2 * 2; zh = int(H * z) // 2 * 2
    vf = (f"scale={zw}:{zh},crop={W}:{H}:x='({zw - W}/2)+{amp:.1f}*({env})*sin(t*{f})':"
          f"y='({zh - H}/2)+{amp:.1f}*({env})*cos(t*{f * 1.3:.1f})'")
    # outside the shakes, show the original framing (no constant 6% crop)
    fc = (f"[0:v]split[o][s];[s]{vf}[sh];[o][sh]overlay=0:0:enable='{'+'.join(f'between(t,{t:.3f},{t + d:.3f})' for t in ts)}',format=yuv420p[v]")
    return ffmpeg_filter(c.video, c.out, filter_complex=fc, maps=['[v]', '0:a?'])


@skill('116', 'reel-velocity-beat-sync-warp', cat='reel', roll='motion', stage=65,
       purpose='Velocity edit: the clip speeds up between beats and slows right on each beat (smooth eased ramps), locked to the music, '
               'with the music as the soundtrack.',
       use='B-roll, car, gym, dance, travel montages with music.', skip='Talking clips (voice gets dropped).',
       params={'music': ('', 'music track (required)'), 'fast': (2.2, 'speed between beats'), 'slow': (0.45, 'speed on the beat'),
               'start': (0.0, 'where to start in the music'), 'dur': ('', 'output length (default: as long as the footage lasts)')},
       triggers=['velocity edit', 'beat sync speed', 'speed ramp to beat'], example='Apply skill 116 with music=beat.mp3 fast=2.5 slow=0.4')
def velocity(c, p):
    from .ops_long import retime
    if not p['music']:
        raise SkillError('Give music=track.mp3')
    _, grid = A.beats(p['music'])
    s0 = float(p['start'])
    grid = [g - s0 for g in grid if g >= s0]
    if len(grid) < 2:
        raise SkillError('Not enough beats in the music')
    fast, slow = float(p['fast']), float(p['slow'])
    gp = np.array(grid)

    def speed(t):
        i = np.searchsorted(gp, t)
        dist = min(abs(t - gp[max(0, i - 1)]), abs(t - gp[min(len(gp) - 1, i)]))
        x = clamp(dist / 0.18)
        return slow + (fast - slow) * (x * x * (3 - 2 * x))
    avg = (fast + slow) / 2
    D = float(p['dur']) if p['dur'] else c.info['duration'] / avg
    tmp = tmp_path(c.video, 'vel.mp4')
    retime(c, c.video, tmp, speed, D, c.info['fps'], blend=True)
    D2 = probe(tmp)['duration']
    run(['ffmpeg', '-y', '-i', tmp, '-ss', f'{s0:.3f}', '-i', p['music'], '-map', '0:v', '-map', '1:a', '-c:v', 'copy'] + AAC +
        ['-af', f'afade=t=out:st={max(0, D2 - 0.4):.3f}:d=0.4', '-t', f'{D2:.3f}', c.out])
    return c.out


@skill('117', 'reel-zoom-through-portal-transition', cat='reel', roll='transition', stage=68,
       purpose='Zoom-through transition: the outgoing shot rushes into a point (a door, a dark area, the lens) with radial blur and the next '
               'shot bursts out of it.',
       use='Location changes, "let me show you" moments, outfit/scene transitions.', skip='Calm content.',
       params={'at': ('', 'cut times joined with | (default: detected cuts)'), 'clips': ('', 'or: clips to join with this transition (a.mp4|b.mp4)'),
               'x': (0.5, 'portal point x (0-1)'), 'y': (0.45, 'portal point y (0-1)'), 'dur': (0.5, 'transition length'), 'sfx': (True, 'whoosh')},
       triggers=['zoom transition', 'portal transition', 'zoom through'], example='Apply skill 117 with at=6.4 x=0.5 y=0.4')
def portal(c, p):
    from .vision import cv2
    cv = cv2()
    src = c.video
    if p['clips']:
        src = tmp_path(c.video, 'portal_join.mp4')
        files = [c.video] + as_list(p['clips'])
        concat_files(files, src)
        ts, acc = [], 0
        for f in files[:-1]:
            acc += probe(f)['duration']; ts.append(acc)
    else:
        ts = _cut_times(c, p)
    d = float(p['dur']); px, py = float(p['x']), float(p['y'])
    cur = src
    for i, t in enumerate(ts):
        def fx(fr, tt, tl, dd, t=t):
            H_, W_ = fr.shape[:2]
            x = (tt - t) / (d / 2)                 # -1..1
            z = 1 + 3.0 * (x + 1) ** 2.2 if x < 0 else 1 + 2.5 * (1 - x) ** 2.2
            acc = np.zeros_like(fr, np.float32); n = 5
            for j in range(n):
                zz = 1 + (z - 1) * (0.75 + 0.25 * (j + 1) / n)
                w2, h2 = max(8, int(W_ / zz)), max(8, int(H_ / zz))
                x0 = int(clamp(px * W_ - w2 / 2, 0, W_ - w2)); y0 = int(clamp(py * H_ - h2 / 2, 0, H_ - h2))
                acc += cv.resize(fr[y0:y0 + h2, x0:x0 + w2], (W_, H_))
            return (acc / n).astype(np.uint8)
        nxt = tmp_path(c.video, f'portal{i}.mp4') if (i < len(ts) - 1 or as_bool(p['sfx'])) else c.out
        process_window(cur, t - d / 2, t + d / 2, fx, nxt, f'portal{i}')
        cur = nxt
    if as_bool(p['sfx']):
        return A.mix_sfx(cur, [(t - d / 2, 'whoosh') for t in ts], c.out, sfx_db=-20)
    return c.out


@skill('118', 'reel-face-lock-center-stabilizer', cat='reel', roll='A-roll', stage=60,
       purpose='Locks your face to the centre of the frame (tracks it every 0.1 s and crops around it with a small zoom), so walk-and-talk and '
               'handheld selfie shots feel steady.',
       use='Handheld/walking selfie reels, gimbal-free vlogs.', skip='Tripod shots (no need), wide shots with several people.',
       params={'zoom': (1.15, 'crop zoom (room to move)'), 'y': (0.40, 'where the face sits vertically (0-1)'), 'smooth': (0.35, 'smoothing 0-1')},
       triggers=['face lock', 'center my face', 'stabilize face', 'face tracking stabilizer'], example='Apply skill 118 with zoom=1.2')
def face_lock(c, p):
    from .vision import track_faces, smooth_track
    W, H = c.info['w'], c.info['h']
    z = float(p['zoom']); fy_t = float(p['y'])
    ts, tr, raw = track_faces(c.video, 0, None, 0.1)
    pts = [(t, f) for t, f in zip(ts, tr) if f]
    if not pts:
        raise SkillError('No face found')
    zw, zh = int(W * z) // 2 * 2, int(H * z) // 2 * 2
    fx = focus_expr([(t, f[0]) for t, f in pts], 0.5)
    fy = focus_expr([(t, f[1]) for t, f in pts], 0.4)
    vf = (f"scale={zw}:{zh},crop={W}:{H}:x='clip(iw*({fx})-{W}/2,0,iw-{W})':y='clip(ih*({fy})-{H}*{fy_t},0,ih-{H})'")
    return ffmpeg_filter(c.video, c.out, vf=vf)


@skill('119', 'reel-broll-overlay-15-percent-opacity-texture', cat='reel', roll='B-roll', stage=58,
       purpose='Lays a texture or B-roll clip over the whole reel at ~15% opacity (screen/overlay blend): film dust, paper, light, or your '
               'own footage for a layered, premium feel. With no file it generates a soft film-dust/grain texture.',
       use='Aesthetic, motivational, edit-heavy reels.', skip='Clean educational content where clarity matters.',
       params={'texture': ('', 'texture/B-roll video or image (default: generated dust)'), 'opacity': (0.15, 'opacity 0-1'),
               'mode': ('screen', 'screen, overlay, softlight or multiply'), 'start': (0.0, 'start'), 'end': ('', 'end')},
       triggers=['texture overlay', 'overlay broll', 'film dust', 'low opacity overlay'], example='Apply skill 119 with texture=dust.mp4 opacity=0.2')
def texture(c, p):
    W, H, D = c.info['w'], c.info['h'], c.info['duration']
    s = resolve_time(p['start'], c.words, 0.0); e = resolve_time(p['end'], c.words, D)
    tx = p['texture']
    if tx and os.path.exists(tx):
        inp = ('-loop', '1', '-t', f'{D:.3f}', '-i', tx) if tx.lower().endswith(IMG_EXT) else ('-stream_loop', '-1', '-t', f'{D:.3f}', '-i', tx)
        src = f"[1:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,fps={c.info['fps']},format=gbrp[tx]"
        extra = [inp]
    else:
        src = (f"nullsrc=s={W // 4}x{H // 4}:r={c.info['fps']}:d={D:.3f},geq=lum='if(lt(random(1),0.0015),255,0)':cb=128:cr=128,"
               f"gblur=sigma=0.6,scale={W}:{H},noise=alls=12:allf=t,format=gbrp[tx]")
        extra = []
    mode = {'softlight': 'softlight', 'overlay': 'overlay', 'multiply': 'multiply'}.get(p['mode'], 'screen')
    fc = (f"{src};[0:v]format=gbrp,split[o][b];[b][tx]blend=all_mode={mode}:all_opacity={float(p['opacity']):.3f}:shortest=1[bl];"
          f"[o][bl]overlay=0:0:enable='between(t,{s:.3f},{e:.3f})',format=yuv420p[v]")
    return ffmpeg_filter(c.video, c.out, filter_complex=fc, extra_in=extra, maps=['[v]', '0:a?'])


@skill('120', 'reel-red-rec-border-urgency-frame', cat='reel', roll='graphics', stage=80,
       purpose='Urgency frame: a pulsing red border, a blinking REC dot, a running timecode and an optional "LIVE"/"BREAKING" tag.',
       use='Urgent news, "stop doing this", exposés, behind-the-scenes, rants.', skip='Calm/aesthetic content.',
       params={'start': (0.0, 'start'), 'end': ('', 'end (default whole video)'), 'tag': ('REC', 'tag text'), 'color': ('#FF2D2D', 'border colour'),
               'width': (14, 'border px')},
       triggers=['red border', 'rec frame', 'urgency', 'breaking'], example='Apply skill 120 with tag="BREAKING"')
def rec_border(c, p):
    W, H, u = c.info['w'], c.info['h'], U(c)
    s = resolve_time(p['start'], c.words, 0.0); e = resolve_time(p['end'], c.words, c.info['duration'])
    col = rgba(p['color']); bw = int(float(p['width']) * u)
    top = H * SAFE['top'] + 20 * u
    tag = gfx.text_img(p['tag'].upper(), 'jetbrains-mono', 44 * u, fill='#FFFFFF', stroke=2)
    digits = {}

    def draw(t, d):
        im = gfx.canvas(W, H); dr = ImageDraw.Draw(im)
        pulse = 0.55 + 0.45 * (0.5 + 0.5 * math.sin(t * 2 * math.pi * 1.2))
        dr.rectangle([0, 0, W - 1, H - 1], outline=col[:3] + (int(255 * pulse),), width=bw)
        inner = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(inner).rectangle([bw, bw, W - bw, H - bw], outline=col[:3] + (int(90 * pulse),), width=int(bw * 1.6))
        im.alpha_composite(inner.filter(ImageFilter.GaussianBlur(bw)))
        x0 = 40 * u
        if int(t * 2) % 2 == 0:
            dr.ellipse([x0, top, x0 + 34 * u, top + 34 * u], fill=col)
        gfx.place(im, tag, x0 + 50 * u, top + 17 * u, anchor='left')
        tc = f'00:{int(t) // 60:02d}:{int(t) % 60:02d}:{int(t * 30) % 30:02d}'
        if tc not in digits:
            digits.clear(); digits[tc] = gfx.text_img(tc, 'jetbrains-mono', 40 * u, fill='#FFFFFF', stroke=2)
        gfx.place(im, digits[tc], W - 40 * u, top + 17 * u, anchor='right')
        return im
    return composite(c.video, [Layer(s, e, draw, name='rec', fps=15)], c.out)


# ============================================================ Motion graphics (121-138)

def _full(c, s, e, draw, name, glass=None, blur=24, fps=None):
    return Layer(s, e, draw, glass=glass, blur=blur, name=name, fps=fps)


@skill('121', 'motion-kinetic-typography-wall', cat='reel', roll='motion', stage=78, words='optional',
       purpose='A wall of big stacked words filling the screen (mixed sizes, alternate weights/colours) that builds line by line in sync with '
               'the voice, over a dimmed background.',
       use='The hook line, a quote, the key message of the reel.', skip='Long stretches (>5 s) or when your face must stay visible.',
       params={'text': ('', 'text (default: the spoken words in the window)'), 'start': ('', 'start (s/word, required)'), 'end': ('', 'end'),
               'dur': (3.5, 'length if no end'), 'dim': (0.75, 'background darkness 0-1'), 'accent': ('', 'accent colour')},
       triggers=['kinetic typography', 'text wall', 'word wall'], example='Apply skill 121 with start=word:stop dur=3')
def type_wall(c, p):
    s, e = window(c, p, float(p['dur']), 0.0)
    W, H, u = c.info['w'], c.info['h'], U(c)
    acc = p['accent'] or ACC(c)
    if p['text']:
        toks = p['text'].split(); n = len(toks)
        times = [s + i * (e - s) * 0.7 / max(1, n) for i in range(n)]
    else:
        ws = words_between(c.words, s, e)
        if not ws:
            raise SkillError('No words in that window: pass text=...')
        toks = [w['w'].strip('.,!?') for w in ws]; times = [w['s'] for w in ws]
    # pack words into lines of ~2-3 words, each line scaled to full width
    lines, cur = [], []
    for i, tk in enumerate(toks):
        cur.append(i)
        if len(cur) >= (1 if len(tk) > 8 else (3 if len(tk) <= 3 else 2)):
            lines.append(cur); cur = []
    if cur:
        lines.append(cur)
    fonts = [TF(c), 'montserrat-black', 'bebas']
    imgs = []
    for li, L in enumerate(lines):
        txt = ' '.join(toks[i] for i in L).upper()
        col = acc if li % 3 == 1 else '#FFFFFF'
        im = gfx.text_img(txt, fonts[li % len(fonts)], 200 * u, fill=col)
        imgs.append(im.resize((int(W * 0.9), max(1, int(im.height * W * 0.9 / im.width)))))
    total = sum(im.height * 0.82 for im in imgs)
    sc = min(1.0, H * 0.72 / total)
    y = H / 2 - total * sc / 2

    pos = []
    for im in imgs:
        pos.append(y + im.height * 0.82 * sc / 2); y += im.height * 0.82 * sc

    def draw(t, d):
        T = s + t
        im = gfx.canvas(W, H)
        a = clamp(t / 0.15) * clamp((d - t) / 0.2)
        im.alpha_composite(Image.new('RGBA', (W, H), (8, 8, 10, int(255 * float(p['dim']) * a))))
        for li, L in enumerate(lines):
            q = T - times[L[0]]
            if q < 0:
                continue
            k = ease_out_back(clamp(q / 0.22))
            gfx.place(im, imgs[li], W / 2, pos[li], scale=sc * (0.6 + 0.4 * k), alpha=a * clamp(q / 0.08))
        return im
    return composite(c.video, [_full(c, s, e, draw, 'wall')], c.out)


def _load_imgs(spec, n_min=1):
    files = [f for f in as_list(spec) if os.path.exists(f)]
    if len(files) < n_min:
        raise SkillError(f'Give {n_min}+ images: images=a.jpg|b.jpg')
    return [Image.open(f).convert('RGB') for f in files]


@skill('122', 'motion-2-5d-photo-parallax-collage', cat='reel', roll='motion', stage=72,
       purpose='Turns still photos into 2.5D parallax shots: the person/subject is cut out and drifts forward while the background moves slower '
               'and zooms, one photo after another (full screen), like a documentary.',
       use='Throwback photos, travel stills, transformation pics, product photos.', skip='Low-res photos (<1000 px).',
       params={'images': ('', 'photos joined with | (required)'), 'start': (0.0, 'start'), 'each': (2.0, 'seconds per photo'), 'depth': (0.06, 'parallax amount')},
       triggers=['parallax', '2.5d photo', 'photo animation', 'ken burns photos'], example='Apply skill 122 with images=a.jpg|b.jpg|c.jpg each=1.8')
def parallax(c, p):
    from .vision import Segmenter, cv2
    seg = Segmenter(); cv = cv2()
    W, H = c.info['w'], c.info['h']
    s = resolve_time(p['start'], c.words, 0.0); each = float(p['each']); dp = float(p['depth'])
    shots = []
    for im in _load_imgs(p['images']):
        big = ImageOps.fit(im, (int(W * 1.25), int(H * 1.25)))
        arr = np.asarray(big)
        m = seg.mask(arr)
        m = cv.GaussianBlur((m > 0.5).astype(np.float32), (9, 9), 0)
        fg = Image.fromarray(np.dstack([arr, (m * 255).astype(np.uint8)]), 'RGBA')
        # background: inpaint the subject roughly so the drift doesn't reveal a hole
        hole = (cv.dilate((m > 0.3).astype(np.uint8), np.ones((25, 25), np.uint8)) * 255)
        small = cv.resize(arr, None, fx=0.25, fy=0.25); hs = cv.resize(hole, None, fx=0.25, fy=0.25)
        bgs = cv.inpaint(small, hs, 5, cv.INPAINT_TELEA)
        bg = Image.fromarray(cv.resize(bgs, (big.width, big.height))).filter(ImageFilter.GaussianBlur(2)).convert('RGBA')
        bg.paste(big.convert('RGBA'), (0, 0), Image.fromarray(255 - hole).filter(ImageFilter.GaussianBlur(8)))
        shots.append((bg, fg))
    layers = []
    for i, (bg, fg) in enumerate(shots):
        t0 = s + i * each

        def draw(t, d, bg=bg, fg=fg, i=i):
            k = t / d
            im = gfx.canvas(W, H)
            sgn = 1 if i % 2 == 0 else -1
            gfx.place(im, bg, W / 2 + sgn * W * dp * 0.4 * (k - 0.5), H / 2, scale=0.82 + 0.03 * k)
            gfx.place(im, fg, W / 2 + sgn * W * dp * 1.2 * (k - 0.5), H / 2, scale=0.82 + 0.03 * k + dp * k)
            if t < 0.12:
                im.putalpha(im.split()[-1].point(lambda v: int(v * t / 0.12)))
            return im
        layers.append(Layer(t0, t0 + each, draw, name=f'px{i}', opaque=True))
    return composite(c.video, layers, c.out)


@skill('123', 'motion-1990-vs-2026-split-collage', cat='reel', roll='motion', stage=72,
       purpose='Then-vs-now split: the "then" photo/clip on top with a faded sepia film look and the "now" on the bottom in full colour, big '
               'year labels counting up, divider wipes in.',
       use='Evolution reels: gyms then vs now, prices, phones, cities, your own transformation.', skip='When the two images do not match in subject.',
       params={'then': ('', 'old image/clip (required)'), 'now': ('', 'new image/clip (default: this video)'), 'then_label': ('1990', 'top label'),
               'now_label': ('2026', 'bottom label'), 'start': (0.0, 'start'), 'dur': (4.0, 'length')},
       triggers=['then vs now', '1990 vs 2026', 'old vs new', 'evolution'], example='Apply skill 123 with then=old.jpg then_label=2005')
def then_now(c, p):
    W, H, u = c.info['w'], c.info['h'], U(c)
    s, e = window(c, p, float(p['dur']), 0.0)
    if not p['then']:
        raise SkillError('Give then=old.jpg')

    def still(path):
        return ImageOps.fit(Image.open(path).convert('RGB'), (W, H // 2)) if path.lower().endswith(IMG_EXT) else \
            ImageOps.fit(Image.fromarray(frame_at(path, min(1.0, probe(path)['duration'] / 2))), (W, H // 2))
    top = still(p['then'])
    top = ImageOps.colorize(ImageOps.grayscale(top), '#2B1D0E', '#F3E3C3').convert('RGBA')
    noise = Image.effect_noise((W, H // 2), 40).convert('L')
    top = Image.blend(top, Image.merge('RGBA', [noise] * 3 + [Image.new('L', noise.size, 255)]), 0.08)
    bot = still(p['now']).convert('RGBA') if p['now'] else None
    lab1 = gfx.text_img(p['then_label'], 'anton', 150 * u, fill='#F3E3C3', stroke=5, stroke_fill='#000')
    lab2 = gfx.text_img(p['now_label'], 'anton', 150 * u, fill='#FFFFFF', stroke=5, stroke_fill='#000')

    def draw(t, d):
        im = gfx.canvas(W, H)
        k = ease_out_cubic(clamp(t / 0.5))
        im.alpha_composite(top, (int(-W * (1 - k)), 0))
        if bot is not None:
            im.alpha_composite(bot, (int(W * (1 - k)), H // 2))
        else:
            ImageDraw.Draw(im).rectangle([0, H // 2, W, H], fill=(0, 0, 0, 0))
        ImageDraw.Draw(im).rectangle([0, H // 2 - 5 * u, W * k, H // 2 + 5 * u], fill=(255, 255, 255, 255))
        sc = ease_out_back(clamp((t - 0.3) / 0.35))
        gfx.place(im, lab1, W / 2, H * 0.25 + 0 * u, scale=sc)
        gfx.place(im, lab2, W / 2, H * 0.75, scale=ease_out_back(clamp((t - 0.6) / 0.35)))
        a = clamp((d - t) / 0.2)
        if a < 1:
            im.putalpha(im.split()[-1].point(lambda v: int(v * a)))
        return im
    if bot is None:
        # live video in the bottom half: draw only the top half + labels as an overlay
        def draw2(t, d):
            im = draw(t, d)
            ImageDraw.Draw(im).rectangle([0, H // 2 + 6 * u, W, H], fill=(0, 0, 0, 0))
            gfx.place(im, lab2, W / 2, H * 0.75, scale=ease_out_back(clamp((t - 0.6) / 0.35)))
            return im
        return composite(c.video, [Layer(s, e, draw2, name='thennow')], c.out)
    return composite(c.video, [Layer(s, e, draw, name='thennow', opaque=True)], c.out)


@skill('124', 'motion-3d-card-flip-myth-fact', cat='reel', roll='motion', stage=78, words='optional',
       purpose='A card shows "MYTH" with the claim, then flips in 3D to "FACT" with the truth (red side -> green side), with a whoosh.',
       use='Myth-busting reels: fitness, nutrition, finance, health.', skip='When the text is longer than ~12 words per side.',
       params={'myth': ('Eating fat makes you fat', 'myth text'), 'fact': ('Excess calories make you fat', 'fact text'), 'start': ('', 'start (s/word)'),
               'flip': ('', 'flip time (s/word; default start+2)'), 'dur': (4.5, 'total length'), 'y': (0.30, 'card centre height 0-1'), 'sfx': (True, 'whoosh on flip')},
       triggers=['myth vs fact', 'card flip', 'myth busting'], example='Apply skill 124 with myth="Carbs are bad" fact="Carbs fuel training" start=word:myth flip=word:actually')
def myth_fact(c, p):
    W, H, u = c.info['w'], c.info['h'], U(c)
    s, e = window(c, p, float(p['dur']), 0.5)
    tf = resolve_time(p['flip'], c.words, s + 2.0)
    cw, ch = int(W * 0.82), int(H * 0.25)

    def face(label, text, col):
        card = gfx.rounded(cw, ch, 36 * u, col)
        lab = gfx.text_img(label, 'anton', 92 * u, fill='#FFFFFF')
        ic = (gfx.cross_icon if label == 'MYTH' else gfx.check_icon)(int(110 * u), color='#FFFFFF', bg=False)
        gfx.place(card, lab, cw / 2 - ic.width * 0.6, ch * 0.24)
        gfx.place(card, ic, cw / 2 + lab.width / 2 + 10 * u, ch * 0.24)
        body = gfx.multiline(gfx.wrap(text, 'poppins', 60 * u, cw * 0.86), 'poppins', 60 * u, fill='#FFFFFF', align='center', spacing=1.1)
        gfx.place(card, body, cw / 2, ch * 0.64, scale=min(1, ch * 0.5 / max(1, body.height)))
        return gfx.shadow(card, radius=int(30 * u), offset=(0, int(18 * u)), color=(0, 0, 0, 160))
    myth = face('MYTH', p['myth'], '#E53935')
    fact = face('FACT', p['fact'], '#1E9E55')
    cy = H * float(p['y'])

    def draw(t, d):
        T = s + t
        im = gfx.canvas(W, H)
        a = clamp((d - t) / 0.25)
        q = (T - tf) / 0.45
        if q < 0:
            k = ease_out_back(clamp(t / 0.35))
            gfx.place(im, myth, W / 2, cy, scale=k, alpha=a)
        else:
            ang = clamp(q) * math.pi
            sx = abs(math.cos(ang))
            img = myth if ang < math.pi / 2 else fact
            if sx > 0.02:
                sq = img.resize((max(2, int(img.width * sx)), int(img.height * (1 + 0.08 * math.sin(ang)))))
                if ang < math.pi:
                    sq = gfx.perspective(sq, tilt_x=0.35 * math.sin(ang) * (1 if ang < math.pi / 2 else -1))
                gfx.place(im, sq, W / 2, cy, alpha=a)
        return im
    tmp = tmp_path(c.video, 'flip.mp4')
    composite(c.video, [Layer(s, e, draw, name='mythfact')], tmp)
    return _sfx_then(c, tmp, [(tf, 'whoosh'), (tf + 0.4, 'pop')], -20, as_bool(p['sfx']))


@skill('125', 'motion-red-cross-green-check-slam', cat='reel', roll='motion', stage=78, words='optional',
       purpose='A big red ✗ or green ✓ slams onto the screen (scale-down impact, tiny shake, stamp sound) to judge what you just said.',
       use='Do/don\'t, right/wrong form, myth/fact verdicts.', skip='More than ~4 per reel.',
       params={'items': ('', 'marks as time:kind joined with |, kind = cross or check (e.g. 2.1:cross|6.4:check or word:wrong:cross)'),
               'dur': (1.1, 'seconds on screen'), 'size': (0.42, 'mark size (fraction of width)'), 'x': (0.5, 'centre x'), 'y': (0.35, 'centre y'), 'sfx': (True, 'stamp sound')},
       triggers=['red cross', 'green tick', 'check mark', 'wrong right'], example='Apply skill 125 with items=word:wrong:cross|word:right:check')
def cross_check(c, p):
    W, H, u = c.info['w'], c.info['h'], U(c)
    marks = []
    for it in as_list(p['items']):
        tm, kind = it.rsplit(':', 1)
        t = resolve_time(tm, c.words, None)
        if t is None:
            raise SkillError(f'Could not place "{it}"')
        marks.append((t, kind.strip().lower()))
    if not marks:
        raise SkillError('Give items=2.1:cross|6.4:check')
    sz = int(W * float(p['size']))
    icons = {'cross': gfx.shadow(gfx.cross_icon(sz), radius=int(24 * u), offset=(0, int(14 * u))),
             'check': gfx.shadow(gfx.check_icon(sz), radius=int(24 * u), offset=(0, int(14 * u)))}
    d = float(p['dur']); layers = []
    for i, (t0, kind) in enumerate(marks):
        ic = icons['check' if kind.startswith(('ch', 'ti', 'ok', 'ri')) else 'cross']

        def draw(t, dd, ic=ic):
            im = gfx.canvas(W, H)
            k = clamp(t / 0.14)
            sc = 2.2 - 1.2 * ease_out_cubic(k)
            sh = 10 * u * max(0, 1 - (t - 0.14) / 0.2) * math.sin(t * 80) if t > 0.14 else 0
            gfx.place(im, ic, W * float(p['x']) + sh, H * float(p['y']) + sh * 0.5, scale=sc, alpha=clamp(t / 0.06) * clamp((dd - t) / 0.18),
                      rotate=-8 * (1 - k))
            return im
        layers.append(Layer(t0, t0 + d, draw, name=f'mark{i}'))
    tmp = tmp_path(c.video, 'marks.mp4')
    composite(c.video, layers, tmp)
    return _sfx_then(c, tmp, [(t + 0.12, 'stamp') for t, _ in marks], -18, as_bool(p['sfx']))


@skill('126', 'motion-ios-notification-dm-popup', cat='reel', roll='motion', stage=79, words='optional',
       purpose='An iOS-style notification banner (frosted glass, app icon, sender, message) drops in from the top with a ding, then slides away.',
       use='"When your coach texts you...", DMs, reminders, story beats.', skip='Real people\'s names/messages without consent.',
       params={'app': ('MESSAGES', 'app name'), 'sender': ('Coach', 'sender / title'), 'text': ('Bro you skipped leg day again 👀', 'message'),
               'start': (1.0, 'start (s/word)'), 'dur': (3.0, 'length'), 'icon_color': ('#34C759', 'app icon colour'), 'sfx': (True, 'ding')},
       triggers=['notification', 'imessage popup', 'dm popup', 'ios banner'], example='Apply skill 126 with sender="Mom" text="Khana kha liya?"')
def notif(c, p):
    W, H, u = c.info['w'], c.info['h'], U(c)
    s, e = window(c, p, float(p['dur']), 1.0)
    bw, bh = int(W * 0.92), int(200 * u)
    x0, y_end = (W - bw) // 2, int(H * SAFE['top'] * 0.55)

    def card_img():
        cd = gfx.glass_card(bw, bh, 44 * u, tint=(245, 245, 250, 150), border=(255, 255, 255, 120))
        ic = gfx.rounded(90 * u, 90 * u, 22 * u, p['icon_color'])
        bub = Image.new('RGBA', ic.size, (0, 0, 0, 0)); bd = ImageDraw.Draw(bub)
        bd.ellipse([ic.width * 0.18, ic.height * 0.22, ic.width * 0.82, ic.height * 0.72], fill='#FFFFFF')
        bd.polygon([(ic.width * 0.30, ic.height * 0.62), (ic.width * 0.22, ic.height * 0.82), (ic.width * 0.45, ic.height * 0.68)], fill='#FFFFFF')
        ic.alpha_composite(bub)
        cd.alpha_composite(ic, (int(30 * u), int(30 * u)))
        gfx.place(cd, gfx.text_img(p['app'].upper(), 'inter-semibold', 26 * u, fill=(60, 60, 67, 220)), 140 * u, 52 * u, anchor='left')
        gfx.place(cd, gfx.text_img('now', 'inter', 26 * u, fill=(60, 60, 67, 180)), bw - 30 * u, 52 * u, anchor='right')
        gfx.place(cd, gfx.text_img(p['sender'], 'inter-bold', 38 * u, fill='#111111'), 140 * u, 100 * u, anchor='left')
        msg = p['text'] if len(p['text']) < 60 else p['text'][:57] + '…'
        gfx.place(cd, _text_with_emoji(msg, 'inter', 34 * u, '#1C1C1E'), 140 * u, 148 * u, anchor='left')
        return cd
    cd = card_img()

    def draw(t, d, w, h):
        im = blank(w, h)
        k = spring(clamp(t / 0.55)) if t < d - 0.35 else 1 - ease_out_cubic(clamp((t - (d - 0.35)) / 0.35))
        im.alpha_composite(cd, (0, int(-bh * 1.3 * (1 - k)) + int(20 * u)))
        return im
    L = region_layer(c, s, e, x0, y_end - 20 * u, bw, bh + 40 * u, draw, glass=None, name='notif')
    tmp = tmp_path(c.video, 'notif.mp4')
    composite(c.video, [L], tmp)
    return _sfx_then(c, tmp, [(s + 0.15, 'ding')], -22, as_bool(p['sfx']))


@skill('127', 'motion-comment-reply-sticker-pop', cat='reel', roll='motion', stage=79,
       purpose='Instagram-style "Replying to @user\'s comment" sticker (white bubble, avatar, comment text) that pops in with a spring and stays.',
       use='Reels that answer a viewer comment/question.', skip='Fake comments presented as real.',
       params={'user': ('fitfan_21', 'commenter handle (no @)'), 'comment': ('Bhai protein powder safe hai kya?', 'comment text'),
               'start': (0.0, 'start'), 'dur': (4.0, 'length (0 = whole video)'), 'y': (0.20, 'centre height 0-1')},
       triggers=['reply to comment', 'comment sticker', 'answering comment'], example='Apply skill 127 with user=rahul.lifts comment="Creatine safe?"')
def comment_sticker(c, p):
    W, H, u = c.info['w'], c.info['h'], U(c)
    s = resolve_time(p['start'], c.words, 0.0)
    e = c.info['duration'] if float(p['dur'] or 0) <= 0 else min(c.info['duration'], s + float(p['dur']))
    lines = gfx.wrap(p['comment'], 'inter-bold', 44 * u, W * 0.62)
    body = gfx.multiline(lines, 'inter-bold', 44 * u, fill='#111111', spacing=1.15)
    head = gfx.text_img(f"Reply to @{p['user'].lstrip('@')}'s comment", 'inter', 30 * u, fill=(80, 80, 85, 255))
    bw = int(max(body.width, head.width + 80 * u) + 70 * u); bh = int(body.height + head.height + 70 * u)
    card = gfx.rounded(bw, bh, 30 * u, '#FFFFFF')
    av = Image.new('RGBA', (int(56 * u), int(56 * u)), (0, 0, 0, 0))
    ImageDraw.Draw(av).ellipse([0, 0, av.width - 1, av.height - 1], fill=(255, 120, 60, 255))
    card.alpha_composite(av, (int(26 * u), int(22 * u)))
    card.alpha_composite(head, (int(94 * u), int(32 * u)))
    card.alpha_composite(body, (int(32 * u), int(head.height + 46 * u)))
    card = gfx.shadow(card, radius=int(26 * u), offset=(0, int(12 * u)), color=(0, 0, 0, 120))
    cy = H * float(p['y'])

    def draw(t, d):
        im = gfx.canvas(W, H)
        gfx.place(im, card, W / 2, cy, scale=spring(clamp(t / 0.5)), rotate=-3, alpha=clamp((d - t) / 0.25))
        return im
    return composite(c.video, [Layer(s, e, draw, name='comment', fps=30 if e - s < 8 else 10)], c.out)


@skill('128', 'motion-odometer-stat-counter', cat='reel', roll='motion', stage=79, words='optional',
       purpose='A big number rolls up like an odometer (each digit scrolls vertically, eases into place) with a label: 0 -> 1,00,000.',
       use='Stats, prices, follower counts, calories, reps, kg lifted.', skip='More than 2 numbers at once (use 138).',
       params={'value': ('1,00,000', 'final number (commas/₹/% kept)'), 'label': ('FOLLOWERS IN 30 DAYS', 'label under it'), 'start': (1.0, 'start (s/word)'),
               'dur': (3.0, 'length'), 'roll': (1.4, 'roll time'), 'y': (0.30, 'centre height'), 'color': ('', 'number colour')},
       triggers=['counter', 'odometer', 'number count up', 'stat counter'], example='Apply skill 128 with value=₹45,000 label="SAVED IN 6 MONTHS"')
def odometer(c, p):
    W, H, u = c.info['w'], c.info['h'], U(c)
    s, e = window(c, p, float(p['dur']), 1.0)
    val = str(p['value']); col = p['color'] or ACC(c)
    fz = 190 * u
    dig = {ch: gfx.text_img(ch, 'anton', fz, fill=col, stroke=4, stroke_fill='#000') for ch in '0123456789'}
    other = {ch: gfx.text_img(ch, 'anton', fz, fill=col, stroke=4, stroke_fill='#000') for ch in set(val) if not ch.isdigit()}
    cw = max(im.width for im in dig.values()); chh = max(im.height for im in dig.values())
    widths = [cw if ch.isdigit() else other[ch].width for ch in val]
    tw = sum(widths)
    lab = gfx.text_img(p['label'].upper(), 'montserrat-black', 52 * u, fill='#FFFFFF', stroke=3, stroke_fill='#000', tracking=int(3 * u))
    rl = float(p['roll'])
    ndig = sum(ch.isdigit() for ch in val)

    def draw(t, d):
        im = gfx.canvas(W, H)
        a = clamp(t / 0.15) * clamp((d - t) / 0.25)
        strip = Image.new('RGBA', (int(tw), int(chh)), (0, 0, 0, 0))
        x = 0; di = 0
        for ch, w_ in zip(val, widths):
            if ch.isdigit():
                target = int(ch)
                delay = (ndig - 1 - di) * 0.06          # right-most digits settle last
                k = ease_out_cubic(clamp((t - delay) / rl))
                spins = (ndig - di)                    # more spins on lower digits
                pos = (target + 10 * spins) * k          # in digit units
                base = int(math.floor(pos)); frac = pos - base
                for j, off in ((base % 10, -frac), ((base + 1) % 10, 1 - frac)):
                    strip.alpha_composite(dig[str(j)], (int(x + (cw - dig[str(j)].width) / 2), int(off * chh * 0.85)))
                di += 1
            else:
                strip.alpha_composite(other[ch], (int(x), 0))
            x += w_
        sc = min(1, W * 0.86 / max(1, tw))
        gfx.place(im, strip, W / 2, H * float(p['y']), scale=sc * ease_out_back(clamp(t / 0.3)), alpha=a)
        gfx.place(im, lab, W / 2, H * float(p['y']) + chh * sc * 0.62, alpha=a * clamp((t - 0.3) / 0.3))
        return im
    return composite(c.video, [Layer(s, e, draw, name='odo')], c.out)


@skill('129', 'motion-apple-watch-macro-rings', cat='reel', roll='motion', stage=79,
       purpose='Activity-ring style card: three concentric rings (e.g. protein / carbs / fats or move / exercise / stand) fill to their '
               'percentages with labels and values.',
       use='Macros, daily goals, step/calorie progress, habit tracking.', skip='More than 3 metrics.',
       params={'rings': ('Protein::82::#FA114F|Carbs::64::#A6FF00|Fats::45::#00F0FF', 'label::percent::colour joined with |'),
               'title': ('TODAY', 'title'), 'start': (1.0, 'start'), 'dur': (4.0, 'length'), 'y': (0.30, 'centre height'), 'x': (0.5, 'centre x')},
       triggers=['activity rings', 'macro rings', 'apple watch rings', 'progress rings'], example='Apply skill 129 with rings=Move::90::#FA114F|Exercise::60::#A6FF00|Stand::75::#00F0FF')
def rings(c, p):
    W, H, u = c.info['w'], c.info['h'], U(c)
    s, e = window(c, p, float(p['dur']), 1.0)
    rs = []
    for it in as_list(p['rings']):
        parts = it.split('::')
        rs.append((parts[0], float(parts[1]) if len(parts) > 1 else 50, parts[2] if len(parts) > 2 else '#FA114F'))
    cw, ch = int(W * 0.84), int(W * 0.5)
    R = ch * 0.40; th = R * 0.2
    labs = [(gfx.text_img(n.upper(), 'inter-bold', 34 * u, fill=col), n) for n, _, col in rs]
    title = gfx.text_img(p['title'], 'inter-extrabold', 40 * u, fill='#FFFFFF')

    def draw(t, d, w, h):
        im = blank(w, h)
        a = clamp(t / 0.2) * clamp((d - t) / 0.25)
        card = gfx.rounded(w, h, 48 * u, (12, 12, 14, int(235 * a)))
        im.alpha_composite(card)
        cx, cy = h * 0.5, h * 0.5
        dr = ImageDraw.Draw(im)
        for i, (n, pct, col) in enumerate(rs):
            r = R - i * th * 1.15
            box = [cx - r, cy - r, cx + r, cy + r]
            cr = rgba(col)
            dr.arc(box, 0, 360, fill=cr[:3] + (int(60 * a),), width=int(th))
            k = ease_out_cubic(clamp((t - 0.2 - i * 0.15) / 1.3))
            ang = 360 * pct / 100 * k
            if ang > 1:
                dr.arc(box, -90, -90 + ang, fill=cr[:3] + (int(255 * a),), width=int(th))
            val = gfx.text_img(f'{pct * k:.0f}%', 'inter-extrabold', 46 * u, fill='#FFFFFF')
            ly = h * 0.30 + i * h * 0.22
            gfx.place(im, labs[i][0], h * 1.05, ly, anchor='left', alpha=a)
            gfx.place(im, val, h * 1.05, ly + 46 * u, anchor='left', alpha=a)
        gfx.place(im, title, w - 40 * u, 50 * u, anchor='right', alpha=a)
        return im
    L = region_layer(c, s, e, W * float(p['x']) - cw / 2, H * float(p['y']) - ch / 2, cw, ch, draw, name='rings')
    return composite(c.video, [L], c.out)


@skill('130', 'motion-paper-rip-collage-transition', cat='reel', roll='transition', stage=68,
       purpose='Paper-rip transition: the outgoing frame tears down the middle along a jagged white paper edge and the halves fly apart, '
               'revealing the next shot.',
       use='Collage/scrapbook edits, "but then..." moments, outfit/scene changes.', skip='Serious content.',
       params={'at': ('', 'cut times joined with | (default: detected cuts)'), 'dur': (0.55, 'transition length'), 'sfx': (True, 'rip sound (noise burst)')},
       triggers=['paper rip', 'tear transition', 'ripped paper'], example='Apply skill 130 with at=5.2')
def paper_rip(c, p):
    W, H = c.info['w'], c.info['h']
    ts = _cut_times(c, p)
    d = float(p['dur'])
    rng = np.random.default_rng(7)
    # jagged tear line x(y)
    ys = np.linspace(0, H, 40)
    xs = W / 2 + np.cumsum(rng.normal(0, W * 0.02, 40)); xs = xs - xs.mean() + W / 2
    poly_l = [(0, 0)] + [(float(x), float(y)) for x, y in zip(xs, ys)] + [(0, H)]
    mL = Image.new('L', (W, H), 0); ImageDraw.Draw(mL).polygon(poly_l, fill=255)
    edge = Image.new('L', (W, H), 0); ImageDraw.Draw(edge).line([(float(x), float(y)) for x, y in zip(xs, ys)], fill=255, width=int(W * 0.018))
    edge = edge.filter(ImageFilter.GaussianBlur(1.5))
    mL_np = np.asarray(mL) > 127
    cur = c.video
    for i, t in enumerate(ts):
        prev = frame_at(cur, max(0, t - 1.5 / c.info['fps']))
        paper = np.asarray(prev).copy()
        e_np = np.asarray(edge)[..., None] / 255.0
        paper = (paper * (1 - e_np) + np.array([246, 242, 232]) * e_np).astype(np.uint8)
        left = Image.fromarray(np.dstack([paper, (mL_np | (np.asarray(edge) > 60)) * 255]).astype(np.uint8), 'RGBA')
        right = Image.fromarray(np.dstack([paper, ((~mL_np) | (np.asarray(edge) > 60)) * 255]).astype(np.uint8), 'RGBA')

        def fx(fr, tt, tl, dd, left=left, right=right):
            k = ease_in_out(clamp(tl / dd))
            base = Image.fromarray(fr).convert('RGBA')
            sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
            gfx.place(sh, left, W / 2 - W * 0.65 * k, H / 2 + H * 0.05 * k, rotate=8 * k)
            gfx.place(sh, right, W / 2 + W * 0.65 * k, H / 2 + H * 0.03 * k, rotate=-6 * k)
            base.alpha_composite(gfx.shadow(sh, radius=18, offset=(0, 10), color=(0, 0, 0, 140)).crop((0, 0, W, H)) if False else sh)
            return np.asarray(base.convert('RGB'))
        nxt = tmp_path(c.video, f'rip{i}.mp4')
        process_window(cur, t, t + d, fx, nxt, f'rip{i}')
        cur = nxt
    if as_bool(p['sfx']):
        return A.mix_sfx(cur, [(t, 'whoosh') for t in ts], c.out, sfx_db=-22)
    shutil.move(cur, c.out)
    return c.out


@skill('131', 'motion-spotlight-vignette-callout', cat='reel', roll='motion', stage=77, words='optional',
       purpose='Dims everything by ~65% except a soft circle that follows your face (or a fixed point), with an optional label: "look here".',
       use='Pointing at yourself/an object, reveals, "this guy..." moments.', skip='Long stretches.',
       params={'start': ('', 'start (s/word, required)'), 'dur': (2.5, 'length'), 'end': ('', 'end'), 'dim': (0.65, 'darkness 0-1'),
               'target': ('face', 'face or x,y (0-1)'), 'radius': (0.28, 'circle radius (fraction of width)'), 'label': ('', 'optional label')},
       triggers=['spotlight', 'dim background', 'focus circle', 'callout'], example='Apply skill 131 with start=word:this target=0.7,0.6')
def spotlight(c, p):
    W, H, u = c.info['w'], c.info['h'], U(c)
    s, e = window(c, p, float(p['dur']), 0.5)
    if p['target'] == 'face':
        from .vision import track_faces, face_at
        ts, tr, _ = track_faces(c.video, s, e - s + 0.2, 0.1)
        def at(t):
            f = face_at(ts, tr, t)
            return (f[0], f[1]) if f else (0.5, 0.4)
    else:
        x, y = [float(v) for v in p['target'].split(',')]
        at = lambda t: (x, y)  # noqa: E731
    r = W * float(p['radius'])
    sm = 4
    hole = Image.new('L', (int(2 * r * 1.6) // sm, int(2 * r * 1.6) // sm), 0)
    ImageDraw.Draw(hole).ellipse([hole.width * 0.19, hole.height * 0.19, hole.width * 0.81, hole.height * 0.81], fill=255)
    hole = hole.filter(ImageFilter.GaussianBlur(hole.width * 0.06)).resize((int(2 * r * 1.6), int(2 * r * 1.6)), Image.BILINEAR)
    lab = gfx.text_img(p['label'].upper(), 'montserrat-black', 64 * u, fill='#FFFFFF', stroke=4) if p['label'] else None

    def draw(t, d):
        a = clamp(t / 0.25) * clamp((d - t) / 0.25)
        fx_, fy_ = at(s + t)
        m = Image.new('L', (W, H), int(255 * float(p['dim']) * a))
        k = 0.85 + 0.15 * ease_out_back(clamp(t / 0.4))
        hh = hole.resize((int(hole.width * k), int(hole.height * k)))
        inv = Image.new('L', hh.size, 0)
        inv.paste(m.crop((0, 0, hh.width, hh.height)), (0, 0))
        x0, y0 = int(fx_ * W - hh.width / 2), int(fy_ * H - hh.height / 2)
        region = m.crop((x0, y0, x0 + hh.width, y0 + hh.height))
        region = Image.fromarray((np.asarray(region, np.float32) * (1 - np.asarray(hh, np.float32) / 255)).astype(np.uint8))
        m.paste(region, (x0, y0))
        im = Image.new('RGBA', (W, H), (0, 0, 0, 255)); im.putalpha(m)
        if lab is not None:
            gfx.place(im, lab, fx_ * W, fy_ * H + r * 1.15 * k, alpha=a)
        return im
    return composite(c.video, [Layer(s, e, draw, name='spot')], c.out)


@skill('132', 'motion-rgb-glitch-chromatic-hit', cat='reel', roll='motion', stage=76, words='optional',
       purpose='A 120 ms digital glitch hit: RGB channels split, horizontal slices jump, scanlines flash, with a glitch sound.',
       use='Transitions, "error"/"wrong" moments, tech/gaming reels, beat accents.', skip='More than once every few seconds.',
       params={'at': ('', 'times/words joined with | (required)'), 'dur': (0.12, 'hit length (s)'), 'amount': (24, 'channel offset px at 1080p'), 'sfx': (True, 'glitch sound')},
       triggers=['glitch', 'rgb split', 'chromatic aberration', 'digital glitch'], example='Apply skill 132 with at=word:error|5.5')
def glitch(c, p):
    ts = times_list(c, p['at'])
    if not ts:
        raise SkillError('Give at=time|word:xyz')
    d = float(p['dur']); amt = int(float(p['amount']) * U(c))
    cur = c.video
    for i, t in enumerate(ts):
        rng = np.random.default_rng(i + 3)

        def fx(fr, tt, tl, dd, rng=rng):
            o = fr.copy()
            k = 1 - abs(tl / dd * 2 - 1) * 0.5
            a = int(amt * k)
            o[..., 0] = np.roll(fr[..., 0], a, axis=1); o[..., 2] = np.roll(fr[..., 2], -a, axis=1)
            H_ = fr.shape[0]
            for _ in range(7):
                y0 = int(rng.integers(0, H_ - 10)); hh = int(rng.integers(8, H_ // 12))
                o[y0:y0 + hh] = np.roll(o[y0:y0 + hh], int(rng.integers(-a * 4, a * 4 + 1)), axis=1)
            o[::4] = (o[::4] * 0.75).astype(np.uint8)
            return o
        nxt = tmp_path(c.video, f'gl{i}.mp4')
        process_window(cur, t, t + d, fx, nxt, f'gl{i}')
        cur = nxt
    return _sfx_then(c, cur, [(t, 'glitch') for t in ts], -22, as_bool(p['sfx']))


@skill('133', 'motion-floating-3d-product-card', cat='reel', roll='motion', stage=79,
       purpose='Your product photo on a floating card that bobs and tilts gently in 3D, with a soft shadow, name and price.',
       use='Product mentions, affiliate links, supplements, gear, "what I use".', skip='Low-res or busy product photos (cut them out first).',
       params={'image': ('', 'product photo (required; PNG with transparency looks best)'), 'name': ('Whey Isolate', 'product name'), 'price': ('₹2,499', 'price/subtitle'),
               'start': (1.0, 'start (s/word)'), 'dur': (4.0, 'length'), 'x': (0.5, 'centre x'), 'y': (0.32, 'centre y')},
       triggers=['product card', 'floating product', 'show product'], example='Apply skill 133 with image=whey.png name="Gold Whey" price="₹2,999"')
def product_card(c, p):
    W, H, u = c.info['w'], c.info['h'], U(c)
    if not p['image'] or not os.path.exists(p['image']):
        raise SkillError('Give image=product.png')
    s, e = window(c, p, float(p['dur']), 1.0)
    cw, ch = int(W * 0.56), int(W * 0.72)
    card = gfx.glass_card(cw, ch, 42 * u, tint=(255, 255, 255, 235), border=(255, 255, 255, 255), highlight=False)
    ph = Image.open(p['image']).convert('RGBA'); ph.thumbnail((int(cw * 0.8), int(ch * 0.6)))
    card.alpha_composite(ph, (int((cw - ph.width) / 2), int(ch * 0.06 + (ch * 0.6 - ph.height) / 2)))
    gfx.place(card, gfx.text_img(p['name'], 'inter-extrabold', 46 * u, fill='#111111'), cw / 2, ch * 0.76)
    pill = gfx.rounded(260 * u, 70 * u, 35 * u, ACC(c))
    gfx.place(pill, gfx.text_img(p['price'], 'inter-extrabold', 40 * u, fill='#111111'), pill.width / 2, pill.height / 2)
    gfx.place(card, pill, cw / 2, ch * 0.88)

    def draw(t, d):
        im = gfx.canvas(W, H)
        a = clamp((d - t) / 0.3)
        k = spring(clamp(t / 0.6))
        bob = math.sin(t * 2.4) * 16 * u
        tilt = math.sin(t * 1.6) * 0.18
        cd = gfx.perspective(card, tilt_x=tilt, tilt_y=0.05)
        sh = Image.new('RGBA', (int(cw * 0.9), int(60 * u)), (0, 0, 0, 0))
        ImageDraw.Draw(sh).ellipse([0, 0, sh.width, sh.height], fill=(0, 0, 0, 120))
        sh = sh.filter(ImageFilter.GaussianBlur(18 * u))
        cx, cy = W * float(p['x']), H * float(p['y'])
        gfx.place(im, sh, cx, cy + ch / 2 + 40 * u, scale=k * (1 - bob / (400 * u)), alpha=a)
        gfx.place(im, cd, cx, cy + bob, scale=k, rotate=math.sin(t * 1.2) * 2, alpha=a)
        return im
    return composite(c.video, [Layer(s, e, draw, name='product')], c.out)


@skill('134', 'motion-animated-arrow-tracker', cat='reel', roll='motion', stage=77, words='optional',
       purpose='A hand-drawn arrow that draws itself and keeps pointing at your face (tracked) or a fixed point, bobbing, with a label.',
       use='"This guy", pointing at a product, highlighting something in frame.', skip='When the target moves out of frame.',
       params={'target': ('face', 'face or x,y (0-1)'), 'label': ('ME', 'label at the arrow tail'), 'start': ('', 'start (s/word)'), 'dur': (3.0, 'length'),
               'from_side': ('right', 'arrow comes from left or right'), 'color': ('', 'colour')},
       triggers=['arrow', 'pointing arrow', 'arrow tracker'], example='Apply skill 134 with label="THIS" target=0.3,0.6')
def arrow(c, p):
    W, H, u = c.info['w'], c.info['h'], U(c)
    s, e = window(c, p, float(p['dur']), 0.5)
    col = p['color'] or ACC(c)
    if p['target'] == 'face':
        from .vision import track_faces, face_at
        ts, tr, _ = track_faces(c.video, s, e - s + 0.2, 0.1)

        def at(t):
            f = face_at(ts, tr, t)
            return (f[0] + (f[2] * 0.55 if p['from_side'] == 'right' else -f[2] * 0.55), f[1]) if f else (0.5, 0.4)
    else:
        x, y = [float(v) for v in p['target'].split(',')]
        at = lambda t: (x, y)  # noqa: E731
    lab = gfx.text_img(p['label'].upper(), 'permanent-marker' if False else 'montserrat-black', 70 * u, fill=col, stroke=4, stroke_fill='#000') if p['label'] else None
    sgn = 1 if p['from_side'] == 'right' else -1

    def draw(t, d):
        im = gfx.canvas(W, H)
        a = clamp((d - t) / 0.25)
        tx, ty = at(s + t)
        bob = math.sin(t * 7) * 10 * u
        hx, hy = tx * W + sgn * (20 * u + bob), ty * H
        tail = (hx + sgn * W * 0.28, hy + H * 0.12)
        ctrl = (hx + sgn * W * 0.24, hy - H * 0.02)
        pts = gfx.bezier(tail, ctrl, (hx, hy), 40)
        k = ease_out_cubic(clamp(t / 0.45))
        part = pts[:max(2, int(len(pts) * k))]
        gfx.draw_path(im, part, rgba(col, a), int(12 * u), head=k > 0.95, head_size=int(42 * u))
        if lab is not None:
            gfx.place(im, lab, tail[0] + sgn * lab.width * 0.3, tail[1] + 40 * u, alpha=a * clamp((t - 0.3) / 0.25), rotate=-4 * sgn)
        return im
    return composite(c.video, [Layer(s, e, draw, name='arrow')], c.out)


@skill('135', 'motion-headline-newspaper-cutout', cat='reel', roll='motion', stage=79, words='optional',
       purpose='A newspaper clipping (masthead, date, bold serif headline, column text, torn edges) slaps onto the screen slightly rotated.',
       use='News reactions, "studies say", shocking stats, storytelling.', skip='Real outlets\' names/logos (keep it generic).',
       params={'headline': ('Indians Eat Half The Protein They Need', 'headline'), 'paper': ('THE DAILY GAINS', 'masthead name (keep it fictional)'),
               'date': ('', 'date line'), 'start': (0.5, 'start (s/word)'), 'dur': (3.5, 'length'), 'y': (0.30, 'centre height')},
       triggers=['newspaper', 'headline', 'news clipping'], example='Apply skill 135 with headline="Gym Memberships Up 300%"')
def newspaper(c, p):
    W, H, u = c.info['w'], c.info['h'], U(c)
    s, e = window(c, p, float(p['dur']), 0.5)
    pw, ph = int(W * 0.84), int(W * 0.66)
    paper = Image.new('RGBA', (pw, ph), (242, 236, 222, 255))
    noise = Image.effect_noise((pw, ph), 22).convert('L')
    paper = Image.composite(Image.new('RGBA', (pw, ph), (225, 218, 200, 255)), paper, noise.point(lambda v: 60 if v > 140 else 0))
    d = ImageDraw.Draw(paper)
    gfx.place(paper, gfx.text_img(p['paper'].upper(), 'playfair', 56 * u, fill='#111111'), pw / 2, 52 * u)
    d.line([30 * u, 92 * u, pw - 30 * u, 92 * u], fill=(20, 20, 20, 255), width=int(3 * u))
    gfx.place(paper, gfx.text_img(p['date'] or 'SPECIAL EDITION', 'inter-semibold', 22 * u, fill='#333333'), pw / 2, 112 * u)
    d.line([30 * u, 130 * u, pw - 30 * u, 130 * u], fill=(20, 20, 20, 255), width=int(1 * u) or 1)
    hl = gfx.multiline(gfx.wrap(p['headline'], 'playfair', 84 * u, pw * 0.88), 'playfair', 84 * u, fill='#0A0A0A', align='center', spacing=1.0)
    hs = min(1, (ph * 0.45) / max(1, hl.height))
    gfx.place(paper, hl, pw / 2, 150 * u + hl.height * hs / 2, scale=hs)
    y = 170 * u + hl.height * hs
    for col in range(3):
        x0 = 30 * u + col * (pw - 60 * u) / 3
        for r_ in range(int((ph - y - 30 * u) / (18 * u))):
            ln = (pw - 60 * u) / 3 - 24 * u
            d.line([x0, y + r_ * 18 * u, x0 + ln * (0.6 if r_ % 7 == 6 else 1), y + r_ * 18 * u], fill=(90, 90, 90, 255), width=int(5 * u))
    # torn edges
    m = Image.new('L', (pw, ph), 255); md = ImageDraw.Draw(m)
    rng = np.random.default_rng(3)
    for side in range(4):
        n = 60
        for i in range(n):
            if side in (0, 1):
                x = pw * i / n; dd = rng.uniform(2, 10) * u
                yy = 0 if side == 0 else ph
                md.polygon([(x, yy), (x + pw / n, yy), (x + pw / n / 2, yy + (dd if side == 0 else -dd))], fill=0)
            else:
                yv = ph * i / n; dd = rng.uniform(2, 10) * u
                xx = 0 if side == 2 else pw
                md.polygon([(xx, yv), (xx, yv + ph / n), (xx + (dd if side == 2 else -dd), yv + ph / n / 2)], fill=0)
    paper.putalpha(m)
    paper = gfx.shadow(paper, radius=int(24 * u), offset=(0, int(16 * u)), color=(0, 0, 0, 160))

    def draw(t, dd):
        im = gfx.canvas(W, H)
        k = clamp(t / 0.16)
        gfx.place(im, paper, W / 2, H * float(p['y']), scale=1.6 - 0.6 * ease_out_cubic(k), rotate=-3 - 5 * (1 - k), alpha=clamp(t / 0.05) * clamp((dd - t) / 0.25))
        return im
    tmp = tmp_path(c.video, 'news.mp4')
    composite(c.video, [Layer(s, e, draw, name='news')], tmp)
    return _sfx_then(c, tmp, [(s + 0.14, 'stamp')], -20, True)


@skill('136', 'motion-progress-bar-hook-timer', cat='reel', roll='motion', stage=81,
       purpose='A slim progress bar that fills across the reel (top or bottom, inside the safe zone), optionally with a "wait for it" label: '
               'viewers see how close the payoff is and stay.',
       use='Lists, tutorials, "wait till the end" reels, longer reels (30 s+).', skip='Very short reels (<10 s).',
       params={'position': ('top', 'top or bottom'), 'color': ('', 'bar colour'), 'label': ('', 'small label at the start, e.g. "WAIT FOR #1"'),
               'end': ('', 'when the bar is full (default end of video)'), 'height': (12, 'bar thickness px')},
       triggers=['progress bar', 'timer bar', 'watch till end'], example='Apply skill 136 with label="WAIT FOR #1" position=bottom')
def hook_bar(c, p):
    W, H, u = c.info['w'], c.info['h'], U(c)
    D = c.info['duration']; e = resolve_time(p['end'], c.words, D)
    col = p['color'] or ACC(c)
    bh = int(float(p['height']) * u)
    y = int(H * SAFE['top'] - bh * 3) if p['position'] == 'top' else int(H * (1 - SAFE['bottom']) + bh * 2)
    x0, bw = int(W * 0.06), int(W * 0.88)
    lab = gfx.text_img(p['label'].upper(), 'inter-extrabold', 30 * u, fill='#FFFFFF', stroke=2) if p['label'] else None
    pad = int(60 * u) if lab is not None else int(4 * u)

    def draw(t, d, w, h):
        im = blank(w, h)
        k = clamp(t / max(0.1, e))
        im.alpha_composite(gfx.rounded(bw, bh, bh / 2, (255, 255, 255, 70)), (0, h - bh - 2))
        if k > 0.002:
            im.alpha_composite(gfx.rounded(max(bh, int(bw * k)), bh, bh / 2, col), (0, h - bh - 2))
        if lab is not None and t < 3.0:
            gfx.place(im, lab, 4, (h - bh) / 2 - 6 * u, anchor='topleft' if False else 'left', alpha=clamp((3 - t) / 0.4))
        return im
    L = region_layer(c, 0, D, x0, y - pad + bh, bw, pad + bh, draw, name='hookbar', fps=15)
    return composite(c.video, [L], c.out)


def _fire_frames(w, h, n, seed=1):
    """Procedural flame texture frames (RGBA uint8, low-res; upscale when drawing)."""
    rng = np.random.default_rng(seed)
    buf = np.zeros((h + 2, w), np.float32)
    out = []
    for i in range(n + 40):
        buf[-1] = rng.random(w) ** 0.6 * 1.6
        buf[-2] = rng.random(w) ** 0.6 * 1.4
        up = (np.roll(buf, -1, 0) + np.roll(np.roll(buf, -1, 0), 1, 1) + np.roll(np.roll(buf, -1, 0), -1, 1) + np.roll(buf, -2, 0)) / 4.08
        buf[:-2] = up[:-2]
        if i >= 40:
            v = np.clip(buf[:h], 0, 1)
            r = np.clip(v * 2.2, 0, 1); g = np.clip(v * 1.6 - 0.35, 0, 1); b = np.clip(v * 2.0 - 1.3, 0, 1)
            a = np.clip(v * 2.4 - 0.15, 0, 1)
            out.append((np.dstack([r, g, b, a]) * 255).astype(np.uint8))
    return out


@skill('137', 'motion-fire-flame-streak-overlay', cat='reel', roll='motion', stage=77, words='optional',
       purpose='Procedural flames rise from the bottom of the frame (additive glow) for a "this is fire / on fire" moment, plus a flame streak '
               'swipe across.',
       use='Hype moments, PRs in the gym, "this deal is fire", hot takes.', skip='Serious/sad topics; overusing it.',
       params={'start': ('', 'start (s/word, required)'), 'dur': (2.0, 'length'), 'end': ('', 'end'), 'height': (0.35, 'flame height (fraction of frame)'),
               'streak': (True, 'add the flame streak swipe')},
       triggers=['fire effect', 'flames', 'on fire', 'fire overlay'], example='Apply skill 137 with start=word:fire')
def fire(c, p):
    W, H = c.info['w'], c.info['h']
    s, e = window(c, p, float(p['dur']), 0.5)
    fh = int(H * float(p['height']))
    n = int((e - s) * c.info['fps']) + 2
    frames = _fire_frames(108, max(20, fh * 108 // W), n)

    def draw(t, d, w, h):
        i = min(len(frames) - 1, int(t * c.info['fps']))
        a = clamp(t / 0.3) * clamp((d - t) / 0.4)
        im = Image.fromarray(frames[i], 'RGBA').resize((w, h), Image.BICUBIC).filter(ImageFilter.GaussianBlur(2))
        im = Image.composite(im, Image.new('RGBA', (w, h), (0, 0, 0, 0)), im.split()[-1].point(lambda v: int(v * a)))
        if as_bool(p['streak']) and t < 0.6:
            st = gfx.canvas(w, h)
            k = ease_out_cubic(t / 0.6)
            ImageDraw.Draw(st).line([(w * (k - 0.5), h * 0.35), (w * k * 1.2, h * 0.15)], fill=(255, 170, 40, int(220 * (1 - t / 0.6))), width=int(h * 0.05))
            im.alpha_composite(gfx.glow(st, radius=int(h * 0.05), color='#FF6A00', strength=2))
        return im
    L = region_layer(c, s, e, 0, H - fh, W, fh, draw, name='fire')
    return composite(c.video, [L], c.out)


@skill('138', 'motion-glassmorphism-stat-pills', cat='reel', roll='motion', stage=79, words='optional',
       purpose='Stacked frosted-glass pills ("Protein 32 g", "Calories 410"...) that slide in one after another with counting numbers.',
       use='Recipe macros, spec lists, results, price breakdowns.', skip='More than 5 items.',
       params={'items': ('Protein::32 g|Calories::410|Carbs::38 g|Fats::9 g', 'label::value joined with |'), 'start': (1.0, 'start (s/word)'),
               'dur': (5.0, 'length'), 'side': ('left', 'left or right'), 'y': (0.24, 'top of the stack (0-1)'), 'stagger': (0.25, 'delay between pills')},
       triggers=['stat pills', 'glass pills', 'macros overlay', 'stats list'], example='Apply skill 138 with items="Price::₹899|Rating::4.8|Delivery::1 day"')
def stat_pills(c, p):
    W, H, u = c.info['w'], c.info['h'], U(c)
    s, e = window(c, p, float(p['dur']), 1.0)
    items = [(it.split('::')[0], it.split('::')[1] if '::' in it else '') for it in as_list(p['items'])]
    pw, ph, gap = int(W * 0.5), int(92 * u), int(22 * u)
    x0 = int(W * 0.05) if p['side'] == 'left' else int(W * 0.95 - pw)
    y0 = int(H * float(p['y']))
    layers = []
    acc = ACC(c)
    for i, (lab, val) in enumerate(items):
        li = gfx.text_img(lab, 'inter-semibold', 36 * u, fill=(255, 255, 255, 230))
        t0 = s + i * float(p['stagger'])

        def draw(t, d, w, h, li=li, val=val):
            im = blank(w, h)
            a = clamp((d - t) / 0.3)
            k = ease_out_cubic(clamp(t / 0.4))
            card = gfx.glass_card(w, h, h / 2, tint=(20, 20, 24, 110), border=(255, 255, 255, 90))
            gfx.place(card, li, 34 * u, h / 2, anchor='left')
            vv = gfx.text_img(count_text(val, ease_out_cubic(clamp((t - 0.2) / 0.8))), 'inter-extrabold', 40 * u, fill=acc)
            gfx.place(card, vv, w - 34 * u, h / 2, anchor='right')
            off = int((1 - k) * w * 0.4) * (-1 if p['side'] == 'left' else 1)
            im.alpha_composite(card, (0, 0))
            if off or a < 1:
                im2 = blank(w, h); gfx.place(im2, im, w / 2 + off, h / 2, alpha=a * k); return im2
            return im
        layers.append(region_layer(c, t0, e, x0, y0 + i * (ph + gap), pw, ph, draw, glass=[(0, 0, pw, ph, ph // 2)], name=f'pill{i}'))
    return composite(c.video, layers, c.out)


# ============================================================ Sound, grade, fonts & cover (139-150)

@skill('139', 'reel-sfx-whoosh-pop-riser-auto', cat='reel', roll='sound', stage=91, words='optional',
       purpose='Auto sound design: whooshes on every cut/transition, soft pops on emphasised keywords, and a riser into the hook payoff, '
               'all at a quiet level under your voice (your own sfx/<name>.wav files are used if present).',
       use='Every edited reel, last before loudness (015).', skip='Calm/ASMR content (or set pops=false).',
       params={'cuts': ('auto', 'auto (detect), none, or times joined with |'), 'pops': (True, 'pop on keywords'), 'max_pops': (8, 'max pops'),
               'riser_to': ('', 'time/word the riser builds into (e.g. the reveal)'), 'level_db': (-24.0, 'SFX level dB')},
       triggers=['sound effects', 'auto sfx', 'whoosh', 'add sfx'], example='Apply skill 139 with riser_to=word:secret level_db=-22')
def auto_sfx(c, p):
    from .captions import group_lines, auto_keywords
    ev = []
    if p['cuts'] not in ('none', 'false', False):
        try:
            cuts = _cut_times(c, {'at': '' if p['cuts'] == 'auto' else p['cuts']})
        except SkillError:
            cuts = []
        ev += [(max(0, t - 0.2), 'whoosh') for t in cuts]
    if as_bool(p['pops']) and c.words:
        lines = auto_keywords(group_lines(c.words, 18, 4))
        keys = [w['s'] for L in lines for w in L if w.get('k')]
        keys = [t for i, t in enumerate(keys) if i == 0 or t - keys[i - 1] > 1.2][:int(p['max_pops'])]
        ev += [(t, 'pop') for t in keys]
    if p['riser_to']:
        t = resolve_time(p['riser_to'], c.words, None)
        if t is not None:
            ev.append((max(0, t - 1.5), 'riser'))
    if not ev:
        raise SkillError('Nothing to add sound to (no cuts, keywords or riser)')
    c.log(f'{len(ev)} sound events')
    return A.mix_sfx(c.video, sorted(ev), c.out, sfx_db=float(p['level_db']), user_dir=os.path.join(c.work, 'sfx'))


@skill('140', 'reel-sfx-bass-boom-sub-drop', cat='reel', roll='sound', stage=91, words='optional',
       purpose='A deep cinematic sub-bass boom (felt on phones with good speakers/headphones) on the hook, a reveal or the beat drop.',
       use='Hooks (with 107), reveals, title slams, transformations.', skip='Every few seconds (fatigue).',
       params={'at': ('0.25', 'times/words joined with |'), 'level_db': (-14.0, 'boom level dB')},
       triggers=['bass boom', 'sub drop', 'boom sound', 'impact sound'], example='Apply skill 140 with at=word:result')
def boom(c, p):
    ts = times_list(c, p['at'])
    return A.mix_sfx(c.video, [(t, 'boom') for t in ts], c.out, sfx_db=float(p['level_db']), user_dir=os.path.join(c.work, 'sfx'))


@skill('141', 'reel-sfx-camera-shutter-flash', cat='reel', roll='sound', stage=76, words='optional',
       purpose='Photo moment: a camera shutter click with a quick white flash (2-3 frames), like a picture being taken.',
       use='Before/after shots, "caught in 4K", freeze frames, product shots.', skip='Overuse.',
       params={'at': ('', 'times/words joined with | (required)'), 'flash': (0.85, 'flash strength 0-1'), 'level_db': (-16.0, 'shutter level')},
       triggers=['camera shutter', 'photo flash', 'snapshot'], example='Apply skill 141 with at=word:photo')
def shutter(c, p):
    ts = times_list(c, p['at'])
    if not ts:
        raise SkillError('Give at=time|word:xyz')
    s = float(p['flash'])
    terms = '+'.join(f"gte(t,{t:.3f})*exp(-(t-{t:.3f})*30)" for t in ts)
    b = f"min(1,{s}*({terms}))"
    tmp = tmp_path(c.video, 'flash.mp4')
    ffmpeg_filter(c.video, tmp, vf=f"eq=brightness='{b}':contrast='1-0.7*{b}':saturation='1-{b}':eval=frame")
    return A.mix_sfx(tmp, [(max(0, t - 0.02), 'shutter') for t in ts], c.out, sfx_db=float(p['level_db']), user_dir=os.path.join(c.work, 'sfx'))


@skill('142', 'reel-music-tight-50ms-ducking', cat='reel', roll='sound', stage=90, words='optional',
       purpose='Word-accurate music ducking: the music dips under every spoken phrase with 50 ms ramps (from the word timestamps) and swells '
               'back in the gaps, so music stays loud but never fights the voice.',
       use='Talking reels with music; better than a compressor for fast speech.', skip='Long-form (use 017).',
       params={'music': ('', 'music track (required)'), 'music_db': (-14.0, 'music level in the gaps'), 'duck_db': (-12.0, 'extra dip under speech'),
               'ramp_ms': (50, 'ramp length'), 'hold_ms': (180, 'stay ducked across gaps shorter than this'), 'start': (0.0, 'start point in the music (s)')},
       triggers=['music ducking', 'duck music', 'lower music when talking', 'background music'], example='Apply skill 142 with music=track.mp3 duck_db=-15')
def tight_duck(c, p):
    if not p['music']:
        raise SkillError('Give music=track.mp3')
    D = c.info['duration']; rate = 48000
    import subprocess
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f"{float(p['start']):.3f}", '-i', p['music'], '-vn', '-ac', '2', '-ar', str(rate),
                          '-f', 'f32le', '-'], capture_output=True).stdout
    mus = np.frombuffer(raw, np.float32).reshape(-1, 2)
    if not len(mus):
        raise SkillError(f"Could not read {p['music']}")
    n = int(D * rate)
    if len(mus) < n:
        mus = np.tile(mus, (int(np.ceil(n / len(mus))), 1))
    mus = mus[:n]
    # speech regions from words (or the voice envelope)
    if c.words:
        reg = [[w['s'], w['e']] for w in c.words]
    else:
        from .media import load_audio
        env = A.envelope(load_audio(c.video, 16000), 16000, 0.05)
        thr = np.percentile(env, 60) * 0.5
        reg = [[i * 0.05, i * 0.05 + 0.05] for i, v in enumerate(env) if v > thr]
    hold = float(p['hold_ms']) / 1000
    merged = []
    for s, e in sorted(reg):
        if merged and s - merged[-1][1] < hold:
            merged[-1][1] = max(merged[-1][1], e)
        else:
            merged.append([s, e])
    g = np.zeros(n, np.float32)
    ramp = float(p['ramp_ms']) / 1000
    for s, e in merged:
        a, b = int(max(0, s - ramp) * rate), int(min(D, e + ramp) * rate)
        g[a:b] = 1
    k = max(1, int(ramp * rate))
    g = np.convolve(g, np.ones(k) / k, mode='same')
    gain = 10 ** ((float(p['music_db']) + float(p['duck_db']) * g) / 20)
    out = mus * gain[:, None]
    fade = int(0.6 * rate); out[-fade:] *= np.linspace(1, 0, fade)[:, None]
    wav = tmp_path(c.video, 'ducked_music.wav')
    A._write_wav(wav, out, rate)
    fc = ('[0:a]aresample=48000,aformat=channel_layouts=stereo[v];[1:a]aformat=channel_layouts=stereo[m];'
          '[v][m]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.97[a]')
    c.log(f'{len(merged)} speech phrases ducked')
    return ffmpeg_filter(c.video, c.out, filter_complex=fc, extra_in=[wav], maps=['0:v', '[a]'], audio='enc')


@skill('143', 'reel-optical-flow-motion-blur', cat='reel', roll='grade', stage=59, words='optional',
       purpose='Adds natural motion blur to fast movement (whip pans, sped-up clips, fast cuts): fast mode blends neighbouring frames; flow mode '
               'smears each pixel along its own motion (OpenCV optical flow) for a cinematic 180° shutter look.',
       use='Sped-up B-roll (116), phone footage shot at high shutter speed, transitions.', skip='Talking heads (softens the face).',
       params={'mode': ('fast', 'fast or flow'), 'strength': (0.6, '0-1 blur amount'), 'start': (0.0, 'start'), 'end': ('', 'end')},
       triggers=['motion blur', 'optical flow blur', 'shutter blur'], example='Apply skill 143 with mode=flow start=3 end=6')
def motion_blur(c, p):
    s = resolve_time(p['start'], c.words, 0.0); e = resolve_time(p['end'], c.words, c.info['duration'])
    st = float(p['strength'])
    if p['mode'] != 'flow':
        w = max(1, int(round(st * 4)))
        fc = (f"[0:v]split[o][b];[b]tmix=frames=3:weights='1 {w} 1'[m];[o][m]overlay=0:0:enable='between(t,{s:.3f},{e:.3f})',format=yuv420p[v]")
        return ffmpeg_filter(c.video, c.out, filter_complex=fc, maps=['[v]', '0:a?'])
    from .vision import cv2
    cv = cv2()
    prev = [None]

    def fx(fr, t, tl, d):
        g = cv.cvtColor(cv.resize(fr, None, fx=0.25, fy=0.25), cv.COLOR_RGB2GRAY)
        if prev[0] is None:
            prev[0] = g; return fr
        flow = cv.calcOpticalFlowFarneback(prev[0], g, None, 0.5, 3, 15, 3, 5, 1.2, 0)
        prev[0] = g
        H_, W_ = fr.shape[:2]
        flow = cv.resize(flow, (W_, H_)) * 4 * st * 0.5
        gx, gy = np.meshgrid(np.arange(W_, dtype=np.float32), np.arange(H_, dtype=np.float32))
        acc = np.zeros_like(fr, np.float32); n = 6
        for i in range(n):
            a = i / (n - 1) - 0.5
            acc += cv.remap(fr, gx + flow[..., 0] * a, gy + flow[..., 1] * a, cv.INTER_LINEAR, borderMode=cv.BORDER_REPLICATE)
        return (acc / n).astype(np.uint8)
    return process_window(c.video, s, e, fx, c.out, 'flowblur')


@skill('144', 'reel-halation-cinematic-glow', cat='reel', roll='grade', stage=57,
       purpose='Film halation: bright highlights bleed a warm red-orange glow plus a soft bloom, for a cinematic, filmic reel.',
       use='Golden hour, night city lights, aesthetic/travel/car reels.', skip='Flat, overcast footage (nothing to glow).',
       params={'strength': (0.45, 'glow amount 0-1'), 'threshold': (0.72, 'highlight threshold 0-1'), 'bloom': (0.25, 'white bloom 0-1')},
       triggers=['halation', 'glow', 'bloom', 'film glow'], example='Apply skill 144 with strength=0.6')
def halation(c, p):
    thr = int(float(p['threshold']) * 255); hs = float(p['strength']); bl = float(p['bloom'])
    sig = max(8, c.info['h'] / 55)
    fc = (f"[0:v]format=gbrp,split=3[base][hl][bm];"
          f"[hl]lutrgb=r='if(gt(val,{thr}),val,0)':g='if(gt(val,{thr}),val*0.45,0)':b='if(gt(val,{thr}),val*0.12,0)',gblur=sigma={sig:.0f}[glow];"
          f"[bm]lutrgb=r='if(gt(val,{thr}),val,0)':g='if(gt(val,{thr}),val,0)':b='if(gt(val,{thr}),val,0)',gblur=sigma={sig * 2.5:.0f}[bloom];"
          f"[base][glow]blend=all_mode=screen:all_opacity={hs:.2f}[x];[x][bloom]blend=all_mode=screen:all_opacity={bl:.2f},format=yuv420p[v]")
    return ffmpeg_filter(c.video, c.out, filter_complex=fc, maps=['[v]', '0:a?'])


@skill('145', 'reel-high-contrast-crush-grade', cat='reel', roll='grade', stage=52,
       purpose='Punchy high-contrast grade: crushed blacks, bright skin-safe mids, slightly desaturated colours, a touch of sharpening: '
               'the gritty "viral edit" look.',
       use='Gym, motivation, street, car reels.', skip='Soft aesthetic/wedding/food content.',
       params={'amount': (1.0, 'grade strength 0-1'), 'sharpen': (0.6, 'sharpening 0-1.5')},
       triggers=['contrast grade', 'crushed blacks', 'gritty grade', 'viral look'], example='Apply skill 145 with amount=0.8')
def crush(c, p):
    from . import luts
    from .ops_shared import _lut_pass
    lut = luts.crush()
    return _lut_pass(c, lut, extra_vf=f"unsharp=5:5:{float(p['sharpen']):.2f}", amount=float(p['amount']))


def _leak_frame(w, h, t, seed, warm=True):
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    out = np.zeros((h, w, 3), np.float32)
    cols = [(1.0, 0.45, 0.12), (1.0, 0.75, 0.3), (0.95, 0.25, 0.35)] if warm else [(0.4, 0.6, 1.0), (0.8, 0.5, 1.0), (0.3, 0.9, 1.0)]
    for i in range(3):
        cx = w * (rng.uniform(-0.2, 1.2) + 0.25 * math.sin(t * rng.uniform(0.6, 1.4) + i))
        cy = h * (rng.uniform(-0.1, 1.1) + 0.15 * math.cos(t * rng.uniform(0.5, 1.2) + i * 2))
        r = w * rng.uniform(0.35, 0.7)
        m = np.exp(-(((xx - cx) ** 2 + (yy - cy) ** 2) / (r * r)))
        out += m[..., None] * np.array(cols[i]) * rng.uniform(0.5, 0.9)
    return np.clip(out, 0, 1)


@skill('146', 'reel-light-leak-film-burn', cat='reel', roll='grade', stage=58, words='optional',
       purpose='Warm light leaks and film burns that drift across the frame (screen blend), as a transition flash or a subtle ambient layer.',
       use='Transitions between clips, intros/outros, nostalgic, travel and wedding reels.', skip='Clean tutorials.',
       params={'at': ('', 'times for burn transitions joined with | (default: whole video, subtle)'), 'dur': (0.8, 'burn length'),
               'strength': (0.55, 'strength 0-1 (ambient mode uses a third of it)'), 'warm': (True, 'warm (orange) or cool (blue)')},
       triggers=['light leak', 'film burn', 'lens flare transition'], example='Apply skill 146 with at=4.5|9.1')
def light_leak(c, p):
    from .vision import cv2
    cv = cv2()
    W, H = c.info['w'], c.info['h']
    ts = times_list(c, p['at'])
    stg = float(p['strength']); warm = as_bool(p['warm'])
    lw, lh = 96, int(96 * H / W)

    def screen(fr, leak, a):
        L = cv.resize((leak * 255 * a).astype(np.float32), (W, H))
        f = fr.astype(np.float32)
        return (255 - (255 - f) * (255 - L) / 255).astype(np.uint8)
    if not ts:
        return process_window(c.video, 0, c.info['duration'], lambda fr, t, tl, d: screen(fr, _leak_frame(lw, lh, t * 0.6, 5, warm), stg / 3), c.out, 'leak')
    cur = c.video; d = float(p['dur'])
    for i, t0 in enumerate(ts):
        def fx(fr, t, tl, dd, i=i):
            k = math.sin(math.pi * clamp(tl / dd)) ** 0.8
            return screen(fr, _leak_frame(lw, lh, tl * 3, 11 + i, warm), stg * 1.6 * k)
        nxt = c.out if i == len(ts) - 1 else tmp_path(c.video, f'leak{i}.mp4')
        process_window(cur, t0 - d / 2, t0 + d / 2, fx, nxt, f'leak{i}')
        cur = nxt
    return c.out


REEL_FONTS = {
    '147': ('bold-viral-impact', {'title_font': 'anton', 'body_font': 'montserrat-black', 'caption_font': 'montserrat-black', 'accent': '#FFE600',
                                  'rules': 'Hooks/titles Anton (Clash Display substitute) uppercase, huge, 1-4 words. Captions Montserrat Black. '
                                           'Yellow accent, thick black outlines. Max 2 fonts.'}),
    '148': ('clean-tech-modern', {'title_font': 'plus-jakarta', 'body_font': 'inter-extrabold', 'caption_font': 'inter-extrabold', 'accent': '#3B82F6',
                                  'rules': 'Titles Plus Jakarta Sans ExtraBold, sentence case. Captions Inter ExtraBold. Blue accent, glass panels, '
                                           'rounded 24 px corners.'}),
    '149': ('aesthetic-editorial', {'title_font': 'instrument-serif', 'body_font': 'geist', 'caption_font': 'geist', 'accent': '#E8D5B7',
                                    'rules': 'Titles Instrument Serif (italic for emphasis), lowercase allowed. Body/captions Geist. Warm beige '
                                             'accent, lots of space, no outlines.'}),
}
FONT_SYSTEMS.update(REEL_FONTS)


def _reel_font_system(c, p, sid):
    out = font_system(c, p, sid)
    th = theme(c.work)
    th['caption_font'] = REEL_FONTS[sid][1]['caption_font']
    if p.get('font_file'):
        th['title_font'] = p['font_file']
    json.dump(th, open(os.path.join(c.work, 'theme.json'), 'w'), indent=1)
    return out


FSR = {'accent': ('', 'override the accent colour'), 'font_file': ('', 'your own licensed .ttf/.otf for titles (e.g. ClashDisplay-Bold.otf)')}


@skill('147', 'reel-font-bold-viral-impact', cat='reel', roll='graphics', stage=1, output='file',
       purpose='Sets the reel typography to the bold viral look: Anton/Montserrat Black titles and captions, yellow accent (Clash Display if you '
               'pass your own font_file). Writes theme.json for all graphics/caption skills.',
       use='Motivation, gym, business, hype reels. Run first.', skip='Aesthetic/luxury content.',
       params=dict(FSR), triggers=['bold fonts', 'viral font', 'impact font'], example='Apply skill 147 with font_file=~/Fonts/ClashDisplay-Bold.otf')
def fs_viral(c, p):
    return _reel_font_system(c, p, '147')


@skill('148', 'reel-font-clean-tech-modern', cat='reel', roll='graphics', stage=1, output='file',
       purpose='Sets the reel typography to clean tech: Plus Jakarta Sans titles + Inter ExtraBold captions, blue accent.',
       use='Tech, finance, productivity, SaaS, education reels.', skip='Hype/gym (use 147).',
       params=dict(FSR), triggers=['clean font', 'tech font', 'modern font'], example='Apply skill 148 with accent=#22C55E')
def fs_tech(c, p):
    return _reel_font_system(c, p, '148')


@skill('149', 'reel-font-aesthetic-editorial', cat='reel', roll='graphics', stage=1, output='file',
       purpose='Sets the reel typography to aesthetic editorial: Instrument Serif titles + Geist captions, warm beige accent.',
       use='Lifestyle, fashion, wellness, food, travel reels.', skip='Hype content.',
       params=dict(FSR), triggers=['aesthetic font', 'serif font', 'editorial font'], example='Apply skill 149')
def fs_aesthetic(c, p):
    return _reel_font_system(c, p, '149')


@skill('150', 'reel-best-frame-thumbnail-cover', cat='reel', roll='export', stage=100, output='file', words='optional',
       purpose='Picks the best cover frame (sharp, face big and centred, eyes-height in the upper third, bright) and makes a 1080x1920 cover '
               'with a bold title inside the grid-safe centre (also exports the 4:5 profile-grid crop).',
       use='Every reel, at the end.', skip='When you already designed a cover.',
       params={'title': ('', 'cover title (default: none)'), 'at': ('', 'force a time instead of auto'), 'samples': (40, 'frames to score'),
               'color': ('', 'title accent colour'), 'font': ('', 'title font (default theme / Anton)')},
       triggers=['thumbnail', 'cover', 'reel cover', 'best frame'], example='Apply skill 150 with title="PROTEIN MYTH"')
def cover(c, p):
    from .vision import FaceFinder, sharpness, cv2
    cv = cv2()
    W, H, u = c.info['w'], c.info['h'], U(c)
    D = c.info['duration']
    if p['at']:
        best_t = resolve_time(p['at'], c.words, 0.0)
    else:
        ff = FaceFinder()
        n = int(p['samples']); best, best_t = -1e9, D / 2
        for i in range(n):
            t = D * (i + 0.5) / n
            fr = frame_at(c.video, t, size=(W // 3, H // 3))
            g = cv.cvtColor(fr, cv.COLOR_RGB2GRAY)
            f = ff.find(fr)
            sc = math.log1p(sharpness(g)) + g.mean() / 255 * 0.8
            if f:
                cx, cy, fw, fh = f[:4]
                sc += 3 * fw - 2 * abs(cx - 0.5) - 1.5 * abs(cy - 0.38)
            else:
                sc -= 2
            # avoid mid-word mouth shapes: prefer frames between words
            if c.words and any(w['s'] + 0.05 < t < w['e'] - 0.05 for w in c.words):
                sc -= 0.3
            if sc > best:
                best, best_t = sc, t
    fr = Image.fromarray(frame_at(c.video, best_t)).convert('RGBA')
    if p['title']:
        col = p['color'] or ACC(c)
        fnt = p['font'] or TF(c)
        words = p['title'].upper().split()
        lines = gfx.wrap(' '.join(words), fnt, 170 * u, W * 0.8)
        y = H * 0.62
        for i, ln in enumerate(lines):
            face = col if i == len(lines) - 1 else '#FFFFFF'
            im = gfx.extrude(ln, fnt, 170 * u, face=face, side=darker(face, 0.5) if face != '#FFFFFF' else None, depth=int(14 * u),
                             outline=int(6 * u), outline_fill='#111111')
            gfx.place(fr, im, W / 2, y + i * 175 * u, scale=min(1, W * 0.86 / im.width))
    base = os.path.splitext(c.video)[0]
    out = base + '_cover.jpg'
    fr.convert('RGB').save(out, quality=95)
    # 4:5 grid crop (what shows on the profile grid)
    gh = int(W * 5 / 4)
    y0 = max(0, min(H - gh, int(H * 0.5 - gh / 2)))
    fr.convert('RGB').crop((0, y0, W, y0 + gh)).save(base + '_cover_grid_4x5.jpg', quality=95)
    c.log(f'best frame at {best_t:.2f}s -> {out} (+ _cover_grid_4x5.jpg)')
    return out


# ============================================================ Template looks (173-176): used by the reel-templates formats

@skill('173', 'reel-black-white-mono-grade', cat='reel', roll='grade', stage=52,
       purpose='Full black-and-white grade for the whole reel: luminance-weighted mono, adjustable contrast and crushed blacks, '
               'optional warm/cool tint, film grain and vignette. Captions and graphics added later stay in colour.',
       use='Moody, motivational, gym and storytelling reels; the base of "B&W footage + yellow/white text" formats.',
       skip='Food, travel and product reels where colour sells the shot.',
       params={'contrast': (1.25, 'contrast 0.8-1.8'), 'brightness': (0.0, 'brightness -0.2..0.2'),
               'tone': ('neutral', 'neutral, warm (sepia hint) or cool (blue hint)'), 'grain': (0.12, 'film grain 0-0.5'),
               'vignette': (0.2, 'edge darkening 0-0.6'), 'sharpen': (0.4, 'sharpening 0-1.5')},
       triggers=['black and white', 'b&w', 'monochrome', 'mono grade', 'grayscale'], example='Apply skill 173 with contrast=1.4 grain=0.2')
def mono(c, p):
    con = float(p['contrast']); br = float(p['brightness']); g = float(p['grain']); v = float(p['vignette'])
    tint = {'warm': 'colorbalance=rs=0.06:gs=0.02:bs=-0.06:rm=0.05:bm=-0.05',
            'cool': 'colorbalance=rs=-0.05:bs=0.07:rm=-0.04:bm=0.06'}.get(str(p['tone']).lower(), '')
    vf = ['colorchannelmixer=.299:.587:.114:0:.299:.587:.114:0:.299:.587:.114', f'eq=contrast={con:.3f}:brightness={br:.3f}']
    if tint:
        vf.append(tint)
    if float(p['sharpen']) > 0:
        vf.append(f"unsharp=5:5:{float(p['sharpen']):.2f}")
    if v > 0:
        vf.append(f'vignette=angle={0.25 + v:.3f}')
    if g > 0:
        vf.append(f'noise=alls={int(g * 40)}:allf=t')
    vf.append('format=yuv420p')
    return ffmpeg_filter(c.video, c.out, vf=','.join(vf))


def _behind_plan(c, p, s, e):
    """[(t_start, t_end, [lines])] for the background words."""
    out = []
    if p['text']:
        parts = [x.strip() for x in str(p['text']).split('|') if x.strip()]
        timed = []
        for i, part in enumerate(parts):
            if '@' in part:
                txt, t = part.rsplit('@', 1); t0 = resolve_time(t.strip(), c.words, s)
            else:
                txt, t0 = part, s + i * (e - s) / len(parts)
            timed.append((t0, txt.strip()))
        timed.sort()
        for i, (t0, txt) in enumerate(timed):
            t1 = timed[i + 1][0] if i + 1 < len(timed) else e
            out.append((max(s, t0), min(e, t1), [x for x in txt.split('/') if x]))
        return out
    ws = words_between(c.words, s, e)
    if not ws:
        raise SkillError('No transcript words in that window: run 009/010 first, or pass text="NO EXCUSES@0|DISCIPLINE@2.5"')
    keys = set(k.strip().lower() for k in as_list(p['keywords'], ','))
    hold = float(p['hold'])
    picks, last = [], -99
    for w in ws:
        tok = re.sub(r"[^\w']", '', w['w'])
        if not tok:
            continue
        if keys and tok.lower() not in keys:
            continue
        if not keys and (len(tok) < 4 or w['s'] - last < hold):
            continue
        picks.append((w['s'], tok)); last = w['s']
    for i, (t0, tok) in enumerate(picks):
        t1 = min(picks[i + 1][0] if i + 1 < len(picks) else e, t0 + max(hold, 2.5))
        out.append((t0, t1, [tok]))
    return out


@skill('174', 'reel-3d-text-behind-presenter', cat='reel', roll='motion', stage=79, words='optional',
       purpose='Huge 3D extruded words placed BEHIND the presenter (AI person segmentation keeps you in front of the text). Lines alternate '
               'colours (default yellow / white), pop in on the voice and hold until the next word.',
       use='Hooks and key words in motivational, gym and talking reels; the signature look of the reel-templates formats.',
       skip='Shots where the presenter fills the whole frame (nothing left to show the text) or busy hair-flip motion.',
       params={'text': ('', 'fixed words: "NO EXCUSES@0|DISCIP/LINE@word:discipline" (| = next card, / = line break, @ = start time). '
                            'Empty = auto from the spoken words'),
               'keywords': ('', 'only these spoken words become background text (comma separated)'),
               'start': (0.0, 'start'), 'end': ('', 'end (default whole video)'), 'hold': (1.2, 'auto mode: min seconds per word'),
               'colors': ('#FFD23F,#FFFFFF', 'face colours, alternating per line'), 'font': ('', 'font (default theme title font / anton)'),
               'y': (34, 'text centre, % from the top'), 'width': (0.94, 'text width as a share of the frame'),
               'depth': (14, '3D depth in px at 1080 wide'), 'dim': (0.15, 'darken the background behind the text 0-0.6'),
               'upper': (True, 'UPPERCASE'), 'edge': (0.5, 'mask edge softness 0-1')},
       triggers=['text behind me', 'text behind presenter', 'words behind subject', '3d text background', 'depth text'],
       example='Apply skill 174 with text="STOP/SKIPPING@0|LEG DAY@word:leg"')
def behind_text(c, p):
    from .vision import Segmenter, cv2
    W, H, u = c.info['w'], c.info['h'], U(c)
    s = resolve_time(p['start'], c.words, 0.0); e = resolve_time(p['end'], c.words, c.info['duration'])
    plan = _behind_plan(c, p, s, e)
    if not plan:
        raise SkillError('Nothing to place: pass text=... or keywords=...')
    cols = as_list(p['colors'], ',') or ['#FFD23F', '#FFFFFF']
    font = p['font'] or TF(c)
    cards = []
    for t0, t1, lines in plan:
        imgs = []
        for li, ln in enumerate(lines):
            txt = ln.upper() if as_bool(p['upper']) else ln
            im = gfx.extrude(txt, font, int(260 * u), face=cols[li % len(cols)], depth=int(float(p['depth']) * u), outline=int(4 * u))
            im = im.crop(im.getbbox())
            sc = min(W * float(p['width']) / im.width, H * 0.17 / im.height)
            imgs.append(im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.LANCZOS))
        total = sum(i.height * 1.04 for i in imgs)
        if total > H * 0.55:
            k = H * 0.55 / total
            imgs = [i.resize((max(1, int(i.width * k)), max(1, int(i.height * k))), Image.LANCZOS) for i in imgs]
            total *= k
        cards.append((t0, t1, imgs, total))
    seg = Segmenter(); cv = cv2()
    k = int(3 + float(p['edge']) * 10) | 1
    cy0 = H * float(p['y']) / 100
    dim = float(p['dim'])

    def fx(fr, t, tl, d):
        live = [cd for cd in cards if cd[0] <= t < cd[1]]
        if not live:
            seg.mask(fr)   # keep the temporal smoothing warm
            return fr
        t0, t1, imgs, total = live[-1]
        q = t - t0
        pop = ease_out_back(clamp(q / 0.25)); a = clamp(q / 0.08) * clamp((t1 - t) / 0.12 + 0.0001)
        layer = Image.fromarray(fr).convert('RGBA')
        if dim > 0:
            layer.alpha_composite(Image.new('RGBA', (W, H), (0, 0, 0, int(255 * dim * a))))
        y = cy0 - total / 2
        for im in imgs:
            gfx.place(layer, im, W / 2, y + im.height * 0.52, scale=0.75 + 0.25 * pop, alpha=a)
            y += im.height * 1.04
        bg = np.asarray(layer.convert('RGB')).astype(np.float32)
        m = cv.GaussianBlur(seg.mask(fr).astype(np.float32), (k, k), 0)[..., None]
        return (fr * m + bg * (1 - m)).astype(np.uint8)
    return process_window(c.video, s, e, fx, c.out, 'behind')


@skill('175', 'reel-greenscreen-explainer-side-swap', cat='reel', roll='layout', stage=57, words='optional',
       purpose='Green-screen explainer without a green screen: your images/screenshots fill the frame and you are cut out (AI segmentation), '
               'scaled down and parked at the bottom corner, swapping sides with each new image every few seconds.',
       use='Explainers, news, reacting to a screenshot/chart/article, "here is the study" moments.',
       skip='When you have no visuals to show (use 091 captions on the plain shot).',
       params={'images': ('', 'images in order, separated by | (required)'), 'every': (5.0, 'seconds per image'),
               'at': ('', 'optional start times per image, | separated (seconds or word:xyz); overrides every'),
               'scale': (0.62, 'presenter size vs the frame 0.4-0.8'), 'side': ('right', 'first side: right or left (then alternates)'),
               'swap': (True, 'alternate sides per image'), 'start': (0.0, 'start'), 'end': ('', 'end (default: after the last image)'),
               'outline': (0, 'white sticker outline around you in px (0 = none)'), 'edge': (0.5, 'mask edge softness 0-1')},
       triggers=['green screen explainer', 'side swap', 'images behind me', 'explain over screenshots'],
       example='Apply skill 175 with images=study.png|chart.png|meme.jpg every=5')
def side_swap(c, p):
    from .vision import Segmenter, cv2
    W, H = c.info['w'], c.info['h']
    files = [f for f in as_list(p['images']) if os.path.exists(os.path.expanduser(f))]
    if not files:
        raise SkillError('images=a.png|b.png ... is required (files must exist)')
    s = resolve_time(p['start'], c.words, 0.0)
    if p['at']:
        starts = [resolve_time(x, c.words, s) for x in as_list(p['at'])][:len(files)]
    else:
        starts = [s + i * float(p['every']) for i in range(len(files))]
    e = resolve_time(p['end'], c.words, min(c.info['duration'], starts[-1] + float(p['every'])))
    bgs = [np.asarray(ImageOps.fit(Image.open(os.path.expanduser(f)).convert('RGB'), (W, H))) for f in files]
    seg = Segmenter(); cv = cv2()
    k = int(3 + float(p['edge']) * 10) | 1
    sc = clamp(float(p['scale']), 0.3, 0.9)
    pw, ph = int(W * sc), int(H * sc)
    first_right = str(p['side']).lower() != 'left'
    ol = int(p['outline'])

    def fx(fr, t, tl, d):
        i = max([j for j, st in enumerate(starts) if st <= t] or [0])
        right = first_right if not as_bool(p['swap']) else (first_right if i % 2 == 0 else not first_right)
        m = cv.GaussianBlur(seg.mask(fr).astype(np.float32), (k, k), 0)
        small = cv.resize(fr, (pw, ph), interpolation=cv.INTER_AREA).astype(np.float32)
        ms = cv.resize(m, (pw, ph))[..., None]
        out = bgs[i].astype(np.float32).copy()
        col = ms[..., 0].sum(0)
        cx = float((col * np.arange(pw)).sum() / col.sum()) if col.sum() > 1 else pw / 2
        x0 = int(W * (0.74 if right else 0.26) - cx); y0 = H - ph   # park the person's centre near the side
        q = clamp((t - starts[i]) / 0.25) if i > 0 else 1.0          # quick slide-in on each swap
        x0 = int(x0 + (1 - ease_out_cubic(q)) * (pw if right else -pw))
        xa, xb = max(0, x0), min(W, x0 + pw)
        if xb <= xa:
            return out.astype(np.uint8)
        sx = xa - x0
        reg = out[y0:H, xa:xb]
        mm = ms[:, sx:sx + (xb - xa)]
        if ol > 0:
            ring = cv.dilate((mm[..., 0] > 0.5).astype(np.uint8), np.ones((ol, ol), np.uint8)).astype(np.float32)[..., None]
            reg[:] = reg * (1 - ring) + 255 * ring
        reg[:] = small[:, sx:sx + (xb - xa)] * mm + reg * (1 - mm)
        return out.astype(np.uint8)
    return process_window(c.video, s, e, fx, c.out, 'sideswap')
