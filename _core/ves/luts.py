"""Original 3D LUTs generated from maths (no third-party LUT files). Each returns a .cube path in the cache."""
import os
import numpy as np
from .common import CACHE

N = 33


def _grid():
    r = np.linspace(0, 1, N)
    b, g, rr = np.meshgrid(r, r, r, indexing='ij')  # .cube order: red fastest
    return np.stack([rr, g, b], axis=-1).reshape(-1, 3)


def _write(name, rgb):
    d = os.path.join(CACHE, 'luts'); os.makedirs(d, exist_ok=True)
    p = os.path.join(d, name + '.cube')
    with open(p, 'w') as f:
        f.write(f'TITLE "{name}"\nLUT_3D_SIZE {N}\n')
        for r, g, b in np.clip(rgb, 0, 1):
            f.write(f'{r:.6f} {g:.6f} {b:.6f}\n')
    return p


def luma(c):
    return c[:, 0] * 0.2126 + c[:, 1] * 0.7152 + c[:, 2] * 0.0722


def s_curve(x, amount=0.5, pivot=0.45):
    x = np.clip(x, 0, 1)
    k = 1 + amount * 4
    y = np.where(x < pivot, pivot * (x / pivot) ** k, 1 - (1 - pivot) * ((1 - x) / (1 - pivot)) ** k)
    return x + (y - x) * amount


def sat(c, s):
    l = luma(c)[:, None]
    return l + (c - l) * s


def skin_weight(c):
    """How 'skin-like' each colour is (hue ~ 10-50 deg, moderate saturation)."""
    r, g, b = c[:, 0], c[:, 1], c[:, 2]
    mx, mn = c.max(1), c.min(1)
    s = np.where(mx > 0, (mx - mn) / (mx + 1e-6), 0)
    h = np.degrees(np.arctan2(np.sqrt(3) * (g - b), 2 * r - g - b)) % 360
    hw = np.clip(1 - np.abs(((h - 28 + 180) % 360) - 180) / 25, 0, 1)
    sw = np.clip((s - 0.12) / 0.15, 0, 1) * np.clip((0.75 - s) / 0.2, 0, 1)
    return hw * sw * (r > g) * (g > b)


def teal_orange(amount=1.0, protect_skin=True):
    c = _grid()
    l = luma(c)[:, None]
    o = s_curve(c, 0.4 * amount, 0.42)
    sh = (1 - l) ** 2 * 0.16 * amount       # shadows -> teal
    hi = l ** 2 * 0.10 * amount             # highlights -> warm orange
    o = o + sh * np.array([-0.9, 0.15, 0.55]) + hi * np.array([0.6, 0.15, -0.55])
    o = sat(o, 1 + 0.15 * amount)
    if protect_skin:
        w = skin_weight(c)[:, None] * 0.8
        warm = sat(s_curve(c, 0.3, 0.42) * np.array([1.02, 1.0, 0.97]), 1.08)
        o = o * (1 - w) + warm * w
    return _write(f'teal_orange_{amount:.2f}', o)


def moody_gym(amount=1.0):
    c = _grid()
    l = luma(c)[:, None]
    o = s_curve(c, 0.55 * amount, 0.5)
    o = np.clip((o - 0.04 * amount) / (1 - 0.04 * amount), 0, 1)  # deeper blacks
    bg = np.clip(1 - skin_weight(c)[:, None] * 1.2, 0, 1)
    o = sat(o, 1 - 0.35 * amount * bg[:, 0:1].mean(axis=1, keepdims=True) * 1.0)
    o = o * (1 - 0.06 * amount) + np.array([0.02, 0.05, 0.08]) * 0.06 * amount * (1 - l) + o * 0.06 * amount
    return _write(f'moody_gym_{amount:.2f}', o)


def crush(amount=1.0):
    c = _grid()
    o = s_curve(c, 0.7 * amount, 0.42)
    o = np.clip((o - 0.03 * amount) * (1 + 0.05 * amount), 0, 1)
    o = sat(o, 1 + 0.22 * amount)
    return _write(f'crush_{amount:.2f}', o)


def slog3_to_709(exposure=0.0, sat_amt=1.0):
    """Sony S-Log3/S-Gamut3.Cine -> Rec.709-ish (published S-Log3 curve, simple gamut + filmic tone map)."""
    c = _grid()
    x = c
    lin = np.where(x >= 171.2102946929 / 1023,
                   (10 ** ((x * 1023 - 420) / 261.5)) * (0.18 + 0.01) - 0.01,
                   (x * 1023 - 95) * 0.01125 / (171.2102946929 - 95))
    lin = np.maximum(lin, 0) * (2 ** exposure)
    M = np.array([[1.3316, -0.1875, -0.1441], [-0.0280, 0.9789, 0.0491], [0.0, -0.0378, 1.0378]])  # approx gamut squeeze
    lin = np.maximum(lin @ M.T, 0)
    tm = lin * (1 + lin / 4.0) / (1 + lin)  # Reinhard-extended tone map
    out = np.where(tm < 0.018, 4.5 * tm, 1.099 * np.power(tm, 0.45) - 0.099)
    return _write(f'slog3_709_{exposure:+.1f}_{sat_amt:.2f}', sat(out, sat_amt))


def dlogm_to_709(exposure=0.0, sat_amt=1.0):
    """DJI D-Log M -> Rec.709 approximation (log curve shaped like D-Log M; use DJI's official LUT when you have it)."""
    c = _grid()
    lin = np.where(c > 0.14, (10 ** ((c - 0.584555) / 0.241514) - 0.0108) / 0.9892, (c - 0.0929) / 6.025)
    lin = np.maximum(lin, 0) * (2 ** exposure)
    tm = lin * (1 + lin / 4.0) / (1 + lin)
    out = np.where(tm < 0.018, 4.5 * tm, 1.099 * np.power(tm, 0.45) - 0.099)
    return _write(f'dlogm_709_{exposure:+.1f}_{sat_amt:.2f}', sat(out, sat_amt * 1.05))


def warm_film(amount=1.0):
    c = _grid()
    o = s_curve(c, 0.2 * amount)
    o = o * np.array([1.0 + 0.04 * amount, 1.0, 1.0 - 0.05 * amount])
    o = 0.03 * amount + o * (1 - 0.05 * amount)  # lifted blacks
    return _write(f'warm_film_{amount:.2f}', o)


def bw(contrast=0.3):
    c = _grid(); l = s_curve(luma(c), contrast)[:, None]
    return _write(f'bw_{contrast:.2f}', np.repeat(l, 3, axis=1))
