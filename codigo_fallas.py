# -*- coding: utf-8 -*-
"""
Created on Mon Dec  7 08:54:46 2026

Script creado para procesar señales obtenidas de un acelerómetro usando como 
ejemplo una señal de https://github.com/srigas/CWRU_Bearing_NumPy/

@author: Carolina Corredor
"""

import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import kurtosis, norm
from scipy.fft import rfft, rfftfreq
from scipy.integrate import cumulative_trapezoid
from scipy.signal import butter, detrend, sosfiltfilt

#%% Carga del archivo 
# Load the .npz file
filename = '1750_B_21_DE12.npz'
s_type = 'FE'           # BA: Baseline, DE: Drive end, FE: Fan-End
with np.load(filename) as data:
    # 1. List all array names (keys) stored in the archive
    print("Keys:", data.files)

    # 2. Access a specific array by its key
    arrays = {key: data[key] for key in data.files}

#%% Parámetros de la señal y conversión a velocidad (mm/s)
acc = arrays[s_type].ravel()

fs = 12e3               # Input the sample frequency of the file
n = len(acc)
time = n / fs
t = np.linspace(0, time, n)

# Conversión de aceleración (g) a velocidad (mm/s) con filtrado pasa-altos (10 Hz)
acc_mm_s2 = detrend(acc, type="constant") * 9806.65
sos = butter(N=4, Wn=10.0, btype="highpass", fs=fs, output="sos")
acc_filt = sosfiltfilt(sos, acc_mm_s2)
vel = cumulative_trapezoid(acc_filt, dx=1.0 / fs, initial=0.0)
vel = sosfiltfilt(sos, vel)

rms = np.sqrt(np.mean(vel**2))

#%% Curtosis
kurt_pearson = kurtosis(vel, fisher=False)

#%% FFT
vel_ac = vel - np.mean(vel)  # Elimina el offset para evitar el pico en 0 Hz

# Compute single-sided FFT and frequency axis
fft_vals = rfft(vel_ac)
freqs = rfftfreq(n, d=1.0 / fs)

# Scale magnitude to recover true peak amplitude (in mm/s)
amplitudes = (2.0 / n) * np.abs(fft_vals)
amplitudes[0] /= 2.0  # Do not double the DC component

#%% Figures
fig = plt.figure(figsize=(14, 8))
gs = fig.add_gridspec(2, 2)

ax_time = fig.add_subplot(gs[0, 0])  # Fila superior, izquierda
ax_hist = fig.add_subplot(gs[0, 1])  # Fila superior, derecha
ax_fft = fig.add_subplot(gs[1, :])   # Fila inferior, doble columna

fig.suptitle(f"{filename} ({s_type})", fontsize=13, fontweight="bold")

# 1. Señal temporal
t = np.arange(len(vel)) / fs
ax_time.plot(t, vel, linewidth=0.7, color="steelblue")
ax_time.axhline(y=rms, color="red", linestyle=":", linewidth=1.5, label=f"RMS = {rms:.3f} mm/s")
ax_time.set_title("Señal de velocidad en el tiempo")
ax_time.set_xlabel("Tiempo [s]")
ax_time.set_ylabel("Velocidad [mm/s]")
ax_time.set_xlim(0, t[-1])
ax_time.grid(True, alpha=0.3)
ax_time.legend(loc="upper right")

# 2. Histograma y curtosis
ax_hist.hist(
    vel,
    bins=60,
    density=True,
    alpha=0.65,
    color="steelblue",
    edgecolor="black",
    label="Histograma de la señal",
)

mu, std = np.mean(vel), np.std(vel)
x = np.linspace(vel.min(), vel.max(), 300)
ax_hist.plot(x, norm.pdf(x, mu, std), "r--", linewidth=2, label="Distribución normal")

stats_text = f"Curtosis: {float(kurt_pearson):.2f}"
ax_hist.text(
    0.97,
    0.93,
    stats_text,
    transform=ax_hist.transAxes,
    ha="right",
    va="top",
    bbox=dict(boxstyle="round", facecolor="white", alpha=0.85),
)
ax_hist.set_title("Histograma de velocidad y curtosis")
ax_hist.set_xlabel("Velocidad [mm/s]")
ax_hist.set_ylabel("Densidad de probabilidad")
ax_hist.legend(loc="upper left")
ax_hist.grid(True, alpha=0.3)

# 3. Espectro de frecuencia (FFT)
ax_fft.plot(freqs, amplitudes, linewidth=0.8, color="steelblue")
ax_fft.set_title("Single-Sided Amplitude Spectrum (FFT)")
ax_fft.set_xlabel("Frecuencia [Hz]")
ax_fft.set_ylabel("Velocidad [mm/s]")
ax_fft.set_xlim(0, fs / 2)
ax_fft.grid(True, alpha=0.3)

plt.tight_layout()
plt.show()