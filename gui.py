import csv
import os
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

import matplotlib.pyplot as plt

from signal_generator import generate_vibration, calculate_statistics, CONDITIONS
from fft_analysis import calculate_fft, dominant_frequencies
from plotter import plot_time_domain, plot_fft, plot_comparison


class VibrationGeneratorGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Interactive Vibration Signal Generator")
        self.root.geometry("820x700")
        self.root.configure(bg="#f4f6f8")

        self.t = None
        self.signal = None
        self.frequencies = None
        self.magnitude = None
        self.stats = None
        self.peaks = []
        self.comparison_results = None

        self._build_interface()

    def _build_interface(self):
        tk.Label(
            self.root,
            text="Interactive Vibration Signal Generator",
            font=("Arial", 20, "bold"),
            bg="#f4f6f8",
            fg="#1f2937"
        ).pack(pady=(18, 5))

        tk.Label(
            self.root,
            text="Machine vibration simulation, FFT analysis and condition comparison",
            font=("Arial", 11),
            bg="#f4f6f8",
            fg="#4b5563"
        ).pack(pady=(0, 15))

        controls = tk.Frame(self.root, bg="white", bd=1, relief="solid")
        controls.pack(fill="x", padx=25, pady=5)

        self.condition = tk.StringVar(value="Normal")
        self.rpm = tk.StringVar(value="1500")
        self.amplitude = tk.StringVar(value="1.0")
        self.duration = tk.StringVar(value="5")
        self.sampling_rate = tk.StringVar(value="1000")
        self.noise = tk.StringVar(value="0.05")

        fields = [
            ("Machine Condition", self.condition, CONDITIONS),
            ("RPM", self.rpm, None),
            ("Amplitude", self.amplitude, None),
            ("Duration (s)", self.duration, None),
            ("Sampling Rate (Hz)", self.sampling_rate, None),
            ("Noise Level", self.noise, None),
        ]

        for i, (label, variable, values) in enumerate(fields):
            row = i // 2
            col = (i % 2) * 2
            tk.Label(
                controls, text=label, bg="white", fg="#111827",
                font=("Arial", 10, "bold")
            ).grid(row=row, column=col, padx=(18, 8), pady=10, sticky="w")

            if values:
                widget = ttk.Combobox(
                    controls, textvariable=variable,
                    values=values, state="readonly", width=18
                )
            else:
                widget = ttk.Entry(controls, textvariable=variable, width=21)

            widget.grid(row=row, column=col + 1, padx=(0, 18), pady=10, sticky="w")

        buttons = tk.Frame(self.root, bg="#f4f6f8")
        buttons.pack(pady=15)

        ttk.Button(buttons, text="Generate Signal", command=self.generate).grid(row=0, column=0, padx=5, pady=5)
        ttk.Button(buttons, text="Time Plot", command=self.show_time_plot).grid(row=0, column=1, padx=5, pady=5)
        ttk.Button(buttons, text="FFT Plot", command=self.show_fft_plot).grid(row=0, column=2, padx=5, pady=5)
        ttk.Button(buttons, text="Compare Conditions", command=self.compare_conditions).grid(row=0, column=3, padx=5, pady=5)
        ttk.Button(buttons, text="Save Plots", command=self.save_plots).grid(row=1, column=1, padx=5, pady=5)
        ttk.Button(buttons, text="Export CSV", command=self.export_csv).grid(row=1, column=2, padx=5, pady=5)
        ttk.Button(buttons, text="Clear", command=self.clear).grid(row=1, column=3, padx=5, pady=5)

        self.result_text = tk.Text(
            self.root, height=19, width=92,
            bg="white", fg="#111827",
            font=("Courier New", 10), relief="solid", bd=1
        )
        self.result_text.pack(padx=25, pady=(0, 20), fill="both", expand=True)
        self._write_result("Select a machine condition and parameters, then click Generate Signal.")

    def _write_result(self, text):
        self.result_text.delete("1.0", tk.END)
        self.result_text.insert(tk.END, text)

    def _read_parameters(self):
        return (
            self.condition.get(),
            float(self.rpm.get()),
            float(self.amplitude.get()),
            float(self.duration.get()),
            float(self.sampling_rate.get()),
            float(self.noise.get()),
        )

    def generate(self):
        try:
            condition, rpm, amplitude, duration, sampling_rate, noise = self._read_parameters()
            self.t, self.signal = generate_vibration(
                condition, rpm, amplitude, duration, sampling_rate, noise
            )
            self.frequencies, self.magnitude = calculate_fft(self.signal, sampling_rate)
            self.stats = calculate_statistics(self.signal, sampling_rate)
            self.peaks = dominant_frequencies(self.frequencies, self.magnitude, count=5)

            lines = [
                "SIGNAL GENERATION RESULT",
                "=" * 62,
                f"Condition          : {condition}",
                f"RPM                : {rpm:.1f}",
                f"Amplitude          : {amplitude:.2f}",
                f"Duration           : {duration:.2f} s",
                f"Sampling Rate      : {sampling_rate:.1f} Hz",
                f"Noise Level        : {noise:.3f}",
                "",
                "TIME-DOMAIN STATISTICS",
                "-" * 62,
                f"RMS                : {self.stats['RMS']:.4f}",
                f"Peak               : {self.stats['Peak']:.4f}",
                f"Mean               : {self.stats['Mean']:.4f}",
                f"Standard Deviation : {self.stats['Standard Deviation']:.4f}",
                f"Samples            : {self.stats['Samples']}",
                "",
                "DOMINANT FREQUENCY COMPONENTS",
                "-" * 62,
            ]

            for frequency, magnitude in self.peaks:
                lines.append(f"{frequency:10.2f} Hz    magnitude = {magnitude:.4f}")

            self._write_result("\n".join(lines))

        except ValueError as error:
            messagebox.showerror("Input Error", str(error))

    def _check_signal(self):
        if self.signal is None:
            messagebox.showwarning("No Signal", "Generate a signal first.")
            return False
        return True

    def show_time_plot(self):
        if self._check_signal():
            plot_time_domain(self.t, self.signal, self.condition.get())
            plt.show()

    def show_fft_plot(self):
        if self._check_signal():
            plot_fft(self.frequencies, self.magnitude, self.condition.get(), self.peaks)
            plt.show()

    def compare_conditions(self):
        try:
            _, rpm, amplitude, duration, sampling_rate, noise = self._read_parameters()
            results = {}
            for condition in CONDITIONS:
                t, signal = generate_vibration(
                    condition, rpm, amplitude, duration, sampling_rate, noise
                )
                frequencies, magnitude = calculate_fft(signal, sampling_rate)
                stats = calculate_statistics(signal, sampling_rate)
                peaks = dominant_frequencies(frequencies, magnitude, count=3)
                dominant_frequency = peaks[0][0] if peaks else 0.0
                results[condition] = {
                    **stats,
                    "Dominant Frequency": dominant_frequency,
                }

            self.comparison_results = results

            lines = [
                "CONDITION COMPARISON",
                "=" * 80,
                f"RPM: {rpm:.1f}    Amplitude: {amplitude:.2f}    Duration: {duration:.2f} s",
                "",
                f"{'Condition':<18}{'RMS':>12}{'Peak':>12}{'Std Dev':>14}{'Dom. Freq.':>16}",
                "-" * 80,
            ]

            for condition, stats in results.items():
                lines.append(
                    f"{condition:<18}{stats['RMS']:>12.4f}{stats['Peak']:>12.4f}"
                    f"{stats['Standard Deviation']:>14.4f}{stats['Dominant Frequency']:>13.2f} Hz"
                )

            lines += [
                "",
                "Interpretation:",
                "Higher RMS/peak values indicate stronger vibration energy.",
                "The dominant frequency shows the strongest frequency component detected by FFT.",
            ]
            self._write_result("\n".join(lines))

            figures = plot_comparison(results)
            plt.show()

        except ValueError as error:
            messagebox.showerror("Input Error", str(error))

    def export_csv(self):
        if not self._check_signal():
            return

        path = filedialog.asksaveasfilename(
            title="Save Vibration Signal",
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv")]
        )
        if not path:
            return

        with open(path, "w", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(["Time_s", "Vibration_Amplitude"])
            writer.writerows(zip(self.t, self.signal))

        messagebox.showinfo("Export Complete", f"Signal data saved to:\n{path}")

    def save_plots(self):
        if not self._check_signal():
            return

        folder = filedialog.askdirectory(title="Select Folder to Save Plots")
        if not folder:
            return

        time_fig = plot_time_domain(self.t, self.signal, self.condition.get())
        fft_fig = plot_fft(self.frequencies, self.magnitude, self.condition.get(), self.peaks)
        time_path = os.path.join(folder, f"{self.condition.get()}_time_domain.png")
        fft_path = os.path.join(folder, f"{self.condition.get()}_fft.png")
        time_fig.savefig(time_path, dpi=200, bbox_inches="tight")
        fft_fig.savefig(fft_path, dpi=200, bbox_inches="tight")
        plt.close(time_fig)
        plt.close(fft_fig)

        messagebox.showinfo(
            "Plots Saved",
            f"Two plots saved successfully in:\n{folder}"
        )

    def clear(self):
        self.t = None
        self.signal = None
        self.frequencies = None
        self.magnitude = None
        self.stats = None
        self.peaks = []
        self.comparison_results = None
        self._write_result("Cleared. Select parameters and click Generate Signal.")

    def run(self):
        self.root.mainloop()
