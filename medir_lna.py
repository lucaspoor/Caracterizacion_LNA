import os
import sys
import time
import csv
import argparse
import pyvisa

def main():
    parser = argparse.ArgumentParser(
        description="Barrido automático S21 vs TG (-20 a -4 dBm) en Siglent SVA1032X"
    )
    parser.add_argument("nombre", help="Nombre de la carpeta / LNA (ej: t02_5v)")
    parser.add_argument("--min", type=int, default=-20, help="Potencia mínima TG en dBm (default: -20)")
    parser.add_argument("--max", type=int, default=-4, help="Potencia máxima TG en dBm (default: -4)")
    parser.add_argument("--wait", type=float, default=1.2, help="Espera por barrido en segundos (default: 1.2)")
    args = parser.parse_args()

    # Crear la carpeta si no existe
    carpeta = args.nombre
    os.makedirs(carpeta, exist_ok=True)
    print(f"Carpeta de salida: ./{carpeta}/")

    # Conectar al SVA1032X por USB
    rm = pyvisa.ResourceManager("@py")
    recursos = rm.list_resources()
    if not recursos:
        print("Error: No se detectó el equipo por USB.")
        sys.exit(1)

    direccion = next((r for r in recursos if "USB" in r), recursos[0])
    vna = rm.open_resource(direccion)
    vna.timeout = 15000
    print("Equipo conectado:", vna.query("*IDN?").strip())

    # Barrido entero desde min hasta max inclusive (ej. -20, -19, ..., -4)
    potencias_tg = list(range(args.min, args.max + 1))
    print(f"Barriendo {len(potencias_tg)} niveles de TG: {potencias_tg[0]} a {potencias_tg[-1]} dBm...")

    for p in potencias_tg:
        vna.write(f":SOUR:POW {p}")
        time.sleep(args.wait)

        # FDAT en SVA1032X devuelve: freq_Hz_0, S21_dB_0, freq_Hz_1, S21_dB_1, ...
        data_str = vna.query(":CALC:DATA:FDAT?").strip()
        valores = [float(x) for x in data_str.split(",") if x]

        frecuencias_hz = valores[0::2]  # Pares -> Frecuencia en Hz
        s21_db = valores[1::2]          # Impares -> S21 en dB

        nombre_archivo = f"{os.path.basename(os.path.normpath(carpeta))}_{p}dbm.csv"
        ruta_csv = os.path.join(carpeta, nombre_archivo)

        with open(ruta_csv, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["Freq_MHz", "S21_dB"])
            for f_hz, mag in zip(frecuencias_hz, s21_db):
                writer.writerow([f"{f_hz / 1e6:.6f}", f"{mag:.4f}"])

        print(f"  -> Guardado: {ruta_csv} ({len(s21_db)} puntos)")

    # Devolver TG a un nivel bajo seguro al terminar
    vna.write(":SOUR:POW -20")
    vna.close()
    print(f"\nListo. Todos los CSV están en ./{carpeta}/")

if __name__ == "__main__":
    main()
