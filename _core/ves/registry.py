"""Skill registry: every numbered skill registers its metadata + implementation with @skill(...)."""
import os
from .common import probe, work_dir, load_words, find_words, out_path, SkillError

REG = {}       # "004" -> Skill
BY_SLUG = {}   # "breath-and-silence-trimmer" -> Skill

FOLDERS = {'shared': '01_shared_foundations', 'long-form': '02_long_form_youtube', 'reel': '03_short_form_reels',
           'carousel': '04_carousels_images'}


class Skill:
    def __init__(self, id, slug, fn, **m):
        self.id, self.slug, self.fn = id, slug, fn
        self.name = m.get('name') or slug.replace('-', ' ').title()
        self.category = m['cat']
        self.roll = m['roll']
        self.stage = m.get('stage', 50)
        self.purpose = m['purpose']
        self.use = m.get('use', '')
        self.skip = m.get('skip', '')
        self.params = m.get('params', {})
        self.triggers = m.get('triggers', [])
        self.deps = m.get('deps', ['ffmpeg'])
        self.words = m.get('words')          # None | 'optional' | 'required'
        self.output = m.get('output', 'video')  # video | file | report | audio
        self.example = m.get('example', '')
        self.notes = m.get('notes', '')
        self.inputs = m.get('inputs', '')

    @property
    def folder(self):
        return f'{FOLDERS[self.category]}/{self.id}_{self.slug}'


def skill(id, slug, **meta):
    def deco(fn):
        s = Skill(id, slug, fn, **meta)
        if id in REG:
            raise RuntimeError(f'duplicate skill id {id}')
        REG[id] = s; BY_SLUG[slug] = s
        return fn
    return deco


def get(key):
    load_all()
    k = str(key).strip().lower()
    if k.isdigit():
        k = f'{int(k):03d}'
    if k in REG:
        return REG[k]
    if k in BY_SLUG:
        return BY_SLUG[k]
    if k[:3].isdigit() and k[:3] in REG:
        return REG[k[:3]]
    raise SkillError(f'No skill "{key}". Use 001-175 or a slug (python ves.py list).')


_loaded = False


def load_all():
    global _loaded
    if not _loaded:
        from . import ops_shared, ops_long, ops_reel, ops_images  # noqa: F401 (registration side effects)
        _loaded = True
    return REG


def _safe_probe(path):
    try:
        return probe(path)
    except Exception:
        return {}


class Ctx:
    def __init__(self, s, video, params, out=None, words=None):
        self.skill, self.video = s, os.path.abspath(video) if video else None
        self.p = params
        self.info = _safe_probe(self.video) if self.video and os.path.isfile(self.video) else {}
        self.work = work_dir(self.video) if self.video else os.getcwd()
        self.words_path = find_words(self.video, words) if self.video else None
        self.words = load_words(self.video, words, required=(s.words == 'required')) if self.video and s.words else []
        tag = f'{s.id}'
        self.out = out or (out_path(self.video, tag) if self.video else None)

    def log(self, *a):
        import sys
        print(*a, file=sys.stderr)

    def words_out(self, words, video_out=None):
        """Save the words that belong to an output video (so the next skill finds them)."""
        from .common import save_words
        p = os.path.splitext(video_out or self.out)[0] + '.words.json'
        save_words(words, p)
        return p


def coerce(defaults, given):
    """Merge user overrides (strings from the CLI) into typed defaults."""
    out = {k: v[0] for k, v in defaults.items()}
    for k, v in (given or {}).items():
        k = k.replace('-', '_')
        if k not in defaults:
            out[k] = v
            continue
        d = defaults[k][0]
        if isinstance(v, str):
            if isinstance(d, bool):
                v = v.lower() in ('1', 'true', 'yes', 'on')
            elif isinstance(d, int) and not isinstance(d, bool):
                v = int(float(v))
            elif isinstance(d, float):
                v = float(v)
        out[k] = v
    return out
