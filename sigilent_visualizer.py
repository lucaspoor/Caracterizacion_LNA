import os
import re
import glob
import csv
import argparse
import numpy as np
import matplotlib.pyplot as plt

def extraer_dbm(ruta):
    match = re.search(r"(-?\d+)dbm\.csv$", os.path.basename(ruta))
    return int(match.group(1)) if match else 0

def leer_csv(ruta):
    freqs, s21 = [], []
    with open(ruta, "r") as f:
        reader = csv.reader(f)
        next(reader, None)  # saltar encabezado
        for row in reader:
            if len(row) >= 2:
                freqs.append(float(row[0]))
                s21.append(float(row[1]))
    return np.array(freqs), np.array(s21)

def valor_en_freq(freqs, s21, f_objetivo):
    idx = np.argmin(np.abs(freqs - f_objetivo))
    return freqs[idx], s21[idx]

def main():
    parser = argparse.ArgumentParser(description="Visualizador estilo Siglent: S21 + Compresión en 1 sola ventana")
    parser.add_argument("carpeta", help="Carpeta con los CSV (ej: s10_5v)")
    parser.add_argument("--banda", action="store_true", help="Hacer zoom a 280–520 MHz")
    args = parser.parse_args()

    archivos = glob.glob(os.path.join(args.carpeta, "*.csv"))
    if not archivos:
        print(f"No se encontraron archivos .csv en ./{args.carpeta}/")
        return

    archivos.sort(key=extraer_dbm)
    datos = []
    for ruta in archivos:
        p_dbm = extraer_dbm(ruta)
        freq, s21 = leer_csv(ruta)
        datos.append((p_dbm, freq, s21))

    # Referencia lineal: la potencia más baja disponible (normalmente -20 dBm)
    p_ref, f_ref, s21_ref = datos[0]

    # --- Resumen numérico en terminal ---
    frecuencias_check = [300, 400, 494, 500]
    print(f"\n=== Resumen de {args.carpeta} (Referencia: {p_ref} dBm) ===")
    header = f"{'TG (dBm)':>8} | " + " | ".join([f"{f:>5} MHz" for f in frecuencias_check])
    print(header)
    print("-" * len(header))
    for p_dbm, freq, s21 in datos:
        vals = [f"{valor_en_freq(freq, s21, f)[1]:>9.2f}" for f in frecuencias_check]
        print(f"{p_dbm:>8} | " + " | ".join(vals))

    print(f"\n=== Caída de ganancia respecto a {p_ref} dBm (dB) ===")
    print(header)
    print("-" * len(header))
    for p_dbm, freq, s21 in datos:
        diffs = []
        for f in frecuencias_check:
            _, g = valor_en_freq(freq, s21, f)
            _, g0 = valor_en_freq(f_ref, s21_ref, f)
            diffs.append(f"{(g - g0):>+9.2f}")
        print(f"{p_dbm:>8} | " + " | ".join(diffs))
    print()

    # --- Gráfica doble estilo Siglent ---
    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(12, 8), sharex=True, gridspec_kw={"height_ratios": [2.2, 1]}
    )
    cmap = plt.get_cmap("turbo")
    n = len(datos)

    for i, (p_dbm, freq, s21) in enumerate(datos):
        color = cmap(i / max(n - 1, 1))
        ax1.plot(freq, s21, label=f"{p_dbm} dBm", color=color, linewidth=1.2)
        if len(s21) == len(s21_ref):
            ax2.plot(freq, s21 - s21_ref, color=color, linewidth=1.1)

    # Marcas de referencia en ambos gráficos
    for ax in (ax1, ax2):
        ax.axvline(300, color="gray", linestyle="--", linewidth=0.8, alpha=0.6)
        ax.axvline(400, color="gray", linestyle=":", linewidth=0.8, alpha=0.6)
        ax.axvline(494, color="red", linestyle="--", linewidth=0.8, alpha=0.5)
        ax.axvline(500, color="gray", linestyle="--", linewidth=0.8, alpha=0.6)
        ax.grid(True, alpha=0.3)

    # Límites de compresión en el gráfico inferior
    ax2.axhline(0.0, color="black", linewidth=0.8, alpha=0.6)
    ax2.axhline(-1.0, color="red", linestyle="--", linewidth=1.2, label="P1dB (-1.0 dB)")

    if args.banda:
        ax1.set_xlim(280, 520)
        ax2.set_ylim(-3.0, 0.5)
    else:
        ax2.set_ylim(-3.5, 0.8)

    ax1.set_title(f"S21 vs Frecuencia — {args.carpeta} (todas las potencias TG)")
    ax1.set_ylabel("S21 (dB)")
    ax1.legend(title="TG Power", bbox_to_anchor=(1.01, 1), loc="upper left", fontsize=8, ncol=1)

    ax2.set_title(f"Compresión (ΔS21 respecto a {p_ref} dBm)")
    ax2.set_xlabel("Frecuencia (MHz)")
    ax2.set_ylabel("ΔGanancia (dB)")
    ax2.legend(loc="lower left", fontsize=8)

    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    main()
