"""Shared helpers: probing, running ffmpeg, paths, words, colours, fonts, easing, time parsing."""
import json, math, os, re, shutil, subprocess, sys, urllib.request

CACHE = os.environ.get('VES_CACHE', os.path.join(os.path.expanduser('~'), '.cache', 'video-editing-skills'))
os.makedirs(CACHE, exist_ok=True)
VERBOSE = os.environ.get('VES_VERBOSE') == '1'


class SkillError(Exception):
    pass


def need(binary, hint=''):
    if not shutil.which(binary):
        raise SkillError(f'NEED_{binary.upper()}: {binary} is not installed. {hint or "Mac: brew install ffmpeg, Windows: winget install ffmpeg"}')


def run(cmd, quiet=True, **kw):
    if VERBOSE:
        print('  $', ' '.join(str(c) for c in cmd), file=sys.stderr)
    cmd = [str(c) for c in cmd]
    if cmd[0] == 'ffmpeg':
        cmd = ['ffmpeg', '-hide_banner', '-nostdin'] + (['-v', 'error'] if quiet else []) + cmd[1:]
    p = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if p.returncode != 0:
        raise SkillError(f'Command failed: {" ".join(cmd[:8])} ...\n{p.stderr[-2500:]}')
    return p


def ffmpeg_out(cmd):
    """Run ffmpeg and return stderr (for analysis filters like silencedetect / ebur128)."""
    cmd = ['ffmpeg', '-hide_banner', '-nostdin', '-nostats'] + [str(c) for c in cmd[1:]]
    return subprocess.run(cmd, capture_output=True, text=True).stderr


_probe_cache = {}


def probe(path):
    path = os.path.abspath(path)
    key = (path, os.path.getmtime(path))
    if key in _probe_cache:
        return _probe_cache[key]
    need('ffprobe')
    d = json.loads(run(['ffprobe', '-v', 'error', '-print_format', 'json', '-show_format', '-show_streams', path]).stdout)
    v = next((s for s in d['streams'] if s['codec_type'] == 'video'), None)
    a = next((s for s in d['streams'] if s['codec_type'] == 'audio'), None)
    info = {'path': path, 'duration': float(d['format'].get('duration', 0) or 0), 'has_audio': a is not None,
            'has_video': v is not None, 'size': int(d['format'].get('size', 0) or 0)}
    if v:
        num, den = (v.get('avg_frame_rate') or '0/1').split('/')
        rnum, rden = (v.get('r_frame_rate') or '0/1').split('/')
        fps = float(num) / float(den) if float(den) else 0
        rfps = float(rnum) / float(rden) if float(rden) else 0
        rot = 0
        for sd in v.get('side_data_list', []) or []:
            if 'rotation' in sd:
                rot = int(sd['rotation'])
        w, h = v['width'], v['height']
        if abs(rot) in (90, 270):
            w, h = h, w
        info.update(w=w, h=h, fps=round(fps or rfps or 30, 3), r_fps=rfps, vfr=abs(fps - rfps) > 0.5 if fps and rfps else False,
                    rotation=rot, vcodec=v.get('codec_name'), pix_fmt=v.get('pix_fmt'),
                    hdr=v.get('color_transfer') in ('smpte2084', 'arib-std-b67'), color_transfer=v.get('color_transfer'),
                    bit_depth=int(v.get('bits_per_raw_sample') or (10 if '10' in (v.get('pix_fmt') or '') else 8)),
                    vertical=h > w)
    if a:
        info.update(arate=int(a.get('sample_rate', 48000)), channels=a.get('channels', 2), acodec=a.get('codec_name'))
    _probe_cache[key] = info
    return info


def work_dir(video):
    base = os.path.splitext(os.path.abspath(video))[0]
    # outputs of earlier skills (e.g. clip_004_trim.mp4) share the original's work folder
    base = re.sub(r'(_\d{3}[a-z0-9-]*)+$', '', base)
    d = base + '_work'
    os.makedirs(d, exist_ok=True)
    return d


def out_path(video, tag, ext='.mp4', out=None):
    if out:
        return out
    base = os.path.splitext(os.path.abspath(video))[0]
    return f'{base}_{tag}{ext}'


def tmp_path(video, name):
    d = os.path.join(work_dir(video), 'tmp')
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, name)


# ---------------------------------------------------------------- words (shared transcript format)

def find_words(video, words=None):
    """words.json for this video: explicit path > <video>.words.json > work/words.json."""
    cands = [words] if words else []
    base = os.path.splitext(os.path.abspath(video))[0]
    cands += [base + '.words.json', os.path.join(work_dir(video), 'words.json')]
    for c in cands:
        if c and os.path.exists(c):
            return c
    return None


def load_words(video, words=None, required=False):
    p = find_words(video, words)
    if not p:
        if required:
            raise SkillError('This skill needs word timings. Run skill 009 (word timestamps) first.')
        return []
    return json.load(open(p, encoding='utf-8'))


def save_words(words, path):
    json.dump(words, open(path, 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    return path


def resolve_time(v, words=None, default=None):
    """A time can be 12.5, "1:02.5", "word:protein", "word:protein#2" (2nd time it's said), "end-3"."""
    if v is None or v == '':
        return default
    if isinstance(v, (int, float)):
        return float(v)
    s = str(v).strip()
    if s.startswith('word:'):
        key, n = s[5:], 1
        if '#' in key:
            key, n = key.rsplit('#', 1); n = int(n)
        key = norm_word(key)
        hits = [w for w in (words or []) if norm_word(w['w']) == key or (len(key) > 3 and norm_word(w['w']).startswith(key))]
        if len(hits) < n:
            raise SkillError(f'The word "{key}" was not found in the transcript ({len(hits)} matches).')
        return hits[n - 1]['s']
    if ':' in s:
        parts = [float(x) for x in s.split(':')]
        return sum(p * 60 ** i for i, p in enumerate(reversed(parts)))
    return float(s)


def norm_word(w):
    return re.sub(r'[^\w\u0900-\u097F]+', '', str(w).lower())


def words_between(words, s, e):
    return [w for w in words if w['s'] >= s - 0.02 and w['s'] < e]


def remap_words(words, keep):
    """Words on the original timeline -> words on a timeline made of `keep` segments [[s,e],...]."""
    out, offset = [], 0.0
    for s, e in keep:
        for w in words:
            mid = (w['s'] + w['e']) / 2
            if s <= mid < e:
                n = dict(w)
                n['s'] = round(max(w['s'], s) - s + offset, 3)
                n['e'] = round(min(w['e'], e) - s + offset, 3)
                out.append(n)
        offset += e - s
    return out


def remap_time(t, keep):
    offset = 0.0
    for s, e in keep:
        if t < s:
            return offset
        if t < e:
            return offset + t - s
        offset += e - s
    return offset


# ---------------------------------------------------------------- colours

NAMED = {'gold': '#FFD700', 'yellow': '#FFD23F', 'electric': '#FFE600', 'red': '#FF3B30', 'green': '#34C759',
         'blue': '#0A84FF', 'white': '#FFFFFF', 'black': '#000000', 'orange': '#FF9F0A', 'purple': '#BF5AF2',
         'pink': '#FF375F', 'cyan': '#64D2FF', 'mint': '#9FF0B8', 'coral': '#FF7A59', 'teal': '#30B0C7'}


def rgba(c, alpha=None):
    if isinstance(c, (tuple, list)):
        t = tuple(int(x) for x in c)
        t = t if len(t) == 4 else t + (255,)
    else:
        s = NAMED.get(str(c).lower(), str(c)).lstrip('#')
        if len(s) == 3:
            s = ''.join(ch * 2 for ch in s)
        if len(s) not in (6, 8):
            raise SkillError(f'Not a colour: {c}')
        t = tuple(int(s[i:i + 2], 16) for i in range(0, len(s), 2))
        t = t if len(t) == 4 else t + (255,)
    if alpha is not None:
        t = t[:3] + (int(alpha * 255) if alpha <= 1 else int(alpha),)
    return t


def hexc(c):
    r, g, b, _ = rgba(c)
    return f'#{r:02X}{g:02X}{b:02X}'


def darker(c, f=0.55):
    r, g, b, a = rgba(c)
    return (int(r * f), int(g * f), int(b * f), a)


def lighter(c, f=0.4):
    r, g, b, a = rgba(c)
    return (int(r + (255 - r) * f), int(g + (255 - g) * f), int(b + (255 - b) * f), a)


# ---------------------------------------------------------------- fonts (Google Fonts, OFL, cached on first use)

_GF = 'https://raw.githubusercontent.com/google/fonts/main/ofl/'
FONTS = {
    'anton': ('Anton-Regular.ttf', 'anton/Anton-Regular.ttf', None),
    'bebas': ('BebasNeue-Regular.ttf', 'bebasneue/BebasNeue-Regular.ttf', None),
    'poppins': ('Poppins-Bold.ttf', 'poppins/Poppins-Bold.ttf', None),
    'poppins-regular': ('Poppins-Regular.ttf', 'poppins/Poppins-Regular.ttf', None),
    'poppins-semibold': ('Poppins-SemiBold.ttf', 'poppins/Poppins-SemiBold.ttf', None),
    'poppins-extrabold': ('Poppins-ExtraBold.ttf', 'poppins/Poppins-ExtraBold.ttf', None),
    'montserrat': ('Montserrat.ttf', 'montserrat/Montserrat%5Bwght%5D.ttf', 700),
    'montserrat-black': ('Montserrat.ttf', 'montserrat/Montserrat%5Bwght%5D.ttf', 900),
    'inter': ('Inter.ttf', 'inter/Inter%5Bopsz,wght%5D.ttf', 400),
    'inter-semibold': ('Inter.ttf', 'inter/Inter%5Bopsz,wght%5D.ttf', 600),
    'inter-bold': ('Inter.ttf', 'inter/Inter%5Bopsz,wght%5D.ttf', 700),
    'inter-extrabold': ('Inter.ttf', 'inter/Inter%5Bopsz,wght%5D.ttf', 800),
    'playfair': ('PlayfairDisplay.ttf', 'playfairdisplay/PlayfairDisplay%5Bwght%5D.ttf', 700),
    'playfair-italic': ('PlayfairDisplay-Italic.ttf', 'playfairdisplay/PlayfairDisplay-Italic%5Bwght%5D.ttf', 500),
    'instrument-serif': ('InstrumentSerif-Regular.ttf', 'instrumentserif/InstrumentSerif-Regular.ttf', None),
    'instrument-serif-italic': ('InstrumentSerif-Italic.ttf', 'instrumentserif/InstrumentSerif-Italic.ttf', None),
    'rajdhani': ('Rajdhani-Bold.ttf', 'rajdhani/Rajdhani-Bold.ttf', None),
    'jetbrains-mono': ('JetBrainsMono.ttf', 'jetbrainsmono/JetBrainsMono%5Bwght%5D.ttf', 500),
    'plus-jakarta': ('PlusJakartaSans.ttf', 'plusjakartasans/PlusJakartaSans%5Bwght%5D.ttf', 800),
    'geist': ('Geist.ttf', 'geist/Geist%5Bwght%5D.ttf', 500),
    'noto-devanagari': ('NotoSansDevanagari.ttf', 'notosansdevanagari/NotoSansDevanagari%5Bwdth,wght%5D.ttf', 700),
    'mukta': ('Mukta-Bold.ttf', 'mukta/Mukta-Bold.ttf', None),
    'emoji': ('NotoColorEmoji-Regular.ttf', 'notocoloremoji/NotoColorEmoji-Regular.ttf', None),
    'mono': ('RobotoMono.ttf', 'robotomono/RobotoMono%5Bwght%5D.ttf', 600),
}
ALIASES = {'clash display': 'anton', 'clash': 'anton', 'helvetica neue': 'inter', 'helvetica': 'inter',
           'montserrat bold': 'montserrat', 'montserrat black': 'montserrat-black', 'inter regular': 'inter',
           'inter extrabold': 'inter-extrabold', 'plus jakarta sans': 'plus-jakarta', 'geist sans': 'geist',
           'instrument serif': 'instrument-serif', 'playfair display': 'playfair', 'jetbrains mono': 'jetbrains-mono',
           'poppins bold': 'poppins', 'bebas neue': 'bebas'}
FONT_DIR = os.path.join(CACHE, 'fonts')


def font_file(name):
    key = ALIASES.get(str(name).lower(), str(name).lower())
    if os.path.exists(str(name)):
        return str(name), None
    if key not in FONTS:
        raise SkillError(f'Unknown font "{name}". Known: {", ".join(sorted(FONTS))} (or a path to a .ttf/.otf)')
    fn, url, wght = FONTS[key]
    os.makedirs(FONT_DIR, exist_ok=True)
    path = os.path.join(FONT_DIR, fn)
    if not os.path.exists(path):
        try:
            print(f'Downloading font {fn} (one time)...', file=sys.stderr)
            urllib.request.urlretrieve(_GF + url, path + '.part')
            os.replace(path + '.part', path)
        except Exception as e:
            fb = fallback_font()
            print(f'  could not download {fn} ({e}); using {fb}', file=sys.stderr)
            return fb, None
    return path, wght


def fallback_font():
    for p in ['/System/Library/Fonts/Supplemental/Arial Bold.ttf', 'C:/Windows/Fonts/arialbd.ttf',
              '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf']:
        if os.path.exists(p):
            return p
    raise SkillError('No usable font found and the download failed.')


_font_cache = {}


def font(name, size):
    from PIL import ImageFont
    size = max(4, int(round(size)))
    k = (name, size)
    if k not in _font_cache:
        path, wght = font_file(name)
        if name == 'emoji':
            f = ImageFont.truetype(path, 109)  # CBDT colour emoji only render at 109
        else:
            f = ImageFont.truetype(path, size)
            if wght:
                try:
                    f.set_variation_by_axes([wght] + ([] if 'opsz' not in path else []))
                except Exception:
                    try:
                        axes = f.get_variation_axes()
                        vals = [wght if b'wght' in (a.get('name') or b'') or a.get('name') in ('Weight', b'Weight') else a['default'] for a in axes]
                        f.set_variation_by_axes(vals)
                    except Exception:
                        pass
        _font_cache[k] = f
    return _font_cache[k]


def has_devanagari(text):
    return bool(re.search(r'[\u0900-\u097F]', text or ''))


def pick_font(name, text):
    """Swap to a Devanagari-capable font when the text needs it and the chosen font lacks it."""
    if has_devanagari(text) and str(name).lower() not in ('poppins', 'poppins-regular', 'poppins-semibold', 'poppins-extrabold',
                                                          'noto-devanagari', 'mukta'):
        return 'poppins' if 'serif' not in str(name) else 'noto-devanagari'
    return name


# ---------------------------------------------------------------- easing / animation

def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def lerp(a, b, t):
    return a + (b - a) * t


def ease_out_cubic(t):
    t = clamp(t); return 1 - (1 - t) ** 3


def ease_in_cubic(t):
    t = clamp(t); return t ** 3


def ease_in_out(t):
    t = clamp(t); return 3 * t * t - 2 * t * t * t


def ease_out_back(t, s=1.70158):
    t = clamp(t) - 1; return 1 + (s + 1) * t ** 3 + s * t ** 2


def spring(t, overshoot=0.18, settle=1.0):
    """0 -> 1 with one overshoot (e.g. 0 -> 118% -> 100%)."""
    t = clamp(t / max(settle, 1e-6))
    if t < 0.55:
        return (1 + overshoot) * ease_out_cubic(t / 0.55)
    return 1 + overshoot * (1 - ease_in_out((t - 0.55) / 0.45))


EASINGS = {'linear': lambda t: clamp(t), 'ease-out': ease_out_cubic, 'ease-in': ease_in_cubic,
           'ease-in-out': ease_in_out, 'back': ease_out_back, 'spring': spring}


def window_alpha(t, dur, fade_in=0.2, fade_out=0.2):
    a = 1.0
    if fade_in > 0:
        a = min(a, clamp(t / fade_in))
    if fade_out > 0:
        a = min(a, clamp((dur - t) / fade_out))
    return a


def fmt_ts(t, ms=False):
    t = max(t, 0)
    h, m, s = int(t // 3600), int(t % 3600 // 60), t % 60
    return (f'{h}:{m:02d}:{s:06.3f}' if ms else f'{h}:{m:02d}:{int(s):02d}') if h else (f'{m}:{s:06.3f}' if ms else f'{m}:{int(s):02d}')


def as_list(v, sep='|'):
    if v is None or v == '':
        return []
    if isinstance(v, (list, tuple)):
        return list(v)
    return [x.strip() for x in str(v).split(sep)]


def as_bool(v):
    return str(v).lower() in ('1', 'true', 'yes', 'on', 'y')


def venv_python():
    """A private venv for heavy optional packages, so the user's Python stays clean."""
    d = os.path.join(CACHE, 'venv')
    py = os.path.join(d, 'Scripts', 'python.exe') if os.name == 'nt' else os.path.join(d, 'bin', 'python')
    return d, py


def ensure_module(mod, pip_name=None, quiet_msg=None):
    """Import `mod`; if missing, pip-install it for the current interpreter (user site). Returns module or None."""
    import importlib
    try:
        return importlib.import_module(mod)
    except ImportError:
        pass
    except OSError as e:  # installed but a system library is missing (e.g. libEGL on headless Linux)
        print(f'  {mod} is installed but cannot load: {e}', file=sys.stderr)
        return None
    print(quiet_msg or f'Installing {pip_name or mod} (one time)...', file=sys.stderr)
    args = [sys.executable, '-m', 'pip', 'install', '-q', pip_name or mod]
    if sys.prefix == sys.base_prefix and not os.environ.get('VIRTUAL_ENV'):
        args.insert(4, '--user')
    r = subprocess.run(args, capture_output=True, text=True)
    if r.returncode != 0 and 'externally-managed' in r.stderr:
        r = subprocess.run(args + ['--break-system-packages'], capture_output=True, text=True)
    if r.returncode != 0:
        print(f'  could not install {pip_name or mod}: {r.stderr.strip()[-300:]}', file=sys.stderr)
        return None
    import site; importlib.reload(site)
    try:
        return importlib.import_module(mod)
    except ImportError:
        return None


def download(url, name):
    os.makedirs(os.path.join(CACHE, 'models'), exist_ok=True)
    path = os.path.join(CACHE, 'models', name)
    if not os.path.exists(path):
        print(f'Downloading {name} (one time)...', file=sys.stderr)
        urllib.request.urlretrieve(url, path + '.part')
        os.replace(path + '.part', path)
    return path


def theme(work):
    """Fonts/colours chosen by the font-system skills (088-090, 147-149), if any."""
    p = os.path.join(work, 'theme.json')
    t = {'title_font': None, 'body_font': None, 'accent': None}
    if os.path.exists(p):
        try:
            t.update(json.load(open(p)))
        except Exception:
            pass
    return t
