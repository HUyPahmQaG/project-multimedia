"""Compare original and LSB-encoded WAV signals."""

import numpy as np
from matplotlib.figure import Figure

from audio.audio_utils import read_wav
from core.errors import IncompatibleSignalError


def evaluate(original: bytes, stego: bytes) -> dict[str, float | Figure]:
    """Return full-signal MSE and PSNR, plus a plot for each channel."""
    original_samples, sample_rate = read_wav(original)
    stego_samples, stego_rate = read_wav(stego)
    if original_samples.shape != stego_samples.shape or sample_rate != stego_rate:
        raise IncompatibleSignalError(
            "Hai tệp WAV phải có cùng số khung mẫu, số kênh và tần số lấy mẫu."
        )

    frames, channels = original_samples.shape
    max_plot_points = 10_000
    step = (frames + max_plot_points - 1) // max_plot_points
    frame_indices = np.arange(0, frames, step)
    time = frame_indices / sample_rate

    # Keep the full-signal calculation bounded in memory while retaining the
    # extrema of each plotted interval, including isolated sample changes.
    squared_error = 0.0
    minimum = np.empty((frame_indices.size, channels))
    maximum = np.empty_like(minimum)
    starts_per_chunk = max(1, 250_000 // step)
    for start in range(0, frame_indices.size, starts_per_chunk):
        indices = frame_indices[start : start + starts_per_chunk]
        first = indices[0]
        stop = indices[-1] + step
        difference = np.subtract(
            stego_samples[first:stop], original_samples[first:stop], dtype=np.float64
        )
        intervals = slice(start, start + indices.size)
        minimum[intervals] = np.minimum.reduceat(difference, indices - first, axis=0)
        maximum[intervals] = np.maximum.reduceat(difference, indices - first, axis=0)
        np.square(difference, out=difference)
        squared_error += float(difference.sum())

    mse = squared_error / original_samples.size
    psnr = float(10 * np.log10(32767**2 / mse)) if mse else float("inf")

    figure = Figure(figsize=(10, 5), layout="constrained")
    waveforms, differences = figure.subplots(2, channels, sharex=True, squeeze=False)
    channel_names = ("Mono",) if channels == 1 else ("Kênh trái", "Kênh phải")
    point_style = {"marker": "."} if time.size == 1 else {}
    for channel, name in enumerate(channel_names):
        waveform = waveforms[channel]
        signals = (
            (original_samples[:, channel], "Gốc", "#164e63", "-"),
            (stego_samples[:, channel], "Đã nhúng", "#c2410c", "--"),
        )
        for signal, label, color, line_style in signals:
            if step == 1:
                waveform.plot(
                    time, signal, label=label, color=color,
                    linestyle=line_style, linewidth=1, **point_style,
                )
            else:
                waveform.fill_between(
                    time, np.minimum.reduceat(signal, frame_indices),
                    np.maximum.reduceat(signal, frame_indices),
                    label=label, color=color, alpha=0.35,
                )
        waveform.set(title=name, ylabel="Biên độ PCM")
        waveform.legend(loc="upper right")

        difference = differences[channel]
        difference.plot(
            time, maximum[:, channel], color="#0e7490", linewidth=1, **point_style
        )
        if step > 1:
            difference.fill_between(
                time, minimum[:, channel], maximum[:, channel], color="#0e7490", alpha=0.22
            )
            difference.plot(time, minimum[:, channel], color="#0e7490", linewidth=1)
        difference.set(xlabel="Thời gian (giây)", ylabel="Hiệu biên độ PCM")
        waveform.grid(alpha=0.2)
        difference.grid(alpha=0.2)

    return {"mse": mse, "psnr": psnr, "figure": figure}
