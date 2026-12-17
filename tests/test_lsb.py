"""
Bo test case cho do an: Giau tin van ban trong am thanh WAV bang ky thuat LSB.
Chay:  python -m pytest -v
Ma TC trung voi bang kiem thu muc 4.2 trong bao cao.
"""
import math

import numpy as np
import pytest

from conftest import (make_wav, make_wav_frames, read_samples, capacity_of,
                      stego_bytes, mse_psnr)

# ===== Import code cua nhom (sua o day neu ten file / ten ham khac) =====
from core.encoder import encode
from core.decoder import decode
import core.errors as errors

try:
    from evaluation.evaluation import evaluate
except ImportError:          # module danh gia chua co thi bo qua cac test lien quan
    evaluate = None

# Neu nhom chua dinh nghia loi nao thi tam dung Exception de test van chay
InvalidAudioError = getattr(errors, "InvalidAudioError", Exception)
EmptyMessageError = getattr(errors, "EmptyMessageError", Exception)
CapacityError = getattr(errors, "CapacityError", Exception)
NoMessageError = getattr(errors, "NoMessageError", Exception)
CorruptDataError = getattr(errors, "CorruptDataError", Exception)


def lsb_bytes(samples_flat, start_bit, n_bytes):
    """Doc LSB tu vi tri start_bit, ghep thanh n_bytes byte (bit cao truoc)."""
    bits = (samples_flat[start_bit:start_bit + 8 * n_bytes] & 1).astype(np.uint8)
    return np.packbits(bits).tobytes()


def make_fake_stego(header=b"STEG", length=5, payload=b"", frames=2000):
    """Tu tay ghi LSB de tao file 'co tin gia' (dung cho test du lieu hong)."""
    import io, soundfile as sf
    data = np.full((frames, 1), 1000, dtype=np.int16).reshape(-1)
    pkt = header + length.to_bytes(4, "big") + payload
    bits = np.unpackbits(np.frombuffer(pkt, np.uint8)).astype(np.int16)
    data[:bits.size] = (data[:bits.size] & ~1) | bits
    buf = io.BytesIO()
    sf.write(buf, data.reshape(-1, 1), 16000, format="WAV", subtype="PCM_16")
    return buf.getvalue()


# ======================= 1. NHUNG VA TRICH XUAT =======================

# TC01: Van ban tieng Anh, file mono -> trich xuat dung
def test_TC01_tieng_anh_mono(mono_wav):
    out = stego_bytes(encode(mono_wav, "Hello LSB steganography"))
    assert decode(out) == "Hello LSB steganography"


# TC02: Van ban tieng Viet co dau (2-3 byte UTF-8 moi ky tu)
def test_TC02_tieng_viet_co_dau(mono_wav):
    msg = "Đại học Thủy Lợi - Giấu tin trong âm thanh"
    out = stego_bytes(encode(mono_wav, msg))
    assert decode(out) == msg


# TC03: File stereo (duyet xen ke L, R)
def test_TC03_file_stereo(stereo_wav):
    msg = "Stereo: kênh trái và kênh phải"
    out = stego_bytes(encode(stereo_wav, msg))
    assert decode(out) == msg


# TC04: Ky tu dac biet, xuong dong va emoji (4 byte UTF-8)
def test_TC04_ky_tu_dac_biet(mono_wav):
    msg = "Dòng 1\nDòng 2\t@#$%^&*() 😀"
    out = stego_bytes(encode(mono_wav, msg))
    assert decode(out) == msg


# TC05: Thong diep dung bang suc chua (bien tren) -> van nhung duoc
def test_TC05_dung_bang_suc_chua():
    wav = make_wav_frames(64 + 8 * 20)          # suc chua = 20 byte
    assert capacity_of(wav) == 20
    msg = "A" * 20
    out = stego_bytes(encode(wav, msg))
    assert decode(out) == msg


# TC06: Thong tin dung luong tra ve (da dung, suc chua, con lai) dung cong thuc
def test_TC06_thong_tin_dung_luong(mono_wav):
    result = encode(mono_wav, "Việt")           # 6 byte UTF-8
    if not isinstance(result, (tuple, list)) or len(result) < 2:
        pytest.skip("encode() khong tra ve thong tin dung luong")
    info = result[1] if len(result) == 2 else result[1:]
    values = list(info.values()) if isinstance(info, dict) else list(info)
    cap = capacity_of(mono_wav)
    assert 6 in values and cap in values and cap - 6 in values


# ======================= 2. TRUONG HOP LOI =======================

# TC07: Van ban rong -> bao loi, khong cho nhung
def test_TC07_van_ban_rong(mono_wav):
    with pytest.raises(EmptyMessageError):
        encode(mono_wav, "")


# TC08: Vuot suc chua 1 byte -> CapacityError
def test_TC08_vuot_suc_chua():
    wav = make_wav_frames(64 + 8 * 20)          # suc chua = 20 byte
    with pytest.raises(CapacityError):
        encode(wav, "A" * 21)


# TC09: Tieng Viet: suc chua tinh theo BYTE, khong theo ky tu
def test_TC09_suc_chua_tinh_theo_byte():
    wav = make_wav_frames(64 + 8 * 20)          # 20 byte
    msg = "ệ" * 10                              # 10 ky tu nhung 30 byte
    with pytest.raises(CapacityError):
        encode(wav, msg)


# TC10: Tep khong phai WAV (du lieu rac) -> InvalidAudioError
def test_TC10_khong_phai_wav():
    with pytest.raises(InvalidAudioError):
        encode(b"day khong phai file am thanh", "abc")
    with pytest.raises(InvalidAudioError):
        decode(b"day khong phai file am thanh")


# TC11: WAV nhung khong phai PCM 16-bit (8-bit, 24-bit, float) -> InvalidAudioError
@pytest.mark.parametrize("subtype", ["PCM_U8", "PCM_24", "FLOAT"])
def test_TC11_sai_do_sau_bit(subtype):
    wav = make_wav(seconds=0.5, subtype=subtype)
    with pytest.raises(InvalidAudioError):
        encode(wav, "abc")


# TC12: Giai ma file am thanh binh thuong (khong co tin) -> NoMessageError
def test_TC12_file_khong_chua_tin(mono_wav):
    with pytest.raises(NoMessageError):
        decode(mono_wav)


# TC13: File qua ngan (< 64 mau) -> NoMessageError
def test_TC13_file_qua_ngan():
    with pytest.raises(NoMessageError):
        decode(make_wav_frames(40))


# TC14: Header dung nhung do dai vuot suc chua -> CorruptDataError
def test_TC14_do_dai_khong_hop_le():
    wav = make_fake_stego(length=10_000_000, frames=2000)
    with pytest.raises(CorruptDataError):
        decode(wav)


# TC15: Header dung, do dai = 0 -> CorruptDataError
def test_TC15_do_dai_bang_0():
    wav = make_fake_stego(length=0, frames=2000)
    with pytest.raises(CorruptDataError):
        decode(wav)


# TC16: Header dung nhung noi dung khong phai UTF-8 hop le -> CorruptDataError
def test_TC16_noi_dung_utf8_hong():
    wav = make_fake_stego(length=2, payload=b"\xff\xfe", frames=2000)
    with pytest.raises(CorruptDataError):
        decode(wav)


# ======================= 3. DINH DANG VA BAO TOAN =======================

# TC17: Magic Header "STEG" + do dai big-endian nam dung o 64 mau dau
def test_TC17_dinh_dang_goi_tin(mono_wav):
    out = stego_bytes(encode(mono_wav, "Hi"))
    flat = read_samples(out)[0].reshape(-1)
    assert lsb_bytes(flat, 0, 4) == b"STEG"
    assert int.from_bytes(lsb_bytes(flat, 32, 4), "big") == 2
    assert lsb_bytes(flat, 64, 2) == b"Hi"


# TC18: Giu nguyen tan so lay mau, so kenh, so frame
def test_TC18_giu_nguyen_thong_so(stereo_wav):
    out = stego_bytes(encode(stereo_wav, "test"))
    a, sr_a = read_samples(stereo_wav)
    b, sr_b = read_samples(out)
    assert sr_a == sr_b
    assert a.shape == b.shape


# TC19: Moi mau lech toi da 1 don vi; cac mau ngoai vung nhung khong doi
def test_TC19_chi_doi_bit_cuoi(mono_wav):
    msg = "Giấu tin"
    out = stego_bytes(encode(mono_wav, msg))
    a = read_samples(mono_wav)[0].reshape(-1).astype(np.int32)
    b = read_samples(out)[0].reshape(-1).astype(np.int32)
    n_bits = 64 + 8 * len(msg.encode("utf-8"))
    assert np.all(np.abs(a - b) <= 1)
    assert np.array_equal(a[n_bits:], b[n_bits:])


# TC20: Khong ghi de du lieu dau vao (tep goc giu nguyen)
def test_TC20_khong_ghi_de_tep_goc(mono_wav):
    ban_sao = bytes(mono_wav)
    out = stego_bytes(encode(mono_wav, "abc"))
    assert mono_wav == ban_sao
    assert out != mono_wav


# TC21: Nhung lan 2 de len file da nhung -> doc ra thong diep moi
def test_TC21_nhung_de_len(mono_wav):
    lan1 = stego_bytes(encode(mono_wav, "Thông điệp cũ rất dài dài dài"))
    lan2 = stego_bytes(encode(lan1, "Mới"))
    assert decode(lan2) == "Mới"


# ======================= 4. DANH GIA CHAT LUONG =======================

needs_eval = pytest.mark.skipif(evaluate is None, reason="Chua co module evaluation")


# TC22: Hai tep giong het nhau -> MSE = 0, PSNR = vo cung
@needs_eval
def test_TC22_tep_giong_nhau(mono_wav):
    mse, psnr = mse_psnr(evaluate(mono_wav, mono_wav))
    assert mse == 0
    assert math.isinf(psnr)


# TC23: Sau khi nhung: 0 < MSE <= 1 va PSNR >= 90.3 dB
@needs_eval
def test_TC23_mse_psnr_sau_nhung(mono_wav):
    out = stego_bytes(encode(mono_wav, "Kiểm tra chất lượng âm thanh"))
    mse, psnr = mse_psnr(evaluate(mono_wav, out))
    assert 0 < mse <= 1
    assert psnr >= 90.3


# TC24: MSE khop cong thuc tinh tay
@needs_eval
def test_TC24_mse_dung_cong_thuc(mono_wav):
    out = stego_bytes(encode(mono_wav, "abc" * 50))
    a = read_samples(mono_wav)[0].astype(np.float64)
    b = read_samples(out)[0].astype(np.float64)
    mse_tay = np.mean((a - b) ** 2)
    psnr_tay = 10 * math.log10(32767 ** 2 / mse_tay)
    mse, psnr = mse_psnr(evaluate(mono_wav, out))
    assert mse == pytest.approx(mse_tay)
    assert psnr == pytest.approx(psnr_tay)


# TC25: Hai tep khac so frame -> khong so sanh duoc (IncompatibleSignalError)
@needs_eval
def test_TC25_hai_tep_khong_tuong_thich():
    loi = getattr(errors, "IncompatibleSignalError", Exception)
    a = make_wav(seconds=1.0)
    b = make_wav(seconds=0.5)
    with pytest.raises(loi):
        evaluate(a, b)


# TC26: Chay tren file am thanh that trong thu muc samples/
def test_TC26_file_mau_that():
    import os
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                        "samples", "sample_audio.wav")
    if not os.path.exists(path) or os.path.getsize(path) == 0:
        pytest.skip("Khong co samples/sample_audio.wav")
    with open(path, "rb") as f:
        wav = f.read()
    msg = "Nhóm 07 - Bài tập lớn Đa phương tiện"
    out = stego_bytes(encode(wav, msg))
    assert decode(out) == msg
