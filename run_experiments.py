"""Thuc nghiem muc 4.3 va 4.4: MSE/PSNR theo do dai thong diep va loai am thanh,
dang song, spectrogram, va do ben khi nen MP3 / doi am luong / cat ghep.
Chay tu thu muc goc cua project:  python run_experiments.py  (ket qua vao thu muc ket_qua/)"""
import io, json, os, random, string, subprocess, sys, tempfile
import numpy as np, soundfile as sf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = sys.argv[1] if len(sys.argv) > 1 else "."
OUT = sys.argv[2] if len(sys.argv) > 2 else "ket_qua"
sys.path.insert(0, ROOT)
from core.encoder import encode
from core.decoder import decode
from evaluation.evaluation import evaluate
import core.errors as E

os.makedirs(OUT, exist_ok=True)
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
SR = 44100

def to_wav(data, sr=SR):
    b = io.BytesIO(); sf.write(b, data.astype(np.int16), sr, format="WAV", subtype="PCM_16"); return b.getvalue()

def read(b):
    return sf.read(io.BytesIO(b), dtype="int16", always_2d=True)

rng = np.random.default_rng(7)
n = SR * 5
t = np.arange(n) / SR
with open(os.path.join(ROOT, "samples", "sample_audio.wav"), "rb") as f:
    sample = f.read()
types = {
    "Tệp mẫu (stereo)": sample,
    "Đơn âm 440 Hz": to_wav((0.3 * 32767 * np.sin(2 * np.pi * 440 * t))[:, None]),
    "Nhiễu trắng": to_wav(np.clip(rng.normal(0, 6000, (n, 1)), -32768, 32767)),
    "Âm rất nhỏ": to_wav(np.round(20 * np.sin(2 * np.pi * 220 * t))[:, None]),
}

def text_of(nbytes):
    rnd = random.Random(nbytes)
    return "".join(rnd.choice(string.ascii_letters + " ") for _ in range(nbytes))

def snr(orig, stego):
    a = orig.astype(np.float64); d = stego.astype(np.float64) - a
    pn = np.mean(d ** 2)
    return float("inf") if pn == 0 else 10 * np.log10(np.mean(a ** 2) / pn)

# ---------------- 4.3: MSE, PSNR theo do dai va loai am thanh ----------------
lengths = [10, 100, 1000, 10000, "max"]
rows = []
for name, wav in types.items():
    a, _ = read(wav)
    cap = max(0, (a.size - 64) // 8)
    for L in lengths:
        nb = cap if L == "max" else L
        st, info = encode(wav, text_of(nb))
        ev = evaluate(wav, st)
        b, _ = read(st)
        rows.append({"loai": name, "kenh": a.shape[1], "so_mau": int(a.size), "suc_chua": cap,
                     "do_dai": nb, "ty_le_dung": nb / cap, "mse": ev["mse"], "psnr": ev["psnr"],
                     "snr": snr(a, b), "mau_doi": float(np.mean(a != b)),
                     "lech_max": int(np.abs(a.astype(int) - b.astype(int)).max())})
        plt.close(ev["figure"]) if hasattr(ev["figure"], "number") else None
json.dump(rows, open(os.path.join(OUT, "bang_43.json"), "w"), ensure_ascii=False, indent=1)

# Bieu do PSNR theo do dai
fig, ax = plt.subplots(figsize=(7.5, 4))
for name in types:
    r = [x for x in rows if x["loai"] == name]
    ax.plot([x["do_dai"] for x in r], [x["psnr"] for x in r], marker="o", label=name)
ax.set_xscale("log"); ax.set_xlabel("Độ dài thông điệp (byte, thang log)"); ax.set_ylabel("PSNR (dB)")
ax.grid(alpha=.3); ax.legend(); ax.set_title("PSNR theo độ dài thông điệp và loại âm thanh")
fig.tight_layout(); fig.savefig(os.path.join(OUT, "h1_psnr_do_dai.png"), dpi=160); plt.close(fig)

# Dang song: dung chinh ham evaluate() cua nhom (tep mau, 1000 byte)
msg = "Nhóm 07 - Giấu tin trong âm thanh bằng LSB. " * 25
st_sample, _ = encode(sample, msg)
ev = evaluate(sample, st_sample)
ev["figure"].savefig(os.path.join(OUT, "h2_dang_song_evaluate.png"), dpi=150)

# Phong to 120 mau dau
a, _ = read(sample); b, _ = read(st_sample)
k = slice(0, 120)
fig, (x1, x2) = plt.subplots(2, 1, figsize=(7.5, 4.2), sharex=True)
x1.plot(a[k, 0], label="Gốc", lw=2.2, color="#1f77b4")
x1.plot(b[k, 0], label="Sau khi nhúng", lw=1, ls="--", color="#d62728")
x1.set_ylabel("Biên độ"); x1.legend(); x1.set_title("120 mẫu đầu kênh trái: gốc và sau khi nhúng")
x2.stem(b[k, 0].astype(int) - a[k, 0].astype(int), basefmt=" ")
x2.set_ylim(-1.5, 1.5); x2.set_ylabel("Hiệu (y − x)"); x2.set_xlabel("Chỉ số mẫu")
fig.tight_layout(); fig.savefig(os.path.join(OUT, "h3_phong_to.png"), dpi=160); plt.close(fig)

# Spectrogram: tep mau, nhung day suc chua
cap = max(0, (a.size - 64) // 8)
st_full, _ = encode(sample, text_of(cap))
b_full, _ = read(st_full)
fig, axs = plt.subplots(1, 3, figsize=(11, 3.6), sharey=True)
kw = dict(Fs=SR, NFFT=1024, noverlap=512, cmap="magma", vmin=-60, vmax=80)
axs[0].specgram(a[:, 0].astype(float), **kw); axs[0].set_title("Gốc")
axs[1].specgram(b_full[:, 0].astype(float), **kw); axs[1].set_title("Sau khi nhúng đầy")
_, _, _, im = axs[2].specgram((b_full[:, 0].astype(float) - a[:, 0]), **kw); axs[2].set_title("Hiệu hai tín hiệu")
for x in axs: x.set_xlabel("Thời gian (s)")
axs[0].set_ylabel("Tần số (Hz)")
fig.colorbar(im, ax=axs, label="dB", shrink=.9)
fig.savefig(os.path.join(OUT, "h4_spectrogram.png"), dpi=150, bbox_inches="tight"); plt.close(fig)
spec = {"nang_luong_hieu_db": float(10*np.log10(np.mean((b_full[:,0].astype(float)-a[:,0])**2))),
        "nang_luong_goc_db": float(10*np.log10(np.mean(a[:,0].astype(float)**2)))}
json.dump(spec, open(os.path.join(OUT, "spec.json"), "w"), indent=1)

# ---------------- 4.4: do ben ----------------
secret = "Bí mật: họp nhóm 07 lúc 9h sáng thứ Hai tại phòng 305."
st, _ = encode(sample, secret)
s_arr, _ = read(st)
L = len(secret.encode("utf-8"))
nbits = 64 + 8 * L

def mp3_roundtrip(wav_bytes, kbps):
    with tempfile.TemporaryDirectory() as d:
        i, m, o = (os.path.join(d, f) for f in ("a.wav", "a.mp3", "b.wav"))
        open(i, "wb").write(wav_bytes)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", i, "-b:a", f"{kbps}k", m], check=True)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", m, "-c:a", "pcm_s16le", o], check=True)
        return open(o, "rb").read()

def scale(wav_bytes, g):
    x, sr = read(wav_bytes)
    return to_wav(np.clip(np.round(x.astype(float) * g), -32768, 32767), sr)

def cut(wav_bytes, sec):
    x, sr = read(wav_bytes); return to_wav(x[int(sec * sr):], sr)

attacks = [
    ("Không thay đổi (đối chứng)", lambda w: w),
    ("Đọc và lưu lại WAV PCM 16-bit", lambda w: to_wav(read(w)[0])),
    ("Nén MP3 320 kbps rồi đổi lại WAV", lambda w: mp3_roundtrip(w, 320)),
    ("Nén MP3 128 kbps rồi đổi lại WAV", lambda w: mp3_roundtrip(w, 128)),
    ("Giảm âm lượng 50% (× 0,5)", lambda w: scale(w, 0.5)),
    ("Tăng âm lượng 20% (× 1,2)", lambda w: scale(w, 1.2)),
    ("Đổi âm lượng rất nhỏ (× 1,01)", lambda w: scale(w, 1.01)),
    ("Cắt bỏ 0,1 giây đầu", lambda w: cut(w, 0.1)),
]
res = []
for name, f in attacks:
    w2 = f(st)
    x2, _ = read(w2)
    m = min(nbits, x2.reshape(-1).size)
    ber = float(np.mean((x2.reshape(-1)[:m] & 1) != (s_arr.reshape(-1)[:m] & 1)))
    try:
        out = decode(w2); kq = "Khôi phục đúng" if out == secret else "Sai nội dung"
    except E.SteganographyError as e:
        kq = type(e).__name__
    res.append({"phep": name, "ber": ber, "ket_qua": kq})
json.dump({"secret_bytes": L, "nbits": nbits, "rows": res},
          open(os.path.join(OUT, "bang_44.json"), "w"), ensure_ascii=False, indent=1)

# Tep de nghe thu
open(os.path.join(OUT, "nghe_goc.wav"), "wb").write(sample)
open(os.path.join(OUT, "nghe_nhung_day.wav"), "wb").write(st_full)
q = types["Âm rất nhỏ"]
qa, _ = read(q)
st_q, _ = encode(q, text_of(max(0, (qa.size - 64) // 8)))
open(os.path.join(OUT, "nghe_am_nho_goc.wav"), "wb").write(q)
open(os.path.join(OUT, "nghe_am_nho_nhung_day.wav"), "wb").write(st_q)
print("xong")
