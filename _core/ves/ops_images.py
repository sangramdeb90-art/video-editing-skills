"""Skills 151-172: Instagram carousels (1080x1350 slides) and photo/image editing (single files or whole folders)."""
import json, math, os, re, shutil, zipfile
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps, ImageEnhance
from .registry import skill
from .common import run, SkillError, as_list, as_bool, rgba, darker, lighter, clamp, theme, probe
from . import gfx

IMG_EXT = ('.jpg', '.jpeg', '.png', '.webp', '.heic', '.tif', '.tiff', '.bmp')
SW, SH = 1080, 1350          # Instagram portrait carousel slide (4:5)
TF = lambda c, d='montserrat-black': theme(c.work).get('title_font') or d  # noqa: E731
BF = lambda c, d='inter-semibold': theme(c.work).get('body_font') or d     # noqa: E731
ACC = lambda c, d='#FFD23F': theme(c.work).get('accent') or d             # noqa: E731

STYLES = {  # background, text, muted, card
    'dark': ('#0E0E12', '#FFFFFF', (255, 255, 255, 150), (255, 255, 255, 18)),
    'light': ('#F6F3EE', '#111111', (17, 17, 17, 140), (0, 0, 0, 14)),
    'accent': (None, '#111111', (17, 17, 17, 150), (255, 255, 255, 60)),
}


# ---------------------------------------------------------------- helpers

def _open(path):
    if path.lower().endswith('.heic'):
        try:
            import pillow_heif  # noqa: F401
            pillow_heif.register_heif_opener()
        except Exception:
            raise SkillError('HEIC needs pillow-heif (pip install pillow-heif) or export as JPG first')
    im = Image.open(path)
    return ImageOps.exif_transpose(im)


def _inputs(c):
    """The input image(s): a single image, or every image in a folder (sorted)."""
    v = c.video
    if v and os.path.isdir(v):
        files = sorted(os.path.join(v, f) for f in os.listdir(v) if f.lower().endswith(IMG_EXT) and not f.startswith('.'))
        if not files:
            raise SkillError(f'No images in {v}')
        return files
    if v and v.lower().endswith(IMG_EXT):
        return [v]
    raise SkillError('Give an image (jpg/png/webp/heic) or a folder of images')


def _out_img(c, ext='.jpg'):
    return os.path.splitext(c.out)[0] + ext


def _save(im, path, quality=95):
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True)
    if path.lower().endswith(('.jpg', '.jpeg')):
        im.convert('RGB').save(path, quality=quality, optimize=True, progressive=True)
    else:
        im.save(path)
    return path


def _per_image(c, fn, ext=None, suffix=None):
    """Apply fn(PIL image, path) -> PIL image to one image (-> <name>_<id>.ext) or a folder (-> <folder>_<id>/)."""
    files = _inputs(c)
    sid = c.skill.id
    if len(files) == 1 and not os.path.isdir(c.video):
        f = files[0]
        e = ext or os.path.splitext(f)[1].lower().replace('.heic', '.jpg')
        out = _out_img(c, e)
        _save(fn(_open(f), f), out)
        return out
    od = c.video.rstrip('/\\') + f'_{suffix or sid}'
    os.makedirs(od, exist_ok=True)
    for i, f in enumerate(files):
        e = ext or os.path.splitext(f)[1].lower().replace('.heic', '.jpg')
        _save(fn(_open(f), f), os.path.join(od, os.path.splitext(os.path.basename(f))[0] + e))
        c.log(f'  {i + 1}/{len(files)} {os.path.basename(f)}')
    return od


def _slides_dir(c, name='slides'):
    if c.video and os.path.isdir(c.video):
        d = os.path.join(c.video, f'{c.skill.id}_{name}')
    else:
        d = f'{os.path.splitext(c.video)[0]}_{c.skill.id}_{name}'
    os.makedirs(d, exist_ok=True)
    for f in os.listdir(d):
        if f.endswith('.png'):
            os.remove(os.path.join(d, f))
    return d


def _bg(c, style):
    b = STYLES.get(style, STYLES['dark'])[0] or ACC(c)
    im = Image.new('RGBA', (SW, SH), rgba(b))
    if style == 'dark':  # subtle top glow so flat black doesn't look dead
        g = Image.new('RGBA', (SW, SH), (0, 0, 0, 0))
        ImageDraw.Draw(g).ellipse([-300, -500, SW + 300, 500], fill=rgba(ACC(c), 0.10))
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(160)))
    return im


def _chrome(c, im, i, n, style, handle='', arrow=True):
    """Handle top-left, page count top-right, progress dots + swipe arrow at the bottom."""
    txt, muted = STYLES.get(style, STYLES['dark'])[1], STYLES.get(style, STYLES['dark'])[2]
    if handle:
        gfx.place(im, gfx.text_img(handle, 'inter-semibold', 30, fill=muted), 70, 80, anchor='left')
    gfx.place(im, gfx.text_img(f'{i + 1}/{n}', 'inter-semibold', 30, fill=muted), SW - 70, 80, anchor='right')
    d = ImageDraw.Draw(im)
    x0 = SW / 2 - (n - 1) * 14
    for k in range(n):
        r = 7 if k == i else 5
        d.ellipse([x0 + k * 28 - r, SH - 80 - r, x0 + k * 28 + r, SH - 80 + r], fill=rgba(txt) if k == i else muted)
    if arrow and i < n - 1:
        ax, ay = SW - 90, SH - 80
        d.line([ax - 34, ay, ax + 10, ay], fill=rgba(txt), width=5)
        d.polygon([(ax + 22, ay), (ax + 4, ay - 14), (ax + 4, ay + 14)], fill=rgba(txt))
    return im


def _text_block(im, text, fnt, size, fill, x, y, max_w, align='left', spacing=1.15, max_h=None):
    lines = gfx.wrap(text, fnt, size, max_w)
    img = gfx.multiline(lines, fnt, size, fill=fill, align=align, spacing=spacing)
    sc = min(1.0, (max_h / img.height) if max_h and img.height > max_h else 1.0)
    gfx.place(im, img, x if align == 'left' else x - img.width * sc / 2, y, scale=sc, anchor='topleft')
    return y + img.height * sc


def _save_slides(c, slides, d):
    paths = []
    for i, s in enumerate(slides):
        p = os.path.join(d, f'slide_{i + 1:02d}.png')
        s.convert('RGB').save(p)
        paths.append(p)
    c.log(f'{len(paths)} slides in {d}')
    return d


def _read_script(c, text):
    if text:
        raw = text.replace('||', '\n\n')
    elif c.video and c.video.lower().endswith(('.txt', '.md')):
        raw = open(c.video, encoding='utf-8').read()
    else:
        raise SkillError('Give a .txt/.md script as the input, or text="Hook||Slide 2 title|body||..."')
    blocks = [b.strip() for b in re.split(r'\n\s*(?:---+\s*)?\n|\n---+\n', raw) if b.strip()]
    out = []
    for b in blocks:
        lines = [x.strip().lstrip('#').strip() for x in b.replace('|', '\n').splitlines() if x.strip()]
        out.append((lines[0], ' '.join(lines[1:])))
    return out


CAR = {'style': ('dark', 'dark, light or accent'), 'handle': ('@yourhandle', 'handle shown on every slide ("" = none)')}


# ============================================================ Carousels (151-161)

@skill('151', 'carousel-text-slides-from-script', cat='carousel', roll='carousel', stage=10, output='file', words=None,
       purpose='Turns a script into a finished Instagram carousel: a big hook slide, one idea per slide (title + body), page numbers, '
               'progress dots, swipe arrows and a save/follow end slide, as 1080x1350 PNGs in your theme fonts.',
       use='Educational/tips carousels, repurposing a reel script or a YouTube chapter list.', skip='Photo-led carousels (use 152/159).',
       params=dict(CAR, text=('', 'script if no .txt input: "Hook||Title|body||Title|body" (blank line or --- between slides in a file)'),
                   cta=('Save this for your next workout', 'end slide line ("" = no end slide)')),
       inputs='script.txt / script.md (or text=...)', triggers=['carousel', 'instagram carousel', 'text slides', 'slides from script'],
       example='Apply skill 151 to tips.txt with style=light handle=@sangram.fit')
def car_script(c, p):
    blocks = _read_script(c, p['text'])
    st = p['style']; txt, muted = STYLES[st][1], STYLES[st][2]
    acc = ACC(c)
    n = len(blocks) + (1 if p['cta'] else 0)
    slides = []
    for i, (title, body) in enumerate(blocks):
        im = _bg(c, st)
        if i == 0:
            gfx.place(im, gfx.rounded(120, 12, 6, acc), 70, 470, anchor='left')
            y = _text_block(im, title.upper(), TF(c), 118, txt, 70, 510, SW - 140, spacing=1.0, max_h=560)
            if body:
                _text_block(im, body, BF(c), 44, muted, 70, y + 40, SW - 140, max_h=260)
        else:
            gfx.place(im, gfx.text_img(f'{i:02d}', TF(c), 150, fill=acc), 70, 300, anchor='left')
            y = _text_block(im, title, TF(c), 76, txt, 70, 420, SW - 140, spacing=1.05, max_h=330)
            if body:
                _text_block(im, body, BF(c), 44, muted, 70, y + 40, SW - 140, spacing=1.35, max_h=SH - y - 260)
        slides.append(_chrome(c, im, i, n, st, p['handle']))
    if p['cta']:
        slides.append(_cta_slide(c, p['cta'], st, p['handle'], n - 1, n))
    return _save_slides(c, slides, _slides_dir(c))


def _cta_slide(c, line, st, handle, i, n):
    im = _bg(c, st); txt, muted = STYLES[st][1], STYLES[st][2]
    acc = ACC(c)
    _text_block(im, line, TF(c), 84, txt, SW / 2, 470, SW - 160, align='center', spacing=1.05)
    for k, (lab, icon) in enumerate((('SAVE', 'save'), ('SHARE', 'share'), ('FOLLOW', 'follow'))):
        cx = SW / 2 + (k - 1) * 260; cy = 900
        ImageDraw.Draw(im).ellipse([cx - 80, cy - 80, cx + 80, cy + 80], fill=rgba(acc))
        d = ImageDraw.Draw(im)
        if icon == 'save':
            d.polygon([(cx - 28, cy - 38), (cx + 28, cy - 38), (cx + 28, cy + 38), (cx, cy + 16), (cx - 28, cy + 38)], fill='#111111')
        elif icon == 'share':
            d.polygon([(cx - 38, cy - 4), (cx + 38, cy - 36), (cx + 10, cy + 38), (cx + 2, cy + 8)], fill='#111111')
        else:
            d.ellipse([cx - 18, cy - 40, cx + 18, cy - 4], fill='#111111'); d.pieslice([cx - 38, cy, cx + 38, cy + 76], 180, 360, fill='#111111')
        gfx.place(im, gfx.text_img(lab, 'inter-extrabold', 30, fill=txt), cx, cy + 120)
    if handle:
        gfx.place(im, gfx.text_img(handle, 'inter-bold', 40, fill=muted), SW / 2, 1150)
    return _chrome(c, im, i, n, st, '', arrow=False)


@skill('152', 'carousel-from-video-keyframes', cat='carousel', roll='carousel', stage=10, output='file', words='optional',
       purpose='Repurposes a reel/YouTube video into a carousel: picks the sharpest frame of each key sentence, crops it 4:5 around the face, '
               'and writes the sentence on it (Hinglish works) with a hook cover.',
       use='Turning every reel into a second post; podcast quote carousels.', skip='Videos without speech (no words.json).',
       params=dict(CAR, slides=(6, 'number of slides (excluding the cover)'), title=('', 'cover title (default: first sentence)')),
       inputs='video (+ its words.json from 009/010)', triggers=['video to carousel', 'repurpose reel', 'carousel from video'],
       example='Apply skill 152 to reel.mp4 with slides=5 title="5 PROTEIN MYTHS"')
def car_frames(c, p):
    from .audio import sentences
    from .media import frame_at
    from .vision import FaceFinder, sharpness, cv2
    if not c.info.get('duration'):
        raise SkillError('Give a video')
    cv = cv2(); ff = FaceFinder()
    D = c.info['duration']
    sents = [(s[0]['s'], s[-1]['e'], ' '.join(w['w'] for w in s)) for s in sentences(c.words)] if c.words else \
        [(D * k / 7, D * (k + 1) / 7, '') for k in range(7)]
    n = int(p['slides'])
    if len(sents) > n:
        idx = np.linspace(0, len(sents) - 1, n).round().astype(int)
        sents = [sents[i] for i in idx]
    st = p['style']; txt = STYLES[st][1]

    def best(s, e):
        cand = []
        for t in np.linspace(s + 0.1, max(s + 0.11, e - 0.1), 4):
            fr = frame_at(c.video, float(t))
            cand.append((sharpness(cv.cvtColor(cv.resize(fr, None, fx=0.25, fy=0.25), cv.COLOR_RGB2GRAY)), fr))
        return max(cand, key=lambda x: x[0])[1]

    def crop45(fr):
        H, W = fr.shape[:2]
        f = ff.find(fr)
        cx = f[0] * W if f else W / 2
        if W / H > 4 / 5:
            cw = int(H * 4 / 5); x0 = int(clamp(cx - cw / 2, 0, W - cw)); fr = fr[:, x0:x0 + cw]
        else:
            ch = int(W * 5 / 4); cy = (f[1] * H if f else H * 0.4); y0 = int(clamp(cy - ch * 0.4, 0, H - ch)); fr = fr[y0:y0 + ch]
        return Image.fromarray(fr).resize((SW, SH), Image.LANCZOS).convert('RGBA')
    slides = []
    total = len(sents) + 1
    for i, (s, e, text) in enumerate([sents[0]] + sents):
        im = crop45(best(s, e))
        shade = Image.new('L', (1, SH)); [shade.putpixel((0, y), int(255 * clamp((y / SH - 0.45) / 0.45) ** 1.3 * 0.85)) for y in range(SH)]
        im.alpha_composite(Image.merge('RGBA', [Image.new('L', (SW, SH), 0)] * 3 + [shade.resize((SW, SH))]))
        if i == 0:
            title = (p['title'] or text or 'WATCH THIS').upper()
            ti = gfx.extrude(title, TF(c), 110, face=ACC(c), side=darker(ACC(c), 0.5)) if len(title) < 22 else None
            if ti is not None:
                gfx.place(im, ti, SW / 2, SH * 0.78, scale=min(1, SW * 0.88 / ti.width))
            else:
                _text_block(im, title, TF(c), 92, '#FFFFFF', SW / 2, SH * 0.66, SW - 140, align='center', spacing=1.0)
        elif text:
            _text_block(im, text, BF(c, 'inter-bold'), 54, '#FFFFFF', 70, SH * 0.70, SW - 140, spacing=1.2, max_h=SH * 0.2)
        slides.append(_chrome(c, im, i, total, 'dark', p['handle']))
    return _save_slides(c, slides, _slides_dir(c))


@skill('153', 'carousel-seamless-panorama-split', cat='carousel', roll='carousel', stage=10, output='file',
       purpose='Splits one wide photo (or a designed panorama) into N 1080x1350 slides that join seamlessly when swiped.',
       use='Landscapes, gym floor panoramas, timelines, "swipe to see the whole thing" posts.', skip='Portrait photos.',
       params={'slides': (3, 'number of slides'), 'fit': ('cover', 'cover (crop to fill) or contain (pad with blurred bg)')},
       inputs='a wide image', triggers=['panorama carousel', 'seamless carousel', 'split image'], example='Apply skill 153 to pano.jpg with slides=4')
def car_pano(c, p):
    f = _inputs(c)[0]
    n = int(p['slides']); W, H = SW * n, SH
    im = _open(f).convert('RGB')
    if p['fit'] == 'contain':
        bg = ImageOps.fit(im, (W, H)).filter(ImageFilter.GaussianBlur(40))
        fg = ImageOps.contain(im, (W, H)); bg.paste(fg, ((W - fg.width) // 2, (H - fg.height) // 2)); im = bg
    else:
        im = ImageOps.fit(im, (W, H), Image.LANCZOS)
    d = _slides_dir(c)
    for i in range(n):
        im.crop((i * SW, 0, (i + 1) * SW, SH)).save(os.path.join(d, f'slide_{i + 1:02d}.png'))
    return d


@skill('154', 'carousel-myth-vs-fact-slides', cat='carousel', roll='carousel', stage=10, output='file',
       purpose='Myth-busting carousel: hook slide, then a red MYTH slide followed by a green FACT slide for each pair, and an end slide.',
       use='Fitness, nutrition, money myths: one of the best-saving carousel formats.', skip='More than ~4 pairs (keep it to 10 slides).',
       params=dict(CAR, title=('5 PROTEIN MYTHS', 'hook title'),
                   pairs=('Protein damages kidneys::Not in healthy people at 1.6-2.2 g/kg|You need protein right after training::Daily total matters far more',
                          'myth::fact pairs joined with |'), cta=('Follow for more myth-busting', 'end slide line')),
       triggers=['myth vs fact carousel', 'myth busting carousel'], example='Apply skill 154 with title="3 FAT LOSS MYTHS" pairs="..."')
def car_myth(c, p):
    pairs = [x.split('::', 1) for x in as_list(p['pairs']) if '::' in x]
    if not pairs:
        raise SkillError('Give pairs="myth::fact|myth::fact"')
    st = p['style']; n = 1 + 2 * len(pairs) + (1 if p['cta'] else 0)
    slides = []
    im = _bg(c, st)
    _text_block(im, p['title'].upper(), TF(c), 130, STYLES[st][1], 70, 500, SW - 140, spacing=1.0)
    slides.append(_chrome(c, im, 0, n, st, p['handle']))
    for k, (m, f) in enumerate(pairs):
        for kind, text, col, icon in (('MYTH', m, '#E53935', gfx.cross_icon), ('FACT', f, '#1E9E55', gfx.check_icon)):
            im = Image.new('RGBA', (SW, SH), rgba(col))
            gfx.place(im, icon(200, color='#FFFFFF', bg=False), SW / 2, 380)
            gfx.place(im, gfx.text_img(f'{kind} #{k + 1}', TF(c), 90, fill='#FFFFFF'), SW / 2, 560)
            _text_block(im, text, BF(c, 'inter-bold'), 64, '#FFFFFF', SW / 2, 650, SW - 160, align='center', spacing=1.2, max_h=480)
            slides.append(_chrome(c, im, len(slides), n, 'accent', p['handle']))
    if p['cta']:
        slides.append(_cta_slide(c, p['cta'], st, p['handle'], n - 1, n))
    return _save_slides(c, slides, _slides_dir(c))


def _single_slide(c, p, draw, name):
    st = p.get('style', 'dark')
    im = _bg(c, st)
    draw(im, STYLES[st][1], STYLES[st][2], ACC(c))
    if p.get('handle'):
        gfx.place(im, gfx.text_img(p['handle'], 'inter-semibold', 30, fill=STYLES[st][2]), 70, 80, anchor='left')
    out = os.path.join(_slides_dir(c, name), f'{name}.png')
    im.convert('RGB').save(out)
    return out


@skill('155', 'carousel-stat-chart-slide', cat='carousel', roll='carousel', stage=10, output='file',
       purpose='A clean bar-chart slide (title, labelled bars, values, source line) in your theme.',
       use='Comparisons inside a carousel: protein per food, prices, results.', skip='More than 7 bars.',
       params=dict(CAR, title=('Protein per 100 g', 'title'), data=('Chicken::31|Paneer::18|Eggs::13|Dal::9', 'label::value joined with |'),
                   unit=('g', 'unit after values'), source=('', 'source line (e.g. USDA FoodData Central)')),
       triggers=['chart slide', 'bar chart carousel', 'stats slide'], example='Apply skill 155 with data="Whey::24|Soy::22|Pea::21"')
def car_chart(c, p):
    data = [(x.split('::')[0], float(re.sub(r'[^\d.]', '', x.split('::')[1]) or 0)) for x in as_list(p['data']) if '::' in x]
    if not data:
        raise SkillError('Give data="A::10|B::20"')

    def draw(im, txt, muted, acc):
        _text_block(im, p['title'], TF(c), 80, txt, 70, 200, SW - 140, spacing=1.05)
        mx = max(v for _, v in data) or 1
        top, bot = 420, SH - 260
        bw = (SW - 140) / len(data)
        d = ImageDraw.Draw(im)
        for i, (lab, v) in enumerate(data):
            h = (bot - top - 60) * v / mx
            x0 = 70 + i * bw + bw * 0.15; x1 = 70 + (i + 1) * bw - bw * 0.15
            col = rgba(acc) if i == 0 else rgba(txt, 0.85)
            im.alpha_composite(gfx.rounded(x1 - x0, max(8, h), 18, col), (int(x0), int(bot - h)))
            vs = f'{v:g}{p["unit"]}'
            gfx.place(im, gfx.text_img(vs, 'inter-extrabold', 40, fill=txt), (x0 + x1) / 2, bot - h - 34)
            gfx.place(im, gfx.text_img(lab, 'inter-semibold', 32, fill=muted), (x0 + x1) / 2, bot + 40)
        d.line([70, bot, SW - 70, bot], fill=muted, width=2)
        if p['source']:
            gfx.place(im, gfx.text_img('Source: ' + p['source'], 'inter', 26, fill=muted), 70, SH - 130, anchor='left')
    return _single_slide(c, p, draw, 'chart')


@skill('156', 'carousel-checklist-slide', cat='carousel', roll='carousel', stage=10, output='file',
       purpose='A checklist slide: title and up to 7 items with green ticks (or red crosses for a "don\'t" list).',
       use='Routines, packing lists, rules, "do this / not this".', skip='Long paragraphs (one line per item).',
       params=dict(CAR, title=('Daily non-negotiables', 'title'), items=('1.6 g/kg protein|8k steps|7+ hours sleep|3L water', 'items joined with |'),
                   mark=('check', 'check or cross')),
       triggers=['checklist slide', 'list slide', 'tick list'], example='Apply skill 156 with title="Don\'t do this" mark=cross')
def car_check(c, p):
    items = as_list(p['items'])[:7]
    icon = gfx.check_icon if p['mark'] != 'cross' else gfx.cross_icon

    def draw(im, txt, muted, acc):
        y = _text_block(im, p['title'], TF(c), 86, txt, 70, 220, SW - 140, spacing=1.05) + 70
        step = min(150, (SH - 200 - y) / max(1, len(items)))
        for i, it in enumerate(items):
            cy = y + i * step + step / 2
            gfx.place(im, icon(76), 110, cy)
            _text_block(im, it, BF(c, 'inter-bold'), 50, txt, 180, cy - 30, SW - 260, max_h=step * 0.9)
    return _single_slide(c, p, draw, 'checklist')


@skill('157', 'carousel-quote-slide', cat='carousel', roll='carousel', stage=10, output='file',
       purpose='An elegant quote slide: big serif quotation mark, the quote in Instrument Serif/Playfair, author line.',
       use='Quote posts, podcast pull-quotes, a reflective last slide.', skip='Quotes longer than ~40 words.',
       params=dict(CAR, quote=('Discipline is choosing between what you want now and what you want most.', 'quote'),
                   by=('— attributed to Abraham Lincoln', 'author line'), style=('light', 'dark, light or accent')),
       triggers=['quote slide', 'quote post', 'quote card'], example='Apply skill 157 with quote="..." by="— Coach Sangram"')
def car_quote(c, p):
    def draw(im, txt, muted, acc):
        gfx.place(im, gfx.text_img('“', 'playfair', 320, fill=acc), 130, 360)
        y = _text_block(im, p['quote'], 'instrument-serif-italic', 92, txt, 90, 470, SW - 180, spacing=1.12, max_h=600)
        gfx.place(im, gfx.text_img(p['by'], 'inter-semibold', 36, fill=muted), 90, y + 70, anchor='left')
    return _single_slide(c, p, draw, 'quote')


@skill('158', 'carousel-before-after-slide', cat='carousel', roll='carousel', stage=10, output='file',
       purpose='A before/after transformation slide: two photos stacked or side by side with BEFORE/AFTER labels and an optional caption '
               '(e.g. "12 weeks, -8 kg").',
       use='Client transformations, room/car makeovers, edit before/after.', skip='Photos with very different framing.',
       params=dict(CAR, after=('', 'after photo (required; the input is BEFORE)'), layout=('side', 'side or stack'),
                   caption=('', 'caption line'), labels=('BEFORE|AFTER', 'labels')),
       inputs='before.jpg + after=after.jpg', triggers=['before after slide', 'transformation post'], example='Apply skill 158 to before.jpg with after=after.jpg caption="12 weeks"')
def car_ba(c, p):
    if not p['after'] or not os.path.exists(p['after']):
        raise SkillError('Give after=after.jpg')
    a, b = _open(_inputs(c)[0]).convert('RGB'), _open(p['after']).convert('RGB')
    labs = as_list(p['labels']) + ['', '']

    def draw(im, txt, muted, acc):
        cap_h = 150 if p['caption'] else 0
        if p['layout'] == 'stack':
            w, h = SW - 120, (SH - 300 - cap_h) // 2; boxes = [(60, 160), (60, 180 + h)]
        else:
            w, h = (SW - 140) // 2, SH - 360 - cap_h; boxes = [(60, 200), (80 + w, 200)]
        for (x, y), ph, lab, col in zip(boxes, (a, b), labs, (muted, acc)):
            tile = ImageOps.fit(ph, (w, h), Image.LANCZOS).convert('RGBA')
            m = gfx.rounded(w, h, 28, '#FFFFFF').split()[-1]; tile.putalpha(m)
            im.alpha_composite(tile, (x, y))
            pill = gfx.rounded(220, 64, 32, (0, 0, 0, 170)); gfx.place(pill, gfx.text_img(lab, 'inter-extrabold', 30, fill='#FFFFFF'), 110, 32)
            im.alpha_composite(pill, (x + 24, y + 24))
        if p['caption']:
            gfx.place(im, gfx.text_img(p['caption'], TF(c), 70, fill=txt), SW / 2, SH - 120 - cap_h / 2)
    return _single_slide(c, p, draw, 'before_after')


@skill('159', 'carousel-cover-hook-slide', cat='carousel', roll='carousel', stage=10, output='image',
       purpose='The first slide that stops the scroll: your photo (face-aware 4:5 crop), dark gradient and a huge 3D hook title in the safe area.',
       use='Cover of any carousel; also works as a single post.', skip='Text-only carousels (151 makes its own hook).',
       params={'title': ('5 PROTEIN MYTHS', 'hook title'), 'sub': ('', 'small line above the title'), 'color': ('', 'accent colour')},
       inputs='a photo', triggers=['carousel cover', 'hook slide', 'first slide'], example='Apply skill 159 to me.jpg with title="STOP DOING THIS"')
def car_cover(c, p):
    from .vision import FaceFinder
    ph = _open(_inputs(c)[0]).convert('RGB')
    arr = np.asarray(ph); f = FaceFinder().find(arr)
    cent = (f[0], clamp(f[1] + 0.15, 0, 1)) if f else (0.5, 0.4)
    im = ImageOps.fit(ph, (SW, SH), Image.LANCZOS, centering=cent).convert('RGBA')
    sh = Image.linear_gradient('L').resize((SW, SH)).point(lambda v: int(max(0, v - 90) * 1.5))
    im.alpha_composite(Image.merge('RGBA', [Image.new('L', (SW, SH), 0)] * 3 + [sh]))
    col = p['color'] or ACC(c)
    lines = gfx.wrap(p['title'].upper(), TF(c, 'anton'), 150, SW - 140)
    y = SH - 220 - 150 * len(lines)
    if p['sub']:
        gfx.place(im, gfx.text_img(p['sub'].upper(), 'inter-extrabold', 36, fill=col, tracking=4), 70, y - 40, anchor='left')
    for i, ln in enumerate(lines):
        face = col if i == len(lines) - 1 else '#FFFFFF'
        t = gfx.extrude(ln, TF(c, 'anton'), 150, face=face, side=darker(face, 0.5) if face != '#FFFFFF' else None, depth=12, outline=5)
        gfx.place(im, t, 70, y + i * 150 + 70, scale=min(1, (SW - 140) / t.width), anchor='left')
    return _save(im, _out_img(c, '.png'))


@skill('160', 'carousel-cta-save-share-slide', cat='carousel', roll='carousel', stage=10, output='file',
       purpose='The last slide: your call to action with Save / Share / Follow icons and your handle.',
       use='End of every carousel.', skip='Single-image posts.',
       params=dict(CAR, line=('Save this for your next gym day', 'CTA line')),
       triggers=['cta slide', 'end slide', 'save share follow'], example='Apply skill 160 with line="Send this to your gym buddy"')
def car_cta(c, p):
    im = _cta_slide(c, p['line'], p['style'], p['handle'], 0, 1)
    out = os.path.join(_slides_dir(c, 'cta'), 'cta.png')
    im.convert('RGB').save(out)
    return out


@skill('161', 'carousel-pdf-zip-export', cat='carousel', roll='export', stage=99, output='file',
       purpose='Exports a folder of slides as a LinkedIn-ready PDF carousel and a ZIP for Instagram, sorted by name, all resized to 1080x1350.',
       use='After 151-160, to post the same carousel on LinkedIn and Instagram.', skip='—',
       params={'pdf': (True, 'make a PDF'), 'zip': (True, 'make a ZIP'), 'size': ('1080x1350', 'slide size WxH')},
       inputs='a folder of slide images', triggers=['carousel pdf', 'linkedin carousel', 'export slides'], example='Apply skill 161 to video_151_slides/')
def car_export(c, p):
    files = _inputs(c)
    w, h = [int(x) for x in p['size'].lower().split('x')]
    ims = [ImageOps.fit(_open(f).convert('RGB'), (w, h), Image.LANCZOS) for f in files]
    base = c.video.rstrip('/\\')
    outs = []
    if as_bool(p['pdf']):
        ims[0].save(base + '.pdf', save_all=True, append_images=ims[1:], resolution=150)
        outs.append(base + '.pdf')
    if as_bool(p['zip']):
        with zipfile.ZipFile(base + '.zip', 'w', zipfile.ZIP_DEFLATED) as z:
            for i, (f, im) in enumerate(zip(files, ims)):
                tmp = os.path.join(c.work, f'_s{i:02d}.jpg'); im.save(tmp, quality=95)
                z.write(tmp, f'{i + 1:02d}.jpg'); os.remove(tmp)
        outs.append(base + '.zip')
    c.log('  ' + '\n  '.join(outs))
    return outs[0] if outs else base


# ============================================================ Photo & image editing (162-172)

@skill('162', 'image-auto-enhance', cat='carousel', roll='image', stage=20, output='image',
       purpose='One-click photo fix: neutral white balance, auto levels (clips 0.3% ends), gentle local contrast ("clarity"), a little '
               'vibrance and sharpening. Works on one photo or a whole folder.',
       use='Every phone photo before posting; gym/progress photos in bad light.', skip='Photos you already graded.',
       params={'wb': (0.6, 'white balance correction 0-1'), 'clarity': (0.5, 'local contrast 0-1'), 'vibrance': (0.12, 'colour boost'),
               'sharpen': (0.6, 'sharpening 0-1.5')},
       inputs='photo or folder', triggers=['enhance photo', 'fix photo', 'auto enhance', 'improve image'], example='Apply skill 162 to photos/ with clarity=0.7')
def img_enhance(c, p):
    def fx(im, f):
        im = im.convert('RGB')
        a = np.asarray(im).astype(np.float32)
        m = a.reshape(-1, 3).mean(0); g = m.mean()
        a = a * (1 + float(p['wb']) * (g / np.maximum(m, 1) - 1))
        lo, hi = np.percentile(a, 0.3), np.percentile(a, 99.7)
        a = np.clip((a - lo) / max(1, hi - lo) * 255, 0, 255)
        im = Image.fromarray(a.astype(np.uint8))
        r = max(8, int(max(im.size) / 60))
        im = im.filter(ImageFilter.UnsharpMask(radius=r, percent=int(80 * float(p['clarity'])), threshold=2))
        im = ImageEnhance.Color(im).enhance(1 + float(p['vibrance']))
        return im.filter(ImageFilter.UnsharpMask(radius=1.6, percent=int(90 * float(p['sharpen'])), threshold=3))
    return _per_image(c, fx)


@skill('163', 'image-portrait-skin-retouch', cat='carousel', roll='image', stage=22, output='image',
       purpose='Natural skin retouch: finds faces, builds a skin mask, smooths skin with an edge-preserving filter (keeps pores and edges), '
               'evens tone slightly and brightens the eyes area. No plastic look at the default strength.',
       use='Portraits, thumbnails, profile photos, carousel covers.', skip='Body/physique photos where texture matters.',
       params={'strength': (0.5, 'smoothing 0-1'), 'even': (0.3, 'tone evening 0-1')},
       inputs='photo or folder', triggers=['skin retouch', 'smooth skin', 'retouch face', 'beauty'], example='Apply skill 163 to me.jpg with strength=0.4')
def img_skin(c, p):
    from .vision import FaceFinder, cv2
    cv = cv2(); ff = FaceFinder()

    def fx(im, f):
        a = np.asarray(im.convert('RGB'))
        H, W = a.shape[:2]
        fc = ff.find(a)
        if not fc:
            c.log(f'  no face in {os.path.basename(f)}: unchanged'); return im.convert('RGB')
        cx, cy, fw, fh = fc[:4]
        ycc = cv.cvtColor(a, cv.COLOR_RGB2YCrCb)
        skin = cv.inRange(ycc, (0, 135, 85), (255, 180, 135)).astype(np.float32) / 255
        roi = np.zeros((H, W), np.float32)
        cv.ellipse(roi, (int(cx * W), int(cy * H)), (int(fw * W * 0.75), int(fh * H * 0.95)), 0, 0, 360, 1, -1)
        m = cv.GaussianBlur(skin * roi, (0, 0), max(3, W / 300))[..., None]
        d = int(max(5, W / 200)) | 1
        sm = cv.bilateralFilter(a, d, 40, d * 2).astype(np.float32)
        sm = cv.bilateralFilter(sm.astype(np.uint8), d, 30, d * 2).astype(np.float32)
        hp = a.astype(np.float32) - cv.GaussianBlur(a, (0, 0), 1.2).astype(np.float32)   # keep fine texture
        out = a * (1 - m * float(p['strength'])) + (sm + hp * 0.5) * m * float(p['strength'])
        mean = (out * m).sum((0, 1)) / max(1, m.sum())
        out = out + (mean - out) * m * float(p['even']) * 0.3
        return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))
    return _per_image(c, fx)


@skill('164', 'image-background-remove', cat='carousel', roll='image', stage=24, output='image',
       purpose='Removes the background around people (AI segmentation) -> transparent PNG, or puts them on a new background (colour, image, '
               'blur, gradient) with an optional white sticker outline.',
       use='Thumbnails, product-with-you shots, carousel cut-outs, stickers.', skip='Objects without people (the model is person-only).',
       params={'bg': ('none', 'none (transparent), #colour, image path, blur or gradient'), 'outline': (0, 'white sticker outline px (0 = none)'),
               'feather': (2, 'edge softness px')},
       inputs='photo or folder', triggers=['remove background', 'cutout', 'transparent png', 'sticker'], example='Apply skill 164 to me.jpg with outline=14')
def img_bgremove(c, p):
    from .vision import Segmenter, cv2
    cv = cv2(); seg = Segmenter()

    def fx(im, f):
        a = np.asarray(im.convert('RGB'))
        H, W = a.shape[:2]
        m = seg.mask(a)
        m = cv.GaussianBlur((m > 0.5).astype(np.float32), (0, 0), max(0.5, float(p['feather'])))
        al = (m * 255).astype(np.uint8)
        cut = Image.fromarray(np.dstack([a, al]), 'RGBA')
        o = int(p['outline'])
        if o:
            big = cv.dilate((m > 0.5).astype(np.uint8) * 255, cv.getStructuringElement(cv.MORPH_ELLIPSE, (2 * o + 1, 2 * o + 1)))
            st = Image.new('RGBA', (W, H), (255, 255, 255, 0)); st.putalpha(Image.fromarray(big).filter(ImageFilter.GaussianBlur(1)))
            st.alpha_composite(cut); cut = st
        b = p['bg']
        if b in ('none', '', None):
            return cut
        if b.startswith('#'):
            base = Image.new('RGBA', (W, H), rgba(b))
        elif b == 'blur':
            base = im.convert('RGBA').filter(ImageFilter.GaussianBlur(W / 40))
        elif b == 'gradient':
            g = Image.linear_gradient('L').resize((W, H))
            base = Image.composite(Image.new('RGBA', (W, H), rgba(ACC(c))), Image.new('RGBA', (W, H), (20, 20, 30, 255)), g)
        elif os.path.exists(b):
            base = ImageOps.fit(_open(b).convert('RGBA'), (W, H))
        else:
            raise SkillError('bg must be none, #colour, blur, gradient or an image path')
        base.alpha_composite(cut)
        return base.convert('RGB')
    return _per_image(c, fx, ext='.png' if p['bg'] in ('none', '') else None)


def _ffmpeg_still(src, out, vf):
    run(['ffmpeg', '-y', '-v', 'error', '-i', src, '-vf', vf, '-frames:v', '1', '-update', '1'] + (['-q:v', '2'] if out.lower().endswith(('.jpg', '.jpeg')) else []) + [out])
    return Image.open(out).copy()


LOOKS = ('teal_orange', 'moody_gym', 'crush', 'warm_film', 'bw')


@skill('165', 'image-color-grade-lut', cat='carousel', roll='image', stage=26, output='image',
       purpose='Grades photos with the same looks as the videos (teal-orange, moody gym, crushed contrast, warm film, B&W) or your own .cube LUT, '
               'so carousels and reels match.',
       use='Matching a photo series to your reel grade; feed consistency.', skip='Already-edited photos.',
       params={'look': ('teal_orange', 'teal_orange, moody_gym, crush, warm_film, bw (or lut=)'), 'lut': ('', 'your .cube file'),
               'amount': (1.0, 'strength 0-1')},
       inputs='photo or folder', triggers=['photo grade', 'photo lut', 'photo filter', 'preset'], example='Apply skill 165 to photos/ with look=moody_gym amount=0.8')
def img_grade(c, p):
    from . import luts
    if p['lut']:
        lut = p['lut']
    else:
        if p['look'] not in LOOKS:
            raise SkillError(f'look must be one of {", ".join(LOOKS)}')
        lut = getattr(luts, p['look'])()
    q = lut.replace('\\', '/').replace(':', '\\:')
    amt = float(p['amount'])

    def fx(im, f):
        src = os.path.join(c.work, '_g_in.png'); im.convert('RGB').save(src)
        g = _ffmpeg_still(src, os.path.join(c.work, '_g_out.png'), f"lut3d='{q}':interp=tetrahedral").convert('RGB')
        return Image.blend(im.convert('RGB'), g, amt) if amt < 0.999 else g
    return _per_image(c, fx)


ASPECTS = {'4:5': (4, 5), '1:1': (1, 1), '9:16': (9, 16), '16:9': (16, 9), '3:4': (3, 4), '1.91:1': (191, 100)}


@skill('166', 'image-smart-crop-resize', cat='carousel', roll='image', stage=28, output='image',
       purpose='Crops photos to any platform ratio (4:5 feed, 1:1, 9:16 story, 16:9 thumbnail) keeping faces in frame (eyes near the upper third), '
               'then resizes to the platform width.',
       use='Preparing photos for each platform; batch-cropping a shoot.', skip='Group photos wider than the target ratio (use contain).',
       params={'aspect': ('4:5', '4:5, 1:1, 9:16, 16:9, 3:4, 1.91:1'), 'width': (1080, 'output width'), 'mode': ('cover', 'cover (crop) or contain (blur pad)')},
       inputs='photo or folder', triggers=['crop photo', 'resize for instagram', '4:5 crop', 'smart crop'], example='Apply skill 166 to photos/ with aspect=9:16')
def img_crop(c, p):
    from .vision import FaceFinder
    ff = FaceFinder()
    aw, ah = ASPECTS.get(p['aspect'], (4, 5)); W = int(p['width']); H = int(W * ah / aw)

    def fx(im, f):
        im = im.convert('RGB')
        if p['mode'] == 'contain':
            bg = ImageOps.fit(im, (W, H)).filter(ImageFilter.GaussianBlur(W / 25))
            fg = ImageOps.contain(im, (W, H), Image.LANCZOS); bg.paste(fg, ((W - fg.width) // 2, (H - fg.height) // 2)); return bg
        fc = ff.find(np.asarray(im))
        cent = (fc[0], clamp(fc[1] + (0.1 if ah > aw else 0), 0, 1)) if fc else (0.5, 0.45)
        return ImageOps.fit(im, (W, H), Image.LANCZOS, centering=cent)
    return _per_image(c, fx)


@skill('167', 'image-text-overlay-poster', cat='carousel', roll='image', stage=30, output='image',
       purpose='Turns a photo into a poster/post: gradient for legibility, big headline (theme font), optional sub line and a tag pill, placed '
               'top or bottom away from the face.',
       use='Single-image posts, announcements, event posters, quote-on-photo.', skip='Busy photos with no calm area (use 164 bg first).',
       params={'headline': ('NO EXCUSES', 'headline'), 'sub': ('', 'sub line'), 'tag': ('', 'small pill text e.g. NEW VIDEO'),
               'position': ('auto', 'auto, top or bottom'), 'color': ('', 'accent colour')},
       inputs='photo or folder', triggers=['poster', 'text on photo', 'image post', 'headline on image'], example='Apply skill 167 to gym.jpg with headline="DAY 1" tag="NEW SERIES"')
def img_poster(c, p):
    from .vision import FaceFinder
    ff = FaceFinder()

    def fx(im, f):
        im = im.convert('RGBA'); W, H = im.size; u = min(W, H) / 1080
        fc = ff.find(np.asarray(im.convert('RGB')))
        pos = p['position'] if p['position'] != 'auto' else ('bottom' if (not fc or fc[1] < 0.55) else 'top')
        g = Image.linear_gradient('L').resize((W, H))
        if pos == 'top':
            g = ImageOps.flip(g)
        g = g.point(lambda v: int(max(0, v - 100) * 1.6))
        im.alpha_composite(Image.merge('RGBA', [Image.new('L', (W, H), 0)] * 3 + [g]))
        acc = p['color'] or ACC(c)
        hl = gfx.multiline(gfx.wrap(p['headline'].upper(), TF(c, 'anton'), 170 * u, W * 0.86), TF(c, 'anton'), 170 * u, fill='#FFFFFF', spacing=0.95)
        y = H - 80 * u - hl.height if pos == 'bottom' else 90 * u + (90 * u if p['tag'] else 0)
        if p['tag']:
            ty = y - 90 * u if pos == 'bottom' else 90 * u
            t = gfx.text_img(p['tag'].upper(), 'inter-extrabold', 34 * u, fill='#111111')
            pill = gfx.rounded(t.width + 50 * u, 66 * u, 33 * u, acc); gfx.place(pill, t, pill.width / 2, pill.height / 2)
            im.alpha_composite(pill, (int(70 * u), int(ty)))
        if p['sub'] and pos == 'bottom':
            s = gfx.text_img(p['sub'], 'inter-semibold', 44 * u, fill=(255, 255, 255, 220)); y -= s.height + 10 * u
            im.alpha_composite(s, (int(70 * u), int(y + hl.height + 10 * u)))
        im.alpha_composite(hl, (int(70 * u), int(y)))
        if p['sub'] and pos == 'top':
            im.alpha_composite(gfx.text_img(p['sub'], 'inter-semibold', 44 * u, fill=(255, 255, 255, 220)), (int(70 * u), int(y + hl.height + 10 * u)))
        return im.convert('RGB')
    return _per_image(c, fx)


@skill('168', 'image-youtube-thumbnail', cat='carousel', roll='image', stage=30, output='image',
       purpose='Builds a 1280x720 YouTube thumbnail from a photo/frame: you cut out with a white outline on the right, a glowing coloured '
               'background, and 2-4 huge words on the left (3D, high contrast), readable at phone size.',
       use='Every long-form video (pairs with 150 for reels).', skip='Channels with a fixed thumbnail template.',
       params={'text': ('PROTEIN MYTH', '2-4 words'), 'color': ('', 'accent / glow colour'), 'bg': ('glow', 'glow, blur or an image path'),
               'side': ('right', 'where you stand: right or left')},
       inputs='photo or video frame (png/jpg)', triggers=['youtube thumbnail', 'thumbnail', 'yt thumbnail'], example='Apply skill 168 to me.jpg with text="I QUIT SUGAR"')
def img_thumb(c, p):
    from .vision import Segmenter, cv2
    cv = cv2(); seg = Segmenter()
    W, H = 1280, 720
    ph = _open(_inputs(c)[0]).convert('RGB')
    acc = p['color'] or ACC(c, '#FFD23F')
    a = np.asarray(ImageOps.fit(ph, (int(H * ph.width / ph.height) if ph.width / ph.height < 1.3 else W, H)))
    m = (seg.mask(a) > 0.5).astype(np.uint8) * 255
    big = cv.dilate(m, cv.getStructuringElement(cv.MORPH_ELLIPSE, (25, 25)))
    st = np.zeros((a.shape[0], a.shape[1], 4), np.uint8); st[big > 0] = (255, 255, 255, 255)
    st[m > 0, :3] = a[m > 0]; st[..., 3] = np.maximum(big, m)
    stk = Image.fromarray(st, 'RGBA')
    bb = stk.getbbox()
    if bb:
        stk = stk.crop(bb)
    if p['bg'] == 'glow':
        base = Image.new('RGBA', (W, H), (14, 14, 20, 255))
        gl = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(gl).ellipse([W * 0.35, -H * 0.3, W * 1.25, H * 1.2] if p['side'] == 'right' else [-W * 0.25, -H * 0.3, W * 0.65, H * 1.2],
                                   fill=rgba(acc, 0.85))
        base.alpha_composite(gl.filter(ImageFilter.GaussianBlur(120)))
    elif p['bg'] == 'blur':
        base = ImageOps.fit(ph, (W, H)).convert('RGBA').filter(ImageFilter.GaussianBlur(25))
        base.alpha_composite(Image.new('RGBA', (W, H), (0, 0, 0, 110)))
    else:
        base = ImageOps.fit(_open(p['bg']).convert('RGB'), (W, H)).convert('RGBA')
    sc = min(H * 1.0 / stk.height, W * 0.55 / stk.width)
    sx = W - stk.width * sc / 2 - 10 if p['side'] == 'right' else stk.width * sc / 2 + 10
    gfx.place(base, gfx.shadow(stk, radius=30, offset=(0, 14), color=(0, 0, 0, 160)), sx, H - stk.height * sc / 2 + 40, scale=sc)
    words = p['text'].upper().split()
    lines = [' '.join(words[i:i + 2]) for i in range(0, len(words), 2)]
    tx = 40 if p['side'] == 'right' else W * 0.48
    for i, ln in enumerate(lines[:3]):
        face = acc if i == len(lines[:3]) - 1 else '#FFFFFF'
        t = gfx.extrude(ln, 'anton', 150, face=face, side=darker(face, 0.5) if face != '#FFFFFF' else '#444444', depth=12, outline=7)
        gfx.place(base, t, tx, H / 2 - (len(lines[:3]) - 1) * 80 + i * 160, scale=min(1, W * 0.52 / t.width), anchor='left')
    return _save(base, _out_img(c, '.jpg'))


@skill('169', 'image-batch-watermark', cat='carousel', roll='image', stage=40, output='image',
       purpose='Adds your handle (or logo PNG) to every image in a folder: corner, size and opacity you choose, scaled to each image.',
       use='Protecting carousels/photos before posting or sharing.', skip='Images already carrying your branding.',
       params={'handle': ('@yourhandle', 'text watermark'), 'logo': ('', 'logo PNG instead of text'), 'corner': ('bottom-right', 'corner or center'),
               'opacity': (0.6, 'opacity 0-1'), 'size': (0.035, 'text height as a fraction of the image height')},
       inputs='photo or folder', triggers=['watermark', 'add handle', 'logo on photos'], example='Apply skill 169 to slides/ with handle=@sangram.fit corner=bottom-left')
def img_watermark(c, p):
    def fx(im, f):
        im = im.convert('RGBA'); W, H = im.size
        if p['logo']:
            mk = _open(p['logo']).convert('RGBA'); mk.thumbnail((int(W * 0.18), int(H * 0.1)))
        else:
            mk = gfx.shadow(gfx.text_img(p['handle'], 'inter-bold', H * float(p['size']), fill='#FFFFFF'), radius=4, offset=(0, 2), color=(0, 0, 0, 120))
        mk.putalpha(mk.split()[-1].point(lambda v: int(v * float(p['opacity']))))
        m = int(min(W, H) * 0.04)
        pos = {'bottom-right': (W - mk.width - m, H - mk.height - m), 'bottom-left': (m, H - mk.height - m), 'top-right': (W - mk.width - m, m),
               'top-left': (m, m), 'center': ((W - mk.width) // 2, (H - mk.height) // 2)}.get(p['corner'], (W - mk.width - m, H - mk.height - m))
        im.alpha_composite(mk, (int(pos[0]), int(pos[1])))
        return im.convert('RGB') if not f.lower().endswith('.png') else im
    return _per_image(c, fx, suffix='169_watermarked')


@skill('170', 'image-collage-grid', cat='carousel', roll='image', stage=30, output='image',
       purpose='Makes a clean photo collage from a folder: auto grid (2x2, 2x3, 3x3) or a big-left mosaic, rounded tiles, even gaps, 1080x1350.',
       use='Photo dumps, progress collages, "my week" posts, meal grids.', skip='More than 9 photos (split into slides).',
       params={'layout': ('auto', 'auto, grid or mosaic'), 'gap': (14, 'gap px'), 'radius': (22, 'tile corner radius'), 'bg': ('#0E0E12', 'background'),
               'size': ('1080x1350', 'output WxH')},
       inputs='a folder of photos', triggers=['collage', 'photo grid', 'photo dump', 'mosaic'], example='Apply skill 170 to week_photos/ with layout=mosaic')
def img_collage(c, p):
    files = _inputs(c)[:9]
    W, H = [int(x) for x in p['size'].lower().split('x')]
    g = int(p['gap']); n = len(files)
    out = Image.new('RGBA', (W, H), rgba(p['bg']))
    boxes = []
    if (p['layout'] == 'mosaic' or (p['layout'] == 'auto' and n in (3, 5))) and n >= 3:
        lw = int((W - 3 * g) * 0.6); rh = (H - g * (n)) // (n - 1)
        boxes.append((g, g, lw, H - 2 * g))
        for i in range(n - 1):
            boxes.append((2 * g + lw, g + i * (rh + g), W - 3 * g - lw, rh))
    else:
        cols = 1 if n == 1 else 2 if n <= 6 else 3
        rows = math.ceil(n / cols)
        cw = (W - (cols + 1) * g) // cols; ch = (H - (rows + 1) * g) // rows
        for i in range(n):
            r_, c_ = divmod(i, cols)
            boxes.append((g + c_ * (cw + g), g + r_ * (ch + g), cw, ch))
    for f, (x, y, w, h) in zip(files, boxes):
        t = ImageOps.fit(_open(f).convert('RGB'), (w, h), Image.LANCZOS).convert('RGBA')
        t.putalpha(gfx.rounded(w, h, int(p['radius']), '#FFFFFF').split()[-1])
        out.alpha_composite(t, (x, y))
    target = os.path.splitext(c.out)[0] if not os.path.isdir(c.video) else c.video.rstrip('/\\') + '_170'
    return _save(out, target + '_collage.jpg')


@skill('171', 'image-film-grain-halation', cat='carousel', roll='image', stage=27, output='image',
       purpose='Film look for photos: red-orange halation around highlights, soft bloom, fine grain and a faint vignette.',
       use='Aesthetic posts, travel photos, matching the reel 144/025 look.', skip='Product/catalogue photos.',
       params={'grain': (14, 'grain amount'), 'halation': (0.4, 'halation 0-1'), 'vignette': (0.25, 'vignette 0-1')},
       inputs='photo or folder', triggers=['film look photo', 'grain', 'halation photo', 'analog'], example='Apply skill 171 to photos/ with grain=20')
def img_film(c, p):
    def fx(im, f):
        im = im.convert('RGB'); W, H = im.size
        src = os.path.join(c.work, '_f_in.png'); im.save(src)
        sig = max(6, H / 70)
        vf = (f"format=gbrp,split[b][h];[h]lutrgb=r='if(gt(val,190),val,0)':g='if(gt(val,190),val*0.45,0)':b='if(gt(val,190),val*0.12,0)',"
              f"gblur=sigma={sig:.0f}[g];[b][g]blend=all_mode=screen:all_opacity={float(p['halation']):.2f},"
              f"noise=alls={int(p['grain'])}:allf=u,vignette=angle={0.2 + float(p['vignette']) * 0.6:.2f},format=rgb24")
        return _ffmpeg_still(src, os.path.join(c.work, '_f_out.png'), vf).convert('RGB')
    return _per_image(c, fx)


PLATFORM = {'instagram': (1080, 1350), 'story': (1080, 1920), 'linkedin': (1200, 1500), 'twitter': (1600, 900), 'youtube': (1280, 720),
            'web': (1600, None)}


@skill('172', 'image-batch-export-web', cat='carousel', roll='export', stage=99, output='image',
       purpose='Exports photos at the right size for each platform (Instagram 1080x1350, story, LinkedIn, X, YouTube, web), sRGB JPEG with '
               'EXIF/location stripped, under a size limit.',
       use='Last step before uploading anything.', skip='Print work (needs full resolution).',
       params={'platform': ('instagram', 'instagram, story, linkedin, twitter, youtube or web'), 'quality': (88, 'JPEG quality'),
               'max_kb': (1500, 'try to stay under this file size (KB)'), 'fit': ('cover', 'cover (crop) or contain (pad)')},
       inputs='photo or folder', triggers=['export for instagram', 'resize photos', 'compress images', 'strip exif'], example='Apply skill 172 to photos/ with platform=linkedin')
def img_export(c, p):
    W, H = PLATFORM.get(p['platform'], PLATFORM['instagram'])

    def fx(im, f):
        im = im.convert('RGB')
        if H is None:
            im.thumbnail((W, W * 4), Image.LANCZOS); out = im
        elif p['fit'] == 'contain':
            out = ImageOps.fit(im, (W, H)).filter(ImageFilter.GaussianBlur(W / 25))
            fg = ImageOps.contain(im, (W, H), Image.LANCZOS); out.paste(fg, ((W - fg.width) // 2, (H - fg.height) // 2))
        else:
            out = ImageOps.fit(im, (W, H), Image.LANCZOS)
        return Image.frombytes('RGB', out.size, out.tobytes())   # drops EXIF/GPS/ICC metadata
    res = _per_image(c, fx, ext='.jpg', suffix=f"172_{p['platform']}")
    files = [res] if os.path.isfile(res) else [os.path.join(res, x) for x in os.listdir(res)]
    q = int(p['quality'])
    for f in files:
        im = Image.open(f).copy(); qq = q
        im.save(f, quality=qq, optimize=True, progressive=True)
        while os.path.getsize(f) > int(p['max_kb']) * 1024 and qq > 60:
            qq -= 6; im.save(f, quality=qq, optimize=True, progressive=True)
    return res
