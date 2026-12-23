import os
import re
import glob
import csv
import argparse
import matplotlib.pyplot as plt
import numpy as np

def extraer_dbm(ruta):
    """Extrae el valor en dBm del nombre del archivo para ordenar la leyenda."""
    match = re.search(r"(-?\d+)dbm\.csv$", os.path.basename(ruta))
    return int(match.group(1)) if match else 0

def leer_csv(ruta):
    freqs, s21 = [], []
    with open(ruta, "r") as f:
        reader = csv.reader(f)
        next(reader, None)  # Saltar encabezado
        for row in reader:
            if len(row) >= 2:
                freqs.append(float(row[0]))
                s21.append(float(row[1]))
    return np.array(freqs), np.array(s21)

def main():
    parser = argparse.ArgumentParser(description="Grafica todos los CSV de S21 dentro de una carpeta")
    parser.add_argument("carpeta", help="Carpeta con los CSV (ej: s10_5v)")
    parser.add_argument("--banda", action="store_true", help="Hacer zoom a la banda de interés 300–500 MHz")
    args = parser.parse_args()

    archivos = glob.glob(os.path.join(args.carpeta, "*.csv"))
    if not archivos:
        print(f"No se encontraron archivos .csv en ./{args.carpeta}/")
        return

    # Ordenar de menor a mayor potencia TG (-20 -> -4)
    archivos.sort(key=extraer_dbm)

    cmap = plt.get_cmap("viridis")
    n = len(archivos)

    plt.figure(figsize=(11, 6))
    for i, ruta in enumerate(archivos):
        freq, s21 = leer_csv(ruta)
        p_dbm = extraer_dbm(ruta)
        color = cmap(i / max(n - 1, 1))
        plt.plot(freq, s21, label=f"{p_dbm} dBm", color=color, linewidth=1.3)

    # Líneas de referencia útiles
    plt.axvline(300, color="gray", linestyle="--", linewidth=0.8, alpha=0.7)
    plt.axvline(400, color="gray", linestyle=":", linewidth=0.8, alpha=0.7)
    plt.axvline(494, color="red", linestyle="--", linewidth=0.8, alpha=0.6, label="494 MHz (peak)")
    plt.axvline(500, color="gray", linestyle="--", linewidth=0.8, alpha=0.7)

    if args.banda:
        plt.xlim(280, 520)

    plt.title(f"S21 vs Frecuencia — {args.carpeta}")
    plt.xlabel("Frecuencia (MHz)")
    plt.ylabel("S21 (dB)")
    plt.grid(True, alpha=0.3)
    plt.legend(title="TG Power", bbox_to_anchor=(1.02, 1), loc="upper left", fontsize=8)
    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    main()
