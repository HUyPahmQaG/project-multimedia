"""Encode UTF-8 text into WAV audio using one LSB per sample."""

import numpy as np

from audio.audio_utils import read_wav, write_wav
from core.errors import CapacityError, EmptyMessageError


MAGIC_HEADER = b"STEG"
LENGTH_BYTES = 4
METADATA_BITS = (len(MAGIC_HEADER) + LENGTH_BYTES) * 8
MAX_MESSAGE_LENGTH = (1 << (LENGTH_BYTES * 8)) - 1


def encode(wav: bytes, text: str) -> tuple[bytes, dict[str, int]]:
    """Embed ``text`` in WAV bytes and return the new WAV plus capacity info.

    The payload is laid out as ``STEG`` + a 4-byte unsigned big-endian UTF-8
    byte length + the UTF-8 message. Bits are written most-significant first.
    Samples are traversed in C order, which interleaves L/R for stereo audio.

    ``used_bytes`` counts only the message body. ``capacity_bytes`` excludes
    the 8-byte header and length field, matching the project README.
    """
    if not isinstance(text, str):
        raise TypeError("text phải là chuỗi str.")
    if text == "":
        raise EmptyMessageError("Văn bản cần giấu không được để trống.")

    try:
        message = text.encode("utf-8")
    except UnicodeEncodeError as exc:
        raise ValueError("Văn bản không thể mã hóa thành UTF-8.") from exc

    if len(message) > MAX_MESSAGE_LENGTH:
        raise CapacityError("Thông điệp vượt quá giới hạn độ dài 4 byte.")

    samples, sample_rate = read_wav(wav)
    flat_sample_count = samples.size
    capacity_bytes = max(0, (flat_sample_count - METADATA_BITS) // 8)
    if len(message) > capacity_bytes:
        raise CapacityError(
            f"Không đủ dung lượng: cần {len(message)} byte, "
            f"âm thanh chứa tối đa {capacity_bytes} byte."
        )

    payload = MAGIC_HEADER + len(message).to_bytes(LENGTH_BYTES, "big") + message
    payload_bits = np.unpackbits(
        np.frombuffer(payload, dtype=np.uint8),
        bitorder="big",
    )

    # View int16 samples as uint16 so bit masking also works for negative
    # samples while preserving their two's-complement representation.
    encoded_samples = samples.copy()
    unsigned_samples = encoded_samples.view(np.uint16).reshape(-1)
    unsigned_samples[: payload_bits.size] = (
        (unsigned_samples[: payload_bits.size] & np.uint16(0xFFFE))
        | payload_bits.astype(np.uint16)
    )

    stego_wav = write_wav(encoded_samples, sample_rate)
    return stego_wav, {
        "used_bytes": len(message),
        "capacity_bytes": capacity_bytes,
        "remaining_bytes": capacity_bytes - len(message),
    }
