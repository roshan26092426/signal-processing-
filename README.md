# Interactive Vibration Signal Generator

A Python GUI project that simulates machine vibration signals for different operating conditions and analyzes them using time-domain plots and FFT.

## Conditions
- Normal
- Unbalance
- Misalignment
- Bearing Fault

## Features
- Tkinter GUI
- RPM, amplitude, duration, sampling-rate and noise controls
- Simulated vibration generation
- Time-domain visualization
- FFT frequency-spectrum visualization
- RMS, peak, mean and standard-deviation statistics
- Dominant-frequency display
- CSV export

## Run

```bash
pip install -r requirements.txt
python main.py
```

## Workflow

User Input -> Machine Condition -> Parameters -> Vibration Generation -> Time-Domain Plot -> FFT -> Frequency Spectrum -> Statistics -> CSV Export

## Scope

This is a software simulation and educational prototype. It does not diagnose real machines or replace industrial condition-monitoring systems.

## Future Scope

- Real accelerometer/DAQ input
- Real vibration datasets
- STFT/spectrogram
- More machine faults
- Machine-learning classification
- Web dashboard
# signal-processing-
