import numpy as np
import matplotlib.pyplot as plt


def plot_time_domain(t, signal, condition, display_seconds=0.5):
    t = np.asarray(t)
    signal = np.asarray(signal)

    end_time = min(
        float(display_seconds),
        float(t[-1]) if len(t) else display_seconds
    )

    mask = t <= end_time

    fig, ax = plt.subplots(figsize=(10, 4.8))

    ax.plot(
        t[mask],
        signal[mask],
        linewidth=1.1
    )

    ax.set_title(f"Time-Domain Vibration Signal - {condition}")
    ax.set_xlabel("Time (s)")
    ax.set_ylabel("Vibration Amplitude")
    ax.grid(True, alpha=0.3)

    fig.tight_layout()

    return fig


def plot_fft(frequencies, magnitude, condition, peaks=None):
    frequencies = np.asarray(frequencies)
    magnitude = np.asarray(magnitude)

    fig, ax = plt.subplots(figsize=(10, 4.8))

    if len(frequencies):
        limit = min(250.0, float(frequencies[-1]))

        mask = frequencies <= limit

        ax.plot(
            frequencies[mask],
            magnitude[mask],
            linewidth=1.1
        )

        ax.set_xlim(0, limit)

        if peaks:
            for frequency, value in peaks[:3]:

                if frequency <= limit:

                    ax.scatter(
                        [frequency],
                        [value],
                        s=35
                    )

                    ax.annotate(
                        f"{frequency:.1f} Hz",
                        (frequency, value),
                        xytext=(5, 8),
                        textcoords="offset points"
                    )

    ax.set_title(f"Frequency Spectrum (FFT) - {condition}")
    ax.set_xlabel("Frequency (Hz)")
    ax.set_ylabel("Magnitude")
    ax.grid(True, alpha=0.3)

    fig.tight_layout()

    return fig


def plot_comparison(results):

    conditions = list(results.keys())

    rms_values = [
        results[c]["RMS"]
        for c in conditions
    ]

    peak_values = [
        results[c]["Peak"]
        for c in conditions
    ]

    frequency_values = [
        results[c]["Dominant Frequency"]
        for c in conditions
    ]

    x = np.arange(len(conditions))

    figures = []

    # -------------------------------------------------
    # 1. RMS COMPARISON
    # -------------------------------------------------

    fig1, ax1 = plt.subplots(figsize=(9, 5))

    bars = ax1.bar(
        x,
        rms_values,
        width=0.55
    )

    ax1.set_xticks(x)
    ax1.set_xticklabels(
        conditions,
        rotation=15
    )

    ax1.set_ylabel("RMS Amplitude")
    ax1.set_title("RMS Comparison Across Machine Conditions")

    ax1.grid(
        axis="y",
        alpha=0.3
    )

    for bar, value in zip(bars, rms_values):
        ax1.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height(),
            f"{value:.3f}",
            ha="center",
            va="bottom"
        )

    fig1.tight_layout()

    figures.append(fig1)

    # -------------------------------------------------
    # 2. PEAK COMPARISON
    # -------------------------------------------------

    fig2, ax2 = plt.subplots(figsize=(9, 5))

    bars = ax2.bar(
        x,
        peak_values,
        width=0.55
    )

    ax2.set_xticks(x)
    ax2.set_xticklabels(
        conditions,
        rotation=15
    )

    ax2.set_ylabel("Peak Amplitude")
    ax2.set_title("Peak Vibration Comparison Across Machine Conditions")

    ax2.grid(
        axis="y",
        alpha=0.3
    )

    for bar, value in zip(bars, peak_values):
        ax2.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height(),
            f"{value:.3f}",
            ha="center",
            va="bottom"
        )

    fig2.tight_layout()

    figures.append(fig2)

    # -------------------------------------------------
    # 3. DOMINANT FREQUENCY COMPARISON
    # -------------------------------------------------

    fig3, ax3 = plt.subplots(figsize=(9, 5))

    bars = ax3.bar(
        x,
        frequency_values,
        width=0.55
    )

    ax3.set_xticks(x)
    ax3.set_xticklabels(
        conditions,
        rotation=15
    )

    ax3.set_ylabel("Frequency (Hz)")
    ax3.set_title(
        "Dominant Frequency Comparison Across Machine Conditions"
    )

    ax3.grid(
        axis="y",
        alpha=0.3
    )

    for bar, value in zip(bars, frequency_values):
        ax3.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height(),
            f"{value:.2f} Hz",
            ha="center",
            va="bottom"
        )

    fig3.tight_layout()

    figures.append(fig3)

    return figures