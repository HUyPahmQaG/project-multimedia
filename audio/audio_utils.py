"""Helpers for reading and writing WAV PCM 16-bit audio."""

from io import BytesIO

import numpy as np
import soundfile as sf

from core.errors import InvalidAudioError


def read_wav(data: bytes) -> tuple[np.ndarray, int]:
    """Read WAV bytes and return int16 samples shaped (frames, channels).

    Only uncompressed PCM 16-bit WAV files are accepted so that changing a
    sample's least significant bit has the documented, predictable behavior.
    """
    if not isinstance(data, (bytes, bytearray, memoryview)) or not data:
        raise InvalidAudioError("Dữ liệu âm thanh trống hoặc không hợp lệ.")

    try:
        source = BytesIO(bytes(data))
        info = sf.info(source)
        if info.format != "WAV" or info.subtype != "PCM_16":
            raise InvalidAudioError("Chỉ hỗ trợ tệp WAV PCM 16-bit.")
        if info.channels not in (1, 2):
            raise InvalidAudioError("Chỉ hỗ trợ âm thanh mono hoặc stereo.")

        source.seek(0)
        samples, sample_rate = sf.read(
            source,
            dtype="int16",
            always_2d=True,
        )
    except InvalidAudioError:
        raise
    except (RuntimeError, OSError, ValueError) as exc:
        raise InvalidAudioError("Không thể đọc tệp WAV.") from exc

    if samples.size == 0 or sample_rate <= 0:
        raise InvalidAudioError("Tệp WAV không có dữ liệu âm thanh hợp lệ.")

    return samples, int(sample_rate)


def write_wav(samples: np.ndarray, sample_rate: int) -> bytes:
    """Serialize samples as WAV PCM 16-bit and return the file bytes."""
    array = np.asarray(samples)
    if array.ndim != 2 or array.shape[1] not in (1, 2):
        raise InvalidAudioError("Mẫu âm thanh phải có 1 hoặc 2 kênh.")
    if array.dtype != np.int16:
        raise InvalidAudioError("Mẫu âm thanh phải có kiểu int16.")
    if (
        isinstance(sample_rate, bool)
        or not isinstance(sample_rate, (int, np.integer))
        or sample_rate <= 0
    ):
        raise InvalidAudioError("Tần số lấy mẫu không hợp lệ.")

    output = BytesIO()
    try:
        sf.write(
            output,
            array,
            int(sample_rate),
            format="WAV",
            subtype="PCM_16",
        )
    except (RuntimeError, OSError, ValueError) as exc:
        raise InvalidAudioError("Không thể tạo tệp WAV.") from exc
    return output.getvalue()
