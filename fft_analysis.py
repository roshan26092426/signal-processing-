import numpy as np


def calculate_fft(signal, sampling_rate):
    signal = np.asarray(signal, dtype=float)
    n = len(signal)
    if n < 2:
        return np.array([]), np.array([])

    centered = signal - np.mean(signal)
    window = np.hanning(n)
    windowed = centered * window

    spectrum = np.fft.rfft(windowed)
    frequencies = np.fft.rfftfreq(n, d=1.0 / sampling_rate)

    correction = np.sum(window) / 2.0
    magnitude = np.abs(spectrum) / correction

    if len(magnitude) > 1:
        magnitude[0] /= 2.0

    return frequencies, magnitude


def dominant_frequencies(frequencies, magnitude, count=5, min_frequency=1.0):
    frequencies = np.asarray(frequencies)
    magnitude = np.asarray(magnitude)

    if len(magnitude) <= 1:
        return []

    valid = np.where(frequencies >= min_frequency)[0]
    if len(valid) == 0:
        return []

    ordered = valid[np.argsort(magnitude[valid])[::-1]]
    selected = []

    # Keep distinct peaks rather than returning several adjacent FFT bins.
    for index in ordered:
        frequency = float(frequencies[index])
        if all(abs(frequency - old_frequency) > 2.0 for old_frequency, _ in selected):
            selected.append((frequency, float(magnitude[index])))
        if len(selected) == count:
            break

    return selected
