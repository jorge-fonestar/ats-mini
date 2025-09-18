# ATS-Mini Controller

Bienvenido a ATS-Mini Controller (EA9093URE)

Esta aplicación permite controlar el ATS-Mini vía puerto serie, con una interfaz gráfica sencilla y amigable.

## Presentación

ATS-Mini Controller es una herramienta para radioaficionados y usuarios del ATS-Mini, que facilita el manejo de bandas y frecuencias, así como el envío de comandos automáticos y manuales al equipo. Incluye botones para auto-movimiento y pulsaciones únicas, además de monitoreo en tiempo real del estado del ATS.

## Requisitos y dependencias

- Python 3.8 o superior (recomendado 3.10+)
- Puertos serie disponibles en el sistema
- Dependencias Python:
  - tkinter (incluido en la mayoría de instalaciones de Python)
  - pyserial
  - pyinstaller (solo para crear el ejecutable)

Instalación de dependencias:

```
pip install pyserial pyinstaller
```

## Uso

1. Ejecuta `ats.py` con Python:
   ```
   python ats.py
   ```
2. Selecciona el puerto serie correspondiente a tu ATS-Mini.
3. Utiliza los botones para auto-movimiento o pulsaciones únicas.
4. Puedes usar las teclas ← y → para enviar comandos, y la barra espaciadora para detener el auto-movimiento.

## Compilación a ejecutable

Para crear el ejecutable con ícono personalizado:

```
python -m PyInstaller --onefile --windowed --icon=logo.ico ats.py
```

El ejecutable se generará en la carpeta `dist/`.

## Contacto y soporte

Para dudas, sugerencias o soporte, contacta a EA9093URE.

¡Gracias por usar ATS-Mini Controller!
