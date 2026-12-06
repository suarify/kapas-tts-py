"""Voice styling presets shared with the JS/npm package."""
import numpy as np

VOICE_PRESETS = {
    "katijah": {"label": "Katijah", "pitch": 0, "brightness": 0, "bass": 0, "lowpassHz": 0, "highpassHz": 0},
    "kamarul": {"label": "Kamarul", "pitch": -4, "brightness": -0.12, "bass": 0.28, "lowpassHz": 4200, "highpassHz": 0},
    "aina": {"label": "Aina", "pitch": 3, "brightness": 0.28, "bass": 0, "lowpassHz": 0, "highpassHz": 0},
    "hakim": {"label": "Hakim", "pitch": -7, "brightness": -0.2, "bass": 0.35, "lowpassHz": 3400, "highpassHz": 0},
    "manja": {"label": "Manja", "pitch": 7, "brightness": 0.4, "bass": 0, "lowpassHz": 0, "highpassHz": 0},
    "radio": {"label": "Radio", "pitch": 0, "brightness": 0, "bass": 0, "lowpassHz": 3200, "highpassHz": 300},
}


def _lowpass(x, sr, cutoff):
    if not cutoff or cutoff >= sr / 2:
        return x
    a = 1.0 - np.exp(-2.0 * np.pi * cutoff / sr)
    out = np.empty_like(x)
    y = 0.0
    for i, v in enumerate(x):
        y += a * (float(v) - y)
        out[i] = y
    return out


def shape(samples, sr, preset="katijah"):
    st = VOICE_PRESETS.get(preset, VOICE_PRESETS["katijah"])
    out = np.asarray(samples, dtype=np.float32).copy()
    if st["pitch"]:
        f = 2.0 ** (st["pitch"] / 12.0)
        n = round(len(out) / f)
        idx = np.arange(n) * f
        i0 = np.floor(idx).astype(int)
        i1 = np.minimum(i0 + 1, len(out) - 1)
        a = idx - i0
        out = out[i0] * (1 - a) + out[i1] * a
    low = _lowpass(out, sr, st["lowpassHz"])
    if st["highpassHz"]:
        out = out - _lowpass(out, sr, st["highpassHz"])
    if st["brightness"]:
        out = out + st["brightness"] * (out - low)
    if st["bass"]:
        out = out + st["bass"] * low
    if st["lowpassHz"]:
        out = low
    peak = float(np.max(np.abs(out))) if out.size else 0.0
    if peak > 0.999:
        out = out / (peak / 0.999)
    return out.astype(np.float32)
