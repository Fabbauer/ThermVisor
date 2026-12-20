import cv2
import numpy as np
import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk


class VisorTermicoApp:
    def __init__(self, window, window_title):
        self.window = window
        self.window.title(window_title)
        self.window.geometry("950x700")
        self.window.configure(bg="#1e1e1e")

        # Variables de control de hardware
        self.indice_camara = 1
        self.cap = cv2.VideoCapture(self.indice_camara)
        self.ancho_objetivo = 640
        self.alto_objetivo = 480
        self.ultimo_frame_guardar = None

        # Coordenadas iniciales del punto fijado con el mouse
        self.mouse_x = 128
        self.mouse_y = 96

        # CONFIGURACIÓN: Paletas térmicas reordenadas según tu preferencia (Inferno por defecto)
        self.paletas = [
            ("INFERNO (Magma)", cv2.COLORMAP_INFERNO),
            ("HOT (Fuego)", cv2.COLORMAP_HOT),
            ("BONE (Escala Grises)", cv2.COLORMAP_BONE),
            ("JET (Arcoíris)", cv2.COLORMAP_JET)
        ]
        self.paleta_actual_idx = 0

        # Declaración previa de los objetos de la interfaz
        self.combo_paletas = None
        self.contenedor_video = None
        self.label_video = None

        # Crear primero la estructura visual completa
        self.crear_widgets()

        # Esperar 100ms a que Windows dibuje la ventana antes de encender la cámara
        self.window.after(100, self.actualizar_video)
        self.window.protocol("WM_DELETE_WINDOW", self.cerrar_aplicacion)

    def crear_widgets(self):
        # --- Panel Superior: Título y Controles ---
        panel_controles = tk.Frame(self.window, bg="#2d2d2d", bd=2, relief=tk.RAISED)
        panel_controles.pack(side=tk.TOP, fill=tk.X, padx=10, pady=10)

        # Selector de Paletas de Color
        tk.Label(panel_controles, text="Paleta:", font=("Arial", 10, "bold"), fg="white", bg="#2d2d2d").pack(
            side=tk.LEFT, padx=5, pady=5)
        nombres_paletas = [p[0] for p in self.paletas]
        self.combo_paletas = ttk.Combobox(panel_controles, values=nombres_paletas, state="readonly", width=22)
        self.combo_paletas.current(0)  # Inferno asignado por defecto
        self.combo_paletas.pack(side=tk.LEFT, padx=5, pady=5)
        self.combo_paletas.bind("<<ComboboxSelected>>", self.cambiar_paleta_combo)

        # Botón de Captura de Foto
        btn_foto = tk.Button(panel_controles, text="📸 Guardar Captura", command=self.guardar_foto, bg="#007acc",
                             fg="white", font=("Arial", 10, "bold"), relief=tk.FLAT, padx=10)
        btn_foto.pack(side=tk.LEFT, padx=15, pady=5)

        # Botón de Alternar Cámara
        btn_cambiar_cam = tk.Button(panel_controles, text="🔄 Cambiar Cámara", command=self.alternar_camara,
                                    bg="#4a4a4a", fg="white", font=("Arial", 10), relief=tk.FLAT, padx=5)
        btn_cambiar_cam.pack(side=tk.RIGHT, padx=10, pady=5)

        # --- Panel Central: Contenedor del Video Térmico ---
        self.contenedor_video = tk.Frame(self.window, bg="#121212")
        self.contenedor_video.pack(side=tk.TOP, fill=tk.BOTH, expand=True, padx=10, pady=5)

        self.label_video = tk.Label(self.contenedor_video, bg="#121212")
        self.label_video.pack(fill=tk.BOTH, expand=True)

        # Vincular el clic izquierdo del mouse para fijar coordenadas
        self.label_video.bind("<Button-1>", self.capturar_clic_mouse)
        self.contenedor_video.bind("<Configure>", self.al_cambiar_tamano)

    def al_cambiar_tamano(self, event):
        if event.width > 100 and event.height > 100:
            self.ancho_objetivo = event.width
            self.alto_objetivo = event.height

    def capturar_clic_mouse(self, event):
        if self.ancho_objetivo > 0 and self.alto_objetivo > 0:
            self.mouse_x = int((event.x / self.ancho_objetivo) * 256)
            self.mouse_y = int((event.y / self.alto_objetivo) * 192)
            self.mouse_x = max(0, min(self.mouse_x, 255))
            self.mouse_y = max(0, min(self.mouse_y, 191))

    def cambiar_paleta_combo(self, event):
        _ = event
        self.paleta_actual_idx = self.combo_paletas.current()

    def alternar_camara(self):
        self.cap.release()
        self.indice_camara = 0 if self.indice_camara == 1 else 1
        self.cap = cv2.VideoCapture(self.indice_camara)

    def guardar_foto(self):
        if self.ultimo_frame_guardar is not None:
            cv2.imwrite("Captura_Inspeccion_Termica.png", self.ultimo_frame_guardar)
            messagebox.showinfo("Éxito", "¡Imagen de inspección guardada correctamente!")

    def actualizar_video(self):
        ret, frame = self.cap.read()
        if ret:
            alto_original, ancho_original, _ = frame.shape

            # Recortar la mitad superior (visual)
            mitad_alto = int(alto_original / 2)
            frame_visual = frame[0:mitad_alto, 0:ancho_original]

            # Redimensionar a la resolución nativa de la cámara
            img_gris_visual = cv2.resize(cv2.cvtColor(frame_visual, cv2.COLOR_BGR2GRAY), (256, 192))

            # Encontrar coordenadas espaciales (x, y) de los puntos extremos
            (_, _, min_loc, max_loc) = cv2.minMaxLoc(img_gris_visual)

            # Extraemos el ID numérico entero de la paleta
            id_paleta_numerica = self.paletas[self.paleta_actual_idx][1]
            thermal_img = cv2.applyColorMap(img_gris_visual, id_paleta_numerica)

            # --- CORRECCIÓN DE COORDENADAS PARA TEXTO ---
            texto_max_pos = (max_loc[0] + 7, max_loc[1] - 7)
            cv2.circle(thermal_img, max_loc, 4, (0, 0, 255), -1)
            cv2.putText(thermal_img, "MAX", texto_max_pos, cv2.FONT_HERSHEY_SIMPLEX, 0.35, (0, 0, 255), 1)

            texto_min_pos = (min_loc[0] + 7, min_loc[1] - 7)
            cv2.circle(thermal_img, min_loc, 4, (255, 0, 0), -1)
            cv2.putText(thermal_img, "MIN", texto_min_pos, cv2.FONT_HERSHEY_SIMPLEX, 0.35, (255, 0, 0), 1)

            # Marcador Manual del Mouse (Verde)
            coor_mouse = (self.mouse_x, self.mouse_y)
            cv2.drawMarker(thermal_img, coor_mouse, (0, 255, 0), cv2.MARKER_CROSS, 12, 1)
            cv2.putText(thermal_img, "FIX", (self.mouse_x + 8, self.mouse_y + 12),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.35, (0, 255, 0), 1)

            self.ultimo_frame_guardar = thermal_img.copy()

            # Escalar al tamaño dinámico de la ventana
            thermal_img = cv2.resize(thermal_img, (self.ancho_objetivo, self.alto_objetivo),
                                     interpolation=cv2.INTER_LINEAR)

            # Convertir a formato compatible con Tkinter
            cv2image = cv2.cvtColor(thermal_img, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(cv2image)
            imgtk = ImageTk.PhotoImage(image=img)

            if self.label_video is not None:
                self.label_video.imgtk = imgtk
                self.label_video.configure(image=imgtk)

        # Repetir el ciclo continuamente
        self.window.after(15, self.actualizar_video)

    def cerrar_aplicacion(self):
        self.cap.release()
        self.window.destroy()


if __name__ == "__main__":
    root_window = tk.Tk()
    app = VisorTermicoApp(root_window, "Visor de Inspección de Contrastes - Mileseey TR256i")
    root_window.mainloop()
