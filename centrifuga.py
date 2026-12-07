# -*- coding: utf-8 -*-
"""
Created on Sat Nov 28 21:53:29 2026
Script para simular un estudio de caso de centrífuga clínica
@author: Asus
"""

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator
from scipy.stats import kurtosis

# =============================================================================
# 1. PARÁMETROS GENERALES DE LA CENTRÍFUGA CLÍNICA
# =============================================================================
fs = 4000          # Frecuencia de muestreo (Hz)
T = 2.0            # Duración de la señal (s)
N = int(fs * T)
t = np.linspace(0, T, N, endpoint=False)

rpm = 3000
f1x = rpm / 60.0   # 50 Hz

# Semilla fija para reproducibilidad
rng = np.random.default_rng(42)


# =============================================================================
# 2. GENERACIÓN DE SEÑALES SINTÉTICAS (EN mm/s)
# =============================================================================

# --- A. LÍNEA BASE (EQUIPO SANO) ---
ruido_sano = rng.normal(0, 0.22, N)
sig_sano = (
    0.75 * np.sqrt(2) * np.sin(2 * np.pi * f1x * t)
    + 0.12 * np.sqrt(2) * np.sin(2 * np.pi * 60.0 * t)
    + 0.15 * np.sqrt(2) * np.sin(2 * np.pi * (4 * f1x) * t)
    + ruido_sano
)

# --- B. ESCENARIO A (DESBALANCEO DE MASA) ---
ruido_a = rng.normal(0, 0.25, N)
sig_esc_a = (
    7.50 * np.sqrt(2) * np.sin(2 * np.pi * f1x * t)
    + 0.25 * np.sqrt(2) * np.sin(2 * np.pi * (2 * f1x) * t)
    + 0.12 * np.sqrt(2) * np.sin(2 * np.pi * 60.0 * t)
    + ruido_a
)

# --- C. ESCENARIO B (DESGASTE DE RODAMIENTOS + HOLGURA MECÁNICA) ---
ruido_b = rng.normal(0, 0.25, N)

# Tren de armónicos suave (crea el fondo ondulado bajo entre impactos)
armonicos = np.zeros(N)
amplitudes_arm = [1.7, 0.85, 0.65, 0.45, 0.25]
fases_arm = [0.0, 0.15, 0.2, 0.6, 1.4]

for i in range(len(amplitudes_arm)):
    orden = i + 1
    armonicos += amplitudes_arm[i] * np.sqrt(2) * np.sin(2 * np.pi * (orden * f1x) * t + fases_arm[i])

# Componentes de alta frecuencia moderados para que resalten en la FFT sin tapar los impactos
alta_frec = np.zeros(N)
frecuencias_af = [380.0, 495.0, 610.0, 760.0, 845.0]
amplitudes_af = [0.60, 0.45, 0.50, 0.55, 0.40]

for i in range(len(frecuencias_af)):
    alta_frec += amplitudes_af[i] * np.sqrt(2) * np.sin(2 * np.pi * frecuencias_af[i] * t)

# Impactos periódicos muy definidos con decaimiento visible (3 impactos en 150 ms)
impactos = np.zeros(N)
f_impacto = 19.0
tiempos_impacto = np.arange(0.02, T, 1.0 / f_impacto)

for t0 in tiempos_impacto:
    idx = t >= t0
    dt = t[idx] - t0
    # Pequeña variación aleatoria en cada golpe para que no sean idénticos
    factor = rng.uniform(0.85, 1.15)
    # Pulso con pico inicial fuerte y cola amortiguada en alta frecuencia
    pulso = factor * np.exp(-190.0 * dt) * (
        22.0 * np.sin(2 * np.pi * 380.0 * dt)
        + 8.0 * np.sin(2 * np.pi * 760.0 * dt)
    )
    impactos[idx] += pulso

sig_esc_b = armonicos + alta_frec + impactos + ruido_b


# =============================================================================
# 3. PROCESAMIENTO (FFT, MÉTRICAS) Y GRAFICACIÓN
# =============================================================================
senales = [sig_sano, sig_esc_a, sig_esc_b]
titulos = [
    "Línea base (Centrífuga sana)",
    "Escenario A",
    "Escenario B"
]
subtitulos = [
    "3.000 RPM (1x = 50 Hz) — Zona B ISO 20816",
    "Medición",
    "Medición"
]
archivos = [
    "espectro_linea_base.png",
    "espectro_escenario_A.png",
    "espectro_escenario_B.png"
]

ventana = np.hanning(N)
freqs = np.fft.rfftfreq(N, d=1.0 / fs)
mask_f = freqs <= 900
mask_t = t <= 0.15

for i in range(len(senales)):
    signal = senales[i]
    titulo = titulos[i]
    subtitulo = subtitulos[i]
    archivo_salida = archivos[i]

    # Cálculo de FFT en mm/s RMS
    fft_vals = np.fft.rfft(signal * ventana)
    mag_peak = (2.0 / np.sum(ventana)) * np.abs(fft_vals)
    mag_rms = mag_peak / np.sqrt(2.0)

    # Cálculo de métricas globales
    rms_global = np.sqrt(np.mean(signal ** 2))
    kurt = kurtosis(signal, fisher=False)

    # Creación de la figura
    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(8.5, 5.4), dpi=300,
        gridspec_kw={"height_ratios": [1, 1.35]}
    )

    # --- Panel superior: Señal temporal ---
    label_temporal = f"Señal de vibración\nRMS: {rms_global:.2f} mm/s"
    ax1.plot(t[mask_t] * 1000, signal[mask_t], color="tab:blue", linewidth=1.2, label=label_temporal)

    ax1.set_title(f"{titulo} — {subtitulo}", fontsize=11, color="black", loc="left")
    ax1.set_xlabel("Tiempo (ms)", fontsize=9.5, color="black")
    ax1.set_ylabel("Velocidad (mm/s)", fontsize=9.5, color="black")
    ax1.set_xlim(0, 150)
    ax1.set_ylim(-35, 35)
    ax1.minorticks_on()
    ax1.grid(True, which="major", linestyle="-", linewidth=0.6, alpha=0.5)
    ax1.grid(True, which="minor", linestyle=":", linewidth=0.4, alpha=0.4)
    ax1.legend(loc="upper right", fontsize=8.5)

 # --- Panel inferior: Espectro FFT ---
    ax2.plot(freqs[mask_f], mag_rms[mask_f], color="tab:blue", linewidth=1.2, label="Amplitud (FFT)", zorder=3)

    # Líneas horizontales de límite de zonas ISO 20816 (Clase I)
    ax2.axhline(0.71, color="#166534", linestyle=":", linewidth=1.1, zorder=2)
    ax2.axhline(1.80, color="#D97706", linestyle="--", linewidth=1.1, zorder=2)
    ax2.axhline(4.50, color="#DC2626", linestyle="--", linewidth=1.1, zorder=2)

    # Letras de cada zona dentro de la gráfica (borde derecho)
    ax2.text(888, 0.35, "A", fontsize=9, fontweight="bold", color="#166534", ha="right", va="center", zorder=4)
    ax2.text(888, 1.25, "B", fontsize=9, fontweight="bold", color="#854D0E", ha="right", va="center", zorder=4)
    ax2.text(888, 3.15, "C", fontsize=9, fontweight="bold", color="#9A3412", ha="right", va="center", zorder=4)
    ax2.text(888, 6.00, "D", fontsize=9, fontweight="bold", color="#991B1B", ha="right", va="center", zorder=4)

    ax2.set_xlabel("Frecuencia (Hz)", fontsize=9.5, color="black")
    ax2.set_ylabel("Amplitud (mm/s RMS)", fontsize=9.5, color="black")
    ax2.set_xlim(0, 900)
    ax2.set_ylim(0, 7.9)

    ax2.xaxis.set_major_locator(MultipleLocator(100))
    ax2.xaxis.set_minor_locator(MultipleLocator(10))
    ax2.yaxis.set_major_locator(MultipleLocator(2))
    ax2.yaxis.set_minor_locator(MultipleLocator(0.5))
    ax2.grid(True, which="major", linestyle="-", linewidth=0.6, alpha=0.5, zorder=1)
    ax2.grid(True, which="minor", linestyle=":", linewidth=0.4, alpha=0.4, zorder=1)
    ax2.legend(loc="upper right", fontsize=8.5)

    plt.tight_layout()
    plt.savefig(archivo_salida, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Guardado: {archivo_salida} | RMS={rms_global:.2f}")