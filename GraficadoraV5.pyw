import numpy as np
import matplotlib
# Choose a backend before importing `pyplot`. Try to use TkAgg if tkinter is available,
# otherwise fall back to a non-GUI backend so the module imports don't fail in headless
# or missing-tk environments.
try:
    import tkinter as _tk
    matplotlib.use('TkAgg')
    HAVE_TK = True
except Exception:
    HAVE_TK = False
    matplotlib.use('Agg')

import matplotlib.pyplot as plt

# Import tkinter names only if available; otherwise set placeholders so the
# rest of the module can give a friendly error later.
if HAVE_TK:
    from tkinter import Tk, Entry, Label, Button, Frame
else:
    Tk = Entry = Label = Button = Frame = None

# Delay importing FigureCanvasTkAgg until runtime to avoid static import resolution issues in some environments

# Definimos señales
def triangulo(t, ancho=2):
    return np.maximum(1 - np.abs(t / (ancho / 2)), 0)

def escalon(t):
    return np.where(t < 0, 0, 1)

def cajon(t, ancho=1):
    return np.where(np.abs(t) < (ancho / 2), 1, 0)

# Vector de tiempo global
t = np.linspace(-10, 10, 1000)

# --- Función para graficar ---
def graficar(y, titulo="Señal"):
    fig, ax = plt.subplots(figsize=(6, 3))
    ax.plot(t, y)
    ax.set_title(titulo)
    ax.set_xlabel("t")
    ax.set_ylabel("Amplitud")

    # Auto-ajustar límites X según donde y != 0
    indices = np.where(y != 0)[0]
    if len(indices) > 0:
        xmin, xmax = t[indices[0]], t[indices[-1]]
        margen = (xmax - xmin) * 0.1
    else:
        xmin, xmax = t[0], t[-1]
        margen = 1
    ax.set_xlim(xmin - margen, xmax + margen)
    ax.set_ylim(min(y) - 0.1, max(y) + 0.1)

    ax.grid(True)
    fig.tight_layout()
    return fig

# --- Interfaz Tkinter ---
root = Tk()
root.title("Graficador de señales")

label = Label(root, text="Funciones: triangulo, escalon, cajon\n"
                         "Escribe la fórmula (ej: cajon(t*2-2, 4)):")
label.pack()

entrada = Entry(root, width=40)
entrada.pack()

# Label de error
error_label = Label(root, text="", fg="red")
error_label.pack()

canvas_widget = None

def actualizar_grafico(event=None):
    global canvas_widget
    error_label.config(text="")  # limpiar error viejo
    
    formula = entrada.get().strip()
    if not formula:
        return
    
    try:
        # Ejecutar la fórmula con variables seguras
        y = eval(formula, {"np": np, "t": t, "triangulo": triangulo, "escalon": escalon, "cajon": cajon})
        fig = graficar(y, titulo=formula)
        
        if canvas_widget:
            canvas_widget.get_tk_widget().destroy()

        # Import FigureCanvasTkAgg at runtime to avoid static import errors in some editors/environments
        try:
            from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        except Exception as imp_e:
            error_label.config(text=f"⚠ Backend TkAgg no disponible: {imp_e}")
            return

        canvas = FigureCanvasTkAgg(fig, master=root)
        canvas.draw()
        canvas.get_tk_widget().pack()
        canvas_widget = canvas

    except Exception as e:
        error_label.config(text=f"⚠ Error en la fórmula: {e}")

# --- Función para insertar texto en la entrada ---
def insertar_texto(txt):
    entrada.insert("end", txt)

# Botones de funciones
frame_botones = Frame(root)
frame_botones.pack()

Button(frame_botones, text="triangulo()", command=lambda: insertar_texto("triangulo(t)")).pack(side="left", padx=5)
Button(frame_botones, text="escalon()", command=lambda: insertar_texto("escalon(t)")).pack(side="left", padx=5)
Button(frame_botones, text="cajon()", command=lambda: insertar_texto("cajon(t, 1)")).pack(side="left", padx=5)

# Botones para borrar y graficar en la misma línea
frame_acciones = Frame(root)
frame_acciones.pack()

btn_borrar = Button(frame_acciones, text="Borrar", command=lambda: entrada.delete(0, "end"))
btn_borrar.pack(side="left", padx=5)

btn = Button(frame_acciones, text="Graficar", command=actualizar_grafico)
btn.pack(side="left", padx=5)

# Ejecutar con Enter
entrada.bind("<Return>", actualizar_grafico)

root.mainloop()
