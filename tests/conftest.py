"""
Cau hinh chung cho bo test (pytest tu dong doc file nay).
- Them thu muc goc cua project vao sys.path de import duoc core/, evaluation/
- Cac ham tao file WAV mau va cac ham "chuyen doi" ket qua cua encode/evaluate
"""
import io
import os
import sys

import numpy as np
import pytest
import soundfile as sf

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)


# ----------------- Tao du lieu WAV mau -----------------
def make_wav(seconds=1.0, sr=16000, channels=1, subtype="PCM_16", silent=False, seed=0):
    """Tra ve bytes cua 1 file WAV duoc tao ngau nhien (giong tieng on nhe)."""
    n = int(seconds * sr)
    if silent:
        data = np.zeros((n, channels), dtype=np.int16)
    else:
        rng = np.random.default_rng(seed)
        t = np.arange(n) / sr
        tone = 8000 * np.sin(2 * np.pi * 440 * t)
        data = np.stack([tone + rng.normal(0, 500, n) for _ in range(channels)], axis=1)
        data = np.clip(data, -32768, 32767).astype(np.int16)
    buf = io.BytesIO()
    sf.write(buf, data, sr, format="WAV", subtype=subtype)
    return buf.getvalue()


def make_wav_frames(frames, channels=1, sr=16000):
    """WAV co dung `frames` frame (dung de test bien suc chua)."""
    data = np.full((frames, channels), 1000, dtype=np.int16)
    buf = io.BytesIO()
    sf.write(buf, data, sr, format="WAV", subtype="PCM_16")
    return buf.getvalue()


def read_samples(wav_bytes):
    data, sr = sf.read(io.BytesIO(wav_bytes), dtype="int16", always_2d=True)
    return data, sr


def capacity_of(wav_bytes):
    """Suc chua theo cong thuc trong bao cao: max(0, (frame x kenh - 64) // 8)."""
    data, _ = read_samples(wav_bytes)
    return max(0, (data.size - 64) // 8)


def stego_bytes(result):
    """encode() co the tra ve bytes, hoac (bytes, thong_tin). Ham nay lay ra phan bytes."""
    if isinstance(result, (bytes, bytearray)):
        return bytes(result)
    if isinstance(result, (tuple, list)):
        return bytes(result[0])
    if isinstance(result, dict):
        for k in ("wav", "wav_bytes", "audio", "data", "output"):
            if k in result:
                return bytes(result[k])
    raise AssertionError("Khong lay duoc bytes WAV tu ket qua encode(): %r" % type(result))


def mse_psnr(result):
    """evaluate() co the tra ve dict hoac tuple (mse, psnr, ...)."""
    if isinstance(result, dict):
        keys = {k.lower(): v for k, v in result.items()}
        return float(keys["mse"]), float(keys["psnr"])
    if isinstance(result, (tuple, list)):
        return float(result[0]), float(result[1])
    raise AssertionError("Khong doc duoc MSE/PSNR tu ket qua evaluate()")


@pytest.fixture
def mono_wav():
    return make_wav(seconds=1.0, channels=1)


@pytest.fixture
def stereo_wav():
    return make_wav(seconds=1.0, channels=2, sr=44100)
