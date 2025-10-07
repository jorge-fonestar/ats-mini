import tkinter as tk
from tkinter import ttk, messagebox
import serial
import threading
import time
import sys


from serial.tools import list_ports
BAUD_RATE = 115200

# === SELECCIÓN DE PUERTO EN VENTANA ===
def seleccionar_puerto_gui():
    puertos = list(list_ports.comports())
    if not puertos:
        messagebox.showerror("Error", "No se encontraron puertos serie disponibles. Cerrando la app.")
        sys.exit(1)
    win = tk.Tk()
    win.title("Selecciona el puerto serie")
    win.geometry("350x120")
    win.resizable(False, False)
    label = ttk.Label(win, text="Selecciona el puerto serie:")
    label.pack(pady=10)
    opciones = [f"{p.device} - {p.description}" for p in puertos]
    var = tk.StringVar(value=opciones[0])
    combo = ttk.Combobox(win, textvariable=var, values=opciones, state="readonly", width=40)
    combo.pack(pady=5)
    seleccionado = {'port': None}
    def confirmar():
        idx = combo.current()
        if idx < 0 or idx >= len(puertos):
            messagebox.showerror("Error", "Selección inválida. Cerrando la app.")
            win.destroy()
            sys.exit(1)
        seleccionado['port'] = puertos[idx].device
        win.destroy()
    btn = ttk.Button(win, text="Confirmar", command=confirmar)
    btn.pack(pady=5)
    win.mainloop()
    return seleccionado['port']

SERIAL_PORT = seleccionar_puerto_gui()

try:
    ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
    time.sleep(0.5)  # espera breve para asegurar apertura
    ser.write(b't')  # activa el monitor/log automáticamente
except Exception as e:
    messagebox.showerror("Error", f"No se pudo abrir el puerto serie: {e}")
    ser = None

# === FUNCIONES SERIE ===
def send_command(cmd: str):
    """Envía un comando por el puerto serie si está disponible"""
    if ser and ser.is_open:
        ser.write((cmd + "\n").encode("utf-8"))
        print(f">> {cmd}")
    else:
        print("⚠️ Puerto serie no abierto.")

# === LOOP DE AUTO LEFT ===
auto_left_active = False
auto_left_interval = 0.25  # Variable global para el tiempo entre comandos

def auto_left_loop():
    global auto_left_interval
    while True:
        if auto_left_active:
            send_command("r")
            time.sleep(auto_left_interval)
        else:
            time.sleep(0.1)

threading.Thread(target=auto_left_loop, daemon=True).start()

# === LOOP DE AUTO RIGHT ===
auto_right_active = False

def auto_right_loop():
    global auto_left_interval
    while True:
        if auto_right_active:
            send_command("R")
            time.sleep(auto_left_interval)
        else:
            time.sleep(0.1)

threading.Thread(target=auto_right_loop, daemon=True).start()

# === LECTURA DE ESTADO DEL ATS ===
def parsear_estado(linea):
    """Parsea la línea del monitor y extrae banda y frecuencia"""
    campos = linea.strip().split(',')
    datos = {}
    for campo in campos:
        if '=' in campo:
            k, v = campo.split('=', 1)
            datos[k.strip()] = v.strip()
    return datos

def actualizar_estado_gui():
    if ser and ser.is_open:
        try:
            # Leer todas las líneas pendientes y usar solo la última
            ultima_linea = None
            while ser.in_waiting:
                ultima_linea = ser.readline().decode(errors='ignore')
            if not ultima_linea:
                ultima_linea = ser.readline().decode(errors='ignore')
            print(f"[SERIAL] Línea recibida: {ultima_linea.strip()}")  # DEBUG
            campos = ultima_linea.strip().split(',')
            # Frecuencia base y BFO offset
            try:
                freq_base = float(campos[1]) if len(campos) > 1 else 0
                bfo_offset = float(campos[2]) if len(campos) > 2 else 0
                # Si la frecuencia base es menor a 100000, asumimos que está en kHz
                if freq_base < 100000:
                    freq_hz = freq_base * 1000
                else:
                    freq_hz = freq_base
                freq_display_hz = freq_hz + bfo_offset
                freq_display_khz = freq_display_hz / 1000
                freq_str = f"{freq_display_khz:.2f}" if freq_display_khz else '---'
            except Exception:
                freq_str = '---'
            banda = campos[4] if len(campos) > 4 else '---'
            modo = campos[5] if len(campos) > 5 else ''
            rssi = campos[10] if len(campos) > 10 else '---'
            snr = campos[11] if len(campos) > 11 else '---'
            if modo:
                lbl_banda.config(text=f"Banda: {banda} ({modo})")
            else:
                lbl_banda.config(text=f"Banda: {banda}")
            lbl_rssi.config(text=f"RSSI: {rssi}")
            lbl_snr.config(text=f"SNR: {snr}")
            lbl_freq.config(text=f"{freq_str}kHz")

            # Stop-on-x RSSI
            try:
                rssi_val = float(rssi)
                if (auto_left_active or auto_right_active) and rssi_val >= stop_rssi_value.get():
                    stop()
            except Exception:
                pass
        except Exception as e:
            lbl_banda.config(text="Banda: [error]")
            lbl_freq.config(text="[error]")
    else:
        lbl_banda.config(text="Banda: N/A")
        lbl_freq.config(text="N/A")
    # Reprograma la función cada 5 segundos
    root.after(1000, actualizar_estado_gui)

# === FUNCIONES GUI ===
def toggle_auto_left():
    global auto_left_active
    auto_left_active = not auto_left_active
    if auto_left_active:
        btn_toggle_left.config(text="<<", background="green", foreground="white")
    else:
        btn_toggle_left.config(text="<<", background="SystemButtonFace", foreground="black")

def toggle_auto_right():
    global auto_right_active
    auto_right_active = not auto_right_active
    if auto_right_active:
        btn_toggle_right.config(text=">>", background="green", foreground="white")
    else:
        btn_toggle_right.config(text=">>", background="SystemButtonFace", foreground="black")

def actualizar_intervalo(val):
    global auto_left_interval
    auto_left_interval = float(val)
    lbl_vel.config(text=f"Velocidad: {float(val):.2f} seg")

def on_key(event):
    stop()
    if event.keysym == "Left":
        send_command("r")
    elif event.keysym == "Right":
        send_command("R")



# === GUI ===
root = tk.Tk()
root.title("ATS Controller (EA9093URE)")

frame = ttk.Frame(root, padding=20)
frame.grid()


# Etiquetas de estado
lbl_banda = ttk.Label(frame, text="Banda: ---", font=("Arial", 14))
lbl_banda.grid(row=0, column=0, pady=5)
lbl_freq = ttk.Label(frame, text="---", font=("Arial", 25))
lbl_freq.grid(row=1, column=0, pady=5)

# Frame para RSSI y SNR
frame_RS = ttk.Frame(frame)
frame_RS.grid(row=2, column=0, pady=5)
lbl_rssi = ttk.Label(frame_RS, text="RSSI: ---", font=("Arial", 8))
lbl_rssi.grid(row=0, column=0, pady=2)
lbl_snr = ttk.Label(frame_RS, text="SNR: ---", font=("Arial", 8))
lbl_snr.grid(row=0, column=1, pady=2)

# Control para stop-on-x RSSI
stop_rssi_value = tk.DoubleVar(value=50)

def actualizar_stop_rssi(val):
    stop_rssi_value.set(float(val))
    lbl_stop_rssi_val.config(text=f"Stop RSSI: {float(val):.0f}")

# Barra Stop-on RSSI
slider_stop_rssi = ttk.Scale(frame, from_=0, to=100, value=stop_rssi_value.get(), command=actualizar_stop_rssi, orient="horizontal", length=150)
slider_stop_rssi.grid(row=4, column=0, padx=10, pady=0)
lbl_stop_rssi_val = ttk.Label(frame, text=f"Stop RSSI: {stop_rssi_value.get():.0f}", font=("Arial", 10))
lbl_stop_rssi_val.grid(row=3, column=0, pady=(0,10))


# Barra Velocidad
slider = ttk.Scale(frame, from_=1.0, to=0.1, value=0.25, command=actualizar_intervalo, orient="horizontal", length=150)
slider.grid(row=6, column=0, padx=10, pady=0)
slider.set(0.25)
lbl_vel = ttk.Label(frame, text=f"Velocidad: {slider.get():.2f} seg", font=("Arial", 10))
lbl_vel.grid(row=5, column=0, padx=10, pady=(0,10))


# Botones
def single_left_action():
    stop()
    send_command("r")

def single_right_action():
    stop()
    send_command("R")

def stop():
    global auto_left_active, auto_right_active
    auto_left_active = False
    auto_right_active = False
    btn_toggle_left.config(text="<<", background="SystemButtonFace", foreground="black")
    btn_toggle_right.config(text=">>", background="SystemButtonFace", foreground="black")

# Frame común con los 5 botones
frame_botones = ttk.Frame(frame)
frame_botones.grid(row=7, column=0, columnspan=1, pady=10, sticky="ew")
frame_botones.columnconfigure(0, weight=1)
frame_botones.columnconfigure(1, weight=1)
frame_botones.columnconfigure(2, weight=1)
frame_botones.columnconfigure(3, weight=1)
frame_botones.columnconfigure(4, weight=1)

btn_width = 4
btn_toggle_left = tk.Button(frame_botones, text="<<", command=toggle_auto_left, width=btn_width)
btn_toggle_left.grid(row=1, column=0, padx=2, sticky="ew")
btn_single_left = tk.Button(frame_botones, text="<", command=single_left_action, width=btn_width)
btn_single_left.grid(row=1, column=1, padx=2, sticky="ew")
btn_toggle_right = tk.Button(frame_botones, text="||", command=stop, width=btn_width)
btn_toggle_right.grid(row=1, column=2, padx=2, sticky="ew")
btn_single_right = tk.Button(frame_botones, text=">", command=single_right_action, width=btn_width)
btn_single_right.grid(row=1, column=3, padx=2, sticky="ew")
btn_toggle_right = tk.Button(frame_botones, text=">>", command=toggle_auto_right, width=btn_width)
btn_toggle_right.grid(row=1, column=4, padx=2, sticky="ew")


# --- MEMORIAS ATS ---
# Frame para memorias
frame_memorias = ttk.Frame(frame)
frame_memorias.grid(row=8, column=0, pady=15, sticky="ew")

# Lista de 99 memorias (inicialmente vacías)
memorias = [f"Memoria {i+1}: ---" for i in range(99)]
memoria_var = tk.StringVar(value=memorias[0])
combo_memorias = ttk.Combobox(frame_memorias, textvariable=memoria_var, values=memorias, state="readonly", width=40)
combo_memorias.grid(row=0, column=0, columnspan=3, padx=5, pady=5, sticky="ew")

# --- ACTUALIZAR MEMORIAS DESDE ATS ---
def actualizar_memorias_desde_ats():
    if not ser or not ser.is_open:
        return
    send_command("$")
    time.sleep(0.3)  # Espera breve para recibir datos
    lines = []
    while ser.in_waiting:
        linea = ser.readline().decode(errors='ignore').strip()
        if linea:
            lines.append(linea)
    # Ordenar las líneas por número de memoria
    memorias_dict = {}
    for linea in lines:
        partes = linea.split(',')
        if len(partes) >= 4:
            try:
                num = int(partes[0].replace('#',''))
            except:
                continue
            memorias_dict[num] = partes
    nuevas_memorias = []
    for i in range(1, 100):
        if i in memorias_dict:
            partes = memorias_dict[i]
            banda = partes[1]
            freq = partes[2]
            modo = partes[3]
            try:
                freq_mhz = float(freq)/1000000 if float(freq) > 100000 else float(freq)/1000
                freq_str = f"{freq_mhz:.3f} MHz" if float(freq) > 100000 else f"{freq_mhz:.1f} kHz"
            except:
                freq_str = freq
            nuevas_memorias.append(f"Memoria {i:02d}: {banda} ({modo}) - {freq_str}")
        else:
            nuevas_memorias.append(f"Memoria {i:02d}: ---")
    combo_memorias["values"] = nuevas_memorias
    memoria_var.set(nuevas_memorias[0])


# Funciones de botones
def cargar_memoria():
    idx = combo_memorias.current()
    send_command(f"${idx+1:02d}")  # Comando para mostrar memoria
    time.sleep(0.2)
    actualizar_estado_gui()

def grabar_memoria():
    idx = combo_memorias.current()
    banda = lbl_banda.cget("text").replace("Banda: ","").split(" (")[0]
    freq = lbl_freq.cget("text").replace("kHz","").strip()
    modo = lbl_banda.cget("text").split("(")[-1].replace(")","") if "(" in lbl_banda.cget("text") else "FM"
    try:
        freq_hz = int(float(freq)*1000)
    except:
        freq_hz = 0
    cmd = f"#{idx+1:02d},{banda},{freq_hz},{modo}"
    send_command(cmd)
    time.sleep(0.2)
    actualizar_memorias_desde_ats()
    actualizar_estado_gui()

def borrar_memoria():
    idx = combo_memorias.current()
    cmd = f"#{idx+1:02d},---,0,---"
    send_command(cmd)
    time.sleep(0.2)
    actualizar_memorias_desde_ats()

# Botones
btn_cargar = ttk.Button(frame_memorias, text="Cargar", command=cargar_memoria)
btn_cargar.grid(row=1, column=0, padx=5, pady=5, sticky="ew")
btn_grabar = ttk.Button(frame_memorias, text="Grabar", command=grabar_memoria)
btn_grabar.grid(row=1, column=1, padx=5, pady=5, sticky="ew")
btn_borrar = ttk.Button(frame_memorias, text="Borrar", command=borrar_memoria)
btn_borrar.grid(row=1, column=2, padx=5, pady=5, sticky="ew")




# Vincular teclas
root.bind("<KeyPress>", on_key)

# Inicia el monitoreo periódico
actualizar_estado_gui()

# Actualiza las memorias al iniciar
actualizar_memorias_desde_ats()

root.mainloop()