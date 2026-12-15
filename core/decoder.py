
import numpy as np

from audio.audio_utils import read_wav
from core.encoder import MAGIC_HEADER, LENGTH_BYTES, METADATA_BITS
from core.errors import NoMessageError, CorruptDataError


def decode(wav: bytes) -> str:
    # 1. Đọc và kiểm tra WAV PCM 16-bit
    samples, _ = read_wav(wav)
    flat = samples.reshape(-1)

    # 2. Kiểm tra số mẫu và Magic Header
    if flat.size < METADATA_BITS:
        raise NoMessageError(
            "Tệp quá ngắn để chứa thông điệp."
        )

    header_bits = len(MAGIC_HEADER) * 8

    header = np.packbits(
        (flat[:header_bits] & 1).astype(np.uint8),
        bitorder="big"
    ).tobytes()

    if header != MAGIC_HEADER:
        raise NoMessageError(
            "Không tìm thấy Magic Header STEG."
        )

    # 3. Đọc và xác thực độ dài nội dung
    length_bits = (
        flat[header_bits:header_bits + LENGTH_BYTES * 8] & 1
    )

    length_bytes = np.packbits(
        length_bits.astype(np.uint8),
        bitorder="big"
    ).tobytes()

    length = int.from_bytes(
        length_bytes, "big", signed=False
    )

    capacity = max(
        0, (flat.size - METADATA_BITS) // 8
    )

    if not 1 <= length <= capacity:
        raise CorruptDataError(
            "Độ dài thông điệp không hợp lệ."
        )

    # 4. Trích xuất LSB và ghép thành byte
    end = METADATA_BITS + length * 8

    bits = (
        flat[METADATA_BITS:end] & 1
    ).astype(np.uint8)

    message = np.packbits(
        bits, bitorder="big"
    ).tobytes()

    # 5. Giải mã UTF-8 và trả về văn bản
    try:
        return message.decode("utf-8")

    except UnicodeDecodeError as exc:
        raise CorruptDataError(
            "Dữ liệu UTF-8 không hợp lệ."
        ) from exc
