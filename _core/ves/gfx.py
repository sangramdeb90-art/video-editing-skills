"""Drawing primitives for overlays (PIL): text styles, 3D extrusion, glow, cards, charts, icons, placement."""
import math
from functools import lru_cache
from PIL import ImageFont, Image, ImageDraw, ImageFilter, ImageChops
from .common import font, rgba, darker, lighter, pick_font, clamp

SS = 2  # supersampling for shapes drawn once and cached


def canvas(W, H):
    return Image.new('RGBA', (W, H), (0, 0, 0, 0))


def text_size(text, fnt):
    l, t, r, b = fnt.getbbox(text)
    return r - l, b - t, l, t


def text_img(text, fnt_name, size, fill='#FFFFFF', stroke=0, stroke_fill='#000000', pad=None, tracking=0):
    """Tight RGBA image of text (with optional outline). tracking = extra px between letters."""
    fname = pick_font(fnt_name, text)
    f = font(fname, size)
    if tracking:
        parts = [text_img(ch, fname, size, fill, stroke, stroke_fill, 0) for ch in text]
        sp = font(fname, size).getlength(' ')
        w = int(sum(p.width if ch != ' ' else sp for p, ch in zip(parts, text)) + tracking * (len(text) - 1)) + 2
        asc, desc = f.getmetrics()
        im = Image.new('RGBA', (w + 2 * stroke + 4, asc + desc + 2 * stroke + 4), (0, 0, 0, 0))
        x = 2
        for p, ch in zip(parts, text):
            if ch != ' ':
                im.alpha_composite(p, (int(x), 0))
                x += p.width + tracking
            else:
                x += sp + tracking
        return im
    pad = stroke + 4 if pad is None else pad
    asc, desc = f.getmetrics()
    w = int(f.getlength(text)) + 2 * pad + 2
    h = asc + desc + 2 * pad
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.text((pad, pad), text, font=f, fill=rgba(fill), stroke_width=int(stroke), stroke_fill=rgba(stroke_fill))
    return im


def shadow(img, radius=12, offset=(0, 8), color=(0, 0, 0, 150), spread=0):
    """Return a bigger image: soft drop shadow under img."""
    radius, spread, offset = int(radius), int(spread), (int(offset[0]), int(offset[1]))
    pad = radius * 3 + abs(offset[0]) + abs(offset[1]) + spread
    W, H = img.width + 2 * pad, img.height + 2 * pad
    a = img.split()[-1]
    if spread:
        a = a.filter(ImageFilter.MaxFilter(spread * 2 + 1))
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    col = Image.new('RGBA', img.size, rgba(color)[:3] + (0,))
    col.putalpha(a.point(lambda v: v * rgba(color)[3] // 255))
    sh.alpha_composite(col, (pad + offset[0], pad + offset[1]))
    sh = sh.filter(ImageFilter.GaussianBlur(radius))
    sh.alpha_composite(img, (pad, pad))
    return sh


def glow(img, radius=18, color='#FFFFFF', strength=2):
    pad = radius * 3
    W, H = img.width + 2 * pad, img.height + 2 * pad
    a = Image.new('L', (W, H), 0)
    a.paste(img.split()[-1], (pad, pad))
    g = a.filter(ImageFilter.GaussianBlur(radius))
    g = g.point(lambda v: min(255, int(v * strength)))
    out = Image.new('RGBA', (W, H), rgba(color)[:3] + (0,))
    out.putalpha(g)
    out.alpha_composite(img, (pad, pad))
    return out


def extrude(text, fnt_name, size, face='#FFFFFF', side=None, depth=9, angle=90, outline=3, outline_fill='#1A1A1A',
            ground_shadow=True, sheen=True):
    """3D extruded text: a stack of darker copies behind the face, outline, sheen and a soft ground shadow."""
    if side is None:
        side = (58, 58, 62, 255) if str(face).upper() in ('#FFFFFF', 'WHITE') else darker(face, 0.35)
    face_img = text_img(text, fnt_name, size, fill=face, stroke=outline, stroke_fill=outline_fill)
    dx, dy = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    side_img = text_img(text, fnt_name, size, fill=side, stroke=outline, stroke_fill=darker(side, 0.6))
    pad = depth + 8
    W, H = face_img.width + 2 * pad, face_img.height + 2 * pad
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for i in range(depth, 0, -1):
        out.alpha_composite(side_img, (int(pad + dx * i), int(pad + dy * i)))
    if sheen:
        # light top sheen: brighten the upper part of the face
        grad = Image.linear_gradient('L').resize(face_img.size).point(lambda v: max(0, 90 - v))
        top = Image.new('RGBA', face_img.size, (255, 255, 255, 0)); top.putalpha(ImageChops.multiply(grad, face_img.split()[-1]))
        f2 = face_img.copy(); f2.alpha_composite(top)
        face_img = f2
    out.alpha_composite(face_img, (pad, pad))
    if ground_shadow:
        out = shadow(out, radius=max(4, size // 14), offset=(0, max(3, size // 12)), color=(0, 0, 0, 140))
    return out


def gradient_fill(mask_img, top, bottom, mid=None):
    """Fill the alpha of mask_img with a vertical gradient (metallic looks)."""
    w, h = mask_img.size
    g = Image.new('RGBA', (w, h))
    stops = [rgba(top), rgba(mid), rgba(bottom)] if mid else [rgba(top), rgba(bottom)]
    d = ImageDraw.Draw(g)
    for y in range(h):
        t = y / max(h - 1, 1)
        if len(stops) == 3:
            a, b, tt = (stops[0], stops[1], t * 2) if t < 0.5 else (stops[1], stops[2], (t - 0.5) * 2)
        else:
            a, b, tt = stops[0], stops[1], t
        d.line([(0, y), (w, y)], fill=tuple(int(a[i] + (b[i] - a[i]) * tt) for i in range(4)))
    g.putalpha(ImageChops.multiply(g.split()[-1], mask_img.split()[-1]))
    return g


def metallic_text(text, fnt_name, size, base='#FFD700', depth=10, sweep=None):
    """Gold/chrome bevel: gradient face, darker extrusion, specular highlight band (sweep 0..1 moves it)."""
    shape = text_img(text, fnt_name, size, fill='#FFFFFF', stroke=2, stroke_fill='#FFFFFF')
    face = gradient_fill(shape, lighter(base, 0.65), darker(base, 0.7), mid=base)
    edge = text_img(text, fnt_name, size, fill=(0, 0, 0, 0), stroke=2, stroke_fill=lighter(base, 0.8))
    face.alpha_composite(edge)
    if sweep is not None:
        w, h = face.size
        band = Image.new('L', (w, h), 0)
        x = int(-w * 0.3 + sweep * w * 1.6)
        ImageDraw.Draw(band).polygon([(x, 0), (x + w * 0.12, 0), (x + w * 0.12 - h * 0.5, h), (x - h * 0.5, h)], fill=200)
        band = band.filter(ImageFilter.GaussianBlur(6))
        hl = Image.new('RGBA', (w, h), (255, 255, 255, 0)); hl.putalpha(ImageChops.multiply(band, shape.split()[-1]))
        face.alpha_composite(hl)
    side = text_img(text, fnt_name, size, fill=darker(base, 0.42), stroke=2, stroke_fill=darker(base, 0.3))
    pad = depth + 6
    out = Image.new('RGBA', (face.width + 2 * pad, face.height + 2 * pad), (0, 0, 0, 0))
    for i in range(depth, 0, -1):
        out.alpha_composite(side, (pad + i // 3, pad + i))
    out.alpha_composite(face, (pad, pad))
    return shadow(out, radius=max(5, size // 12), offset=(0, size // 10), color=(0, 0, 0, 150))


def rounded(w, h, r, fill, outline=None, width=0):
    w, h = max(2, int(w)), max(2, int(h))
    im = Image.new('RGBA', (w * SS, h * SS), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle([0, 0, w * SS - 1, h * SS - 1], radius=int(r * SS), fill=rgba(fill),
                                         outline=rgba(outline) if outline else None, width=int(width * SS))
    return im.resize((w, h), Image.LANCZOS)


def glass_card(w, h, r=28, tint=(20, 20, 24, 120), border=(255, 255, 255, 70), highlight=True):
    """The card drawn on top of a blurred video region (see media.Layer glass=...)."""
    card = rounded(w, h, r, tint, outline=border, width=2)
    if highlight:
        hl = Image.new('RGBA', (int(w), int(h)), (0, 0, 0, 0))
        g = Image.linear_gradient('L').resize((int(w), int(h))).point(lambda v: max(0, 60 - v // 2))
        hl.putalpha(ImageChops.multiply(g, card.split()[-1]))
        hl2 = Image.new('RGBA', hl.size, (255, 255, 255, 0)); hl2.putalpha(hl.split()[-1])
        card.alpha_composite(hl2)
    return card


def place(dst, img, cx, cy, scale=1.0, alpha=1.0, rotate=0.0, anchor='center'):
    """Paste img onto dst centred at (cx, cy) with scale / opacity / rotation."""
    if img is None or alpha <= 0.003 or scale <= 0.003:
        return dst
    im = img
    if abs(scale - 1) > 1e-3:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BICUBIC)
    if abs(rotate) > 0.05:
        im = im.rotate(rotate, resample=Image.BICUBIC, expand=True)
    if alpha < 0.999:
        a = im.split()[-1].point(lambda v: int(v * alpha))
        im = im.copy(); im.putalpha(a)
    if anchor == 'center':
        x, y = int(cx - im.width / 2), int(cy - im.height / 2)
    elif anchor == 'topleft':
        x, y = int(cx), int(cy)
    elif anchor == 'bottom':
        x, y = int(cx - im.width / 2), int(cy - im.height)
    elif anchor == 'left':
        x, y = int(cx), int(cy - im.height / 2)
    else:
        x, y = int(cx - im.width), int(cy - im.height / 2)
    # clip to canvas
    if x >= dst.width or y >= dst.height or x + im.width <= 0 or y + im.height <= 0:
        return dst
    cx0, cy0 = max(0, -x), max(0, -y)
    im = im.crop((cx0, cy0, min(im.width, dst.width - x), min(im.height, dst.height - y)))
    dst.alpha_composite(im, (x + cx0, y + cy0))
    return dst


def perspective(img, tilt_x=0.0, tilt_y=0.0):
    """Cheap 3D tilt: tilt_y > 0 leans the top away (like text on a floor), tilt_x turns left/right."""
    w, h = img.size
    dx, dy = w * tilt_x * 0.25, h * tilt_y * 0.25
    src = [(0, 0), (w, 0), (w, h), (0, h)]
    dst = [(0 + dy * 0.5 + (dx if dx > 0 else 0), 0 + (abs(dx) * 0.3 if dx < 0 else 0)),
           (w - dy * 0.5 - (-dx if dx < 0 else 0), 0 + (abs(dx) * 0.3 if dx > 0 else 0)),
           (w, h - (abs(dx) * 0.3 if dx > 0 else 0)), (0, h - (abs(dx) * 0.3 if dx < 0 else 0))]
    coeffs = _persp_coeffs(dst, src)
    return img.transform((w, h), Image.PERSPECTIVE, coeffs, Image.BICUBIC)


def _persp_coeffs(pa, pb):
    import numpy as np
    m = []
    for (x, y), (X, Y) in zip(pa, pb):
        m.append([x, y, 1, 0, 0, 0, -X * x, -X * y]); m.append([0, 0, 0, x, y, 1, -Y * x, -Y * y])
    A = np.array(m, dtype=float); B = np.array(pb, dtype=float).reshape(8)
    return list(np.linalg.solve(A, B))


# ---------------------------------------------------------------- icons & marks

def check_icon(size, color='#34C759', bg=True):
    s = size * SS
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if bg:
        d.ellipse([0, 0, s - 1, s - 1], fill=rgba(color))
        c = (255, 255, 255, 255)
    else:
        c = rgba(color)
    d.line([(s * .27, s * .52), (s * .44, s * .68), (s * .74, s * .34)], fill=c, width=int(s * .1), joint='curve')
    return im.resize((size, size), Image.LANCZOS)


def cross_icon(size, color='#FF3B30', bg=True):
    s = size * SS
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if bg:
        d.ellipse([0, 0, s - 1, s - 1], fill=rgba(color)); c = (255, 255, 255, 255)
    else:
        c = rgba(color)
    w = int(s * .1)
    d.line([(s * .32, s * .32), (s * .68, s * .68)], fill=c, width=w); d.line([(s * .68, s * .32), (s * .32, s * .68)], fill=c, width=w)
    return im.resize((size, size), Image.LANCZOS)


def ring(size, frac, color, width=None, track=(255, 255, 255, 50)):
    s = size * SS; width = int((width or size * 0.12) * SS)
    im = Image.new('RGBA', (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    box = [width // 2, width // 2, s - width // 2, s - width // 2]
    d.arc(box, 0, 360, fill=rgba(track), width=width)
    if frac > 0.001:
        d.arc(box, -90, -90 + 360 * clamp(frac), fill=rgba(color), width=width)
        # round caps
        for ang in (-90, -90 + 360 * clamp(frac)):
            r = (s - width) / 2; cx = s / 2 + r * math.cos(math.radians(ang)); cy = s / 2 + r * math.sin(math.radians(ang))
            d.ellipse([cx - width / 2, cy - width / 2, cx + width / 2, cy + width / 2], fill=rgba(color))
    return im.resize((size, size), Image.LANCZOS)


def partial_path(points, frac):
    """First `frac` of a polyline (for drawing-on animations)."""
    if frac >= 1:
        return points
    segs = [math.dist(points[i], points[i + 1]) for i in range(len(points) - 1)]
    total = sum(segs) * clamp(frac)
    out, acc = [points[0]], 0
    for i, L in enumerate(segs):
        if acc + L >= total:
            t = (total - acc) / L if L else 0
            out.append((points[i][0] + (points[i + 1][0] - points[i][0]) * t, points[i][1] + (points[i + 1][1] - points[i][1]) * t))
            return out
        out.append(points[i + 1]); acc += L
    return out


def bezier(p0, p1, p2, n=40):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in [i / n for i in range(n + 1)]]


def draw_path(img, pts, color, width, head=False, head_size=None):
    if len(pts) < 2:
        return img
    d = ImageDraw.Draw(img)
    d.line(pts, fill=rgba(color), width=int(width), joint='curve')
    r = width / 2
    for p in (pts[0], pts[-1]):
        d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=rgba(color))
    if head:
        hs = head_size or width * 3.2
        (x1, y1), (x2, y2) = pts[-2], pts[-1]
        a = math.atan2(y2 - y1, x2 - x1)
        p1 = (x2 + hs * 0.35 * math.cos(a), y2 + hs * 0.35 * math.sin(a))
        p2 = (x2 - hs * math.cos(a - 0.5), y2 - hs * math.sin(a - 0.5))
        p3 = (x2 - hs * math.cos(a + 0.5), y2 - hs * math.sin(a + 0.5))
        d.polygon([p1, p2, p3], fill=rgba(color))
    return img


def hand_ellipse(cx, cy, rx, ry, turns=1.12, wobble=0.05, n=90, seed=3):
    import random
    rnd = random.Random(seed)
    pts = []
    for i in range(n + 1):
        a = -math.pi * 0.6 + 2 * math.pi * turns * i / n
        k = 1 + wobble * math.sin(i * 0.31 + rnd.random())
        pts.append((cx + rx * k * math.cos(a), cy + ry * k * math.sin(a)))
    return pts


def noise_texture(w, h, amount=40, seed=0):
    import numpy as np
    rng = np.random.default_rng(seed)
    n = rng.integers(128 - amount, 128 + amount, (h, w), dtype=np.uint8)
    return Image.fromarray(n, 'L')


def wrap(text, fnt_name, size, max_w):
    f = font(pick_font(fnt_name, text), size)
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if f.getlength(t) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur:
        lines.append(cur)
    return lines


def multiline(lines, fnt_name, size, fill='#FFFFFF', align='left', spacing=1.2, stroke=0, stroke_fill='#000'):
    imgs = [text_img(l, fnt_name, size, fill, stroke, stroke_fill) for l in lines]
    if not imgs:
        return Image.new('RGBA', (1, 1), (0, 0, 0, 0))
    lh = int(size * spacing)
    W = max(i.width for i in imgs); H = lh * (len(imgs) - 1) + imgs[-1].height
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for k, im in enumerate(imgs):
        x = 0 if align == 'left' else (W - im.width) // 2 if align == 'center' else W - im.width
        out.alpha_composite(im, (x, k * lh))
    return out


EMOJI_FONTS = [  # (path, native size): bitmap/COLRv0 colour fonts Pillow can draw
    ('/System/Library/Fonts/Apple Color Emoji.ttc', 160),
    ('C:/Windows/Fonts/seguiemj.ttf', 109),
    ('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf', 109),
    ('/usr/share/fonts/noto/NotoColorEmoji.ttf', 109),
    ('/usr/share/fonts/google-noto-emoji/NotoColorEmoji.ttf', 109),
]
_EMOJI_URL = 'https://github.com/googlefonts/noto-emoji/raw/main/fonts/NotoColorEmoji.ttf'
_emoji_font = []


def _get_emoji_font():
    if _emoji_font:
        return _emoji_font[0]
    import os, urllib.request
    from .common import FONT_DIR
    cands = list(EMOJI_FONTS) + [(os.path.join(FONT_DIR, 'NotoColorEmoji-CBDT.ttf'), 109)]
    if not any(os.path.exists(p) for p, _ in cands):
        try:
            os.makedirs(FONT_DIR, exist_ok=True)
            urllib.request.urlretrieve(_EMOJI_URL, cands[-1][0] + '.part'); os.replace(cands[-1][0] + '.part', cands[-1][0])
        except Exception:
            pass
    res = None
    for p, sz in cands:
        if os.path.exists(p):
            try:
                f = ImageFont.truetype(p, sz)
                im = Image.new('RGBA', (sz + 60, sz + 60), (0, 0, 0, 0))
                ImageDraw.Draw(im).text((4, 4), '\U0001F525', font=f, embedded_color=True)
                if im.getbbox():
                    res = (f, sz); break
            except Exception:
                continue
    _emoji_font.append(res)
    return res


def emoji_img(ch, size):
    """Colour emoji as RGBA (None if no colour emoji font is available)."""
    fs = _get_emoji_font()
    if fs is None:
        return None
    f, nat = fs
    im = Image.new('RGBA', (nat * 2, nat + 60), (0, 0, 0, 0))
    try:
        ImageDraw.Draw(im).text((4, 4), ch, font=f, embedded_color=True)
    except Exception:
        return None
    bb = im.getbbox()
    if not bb:
        return None
    im = im.crop(bb)
    s = size / max(im.size)
    return im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
