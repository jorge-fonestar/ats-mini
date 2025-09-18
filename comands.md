# Comandos por Puerto Serie (ATS-Mini)

## Parámetros Serial
- **Baud rate**: 115200 8N1 (también funciona 9600 8N1)

---

## Comandos Básicos

| Comando | Acción |
|---------|--------|
| `R`     | Girar encoder ↑ (subir frecuencia / menú arriba) |
| `r`     | Girar encoder ↓ (bajar frecuencia / menú abajo) |
| `e`     | Pulsación breve encoder |
| `V`     | Subir volumen |
| `v`     | Bajar volumen |
| `B`     | Siguiente banda |
| `b`     | Banda anterior |
| `M`     | Siguiente modo (FM/AM/USB/LSB) |
| `m`     | Modo anterior |
| `S`     | Aumentar paso de sintonía |
| `s`     | Disminuir paso de sintonía |
| `W`     | Aumentar ancho de banda |
| `w`     | Disminuir ancho de banda |
| `A`     | Subir AGC/Atenuador |
| `a`     | Bajar AGC/Atenuador |
| `L`     | Aumentar brillo |
| `l`     | Bajar brillo |
| `I`     | Calibración ↑ |
| `i`     | Calibración ↓ |
| `O`     | Activar modo Sleep |
| `o`     | Desactivar modo Sleep |
| `t`     | Toggle log/monitor serie |
| `C`     | Captura de pantalla (BMP en HEX por serie) |
| `$`     | Mostrar memorias guardadas |
| `#`     | Guardar memoria (ej: `#01,VHF,107900000,FM`) |
| `T`     | Abrir editor de tema |
| `@`     | Mostrar tema actual |
| `!`     | Establecer tema por valores HEX |

---

## Datos en Modo Monitor (Log)

Cuando está activo (`t`), envía en serie:

1. **APP_VERSION** – Versión firmware  
2. **currentFrequency** – Frecuencia actual  
3. **currentBFO** – Frecuencia BFO (SSB)  
4. **bandCal** – Calibración banda/BFO  
5. **bandName** – Nombre de banda  
6. **currentMode** – Modulación actual  
7. **currentStepIdx** – Paso de sintonía  
8. **bandwidthIdx** – Índice de ancho de banda  
9. **agcIdx** – AGC/atenuador  
10. **volume** – Volumen (0–63, 0=mute)  
11. **remoteRssi** – Nivel de señal (RSSI)  
12. **remoteSnr** – Relación señal/ruido  
13. **tuningCapacitor** – Valor capacitor antena (0–6143)  
14. **remoteVoltage** – Voltaje ADC (fórmula: `V = valor × 1.702 / 1000`)  
15. **remoteSeqnum** – Número de secuencia (0–255)  

---
