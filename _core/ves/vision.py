"""Face tracking, person masks, pose and image quality, all optional-dependency aware.

Face: OpenCV YuNet (model downloaded once), falls back to Haar cascade.
Person mask: MediaPipe selfie segmenter (installed on first use), falls back to an ellipse around the face.
"""
import math, os, sys
os.environ.setdefault("OPENCV_LOG_LEVEL", "ERROR")
os.environ.setdefault("GLOG_minloglevel", "2")
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "3")
import numpy as np
from .common import ensure_module, download, SkillError, clamp

YUNET = 'https://media.githubusercontent.com/media/opencv/opencv_zoo/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx'
SEG = 'https://storage.googleapis.com/mediapipe-models/image_segmenter/selfie_segmenter/float16/latest/selfie_segmenter.tflite'
POSE = 'https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_lite/float16/latest/pose_landmarker_lite.task'


def cv2():
    m = ensure_module('cv2', 'opencv-python-headless', 'Installing OpenCV for face tracking (one time)...')
    if m is None:
        raise SkillError('OpenCV is needed for this skill: pip install opencv-python-headless')
    return m


class FaceFinder:
    def __init__(self):
        self.cv = cv2()
        self.det, self.haar = None, None
        try:
            self.det = self.cv.FaceDetectorYN.create(download(YUNET, 'yunet.onnx'), '', (320, 320), 0.7, 0.3, 50)
        except Exception as e:
            print(f'  YuNet unavailable ({e}); using Haar cascade', file=sys.stderr)
            self.haar = self.cv.CascadeClassifier(self.cv.data.haarcascades + 'haarcascade_frontalface_default.xml')

    def find(self, rgb):
        """Biggest face as (cx, cy, w, h, eye_y) in 0..1 frame units, or None."""
        h, w = rgb.shape[:2]
        s = 480 / max(w, h)
        small = self.cv.resize(rgb, (int(w * s), int(h * s)))
        bgr = small[:, :, ::-1].copy()
        if self.det is not None:
            self.det.setInputSize((bgr.shape[1], bgr.shape[0]))
            _, faces = self.det.detect(bgr)
            if faces is None or not len(faces):
                return None
            f = max(faces, key=lambda r: r[2] * r[3])
            x, y, fw, fh = f[:4]
            eye_y = (f[5] + f[7]) / 2
            sw, sh = bgr.shape[1], bgr.shape[0]
            return ((x + fw / 2) / sw, (y + fh / 2) / sh, fw / sw, fh / sh, eye_y / sh)
        g = self.cv.cvtColor(bgr, self.cv.COLOR_BGR2GRAY)
        faces = self.haar.detectMultiScale(g, 1.15, 5, minSize=(g.shape[0] // 12,) * 2)
        if not len(faces):
            return None
        x, y, fw, fh = max(faces, key=lambda r: r[2] * r[3])
        sw, sh = g.shape[1], g.shape[0]
        return ((x + fw / 2) / sw, (y + fh / 2) / sh, fw / sw, fh / sh, (y + fh * 0.4) / sh)


def smooth_track(samples, alpha=0.25, hold=True):
    """samples: list of tuple|None -> filled + median-filtered + eased list of tuples."""
    first = next((s for s in samples if s is not None), None)
    if first is None:
        return [None] * len(samples)
    filled, last = [], first
    for s in samples:
        last = s if s is not None else last
        filled.append(last)
    arr = np.array(filled, dtype=float)
    k = 5
    med = np.array([np.median(arr[max(0, i - k // 2): i + k // 2 + 1], axis=0) for i in range(len(arr))])
    out, cur = [], med[0].copy()
    for m in med:
        cur += (m - cur) * alpha
        out.append(tuple(cur))
    return out


def track_faces(video, start=0.0, dur=None, step=0.1):
    """Smoothed face track over a window, sampled every `step` s. Returns (times, tracks)."""
    from .media import read_frames, probe
    info = probe(video)
    dur = dur if dur is not None else info['duration'] - start
    ff = FaceFinder()
    sw = 640 if info['w'] >= info['h'] else 360
    sh = int(info['h'] * sw / info['w']) // 2 * 2
    ts, raw = [], []
    for t, fr in read_frames(video, start, dur, size=(sw, sh), fps=1 / step):
        ts.append(t); raw.append(ff.find(fr))
    return ts, smooth_track(raw), raw


def face_at(times, track, t, default=(0.5, 0.38, 0.2, 0.25, 0.34)):
    if not times or track[0] is None:
        return default
    i = int(np.searchsorted(times, t))
    i = min(max(i, 0), len(times) - 1)
    if 0 < i < len(times):
        t0, t1 = times[i - 1], times[i]
        a = clamp((t - t0) / (t1 - t0) if t1 > t0 else 0)
        return tuple(track[i - 1][k] + (track[i][k] - track[i - 1][k]) * a for k in range(len(track[i])))
    return track[i]


class Segmenter:
    """Person mask (float 0..1, HxW) from RGB frames."""

    def __init__(self):
        self.mp = ensure_module('mediapipe', 'mediapipe', 'Installing MediaPipe for person cut-outs (one time, ~1 min)...')
        self.seg = None
        if self.mp is not None:
            try:
                from mediapipe.tasks.python import vision as mpv, BaseOptions
                opts = mpv.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path=download(SEG, 'selfie_segmenter.tflite')),
                                                 output_confidence_masks=True)
                self.seg = mpv.ImageSegmenter.create_from_options(opts)
                import atexit
                atexit.register(self._close)
            except Exception as e:
                print(f'  MediaPipe segmenter unavailable ({e}); using face ellipse masks', file=sys.stderr)
        self.faces = None
        self.prev = None

    def _close(self):
        if self.seg is not None:
            try:
                self.seg.close()
            except Exception:
                pass
            self.seg = None

    def mask(self, rgb, smooth=0.5):
        h, w = rgb.shape[:2]
        if self.seg is not None:
            m = self.mp.Image(image_format=self.mp.ImageFormat.SRGB, data=np.ascontiguousarray(rgb))
            r = self.seg.segment(m)
            cm = r.confidence_masks[0].numpy_view()
            mask = cm.astype(np.float32)
            if mask.ndim == 3:
                mask = mask[..., 0]
            if mask.shape != (h, w):
                c = cv2(); mask = c.resize(mask, (w, h))
        else:
            self.faces = self.faces or FaceFinder()
            f = self.faces.find(rgb)
            mask = np.zeros((h, w), np.float32)
            if f:
                c = cv2()
                cx, cy, fw, fh = f[0] * w, f[1] * h, f[2] * w, f[3] * h
                c.ellipse(mask, (int(cx), int(cy + fh * 0.1)), (int(fw * 0.75), int(fh * 0.85)), 0, 0, 360, 1.0, -1)
                c.rectangle(mask, (int(cx - fw * 1.6), int(cy + fh * 0.8)), (int(cx + fw * 1.6), h), 1.0, -1)
                mask = c.GaussianBlur(mask, (0, 0), fw * 0.08 + 1)
        if self.prev is not None and smooth and self.prev.shape == mask.shape:
            mask = self.prev * smooth + mask * (1 - smooth)
        self.prev = mask
        return np.clip(mask, 0, 1)

    def reset(self):
        self.prev = None


class Pose:
    def __init__(self):
        self.mp = ensure_module('mediapipe', 'mediapipe')
        if self.mp is None:
            raise SkillError('Pose tracking needs MediaPipe (pip install mediapipe). Or pass fixed points with --set points=...')
        from mediapipe.tasks.python import vision as mpv, BaseOptions
        self.lm = mpv.PoseLandmarker.create_from_options(mpv.PoseLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=download(POSE, 'pose_landmarker_lite.task'))))
        import atexit
        atexit.register(self.close)

    def close(self):
        if getattr(self, 'lm', None) is not None:
            try:
                self.lm.close()
            except Exception:
                pass
            self.lm = None

    def points(self, rgb):
        r = self.lm.detect(self.mp.Image(image_format=self.mp.ImageFormat.SRGB, data=np.ascontiguousarray(rgb)))
        if not r.pose_landmarks:
            return None
        return [(p.x, p.y, p.visibility) for p in r.pose_landmarks[0]]


POSE_IDS = {'l_shoulder': 11, 'r_shoulder': 12, 'l_elbow': 13, 'r_elbow': 14, 'l_wrist': 15, 'r_wrist': 16, 'l_hip': 23,
            'r_hip': 24, 'l_knee': 25, 'r_knee': 26, 'l_ankle': 27, 'r_ankle': 28}


def angle(a, b, c):
    """Angle at b (degrees) for points a-b-c."""
    v1 = (a[0] - b[0], a[1] - b[1]); v2 = (c[0] - b[0], c[1] - b[1])
    n = math.hypot(*v1) * math.hypot(*v2)
    return math.degrees(math.acos(clamp((v1[0] * v2[0] + v1[1] * v2[1]) / n, -1, 1))) if n else 0


def sharpness(gray):
    c = cv2()
    return float(c.Laplacian(gray, c.CV_64F).var())
