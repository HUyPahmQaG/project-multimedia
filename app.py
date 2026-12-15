"""Streamlit interface for LSB audio steganography."""

from io import BytesIO
from pathlib import Path

import streamlit as st

from audio.audio_utils import read_wav
from core.decoder import decode
from core.encoder import METADATA_BITS, encode
from core.errors import SteganographyError
from evaluation.evaluation import evaluate


def validate_upload(key):
    """Validate on file changes and keep only the metadata needed by the UI."""
    st.session_state.pop(f"{key}_info", None)
    st.session_state.pop(f"{key}_error", None)
    if key == "decode_wav":
        st.session_state.pop("decoded_text", None)

    upload = st.session_state[key]
    if upload is None:
        return

    try:
        samples, sample_rate = read_wav(upload.getvalue())
    except SteganographyError as error:
        st.session_state[f"{key}_error"] = str(error)
    else:
        frames, channels = samples.shape
        capacity = max(0, (samples.size - METADATA_BITS) // 8)
        st.session_state[f"{key}_info"] = (frames, channels, sample_rate, capacity)


def upload_wav(label, key):
    upload = st.file_uploader(
        label, type=["wav"], key=key, on_change=validate_upload, args=(key,)
    )
    error = st.session_state.get(f"{key}_error")
    if error:
        st.error(error)

    info = st.session_state.get(f"{key}_info")
    if info is not None:
        frames, channels, sample_rate, _ = info
        channel_name = "Mono" if channels == 1 else "Stereo"
        st.caption(f"PCM 16-bit · {channel_name} · {sample_rate:,} Hz · {frames / sample_rate:.2f} giây")
        st.audio(upload.getvalue(), format="audio/wav")
    return upload, info


def render_encode():
    st.header("Nhúng văn bản vào âm thanh")
    with st.container(border=True):
        upload, info = upload_wav("Tệp âm thanh gốc", "encode_wav")
        text = st.text_area(
            "Văn bản cần giấu", height=150,
            placeholder="Nhập văn bản tiếng Việt hoặc tiếng Anh…",
        )
        used = len(text.encode("utf-8"))
        capacity = info[3] if info is not None else None
        if capacity is not None:
            st.caption(f"Nội dung UTF-8 {used:,} / {capacity:,} byte · Sức chứa đã trừ 8 byte thông tin phụ trợ")
            if capacity:
                st.progress(min(used / capacity, 1.0))
            if used > capacity:
                st.error(f"Văn bản vượt sức chứa {used - capacity:,} byte.")
            elif capacity == 0:
                st.warning("Tệp quá ngắn để nhúng văn bản. Hãy chọn tệp dài hơn.")
        else:
            st.caption(f"Nội dung UTF-8 {used:,} byte")

        if st.button("Nhúng tin", type="primary", disabled=capacity is None):
            if not text.strip():
                st.error("Hãy nhập văn bản cần giấu.")
            elif used <= capacity:
                original = upload.getvalue()
                try:
                    with st.spinner("Đang nhúng văn bản…"):
                        stego, stats = encode(original, text)
                except (SteganographyError, ValueError) as error:
                    st.error(str(error))
                else:
                    st.session_state.latest_encode = {
                        "name": upload.name,
                        "original": original,
                        "stego": stego,
                        "stats": stats,
                    }
                    st.session_state.pop("evaluation", None)

    result = st.session_state.get("latest_encode")
    if result is None:
        return

    with st.container(border=True):
        st.subheader("Kết quả nhúng gần nhất")
        st.success("Đã nhúng văn bản thành công.")
        st.text(f"Tệp gốc · {result['name']}")
        stats = result["stats"]
        total, used, remaining = st.columns(3)
        total.metric("Sức chứa", f"{stats['capacity_bytes']:,} byte")
        used.metric("Đã dùng", f"{stats['used_bytes']:,} byte")
        remaining.metric("Còn lại", f"{stats['remaining_bytes']:,} byte")
        st.audio(result["stego"], format="audio/wav")
        st.download_button(
            "Tải WAV đã nhúng",
            data=result["stego"],
            file_name=f"{Path(result['name']).stem}_stego.wav",
            mime="audio/wav",
            on_click="ignore",
        )


def render_decode():
    st.header("Trích xuất văn bản từ âm thanh")
    with st.container(border=True):
        upload, info = upload_wav("Tệp WAV đã nhúng tin", "decode_wav")
        if st.button("Trích xuất tin", type="primary", disabled=info is None):
            st.session_state.pop("decoded_text", None)
            try:
                with st.spinner("Đang trích xuất văn bản…"):
                    st.session_state.decoded_text = decode(upload.getvalue())
            except SteganographyError as error:
                st.error(str(error))

    if "decoded_text" in st.session_state:
        with st.container(border=True):
            st.success("Đã trích xuất văn bản thành công.")
            st.subheader("Văn bản khôi phục")
            st.code(st.session_state.decoded_text, language=None, wrap_lines=True)


def render_evaluation():
    st.header("Đánh giá chất lượng âm thanh")
    result = st.session_state.get("latest_encode")
    if result is None:
        st.info("Hãy nhúng tin thành công để so sánh âm thanh gốc và âm thanh đã nhúng.")
        return

    with st.container(border=True):
        st.caption("Phép so sánh dùng hai tệp từ lần nhúng thành công gần nhất.")
        st.text(f"Tệp gốc · {result['name']}")
        if st.button("Tính MSE và PSNR", type="primary"):
            try:
                with st.spinner("Đang so sánh tín hiệu…"):
                    comparison = evaluate(result["original"], result["stego"])
                    with BytesIO() as image:
                        comparison["figure"].savefig(image, format="png", dpi=140)
                        st.session_state.evaluation = (
                            comparison["mse"], comparison["psnr"], image.getvalue()
                        )
            except (SteganographyError, ValueError, OSError) as error:
                st.error(str(error))

        if "evaluation" in st.session_state:
            mse, psnr, plot = st.session_state.evaluation
            error_metric, signal_metric = st.columns(2)
            error_metric.metric("MSE", f"{mse:.6g}")
            psnr_value = "∞ dB" if mse == 0 else f"{psnr:.2f} dB"
            signal_metric.metric("PSNR", psnr_value)
            st.image(plot, width="stretch", caption="Dạng sóng và hiệu tín hiệu đã nhúng so với tín hiệu gốc")
            if mse == 0:
                st.caption("Hai tín hiệu giống nhau ở mọi mẫu. PSNR bằng vô cùng.")


def main():
    st.set_page_config(page_title="Giấu tin trong âm thanh bằng LSB", page_icon="🎧")
    st.title("Giấu tin trong âm thanh bằng LSB")
    st.caption("Dành cho tệp WAV PCM 16-bit mono hoặc stereo và văn bản UTF-8.")

    encode_tab, decode_tab, evaluation_tab = st.tabs(
        ["Nhúng tin", "Trích xuất tin", "Đánh giá chất lượng"]
    )
    with encode_tab:
        render_encode()
    with decode_tab:
        render_decode()
    with evaluation_tab:
        render_evaluation()


if __name__ == "__main__":
    main()
