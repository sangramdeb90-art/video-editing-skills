"""Caption engines.

ASS (libass via ffmpeg): fast, any length -> long-form and simple reel styles.
PIL layers: per-word animated 3D / glass / pill / brush styles for reels (rendered per line, composited once).
"""
import math, os, re
from .common import (rgba, hexc, darker, lighter, font_file, FONT_DIR, pick_font, has_devanagari, norm_word, clamp,
                     spring, ease_out_cubic, ease_out_back, ease_in_out, tmp_path, probe, SkillError, as_list)

END_PUNCT = re.compile(r'[.!?।]$')
SOFT_PUNCT = re.compile(r'[,;:]$')


def group_lines(words, max_chars=32, max_words=7, max_dur=5.0, gap=0.55):
    """Split word list into caption lines. Honours "br": true, sentence ends and pauses."""
    lines, cur = [], []
    for w in words:
        if cur:
            txt = ' '.join(x['w'] for x in cur + [w])
            if len(txt) > max_chars or len(cur) >= max_words or w['e'] - cur[0]['s'] > max_dur or w['s'] - cur[-1]['e'] > gap:
                lines.append(cur); cur = []
        cur.append(w)
        if w.get('br') or END_PUNCT.search(w['w']) or (SOFT_PUNCT.search(w['w']) and len(cur) >= 3):
            lines.append(cur); cur = []
    if cur:
        lines.append(cur)
    return lines


def line_times(lines, lead=0.04, tail=0.3, gapless=True):
    """(start, end) per line: shows `lead` s before the first word, holds until the next line (no blank flicker)."""
    out = []
    for i, L in enumerate(lines):
        s = max(0.0, L[0]['s'] - lead)
        e = L[-1]['e'] + tail
        if i + 1 < len(lines):
            nxt = lines[i + 1][0]['s'] - lead
            e = nxt if (gapless and nxt - L[-1]['e'] < 1.0) else min(e, nxt)
        out.append((s, max(e, s + 0.3)))
    return out


NUM = re.compile(r'\d')


def auto_keywords(lines, extra=()):
    """Mark one key word per line when none is marked: numbers > words from `extra` > longest word."""
    extra = {norm_word(x) for x in extra}
    for L in lines:
        if any(w.get('k') for w in L):
            continue
        cands = [w for w in L if NUM.search(w['w'])] or [w for w in L if norm_word(w['w']) in extra]
        if not cands and len(L) >= 3:
            cands = [max(L, key=lambda w: len(norm_word(w['w'])))] if max(len(norm_word(w['w'])) for w in L) >= 6 else []
        if cands:
            cands[0]['k'] = True
    return lines


def safe_y(H, W, y, vertical=None):
    """Keep reel captions in the safe band (above IG/TikTok bottom UI, below the face area)."""
    vertical = H > W if vertical is None else vertical
    if not vertical:
        return min(max(y, 0.10), 0.93)
    return min(max(y, 0.60), 0.80)


# ======================================================================= ASS

def t_ass(t):
    cs = int(round(max(t, 0) * 100))
    return f'{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}'


def c_ass(c, alpha=0):
    r, g, b, a = rgba(c)
    if alpha == 0 and a < 255:
        alpha = 255 - a
    return f'&H{alpha:02X}{b:02X}{g:02X}{r:02X}'


def esc(s):
    return str(s).replace('\\', '\\\\').replace('{', '(').replace('}', ')').replace('\n', ' ')


def ass_font_name(name):
    """Family name that libass will find in FONT_DIR for a font key."""
    path, _ = font_file(name)
    try:
        from PIL import ImageFont
        return ImageFont.truetype(path, 20).getname()[0]
    except Exception:
        return 'Sans'


class ASS:
    def __init__(self, W, H):
        self.W, self.H = W, H
        self.styles, self.events = [], []

    def style(self, name, fontname, size, primary='#FFFFFF', secondary='#FFFFFF', outline='#000000', back='#000000',
              bold=True, italic=False, border_style=1, outline_w=3, shadow_w=1, align=2, ml=60, mr=60, mv=60,
              back_alpha=0x80, spacing=0):
        self.styles.append(
            f'Style: {name},{fontname},{int(size)},{c_ass(primary)},{c_ass(secondary)},{c_ass(outline)},{c_ass(back, back_alpha)},'
            f'{-1 if bold else 0},{-1 if italic else 0},0,0,100,100,{spacing},0,{border_style},{outline_w},{shadow_w},{align},{ml},{mr},{int(mv)},1')

    def add(self, s, e, text, style='S', layer=0):
        self.events.append(f'Dialogue: {layer},{t_ass(s)},{t_ass(e)},{style},,0,0,0,,{text}')

    def text(self):
        return '\n'.join(['[Script Info]', 'ScriptType: v4.00+', f'PlayResX: {self.W}', f'PlayResY: {self.H}', 'WrapStyle: 2',
                          'ScaledBorderAndShadow: yes', '', '[V4+ Styles]',
                          'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, '
                          'Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, '
                          'MarginR, MarginV, Encoding'] + self.styles +
                         ['', '[Events]', 'Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text'] + self.events) + '\n'


def burn_ass(video, ass_text, out, name='captions'):
    from .media import ffmpeg_filter
    p = tmp_path(video, f'{name}.ass')
    open(p, 'w', encoding='utf-8').write(ass_text)
    def q(x):
        return x.replace('\\', '/').replace(':', '\\:').replace("'", "\\'")
    os.makedirs(FONT_DIR, exist_ok=True)
    return ffmpeg_filter(video, out, vf=f"subtitles='{q(p)}':fontsdir='{q(FONT_DIR)}'")


def ass_captions(video, words, style, opts):
    """Build ASS for the named style. opts: font, size, hl, color, y (0-100 % from top), box_alpha, upper, accent_font."""
    info = probe(video)
    W, H = info['w'], info['h']
    vertical = H > W
    unit = (W if vertical else H) / 1080
    fnt = opts.get('font') or ('poppins' if vertical else 'inter-bold')
    if any(has_devanagari(w['w']) for w in words[:50]):
        fnt = pick_font(fnt, 'क')
    fam = ass_font_name(fnt)
    size = float(opts.get('size', 1.0)) * (84 if vertical else 50) * unit
    hl = opts.get('hl', '#FFD23F')
    y = float(opts.get('y', 72 if vertical else 92))
    if opts.get('safe', True) and vertical:
        y = safe_y(H, W, y / 100) * 100
    mv = int(H * (100 - y) / 100)
    a = ASS(W, H)
    maxc = int(opts.get('max_chars', 16 if vertical else 42))
    maxw = int(opts.get('max_words', 4 if vertical else 9))
    lines = group_lines(words, maxc, maxw)
    times = line_times(lines)
    upper = opts.get('upper', False)
    U = (lambda s: s.upper()) if upper else (lambda s: s)
    kwords = as_list(opts.get('keywords', ''), ',')

    if style in ('clean', 'srt-burn'):
        a.style('S', fam, size, outline='#000000', outline_w=max(2, size / 18), shadow_w=max(1, size / 30), mv=mv, back_alpha=0x90)
        for L, (s, e) in zip(lines, times):
            a.add(s, e, '{\\fad(80,80)}' + esc(U(' '.join(w['w'] for w in L))))
    elif style == 'box':
        a.style('S', fam, size, outline='#000000', back='#000000', border_style=3, outline_w=max(6, size * 0.28), shadow_w=0, mv=mv,
                back_alpha=int(255 * (1 - float(opts.get('box_alpha', 0.6)))))
        for L, (s, e) in zip(lines, times):
            a.add(s, e, '{\\fad(60,60)}' + esc(U(' '.join(w['w'] for w in L))))
    elif style == 'bilingual':
        from .translit import to_hinglish
        cues = opts.get('cues')  # [{s,e,top,bottom}] written by Claude (e.g. English translation on top)
        a.style('T', fam, size * 0.92, outline='#000000', outline_w=max(2, size / 16), shadow_w=1, mv=mv + size * 1.25)
        a.style('B', ass_font_name(pick_font(fnt, 'क')), size * 0.92, primary=opts.get('color2', '#FFE08A'), outline='#000000',
                outline_w=max(2, size / 16), shadow_w=1, mv=mv)
        if cues:
            for c in cues:
                a.add(c['s'], c['e'], esc(c['top']), 'T'); a.add(c['s'], c['e'], esc(c['bottom']), 'B')
        else:
            for L, (s, e) in zip(lines, times):
                txt = ' '.join(w['w'] for w in L)
                top = to_hinglish(txt) if has_devanagari(txt) else txt
                bottom = txt if has_devanagari(txt) else (L[0].get('alt') or '')
                a.add(s, e, esc(top), 'T')
                if bottom:
                    a.add(s, e, esc(bottom), 'B')
    elif style == 'speaker':
        cols = as_list(opts.get('colors', '#FFFFFF|#FFE08A|#9FD8FF|#B8F5C8'))
        for i, c in enumerate(cols):
            a.style(f'P{i + 1}', fam, size, primary=c, outline='#000000', outline_w=max(2, size / 18), shadow_w=1, mv=mv)
        for L, (s, e) in zip(lines, times):
            spk = int(L[0].get('spk', 1))
            name = (opts.get('names') or {}).get(str(spk)) if isinstance(opts.get('names'), dict) else None
            pre = f'{{\\b0\\fscx80\\fscy80}}{esc(name)}: {{\\b1\\fscx100\\fscy100}}' if name else ''
            a.add(s, e, pre + esc(U(' '.join(w['w'] for w in L))), f'P{min(spk, len(cols))}')
    elif style == 'keyword':
        a.style('S', fam, size, outline='#000000', outline_w=max(2, size / 18), shadow_w=1, mv=mv)
        lines = auto_keywords(lines, kwords)
        for L, (s, e) in zip(lines, times):
            parts = [(f'{{\\c{c_ass(hl)}}}' + esc(U(w['w'])) + '{\\c&HFFFFFF&}') if w.get('k') else esc(U(w['w'])) for w in L]
            a.add(s, e, '{\\fad(80,80)}' + ' '.join(parts))
    elif style == 'hormozi':
        lines = group_lines(words, int(opts.get('max_chars', 14)), int(opts.get('max_words', 3)))
        times = line_times(lines, tail=0.15)
        lines = auto_keywords(lines, kwords)
        cols = as_list(opts.get('colors', '#FFFFFF|#FFE600|#3DFF6E'))
        a.style('S', ass_font_name(opts.get('font') or 'montserrat-black'), size * 1.15, outline='#000000',
                outline_w=max(4, size / 8), shadow_w=max(2, size / 14), mv=mv, back_alpha=0x40)
        k = 0
        for L, (s, e) in zip(lines, times):
            parts = []
            for w in L:
                if w.get('k'):
                    k += 1
                    c = cols[1 + (k % (len(cols) - 1))] if len(cols) > 1 else cols[0]
                    parts.append(f'{{\\c{c_ass(c)}\\fscx112\\fscy112}}' + esc(w['w'].upper()) + f'{{\\c{c_ass(cols[0])}\\fscx100\\fscy100}}')
                else:
                    parts.append(esc(w['w'].upper()))
            a.add(s, e, '{\\fscx85\\fscy85\\t(0,70,\\fscx108\\fscy108)\\t(70,140,\\fscx100\\fscy100)}' + ' '.join(parts))
    elif style == 'karaoke':
        a.style('S', fam, size, primary=hl, secondary=opts.get('color', '#FFFFFF'), outline='#000000', outline_w=max(2, size / 16),
                shadow_w=1, mv=mv)
        for L, (s, e) in zip(lines, times):
            parts, cur = [], s
            for j, w in enumerate(L):
                ws = w['s']
                if ws > cur:
                    parts.append(f'{{\\k{int((ws - cur) * 100)}}}')
                dur = (L[j + 1]['s'] if j + 1 < len(L) else w['e']) - ws
                parts.append(f'{{\\kf{max(1, int(dur * 100))}}}' + esc(U(w['w'])) + ' ')
                cur = ws + dur
            a.add(s, e, ''.join(parts).rstrip())
    elif style == 'bounce':
        a.style('S', fam, size, outline='#000000', outline_w=max(3, size / 12), shadow_w=2, mv=mv)
        lines = auto_keywords(lines, kwords)
        for L, (s, e) in zip(lines, times):
            for j, w in enumerate(L):
                ws = max(s, w['s'] - 0.04)
                we = (L[j + 1]['s'] - 0.04) if j + 1 < len(L) else e
                parts = []
                for k2, x in enumerate(L[:j + 1]):
                    col = f'{{\\c{c_ass(hl)}}}' if x.get('k') else '{\\c&HFFFFFF&}'
                    if k2 == j:
                        parts.append('{\\fscx0\\fscy0\\t(0,90,\\fscx118\\fscy118)\\t(90,170,\\fscx100\\fscy100)}' + col + esc(U(x['w'])))
                    else:
                        parts.append('{\\fscx100\\fscy100}' + col + esc(U(x['w'])))
                ghost = ''.join(' {\\alpha&HFF&}' + esc(U(x['w'])) for x in L[j + 1:])
                a.add(ws, max(we, ws + 0.05), ' '.join(parts) + ghost)
    elif style == 'typewriter':
        mono = ass_font_name(opts.get('font') or 'jetbrains-mono')
        a.style('S', mono, size * 0.9, outline='#000000', outline_w=max(2, size / 20), shadow_w=0, mv=mv,
                border_style=3 if opts.get('box') else 1, back_alpha=0x70)
        cursor = opts.get('cursor', '▌')
        for L, (s, e) in zip(lines, times):
            text = U(' '.join(w['w'] for w in L))
            # letters revealed in time with each word
            marks = []
            pos = 0
            for j, w in enumerate(L):
                ws = w['s']; we = L[j + 1]['s'] if j + 1 < len(L) else w['e']
                n = len(w['w'])
                for c in range(n + (1 if j + 1 < len(L) else 0)):
                    marks.append((ws + (we - ws) * 0.7 * c / max(n, 1), pos + c + 1))
                pos += n + 1
            marks = [(max(s, t), p) for t, p in marks]
            for k2, (t, p) in enumerate(marks):
                t2 = marks[k2 + 1][0] if k2 + 1 < len(marks) else e
                if t2 - t < 0.01:
                    continue
                vis = esc(text[:p]); hid = esc(text[p:])
                a.add(t, t2, vis + '{\\alpha&H00&}' + cursor + '{\\alpha&HFF&}' + hid)
    elif style == 'dual-font':
        lines = auto_keywords(lines, kwords)
        serif = ass_font_name(opts.get('accent_font') or 'instrument-serif-italic')
        a.style('S', ass_font_name(opts.get('font') or 'montserrat-black'), size, outline='#000000', outline_w=max(2, size / 20),
                shadow_w=2, mv=mv)
        for L, (s, e) in zip(lines, times):
            parts = [(f'{{\\fn{serif}\\i1\\b0\\fscx118\\fscy118\\c{c_ass(hl)}}}' + esc(w['w'].lower()) +
                      f'{{\\fn{a.styles[0].split(",")[1]}\\i0\\b1\\fscx100\\fscy100\\c&HFFFFFF&}}') if w.get('k') else esc(w['w'].upper())
                     for w in L]
            a.add(s, e, '{\\fad(70,70)}' + ' '.join(parts))
    elif style == 'whisper':
        a.style('S', ass_font_name(opts.get('font') or 'geist'), size * 0.62, primary=opts.get('color', '#FFFFFF'), outline='#000000',
                outline_w=0, shadow_w=max(1, size / 40), mv=mv, bold=False, back_alpha=0x60)
        for L, (s, e) in zip(lines, times):
            a.add(s, e, '{\\fad(180,180)\\blur0.6}' + esc(' '.join(w['w'] for w in L).lower().rstrip('.')))
    else:
        raise SkillError(f'Unknown caption style {style}')
    return a.text()


def srt(words, max_chars=42, lines_per=2):
    lines = group_lines(words, max_chars * lines_per, 14, max_dur=6.0, gap=0.8)
    times = line_times(lines, lead=0.05, tail=0.35, gapless=False)

    def ts(t):
        ms = int(round(max(t, 0) * 1000))
        return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'

    def two(text):
        if len(text) <= max_chars:
            return text
        ws = text.split(' ')
        best = min(range(1, len(ws)), key=lambda i: abs(len(' '.join(ws[:i])) - len(' '.join(ws[i:]))))
        return ' '.join(ws[:best]) + '\n' + ' '.join(ws[best:])
    out = []
    for i, (L, (s, e)) in enumerate(zip(lines, times), 1):
        out.append(f"{i}\n{ts(s)} --> {ts(e)}\n{two(' '.join(w['w'] for w in L))}\n")
    return '\n'.join(out)


# ======================================================================= PIL (reel) captions

class PilCaptions:
    """Per-line layers with per-word animation. style: extrude | tilt | metallic | pill | glass | neon | brush | tape | emoji"""

    def __init__(self, video, words, style, opts):
        from . import gfx
        self.g = gfx
        info = probe(video)
        self.W, self.H, self.fps = info['w'], info['h'], info['fps']
        self.vertical = self.H > self.W
        self.unit = (self.W if self.vertical else self.H) / 1080
        self.style, self.o = style, opts
        self.font = opts.get('font') or {'metallic': 'anton', 'tape': 'anton', 'neon': 'montserrat-black'}.get(style, 'poppins')
        self.size = float(opts.get('size', 1.0)) * (80 if self.vertical else 58) * self.unit
        if style == 'metallic':
            self.size *= 1.5
        self.hl = opts.get('hl', {'extrude': '#FFCD28', 'pill': '#7C3AED', 'neon': '#39FF14', 'brush': '#FFE600',
                                  'tape': '#FFD60A', 'metallic': '#FFD700', 'glass': '#FFE600', 'tilt': '#FFCD28',
                                  'emoji': '#FFE600'}.get(style, '#FFD23F'))
        y = float(opts.get('y', 72.7 if self.vertical else 86)) / 100
        self.y = (safe_y(self.H, self.W, y) if opts.get('safe', True) else y) * self.H
        maxc = int(opts.get('max_chars', 18 if self.vertical else 34))
        maxw = int(opts.get('max_words', 4 if self.vertical else 7))
        if style == 'metallic':
            maxc, maxw = 12, 2
        self.lines = auto_keywords(group_lines(words, maxc, maxw), as_list(opts.get('keywords', ''), ','))
        self.times = line_times(self.lines)
        self.upper = opts.get('upper', style in ('metallic', 'tape', 'neon'))
        self.track = None
        if style == 'tilt':
            from .vision import track_faces
            self.track = track_faces(video, 0, None, 0.1)
        self.cache = {}

    def word_img(self, text, state):
        k = (text, state)
        if k in self.cache:
            return self.cache[k]
        g, s, st = self.g, self.size, self.style
        text = text.upper() if self.upper else text
        if st in ('extrude', 'tilt', 'emoji'):
            face = self.hl if state in ('key', 'active') else '#FFFFFF'
            if state == 'active' and self.o.get('active_color'):
                face = self.o['active_color']
            im = g.extrude(text, self.font, s, face=face, side=None if face == '#FFFFFF' else darker(face, 0.5),
                           depth=max(4, int(s * 0.11)), outline=max(2, int(s * 0.035)), outline_fill='#141414')
        elif st == 'metallic':
            im = g.metallic_text(text, self.font, s, base=self.hl if state != 'plain' else '#E8E8E8', depth=max(5, int(s * 0.09)))
        elif st == 'neon':
            col = self.hl if state in ('key', 'active') else '#FFFFFF'
            base = g.text_img(text, self.font, s, fill='#FFFFFF' if col == '#FFFFFF' else lighter(col, 0.6), stroke=max(2, int(s * 0.03)),
                              stroke_fill=col if col != '#FFFFFF' else '#222222')
            im = g.glow(base, radius=int(s * 0.25), color=col, strength=2.2 if state != 'plain' else 1.2) if col != '#FFFFFF' else \
                g.shadow(base, radius=int(s * 0.08), offset=(0, int(s * 0.05)), color=(0, 0, 0, 170))
        else:  # pill, glass, brush, tape: plain bold white text with soft shadow
            col = '#111111' if (st == 'tape' and state in ('key', 'active')) else '#FFFFFF'
            base = g.text_img(text, self.font, s, fill=col, stroke=max(1, int(s * 0.02)) if col == '#FFFFFF' else 0,
                              stroke_fill='#000000')
            im = g.shadow(base, radius=max(3, int(s * 0.06)), offset=(0, int(s * 0.04)), color=(0, 0, 0, 150)) if col == '#FFFFFF' else base
        self.cache[k] = im
        return im

    def layout(self, L):
        imgs = [self.word_img(w['w'], 'plain') for w in L]
        gap = self.size * (0.22 if self.style not in ('extrude', 'tilt', 'metallic', 'emoji') else 0.05)
        # trim the shadow pad so spacing looks even
        widths = [im.width for im in imgs]
        total = sum(widths) + gap * (len(L) - 1)
        maxw = self.W * 0.9
        scale = min(1.0, maxw / total) if total else 1
        x = self.W / 2 - total * scale / 2
        pos = []
        for wdt in widths:
            pos.append(x + wdt * scale / 2); x += (wdt + gap) * scale
        return pos, scale

    def layers(self):
        from .media import Layer
        out = []
        for i, (L, (s, e)) in enumerate(zip(self.lines, self.times)):
            pos, scale = self.layout(L)
            glass = None
            if self.style == 'glass':
                total = (pos[-1] - pos[0]) + self.word_img(L[-1]['w'], 'plain').width * scale / 2 + self.word_img(L[0]['w'], 'plain').width * scale / 2
                bw, bh = total + self.size * 0.9, self.size * 1.55
                glass = [(self.W / 2 - bw / 2, self.y - bh / 2, bw, bh, bh / 2)]
            out.append(Layer(s, e, self._drawer(L, s, e, pos, scale, glass), glass=glass, blur=22, name=f'cap{i:03d}'))
        return out

    def _drawer(self, L, s0, e0, pos, scale, glass):
        g, W, H = self.g, self.W, self.H
        from PIL import ImageDraw, Image, ImageFilter
        st = self.style
        lead = 0.04

        def draw(t, dur):
            T = s0 + t
            im = g.canvas(W, H)
            out_a = clamp((e0 - T) / 0.08) if self.o.get('fade_out', False) else 1.0
            active = None
            for j, w in enumerate(L):
                if w['s'] - lead <= T:
                    active = j
            if glass:
                x, y, bw, bh, r = glass[0]
                card = g.glass_card(bw, bh, r, tint=(18, 18, 22, 110), border=(255, 255, 255, 60))
                g.place(im, card, x + bw / 2, y + bh / 2, alpha=clamp(t / 0.12) * out_a)
            # background marks behind the active / key word
            for j, w in enumerate(L):
                p = (T - (w['s'] - lead))
                if p < 0:
                    continue
                wi = self.word_img(w['w'], 'plain')
                ww, wh = wi.width * scale, wi.height * scale
                cx = pos[j]
                if st == 'pill' and j == active:
                    # the pill slides from the previous word to this one
                    prev = pos[j - 1] if j else cx
                    k = ease_out_back(clamp(p / 0.16))
                    px = prev + (cx - prev) * k
                    pw = ww * 0.92 + self.size * 0.35
                    pill = g.rounded(pw, self.size * 1.25, self.size * 0.3, self.hl)
                    g.place(im, pill, px, self.y + self.size * 0.04, scale=0.9 + 0.1 * clamp(p / 0.1), alpha=out_a)
                if st == 'brush' and (w.get('k') or j == active and self.o.get('all_words')):
                    k = ease_out_cubic(clamp(p / 0.25))
                    bw_, bh_ = int(ww + self.size * 0.5), int(self.size * 0.95)
                    stroke = self._brush(bw_, bh_)
                    cut = stroke.crop((0, 0, max(1, int(bw_ * k)), bh_))
                    g.place(im, cut, cx - bw_ / 2, self.y - bh_ / 2 + self.size * 0.1, anchor='topleft', alpha=out_a)
                if st == 'tape' and w.get('k'):
                    k = ease_out_cubic(clamp(p / 0.18))
                    tw, th = int(ww + self.size * 0.45), int(self.size * 1.2)
                    tape = self._tape(tw, th)
                    g.place(im, tape, cx, self.y + self.size * 0.05, scale=0.6 + 0.4 * k, alpha=k * out_a, rotate=-3)
            for j, w in enumerate(L):
                p = T - (w['s'] - lead)
                if p < 0 and not self.o.get('show_line', st in ('pill', 'glass', 'karaoke')):
                    continue
                state = 'key' if w.get('k') else 'plain'
                if st in ('extrude', 'tilt', 'emoji') and j == active and self.o.get('active'):
                    state = 'active'
                if st == 'neon' and j == active:
                    state = 'active' if w.get('k') else state
                if st == 'tape' and w.get('k'):
                    state = 'key'
                wi = self.word_img(w['w'], state)
                if p < 0:
                    g.place(im, wi, pos[j], self.y, scale=scale, alpha=0.35 * out_a)
                    continue
                if st in ('extrude', 'tilt', 'emoji', 'metallic'):
                    k = spring(clamp(p / 0.22), 0.16)
                    rise = (1 - ease_out_cubic(clamp(p / 0.18))) * self.size * 0.35
                    g.place(im, wi, pos[j], self.y + rise, scale=scale * max(0.01, k), alpha=clamp(p / 0.08) * out_a)
                    if st == 'emoji' and (w.get('k') or self._emoji(w['w']) is not None):
                        em = self._emoji(w['w'])
                        if em is not None:
                            k2 = spring(clamp((p - 0.05) / 0.3), 0.25)
                            bob = math.sin((p) * 4) * self.size * 0.06
                            g.place(im, em, pos[j], self.y - self.size * 1.35 + bob, scale=max(0.01, k2), alpha=clamp(p / 0.1) * out_a)
                elif st == 'neon':
                    flick = 1.0 if p > 0.12 else (0.4 if int(p * 60) % 2 else 1.0)
                    g.place(im, wi, pos[j], self.y, scale=scale, alpha=flick * out_a)
                else:
                    k = ease_out_cubic(clamp(p / 0.12))
                    g.place(im, wi, pos[j], self.y + (1 - k) * self.size * 0.2, scale=scale, alpha=k * out_a)
            if st == 'tilt' and self.track:
                from .vision import face_at
                ts, tr, _ = self.track
                f = face_at(ts, tr, T)
                tilt_x = (f[0] - 0.5) * float(self.o.get('tilt', 1.6))
                band = im.crop((0, int(self.y - self.size * 1.6), W, int(self.y + self.size * 1.6)))
                band = g.perspective(band, tilt_x=tilt_x, tilt_y=0.25)
                im2 = g.canvas(W, H); im2.alpha_composite(band, (0, int(self.y - self.size * 1.6)))
                im = im2
            return im
        return draw

    def _brush(self, w, h):
        k = ('brush', w, h)
        if k not in self.cache:
            from PIL import Image, ImageDraw, ImageFilter
            import random
            rnd = random.Random(w * 7 + h)
            im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            col = rgba(self.hl)
            for i in range(18):  # bristle strokes
                y = h * 0.18 + (h * 0.64) * i / 17 + rnd.uniform(-2, 2)
                d.line([(rnd.uniform(0, w * 0.05), y), (w - rnd.uniform(0, w * 0.06), y + rnd.uniform(-3, 3))],
                       fill=col[:3] + (rnd.randint(150, 235),), width=max(2, int(h * 0.09)))
            im = im.filter(ImageFilter.GaussianBlur(0.8))
            self.cache[k] = im
        return self.cache[k]

    def _tape(self, w, h):
        k = ('tape', w, h)
        if k not in self.cache:
            from PIL import Image, ImageDraw
            im = Image.new('RGBA', (w, h), rgba(self.hl))
            d = ImageDraw.Draw(im)
            for x in range(0, w, 6):  # torn ends
                d.polygon([(x, 0), (x + 3, 4), (x + 6, 0)], fill=(0, 0, 0, 0))
                d.polygon([(x, h), (x + 3, h - 4), (x + 6, h)], fill=(0, 0, 0, 0))
            self.cache[k] = self.g.shadow(im, radius=6, offset=(0, 5), color=(0, 0, 0, 120))
        return self.cache[k]

    def _emoji(self, word):
        e = EMOJI.get(norm_word(word))
        if not e:
            for kw, em in EMOJI.items():
                if len(kw) > 3 and norm_word(word).startswith(kw):
                    e = em; break
        if not e:
            return None
        k = ('emoji', e)
        if k not in self.cache:
            self.cache[k] = self.g.emoji_img(e, int(self.size * 1.6))
        return self.cache[k]


EMOJI = {'fire': '🔥', 'hot': '🔥', 'money': '💰', 'rupees': '💰', 'price': '💸', 'cheap': '💸', 'protein': '🥩', 'egg': '🥚',
         'eggs': '🥚', 'chicken': '🍗', 'gym': '🏋️', 'workout': '🏋️', 'lift': '🏋️', 'muscle': '💪', 'muscles': '💪', 'strong': '💪',
         'strength': '💪', 'arms': '💪', 'run': '🏃', 'running': '🏃', 'cardio': '🏃', 'heart': '❤️', 'love': '❤️', 'sleep': '😴',
         'water': '💧', 'time': '⏰', 'fast': '⚡', 'speed': '⚡', 'power': '⚡', 'battery': '🔋', 'charging': '🔌', 'car': '🚗',
         'drive': '🚗', 'engine': '⚙️', 'brain': '🧠', 'think': '🤔', 'idea': '💡', 'tip': '💡', 'secret': '🤫', 'warning': '⚠️',
         'mistake': '❌', 'wrong': '❌', 'galat': '❌', 'right': '✅', 'correct': '✅', 'sahi': '✅', 'win': '🏆', 'best': '🏆',
         'goal': '🎯', 'target': '🎯', 'focus': '🎯', 'growth': '📈', 'results': '📈', 'result': '📈', 'up': '📈', 'down': '📉',
         'fat': '🍔', 'sugar': '🍬', 'diet': '🥗', 'food': '🍽️', 'coffee': '☕', 'phone': '📱', 'video': '🎬', 'camera': '📷',
         'travel': '✈️', 'trip': '✈️', 'mountain': '⛰️', 'beach': '🏖️', 'stop': '🛑', 'boom': '💥', 'crazy': '🤯', 'shocking': '😱',
         'happy': '😄', 'sad': '😢', 'laugh': '😂', 'pain': '😣', 'cold': '🥶', 'calories': '🔥', 'calorie': '🔥', 'weight': '⚖️',
         'scale': '⚖️', 'pump': '💪', 'legs': '🦵', 'back': '🔙', 'science': '🔬', 'study': '📚', 'research': '🔬', 'doctor': '🩺',
         'health': '🩺', 'rich': '💎', 'king': '👑', 'number': '🔢', 'yes': '👍', 'no': '🙅'}
