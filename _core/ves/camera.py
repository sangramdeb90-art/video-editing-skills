"""Camera moves as ffmpeg expressions: punch-ins, pushes, pulls, shakes, all time-windowed and face-aware."""
from .common import probe, tmp_path
from .media import ffmpeg_filter


def _u(s, e):
    return f'clip((t-{s:.3f})/{max(e - s, 1e-3):.3f},0,1)'


def ease(kind, u):
    if kind == 'linear':
        return u
    if kind == 'ease-out':
        return f'(1-pow(1-{u},3))'
    if kind == 'ease-in':
        return f'pow({u},3)'
    return f'(3*pow({u},2)-2*pow({u},3))'  # ease-in-out


def zoom_expr(windows):
    """windows: [(s, e, z0, z1, easing)] -> ffmpeg expr for zoom factor at time t (1 outside windows)."""
    parts = []
    for s, e, z0, z1, kind in windows:
        u = _u(s, e)
        parts.append(f"between(t,{s:.3f},{e:.3f})*({z0:.4f}+({z1 - z0:.4f})*{ease(kind, u)}-1)")
    return '1+' + '+'.join(parts) if parts else '1'


def focus_expr(points, axis_default):
    """points: [(t, value)] sampled focus (0..1) -> piecewise-linear ffmpeg expr."""
    if not points:
        return str(axis_default)
    if len(points) == 1:
        return f'{points[0][1]:.4f}'
    # keep the expression small: at most ~60 knots
    step = max(1, len(points) // 60)
    pts = points[::step]
    expr = f'{pts[-1][1]:.4f}'
    for (t0, v0), (t1, v1) in reversed(list(zip(pts, pts[1:]))):
        expr = f'if(lt(t,{t1:.2f}),{v0:.4f}+({v1 - v0:.4f})*clip((t-{t0:.2f})/{max(t1 - t0, 0.01):.2f},0,1),{expr})'
    return f'if(lt(t,{pts[0][0]:.2f}),{pts[0][1]:.4f},{expr})'


def apply_zoom(c, windows, out=None, focus='face', shake=None, extra_vf=None):
    """Scale-then-crop zoom with time-varying factor, centred on the speaker's face (or a fixed point)."""
    W, H = c.info['w'], c.info['h']
    z = zoom_expr(windows)
    if focus == 'face':
        from .vision import track_faces
        ts, tr, _ = track_faces(c.video, 0, None, 0.25)
        fx = focus_expr([(t, f[0]) for t, f in zip(ts, tr) if f], 0.5)
        fy = focus_expr([(t, f[1]) for t, f in zip(ts, tr) if f], 0.4)
    else:
        fx, fy = str(focus[0]), str(focus[1])
    sx = f"(({shake[0]})*sin(t*{shake[1]}))" if shake else '0'
    sy = f"(({shake[0]})*cos(t*{shake[1]}*1.31))" if shake else '0'
    vf = (f"scale=w='trunc({W}*({z})/2)*2':h='trunc({H}*({z})/2)*2':eval=frame:flags=bicubic,"
          f"crop={W}:{H}:x='clip(iw*({fx})-{W}/2+{sx},0,iw-{W})':y='clip(ih*({fy})-{H}/2+{sy},0,ih-{H})'")
    if extra_vf:
        vf += ',' + extra_vf
    return ffmpeg_filter(c.video, out or c.out, vf=vf)
