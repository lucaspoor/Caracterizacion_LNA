import time
import csv
import pyvisa

# 1. Buscar instrumentos conectados por USB
rm = pyvisa.ResourceManager("@py")
recursos = rm.list_resources()
print("Dispositivos encontrados:", recursos)

if not recursos:
    print("No se detectó el equipo. Revisa que el cable esté en el puerto USB trasero (Device).")
    raise SystemExit

direccion = next((r for r in recursos if "USB" in r), recursos[0])
print(f"Conectando a: {direccion}")

vna = rm.open_resource(direccion)
vna.timeout = 15000

print("Equipo conectado:", vna.query("*IDN?").strip())

# 2. Parámetros de tu prueba (solo -20 y -10 dBm)
nombre_lna = "LNA_prueba_5v"
potencias_tg = [-20, -10]

# Leer la lista de frecuencias
freq_str = vna.query(":SENS:FREQ:DATA?").strip()
frecuencias_hz = [float(x) for x in freq_str.split(",") if x]

# 3. Barrido automático variando el TG
for p in potencias_tg:
    print(f"Configurando TG en {p} dBm...")
    vna.write(f":SOUR:POW {p}")
    time.sleep(1.5)

    data_str = vna.query(":CALC:DATA:FDAT?").strip()
    valores = [float(x) for x in data_str.split(",") if x]

    if len(valores) == 2 * len(frecuencias_hz):
        s21_db = valores[0::2]
    else:
        s21_db = valores

    archivo = f"{nombre_lna}_{p}dbm.csv"
    with open(archivo, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Freq_MHz", "S21_dB"])
        for f_hz, mag in zip(frecuencias_hz, s21_db):
            writer.writerow([f"{f_hz / 1e6:.6f}", f"{mag:.4f}"])

    print(f"  -> Guardado: {archivo} ({len(s21_db)} puntos)")

# Devolver el TG al nivel más bajo seguro al terminar (-20 dBm)
vna.write(":SOUR:POW -20")
vna.close()
print("Prueba finalizada.")
