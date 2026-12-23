# Caracterizacion_LNA

Scripts para barrer la potencia del TG (`-20` a `-4 dBm`) en el **Siglent SVA1032X** por USB y graficar las curvas

## Requisitos previos
* Cable USB conectado al puerto **trasero (`USB Device`)** del Siglent (no el frontal).
* Instalar dependencias en un entorno virtual:
* 
  ```bash
  python -m venv .venv
  source .venv/bin/activate
  pip install pyvisa pyvisa-py pyusb matplotlib numpy
