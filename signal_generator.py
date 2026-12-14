import numpy as np


CONDITIONS = ["Normal", "Unbalance", "Misalignment", "Bearing Fault"]


def generate_vibration(condition, rpm, amplitude, duration, sampling_rate, noise_level):
    rpm = float(rpm)
    amplitude = float(amplitude)
    duration = float(duration)
    sampling_rate = float(sampling_rate)
    noise_level = float(noise_level)

    if condition not in CONDITIONS:
        raise ValueError("Unknown machine condition.")
    if rpm <= 0 or amplitude <= 0 or duration <= 0 or sampling_rate <= 0:
        raise ValueError("RPM, amplitude, duration and sampling rate must be positive.")
    if noise_level < 0:
        raise ValueError("Noise level cannot be negative.")
    if sampling_rate < 2 * (rpm / 60.0):
        raise ValueError("Sampling rate must be at least twice the rotational frequency.")

    n = int(duration * sampling_rate)
    if n < 32:
        raise ValueError("Increase duration or sampling rate. At least 32 samples are required.")

    t = np.arange(n) / sampling_rate
    f = rpm / 60.0

    if condition == "Normal":
        signal = (
            amplitude * np.sin(2 * np.pi * f * t)
            + 0.06 * amplitude * np.sin(2 * np.pi * 2 * f * t)
        )

    elif condition == "Unbalance":
        signal = (
            1.40 * amplitude * np.sin(2 * np.pi * f * t)
            + 0.10 * amplitude * np.sin(2 * np.pi * 2 * f * t)
        )

    elif condition == "Misalignment":
        signal = (
            0.85 * amplitude * np.sin(2 * np.pi * f * t)
            + 0.70 * amplitude * np.sin(2 * np.pi * 2 * f * t)
            + 0.45 * amplitude * np.sin(2 * np.pi * 3 * f * t)
        )

    elif condition == "Bearing Fault":
        # Base rotation plus periodic impulsive events at a fault-related frequency.
        signal = 0.30 * amplitude * np.sin(2 * np.pi * f * t)
        fault_frequency = 4.0 * f
        period = max(1, int(round(sampling_rate / fault_frequency)))
        resonance = min(220.0, sampling_rate * 0.40)
        decay = 0.025

        for start in range(0, n, period):
            length = min(max(1, int(0.10 * sampling_rate)), n - start)
            local_t = np.arange(length) / sampling_rate
            impulse = (
                1.30 * amplitude
                * np.exp(-local_t / decay)
                * np.sin(2 * np.pi * resonance * local_t)
            )
            signal[start:start + length] += impulse

    rng = np.random.default_rng(42)
    signal += rng.normal(0, noise_level * amplitude, n)
    return t, signal


def calculate_statistics(signal, sampling_rate):
    signal = np.asarray(signal)
    rms = np.sqrt(np.mean(signal ** 2))
    return {
        "RMS": float(rms),
        "Peak": float(np.max(np.abs(signal))),
        "Mean": float(np.mean(signal)),
        "Standard Deviation": float(np.std(signal)),
        "Samples": int(len(signal)),
        "Sampling Rate": float(sampling_rate),
        "Duration": float(len(signal) / sampling_rate),
    }
