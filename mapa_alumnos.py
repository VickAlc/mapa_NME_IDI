"""
Aplicacion de escritorio: Mapa Curricular de alumnos.
Ingenieria en Diseno Industrial en Competencias Profesionales.

Requisitos:
    pip install customtkinter

Ejecutar:
    python mapa_alumnos.py
"""

import io
import tkinter as tk
from tkinter import messagebox, ttk
from datetime import datetime
import customtkinter as ctk
import sqlite3

# OpenCV y Pillow para la captura y visualizacion de fotos.
# Si no estan instalados, las pantallas relacionadas mostraran un aviso
# en lugar de bloquear el resto de la aplicacion.
try:
    import cv2  # type: ignore
    from PIL import Image, ImageTk  # type: ignore
    _CAMARA_DISPONIBLE = True
except ImportError:
    cv2 = None  # type: ignore
    Image = None  # type: ignore
    ImageTk = None  # type: ignore
    _CAMARA_DISPONIBLE = False

import database as db
from curriculum import (
    CURRICULUM,
    CICLO_ESTADOS,
    ESTADO_COLOR,
    ESTADO_NOMBRE,
    ESTADO_NO_CURSADA,
    ESTADO_APROBADA,
    ESTADO_REPROBADA,
    ESTADO_PENDIENTE,
    todos_los_ids,
)

# -------- Configuracion visual global --------
ctk.set_appearance_mode("Light")
ctk.set_default_color_theme("blue")

FUENTE_TITULO  = ("Segoe UI", 16, "bold")
FUENTE_SUBT    = ("Segoe UI", 11, "bold")
FUENTE_CELDA   = ("Segoe UI", 9,  "bold")
FUENTE_ETQ     = ("Segoe UI", 10)
FUENTE_ESTADIA = ("Segoe UI", 12, "bold")

CELDA_ANCHO = 135
CELDA_ALTO  = 80
ESTADIA_ANCHO = 55
ESTADIA_ALTO_TOTAL = (CELDA_ALTO + 4) * 7  # alineado con 7 filas + padding vertical

COLOR_BORDE = "#333333"


# ============================================================
# Widget: celda de materia clicable
# ============================================================
class CeldaMateria(ctk.CTkFrame):
    """Celda rectangular que representa una materia. Cambia de color al hacer clic."""

    def __init__(self, master, materia_id, nombre, on_change, estado=ESTADO_NO_CURSADA, **kwargs):
        super().__init__(
            master,
            width=CELDA_ANCHO,
            height=CELDA_ALTO,
            corner_radius=4,
            border_width=1,
            border_color=COLOR_BORDE,
            fg_color=ESTADO_COLOR[estado][0],
            **kwargs,
        )
        self.grid_propagate(False)
        self.pack_propagate(False)

        self.materia_id = materia_id
        self.nombre = nombre
        self.estado = estado
        self.on_change = on_change

        self.label = ctk.CTkLabel(
            self,
            text=nombre,
            font=FUENTE_CELDA,
            text_color=ESTADO_COLOR[estado][1],
            wraplength=CELDA_ANCHO - 10,
            justify="center",
        )
        self.label.place(relx=0.5, rely=0.5, anchor="center")

        self.bind("<Button-1>", self._click_avanzar)
        self.label.bind("<Button-1>", self._click_avanzar)
        self.bind("<Button-3>", self._click_reset)
        self.label.bind("<Button-3>", self._click_reset)

    def _click_avanzar(self, _event=None):
        if self.on_change is None:
            return
        idx = CICLO_ESTADOS.index(self.estado) if self.estado in CICLO_ESTADOS else 0
        nuevo = CICLO_ESTADOS[(idx + 1) % len(CICLO_ESTADOS)]
        self.set_estado(nuevo)
        self.on_change(self.materia_id, nuevo)

    def _click_reset(self, _event=None):
        if self.on_change is None:
            return
        self.set_estado(ESTADO_NO_CURSADA)
        self.on_change(self.materia_id, ESTADO_NO_CURSADA)

    def set_estado(self, estado):
        self.estado = estado
        bg, fg = ESTADO_COLOR[estado]
        self.configure(fg_color=bg)
        self.label.configure(text_color=fg)

    def set_interactivo(self, interactivo):
        color = ESTADO_COLOR[self.estado][0] if interactivo else "#E8E8E8"
        self.configure(fg_color=color)


# ============================================================
# Widget: celda vertical (Estadia)
# ============================================================
class CeldaEstadia(ctk.CTkFrame):
    """Celda alargada vertical que representa la Estadia con texto rotado."""

    def __init__(self, master, materia_id, titulo, leyenda, on_change,
                 estado=ESTADO_NO_CURSADA, altura=ESTADIA_ALTO_TOTAL, **kwargs):
        super().__init__(
            master,
            width=ESTADIA_ANCHO,
            height=altura,
            corner_radius=4,
            border_width=1,
            border_color=COLOR_BORDE,
            fg_color=ESTADO_COLOR[estado][0],
            **kwargs,
        )
        self.grid_propagate(False)
        self.pack_propagate(False)

        self.materia_id = materia_id
        self.titulo = titulo
        self.leyenda = leyenda
        self.estado = estado
        self.on_change = on_change
        self.altura = altura

        self.canvas = tk.Canvas(
            self,
            width=ESTADIA_ANCHO - 2,
            height=altura - 2,
            highlightthickness=0,
            bd=0,
            bg=ESTADO_COLOR[estado][0],
        )
        self.canvas.place(relx=0.5, rely=0.5, anchor="center")

        self._dibujar_texto()

        self.canvas.bind("<Button-1>", self._click_avanzar)
        self.canvas.bind("<Button-3>", self._click_reset)
        self.bind("<Button-1>", self._click_avanzar)
        self.bind("<Button-3>", self._click_reset)

    def _dibujar_texto(self):
        self.canvas.delete("all")
        bg, fg = ESTADO_COLOR[self.estado]
        self.canvas.configure(bg=bg)
        ancho = int(self.canvas.cget("width"))
        alto = int(self.canvas.cget("height"))

        self.canvas.create_text(
            ancho / 2, alto * 0.14,
            text=self.titulo,
            fill=fg,
            font=FUENTE_ESTADIA,
            angle=90,
            anchor="center",
        )
        self.canvas.create_text(
            ancho / 2, alto * 0.6,
            text=self.leyenda,
            fill=fg,
            font=("Segoe UI", 10, "bold"),
            angle=90,
            anchor="center",
            width=alto * 0.75,
        )

    def _click_avanzar(self, _event=None):
        if self.on_change is None:
            return
        idx = CICLO_ESTADOS.index(self.estado) if self.estado in CICLO_ESTADOS else 0
        nuevo = CICLO_ESTADOS[(idx + 1) % len(CICLO_ESTADOS)]
        self.set_estado(nuevo)
        self.on_change(self.materia_id, nuevo)

    def _click_reset(self, _event=None):
        if self.on_change is None:
            return
        self.set_estado(ESTADO_NO_CURSADA)
        self.on_change(self.materia_id, ESTADO_NO_CURSADA)

    def set_estado(self, estado):
        self.estado = estado
        bg, _ = ESTADO_COLOR[estado]
        self.configure(fg_color=bg)
        self._dibujar_texto()

    def set_interactivo(self, interactivo):
        if interactivo:
            bg = ESTADO_COLOR[self.estado][0]
        else:
            bg = "#E8E8E8"
        self.configure(fg_color=bg)
        self.canvas.configure(bg=bg)


# ============================================================
# Ventana: Registrar alumno
# ============================================================
class DialogoRegistro(ctk.CTkToplevel):
    def __init__(self, master):
        super().__init__(master)
        self.title("Registrar alumno")
        self.geometry("400x220")
        self.resizable(False, False)
        self.grab_set()
        self.resultado = None

        ctk.CTkLabel(self, text="Registrar nuevo alumno", font=FUENTE_TITULO).pack(pady=(15, 10))

        frame = ctk.CTkFrame(self, fg_color="transparent")
        frame.pack(padx=20, pady=5, fill="x")

        ctk.CTkLabel(frame, text="Matricula:", anchor="w").grid(row=0, column=0, sticky="w", pady=5)
        self.ent_matricula = ctk.CTkEntry(frame, width=220)
        self.ent_matricula.grid(row=0, column=1, pady=5, padx=(10, 0))

        ctk.CTkLabel(frame, text="Nombre:", anchor="w").grid(row=1, column=0, sticky="w", pady=5)
        self.ent_nombre = ctk.CTkEntry(frame, width=220)
        self.ent_nombre.grid(row=1, column=1, pady=5, padx=(10, 0))

        botones = ctk.CTkFrame(self, fg_color="transparent")
        botones.pack(pady=15)
        ctk.CTkButton(botones, text="Cancelar", width=110, fg_color="#9a9a9a",
                      hover_color="#7a7a7a", command=self._cancelar).pack(side="left", padx=10)
        ctk.CTkButton(botones, text="Registrar", width=110, command=self._aceptar).pack(side="left", padx=10)

        self.ent_matricula.focus()
        self.bind("<Return>", lambda e: self._aceptar())

    def _aceptar(self):
        mat = self.ent_matricula.get().strip()
        nom = self.ent_nombre.get().strip()
        if not mat or not nom:
            messagebox.showwarning("Datos incompletos", "Debes ingresar matricula y nombre.", parent=self)
            return
        self.resultado = (mat, nom)
        self.destroy()

    def _cancelar(self):
        self.resultado = None
        self.destroy()


class DialogoSeleccionAlumno(ctk.CTkToplevel):
    def __init__(self, master, alumnos, titulo="Seleccionar alumno"):
        super().__init__(master)
        self.title(titulo)
        self.geometry("420x360")
        self.resizable(False, False)
        self.grab_set()
        self.seleccion = None

        ctk.CTkLabel(self, text=titulo, font=FUENTE_TITULO).pack(pady=(12, 6))

        contenedor = ctk.CTkScrollableFrame(self, width=380, height=230)
        contenedor.pack(padx=15, pady=5, fill="both", expand=True)

        self._var = tk.StringVar(value="")
        if not alumnos:
            ctk.CTkLabel(contenedor, text="(Sin alumnos registrados)").pack(pady=20)
        else:
            for mat, nom in alumnos:
                ctk.CTkRadioButton(
                    contenedor,
                    text="{}   -   {}".format(mat, nom),
                    variable=self._var,
                    value=mat,
                ).pack(anchor="w", pady=2, padx=5)

        botones = ctk.CTkFrame(self, fg_color="transparent")
        botones.pack(pady=10)
        ctk.CTkButton(botones, text="Cancelar", width=110, fg_color="#9a9a9a",
                      hover_color="#7a7a7a", command=self._cancelar).pack(side="left", padx=10)
        ctk.CTkButton(botones, text="Aceptar", width=110, command=self._aceptar).pack(side="left", padx=10)

    def _aceptar(self):
        val = self._var.get()
        if not val:
            messagebox.showwarning("Sin seleccion", "Selecciona un alumno.", parent=self)
            return
        self.seleccion = val
        self.destroy()

    def _cancelar(self):
        self.seleccion = None
        self.destroy()


# ============================================================
# Ventana: Captura de foto con la camara web
# ============================================================
class DialogoCapturaFoto(ctk.CTkToplevel):
    """Muestra la imagen en vivo de la camara y permite capturar una foto."""

    ANCHO_PREVIEW = 480
    ALTO_PREVIEW = 360
    CALIDAD_JPEG = 85

    def __init__(self, master):
        super().__init__(master)
        self.title("Tomar fotografia")
        self.geometry("520x500")
        self.resizable(False, False)
        self.grab_set()
        self.foto_bytes = None  # bytes JPEG si el usuario capturo

        ctk.CTkLabel(self, text="Tomar fotografia", font=FUENTE_TITULO).pack(pady=(12, 4))
        self.lbl_estado = ctk.CTkLabel(
            self, text="Iniciando camara...", font=FUENTE_ETQ, text_color="#555555",
        )
        self.lbl_estado.pack(pady=(0, 6))

        # Canvas/Label que muestra el preview
        self.preview = tk.Label(
            self,
            width=self.ANCHO_PREVIEW, height=self.ALTO_PREVIEW,
            bg="#222222",
        )
        self.preview.pack(padx=15, pady=4)

        # Botonera
        botones = ctk.CTkFrame(self, fg_color="transparent")
        botones.pack(pady=10)
        self.btn_capturar = ctk.CTkButton(
            botones, text="Capturar", width=120,
            fg_color="#2FA84F", hover_color="#27873F",
            command=self._capturar,
        )
        self.btn_capturar.pack(side="left", padx=8)
        ctk.CTkButton(
            botones, text="Cancelar", width=120,
            fg_color="#9a9a9a", hover_color="#7a7a7a",
            command=self._cancelar,
        ).pack(side="left", padx=8)

        self._cap = None
        self._frame_actual = None  # ultimo frame BGR (numpy array)
        self._foto_tk = None  # referencia para evitar GC
        self._cerrando = False

        # Si OpenCV no esta disponible, avisamos y cerramos.
        if not _CAMARA_DISPONIBLE:
            self.lbl_estado.configure(
                text="OpenCV no esta instalado. Instala los requerimientos.",
                text_color="#C0392B",
            )
            self.btn_capturar.configure(state="disabled")
            return

        self.protocol("WM_DELETE_WINDOW", self._cancelar)
        # Iniciar la camara despues de que la ventana este visible
        self.after(50, self._iniciar_camara)

    def _iniciar_camara(self):
        # CAP_DSHOW da menos lag en Windows
        try:
            backend = getattr(cv2, "CAP_DSHOW", 0)
            self._cap = cv2.VideoCapture(0, backend)
        except Exception:
            self._cap = cv2.VideoCapture(0)

        if not self._cap or not self._cap.isOpened():
            self.lbl_estado.configure(
                text="No se detecto camara web.", text_color="#C0392B",
            )
            self.btn_capturar.configure(state="disabled")
            return

        # Resolucion estandar
        self._cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        self._cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        self.lbl_estado.configure(
            text="Encuadra al alumno y presiona Capturar.", text_color="#1F3A68",
        )
        self._loop_preview()

    def _loop_preview(self):
        if self._cerrando or self._cap is None:
            return
        ok, frame = self._cap.read()
        if ok:
            self._frame_actual = frame
            # BGR -> RGB
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(rgb)
            img.thumbnail((self.ANCHO_PREVIEW, self.ALTO_PREVIEW))
            self._foto_tk = ImageTk.PhotoImage(img)
            self.preview.configure(image=self._foto_tk)
        # ~25 FPS
        self.after(40, self._loop_preview)

    def _capturar(self):
        if self._frame_actual is None:
            messagebox.showwarning("Sin imagen",
                                   "Aun no hay imagen disponible de la camara.",
                                   parent=self)
            return
        # Codificar a JPEG para almacenamiento eficiente
        ok, buf = cv2.imencode(
            ".jpg", self._frame_actual,
            [int(cv2.IMWRITE_JPEG_QUALITY), self.CALIDAD_JPEG],
        )
        if not ok:
            messagebox.showerror("Error",
                                 "No se pudo codificar la imagen.", parent=self)
            return
        self.foto_bytes = bytes(buf)
        self._terminar()

    def _cancelar(self):
        self.foto_bytes = None
        self._terminar()

    def _terminar(self):
        self._cerrando = True
        try:
            if self._cap is not None:
                self._cap.release()
        except Exception:
            pass
        self._cap = None
        try:
            self.destroy()
        except tk.TclError:
            pass


# ============================================================
# Ventana: Datos del alumno (telefonos, seguro social, foto)
# ============================================================
class DialogoDatos(ctk.CTkToplevel):
    """Captura los datos personales del alumno y administra su foto."""

    THUMB_W = 160
    THUMB_H = 200

    def __init__(self, master, matricula, nombre_alumno, alumno_data):
        super().__init__(master)
        self.matricula = matricula
        self.title("Datos del alumno")
        self.geometry("620x440")
        self.resizable(False, False)
        self.grab_set()
        self._foto_tk = None

        # Prioridad: la carpeta fotos/<matricula>.{jpg,jpeg,png} tiene
        # preferencia sobre la foto guardada en la base de datos. Asi, si
        # el docente coloca un archivo nuevo en la carpeta, se reflejara
        # automaticamente sin tener que tomar la foto otra vez.
        foto_carpeta = db.obtener_foto_desde_carpeta(matricula)
        if foto_carpeta is not None:
            self._foto_actual_bytes = foto_carpeta
            self._foto_origen = "carpeta"
        elif alumno_data.get("foto"):
            self._foto_actual_bytes = alumno_data.get("foto")
            self._foto_origen = "camara"
        else:
            self._foto_actual_bytes = None
            self._foto_origen = "ninguna"

        cab = ctk.CTkFrame(self, fg_color="transparent")
        cab.pack(fill="x", padx=15, pady=(12, 4))
        ctk.CTkLabel(cab, text="Datos del alumno", font=FUENTE_TITULO).pack(side="left")
        ctk.CTkLabel(
            cab, text="{} ({})".format(nombre_alumno or "", matricula),
            font=FUENTE_SUBT,
        ).pack(side="right")

        cuerpo = ctk.CTkFrame(self, fg_color="transparent")
        cuerpo.pack(fill="both", expand=True, padx=15, pady=4)

        # ---- Lado izquierdo: formulario ----
        form = ctk.CTkFrame(cuerpo, fg_color="transparent")
        form.pack(side="left", fill="both", expand=True, padx=(0, 10))

        ctk.CTkLabel(form, text="Numero de inscripcion:", font=FUENTE_SUBT).grid(
            row=0, column=0, sticky="w", pady=4)
        num_insc = db.calcular_numero_inscripcion(matricula)
        if num_insc is not None:
            texto_insc = str(num_insc)
        else:
            texto_insc = "No disponible"
        self.lbl_inscripcion = ctk.CTkLabel(
            form, text=texto_insc,
            font=("Segoe UI", 12, "bold"), text_color="#1F3A68",
        )
        self.lbl_inscripcion.grid(row=0, column=1, sticky="w", pady=4, padx=(8, 0))
        ctk.CTkLabel(
            form,
            text="(calculado a partir de la matricula y la fecha actual)",
            font=("Segoe UI", 9), text_color="#777777",
        ).grid(row=1, column=0, columnspan=2, sticky="w", pady=(0, 8))

        ctk.CTkLabel(form, text="Telefono del alumno:", font=FUENTE_SUBT).grid(
            row=2, column=0, sticky="w", pady=4)
        self.ent_tel_alumno = ctk.CTkEntry(form, width=240, font=FUENTE_ETQ)
        self.ent_tel_alumno.grid(row=3, column=0, columnspan=2, sticky="we", pady=(0, 6))
        self.ent_tel_alumno.insert(0, alumno_data.get("telefono_alumno", "") or "")

        ctk.CTkLabel(form, text="Telefono de un familiar:", font=FUENTE_SUBT).grid(
            row=4, column=0, sticky="w", pady=4)
        self.ent_tel_familiar = ctk.CTkEntry(form, width=240, font=FUENTE_ETQ)
        self.ent_tel_familiar.grid(row=5, column=0, columnspan=2, sticky="we", pady=(0, 6))
        self.ent_tel_familiar.insert(0, alumno_data.get("telefono_familiar", "") or "")

        ctk.CTkLabel(form, text="Numero de Seguro Social:", font=FUENTE_SUBT).grid(
            row=6, column=0, sticky="w", pady=4)
        self.ent_nss = ctk.CTkEntry(form, width=240, font=FUENTE_ETQ)
        self.ent_nss.grid(row=7, column=0, columnspan=2, sticky="we", pady=(0, 6))
        self.ent_nss.insert(0, alumno_data.get("seguro_social", "") or "")

        # ---- Lado derecho: foto ----
        foto_panel = ctk.CTkFrame(cuerpo, fg_color="transparent", width=200)
        foto_panel.pack(side="right", fill="y")
        foto_panel.pack_propagate(False)

        ctk.CTkLabel(foto_panel, text="Fotografia", font=FUENTE_SUBT).pack(pady=(0, 4))

        self.lbl_foto = tk.Label(
            foto_panel, width=self.THUMB_W, height=self.THUMB_H,
            bg="#E0E0E0", text="(sin foto)", fg="#777777",
            font=("Segoe UI", 10),
        )
        self.lbl_foto.pack(pady=4)

        # Etiqueta que indica de donde proviene la foto
        self.lbl_origen = ctk.CTkLabel(
            foto_panel, text="", font=("Segoe UI", 9),
            text_color="#555555", wraplength=180, justify="center",
        )
        self.lbl_origen.pack(pady=(0, 2))

        ctk.CTkButton(
            foto_panel, text="Tomar foto", width=160,
            fg_color="#2F6FA8", hover_color="#245683",
            command=self._tomar_foto,
        ).pack(pady=(8, 4))
        ctk.CTkButton(
            foto_panel, text="Eliminar foto", width=160,
            fg_color="#C0392B", hover_color="#962D22",
            command=self._eliminar_foto,
        ).pack(pady=2)

        self._render_foto()

        # ---- Botones de cierre ----
        botones = ctk.CTkFrame(self, fg_color="transparent")
        botones.pack(fill="x", padx=15, pady=(4, 12))
        ctk.CTkButton(botones, text="Cancelar", width=110, fg_color="#9a9a9a",
                      hover_color="#7a7a7a", command=self.destroy).pack(side="right", padx=4)
        ctk.CTkButton(botones, text="Guardar", width=110,
                      command=self._guardar).pack(side="right", padx=4)

    def _render_foto(self):
        """Pinta la foto actual (o el placeholder) en el label y actualiza
        el indicador de procedencia."""
        if self._foto_actual_bytes and _CAMARA_DISPONIBLE:
            try:
                img = Image.open(io.BytesIO(self._foto_actual_bytes))
                img.thumbnail((self.THUMB_W, self.THUMB_H))
                self._foto_tk = ImageTk.PhotoImage(img)
                self.lbl_foto.configure(image=self._foto_tk, text="",
                                        width=self.THUMB_W, height=self.THUMB_H)
                self._actualizar_origen()
                return
            except Exception:
                pass
        # Placeholder
        self._foto_tk = None
        self.lbl_foto.configure(image="", text="(sin foto)",
                                width=self.THUMB_W, height=self.THUMB_H)
        self._actualizar_origen()

    def _actualizar_origen(self):
        if not self._foto_actual_bytes:
            self.lbl_origen.configure(text="", text_color="#555555")
            return
        if self._foto_origen == "carpeta":
            self.lbl_origen.configure(
                text="Cargada de la carpeta fotos/",
                text_color="#1F7A3A",
            )
        elif self._foto_origen == "camara":
            self.lbl_origen.configure(
                text="Tomada con la camara web",
                text_color="#1F3A68",
            )
        else:
            self.lbl_origen.configure(text="", text_color="#555555")

    def _tomar_foto(self):
        if not _CAMARA_DISPONIBLE:
            messagebox.showwarning(
                "Camara no disponible",
                "Las librerias OpenCV y Pillow no estan instaladas.\n"
                "Corre instalar.bat nuevamente para descargarlas.",
                parent=self,
            )
            return
        dlg = DialogoCapturaFoto(self)
        self.wait_window(dlg)
        if dlg.foto_bytes:
            self._foto_actual_bytes = dlg.foto_bytes
            self._foto_origen = "camara"
            self._render_foto()

    def _eliminar_foto(self):
        if not self._foto_actual_bytes:
            return
        if self._foto_origen == "carpeta":
            messagebox.showinfo(
                "Foto desde carpeta",
                "Esta foto se carga automaticamente desde la carpeta fotos/.\n"
                "Para quitarla, borra o renombra el archivo de imagen.",
                parent=self,
            )
            return
        if not messagebox.askyesno(
            "Confirmar",
            "Eliminar la fotografia actual?",
            parent=self,
        ):
            return
        self._foto_actual_bytes = None
        self._foto_origen = "ninguna"
        self._render_foto()

    def _guardar(self):
        db.actualizar_datos_personales(
            self.matricula,
            telefono_alumno=self.ent_tel_alumno.get(),
            telefono_familiar=self.ent_tel_familiar.get(),
            seguro_social=self.ent_nss.get(),
        )
        # Si la foto viene de la carpeta fotos/, no la duplicamos en la DB:
        # se seguira leyendo del archivo en cada apertura. Solo persistimos
        # cuando la foto se tomo con la camara o cuando se solicito eliminar
        # una foto previa de la DB.
        if self._foto_origen == "camara":
            db.actualizar_foto(self.matricula, self._foto_actual_bytes)
        elif self._foto_origen == "ninguna":
            db.actualizar_foto(self.matricula, None)
        # Si origen == "carpeta", no tocamos la foto en la DB.
        self.destroy()


# ============================================================
# Ventana: Comentarios del alumno
# ============================================================
class DialogoComentarios(ctk.CTkToplevel):
    """Cuadro de texto para registrar comentarios cortos sobre el alumno."""

    LIMITE_CARACTERES = 1000

    def __init__(self, master, matricula, nombre_alumno, texto_inicial=""):
        super().__init__(master)
        self.matricula = matricula
        self.title("Comentarios del alumno")
        self.geometry("520x360")
        self.resizable(True, True)
        self.minsize(420, 280)
        self.grab_set()
        self.guardado = False

        cab = ctk.CTkFrame(self, fg_color="transparent")
        cab.pack(fill="x", padx=15, pady=(12, 4))
        ctk.CTkLabel(cab, text="Comentarios", font=FUENTE_TITULO).pack(side="left")
        ctk.CTkLabel(
            cab, text="{} ({})".format(nombre_alumno or "", matricula),
            font=FUENTE_SUBT,
        ).pack(side="right")

        self.txt = ctk.CTkTextbox(self, font=("Segoe UI", 11), wrap="word")
        self.txt.pack(fill="both", expand=True, padx=15, pady=6)
        if texto_inicial:
            self.txt.insert("1.0", texto_inicial)

        # Contador de caracteres
        self.lbl_contador = ctk.CTkLabel(
            self, text="", font=("Segoe UI", 9), text_color="#555555",
        )
        self.lbl_contador.pack(anchor="e", padx=18)
        self.txt.bind("<KeyRelease>", lambda e: self._actualizar_contador())
        self._actualizar_contador()

        botones = ctk.CTkFrame(self, fg_color="transparent")
        botones.pack(fill="x", padx=15, pady=(4, 12))

        ctk.CTkButton(botones, text="Cancelar", width=110, fg_color="#9a9a9a",
                      hover_color="#7a7a7a", command=self.destroy).pack(side="right", padx=4)
        ctk.CTkButton(botones, text="Guardar", width=110,
                      command=self._guardar).pack(side="right", padx=4)

        self.txt.focus_set()

    def _actualizar_contador(self):
        texto = self.txt.get("1.0", "end-1c")
        n = len(texto)
        color = "#C0392B" if n > self.LIMITE_CARACTERES else "#555555"
        self.lbl_contador.configure(
            text="{} / {} caracteres".format(n, self.LIMITE_CARACTERES),
            text_color=color,
        )

    def _guardar(self):
        texto = self.txt.get("1.0", "end-1c").strip()
        if len(texto) > self.LIMITE_CARACTERES:
            messagebox.showwarning(
                "Comentario muy largo",
                "El comentario supera los {} caracteres permitidos.".format(self.LIMITE_CARACTERES),
                parent=self,
            )
            return
        db.actualizar_comentarios(self.matricula, texto)
        self.guardado = True
        self.destroy()


# ============================================================
# Ventana: Nueva actividad extracurricular
# ============================================================
class DialogoNuevaActividad(ctk.CTkToplevel):
    """Pequeno dialogo para capturar una actividad + fecha."""

    def __init__(self, master, actividad_inicial="", fecha_inicial=""):
        super().__init__(master)
        self.title("Nueva actividad")
        self.geometry("460x220")
        self.resizable(False, False)
        self.grab_set()
        self.resultado = None  # (actividad, fecha) o None

        ctk.CTkLabel(self, text="Agregar actividad extracurricular",
                     font=FUENTE_TITULO).pack(pady=(12, 8))

        frame = ctk.CTkFrame(self, fg_color="transparent")
        frame.pack(padx=20, pady=4, fill="x")

        ctk.CTkLabel(frame, text="Actividad:", anchor="w").grid(row=0, column=0, sticky="w", pady=6)
        self.ent_actividad = ctk.CTkEntry(frame, width=260)
        self.ent_actividad.grid(row=0, column=1, pady=6, padx=(10, 0))
        if actividad_inicial:
            self.ent_actividad.insert(0, actividad_inicial)

        ctk.CTkLabel(frame, text="Fecha (DD/MM/AAAA):", anchor="w").grid(row=1, column=0, sticky="w", pady=6)
        self.ent_fecha = ctk.CTkEntry(frame, width=120)
        self.ent_fecha.grid(row=1, column=1, sticky="w", pady=6, padx=(10, 0))
        self.ent_fecha.insert(0, fecha_inicial or datetime.now().strftime("%d/%m/%Y"))

        botones = ctk.CTkFrame(self, fg_color="transparent")
        botones.pack(pady=12)
        ctk.CTkButton(botones, text="Cancelar", width=110, fg_color="#9a9a9a",
                      hover_color="#7a7a7a", command=self._cancelar).pack(side="left", padx=8)
        ctk.CTkButton(botones, text="Guardar", width=110, command=self._aceptar).pack(side="left", padx=8)

        self.ent_actividad.focus()
        self.bind("<Return>", lambda e: self._aceptar())

    def _aceptar(self):
        act = self.ent_actividad.get().strip()
        fecha = self.ent_fecha.get().strip()
        if not act:
            messagebox.showwarning("Dato incompleto",
                                   "Ingresa el nombre de la actividad.", parent=self)
            return
        if not fecha:
            messagebox.showwarning("Dato incompleto",
                                   "Ingresa una fecha.", parent=self)
            return
        try:
            datetime.strptime(fecha, "%d/%m/%Y")
        except ValueError:
            messagebox.showwarning("Fecha invalida",
                                   "Usa el formato DD/MM/AAAA (por ejemplo 17/04/2026).",
                                   parent=self)
            return
        self.resultado = (act, fecha)
        self.destroy()

    def _cancelar(self):
        self.resultado = None
        self.destroy()


# ============================================================
# Ventana: Actividades extracurriculares
# ============================================================
class DialogoActividades(ctk.CTkToplevel):
    """Lista de actividades del alumno con opciones de agregar y eliminar."""

    def __init__(self, master, matricula):
        super().__init__(master)
        self.matricula = matricula
        self.title("Actividades extracurriculares")
        self.geometry("560x420")
        self.resizable(True, True)
        self.minsize(460, 320)
        self.grab_set()

        cab = ctk.CTkFrame(self, fg_color="transparent")
        cab.pack(fill="x", padx=15, pady=(12, 4))
        ctk.CTkLabel(cab, text="Actividades extracurriculares",
                     font=FUENTE_TITULO).pack(side="left")
        ctk.CTkLabel(cab, text="Matricula: {}".format(matricula),
                     font=FUENTE_SUBT).pack(side="right")

        # Tabla (Treeview tiene mejor soporte de columnas que customtkinter)
        tabla_frame = ctk.CTkFrame(self, fg_color="transparent")
        tabla_frame.pack(fill="both", expand=True, padx=15, pady=6)

        estilo = ttk.Style(self)
        try:
            estilo.theme_use("clam")
        except tk.TclError:
            pass
        estilo.configure("Actividades.Treeview",
                         font=("Segoe UI", 10),
                         rowheight=24)
        estilo.configure("Actividades.Treeview.Heading",
                         font=("Segoe UI", 10, "bold"))

        self.tree = ttk.Treeview(
            tabla_frame,
            columns=("actividad", "fecha"),
            show="headings",
            selectmode="browse",
            style="Actividades.Treeview",
        )
        self.tree.heading("actividad", text="Actividad")
        self.tree.heading("fecha", text="Fecha")
        self.tree.column("actividad", width=360, anchor="w")
        self.tree.column("fecha", width=120, anchor="center")

        scroll = ttk.Scrollbar(tabla_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        # Doble click para ver/editar el texto completo (util si es largo)
        self.tree.bind("<Double-1>", self._on_doble_click)

        # Botones
        botones = ctk.CTkFrame(self, fg_color="transparent")
        botones.pack(fill="x", padx=15, pady=(4, 12))

        ctk.CTkButton(botones, text="Agregar", width=120, fg_color="#2FA84F",
                      hover_color="#27873F", command=self._agregar).pack(side="left", padx=4)
        ctk.CTkButton(botones, text="Eliminar", width=120, fg_color="#C0392B",
                      hover_color="#962D22", command=self._eliminar).pack(side="left", padx=4)
        ctk.CTkButton(botones, text="Cerrar", width=110, fg_color="#555",
                      hover_color="#333", command=self.destroy).pack(side="right", padx=4)

        self._recargar()

    def _recargar(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for act in db.obtener_actividades(self.matricula):
            # iid = id de la DB (como string) para poder mapear despues
            self.tree.insert(
                "", "end",
                iid=str(act["id"]),
                values=(act["actividad"], act["fecha"]),
            )

    def _agregar(self):
        dlg = DialogoNuevaActividad(self)
        self.wait_window(dlg)
        if not dlg.resultado:
            return
        actividad, fecha = dlg.resultado
        db.agregar_actividad(self.matricula, actividad, fecha)
        self._recargar()

    def _eliminar(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Sin seleccion",
                                "Selecciona una actividad para eliminar.",
                                parent=self)
            return
        iid = sel[0]
        valores = self.tree.item(iid, "values")
        actividad = valores[0] if valores else ""
        if not messagebox.askyesno(
            "Confirmar",
            "Eliminar la actividad:\n\n{}\n\nEsta accion no se puede deshacer.".format(actividad),
            parent=self,
        ):
            return
        db.eliminar_actividad(int(iid))
        self._recargar()

    def _on_doble_click(self, _event):
        sel = self.tree.selection()
        if not sel:
            return
        valores = self.tree.item(sel[0], "values")
        if not valores:
            return
        messagebox.showinfo(
            "Actividad",
            "Actividad: {}\nFecha: {}".format(valores[0], valores[1]),
            parent=self,
        )


# ============================================================
# Aplicacion principal
# ============================================================
class AppMapaCurricular(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Mapa Curricular - Ingenieria en Diseno Industrial")

        db.init_db()

        self.matricula_actual = None
        self.celdas = {}

        self._crear_encabezado()
        self._crear_area_mapa()
        self._crear_panel_derecho()
        self._crear_barra_inferior()

        self._bloquear_interaccion(True)
        self._actualizar_progreso()

        # Ajustar el tamano de la ventana al contenido y desactivar el
        # redimensionado (esto tambien deshabilita el boton de maximizar
        # en Windows, manteniendo siempre el mismo tamano).
        self.update_idletasks()
        ancho = self.winfo_reqwidth()
        alto = self.winfo_reqheight()
        self.geometry("{}x{}".format(ancho, alto*.9))
        self.resizable(True, True)
        # Centrar la ventana en la pantalla al iniciar
        self.after(10, self._centrar_ventana)

    def _centrar_ventana(self):
        self.update_idletasks()
        ancho = self.winfo_width()
        alto = self.winfo_height()
        x = max(0, (self.winfo_screenwidth() - ancho) // 2)
        y = max(0, (self.winfo_screenheight() - alto) // 2)
        self.geometry("{}x{}+{}+{}".format(ancho, alto, x, y))

    def _crear_encabezado(self):
        top = ctk.CTkFrame(self, fg_color="transparent")
        top.pack(side="top", fill="x", padx=15, pady=(10, 2))

        ctk.CTkLabel(top, text=CURRICULUM["titulo"], font=FUENTE_TITULO).pack(pady=(0, 6))

        fila = ctk.CTkFrame(top, fg_color="transparent")
        fila.pack(fill="x", pady=4)

        ctk.CTkLabel(fila, text="Matricula:", font=FUENTE_SUBT).pack(side="left", padx=(5, 3))
        self.ent_matricula = ctk.CTkEntry(fila, width=150, font=FUENTE_ETQ)
        self.ent_matricula.pack(side="left", padx=(0, 15))
        self.ent_matricula.bind("<Return>", lambda e: self._buscar_alumno())
        self.ent_matricula.bind("<FocusOut>", lambda e: self._buscar_alumno(silencioso=True))

        ctk.CTkButton(fila, text="Buscar", width=80, command=self._buscar_alumno).pack(side="left", padx=2)

        ctk.CTkLabel(fila, text="Alumno:", font=FUENTE_SUBT).pack(side="left", padx=(20, 3))
        self.ent_nombre = ctk.CTkEntry(fila, width=280, font=FUENTE_ETQ)
        self.ent_nombre.pack(side="left", padx=(0, 15))
        self.ent_nombre.configure(state="disabled")

        ctk.CTkButton(fila, text="Registrar alumno", width=130, fg_color="#2FA84F",
                      hover_color="#27873F", command=self._abrir_registro).pack(side="right", padx=4)
        ctk.CTkButton(fila, text="Eliminar alumno", width=130, fg_color="#C0392B",
                      hover_color="#962D22", command=self._eliminar_alumno).pack(side="right", padx=4)
        ctk.CTkButton(fila, text="Reiniciar estados", width=130, fg_color="#555",
                      hover_color="#333", command=self._reiniciar_estados).pack(side="right", padx=4)
        self.btn_actividades = ctk.CTkButton(
            fila, text="Actividades extracurriculares", width=200,
            fg_color="#2F6FA8", hover_color="#245683",
            command=self._abrir_actividades,
        )
        self.btn_actividades.pack(side="right", padx=4)
        self.btn_comentarios = ctk.CTkButton(
            fila, text="Comentarios", width=120,
            fg_color="#7D4BBA", hover_color="#5F3891",
            command=self._abrir_comentarios,
        )
        self.btn_comentarios.pack(side="right", padx=4)
        self.btn_datos = ctk.CTkButton(
            fila, text="Datos", width=100,
            fg_color="#D98B26", hover_color="#A86A1A",
            command=self._abrir_datos,
        )
        self.btn_datos.pack(side="right", padx=4)

    def _crear_area_mapa(self):
        # fill="x", expand=False --> el cuerpo toma solo la altura natural
        # de su contenido, evitando espacio en blanco al fondo.
        self.cuerpo = ctk.CTkFrame(self, fg_color="transparent")
        self.cuerpo.pack(side="top", fill="x", expand=False, padx=15, pady=(4, 4))

        self.area_mapa = ctk.CTkFrame(self.cuerpo, fg_color="transparent")
        self.area_mapa.pack(side="left", fill="y", expand=True)

        contenedor_ciclos = ctk.CTkFrame(self.area_mapa, fg_color="transparent")
        contenedor_ciclos.pack(side="top", fill="none", expand=False, anchor="nw")

        for idx, ciclo in enumerate(CURRICULUM["ciclos"]):
            self._crear_bloque_ciclo(contenedor_ciclos, ciclo)
            if idx < len(CURRICULUM["ciclos"]) - 1:
                sep = ctk.CTkFrame(contenedor_ciclos, width=4, fg_color="transparent")
                sep.pack(side="left", fill="y")

    def _crear_bloque_ciclo(self, parent, ciclo):
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.pack(side="left", fill="y", padx=2)

        header = ctk.CTkLabel(
            frame,
            text=ciclo["nombre"],
            font=("Segoe UI", 11, "bold"),
            fg_color=ciclo["color_encabezado"],
            text_color="#000000",
            corner_radius=4,
            height=26,
        )
        header.pack(fill="x", padx=2, pady=(0, 4))

        fila_nombres = ctk.CTkFrame(frame, fg_color="transparent")
        fila_nombres.pack(fill="x")

        fila_materias = ctk.CTkFrame(frame, fg_color="transparent")
        fila_materias.pack(fill="x", pady=(2, 0))

        for col in ciclo["columnas"]:
            col_frame_nombre = ctk.CTkFrame(fila_nombres, fg_color="transparent")
            ancho_col = ESTADIA_ANCHO if col.get("tipo") == "estadia" else CELDA_ANCHO
            col_frame_nombre.configure(width=ancho_col, height=34)
            col_frame_nombre.pack(side="left", padx=2)
            col_frame_nombre.pack_propagate(False)

            if col.get("tipo") != "estadia":
                ctk.CTkLabel(
                    col_frame_nombre,
                    text=col["nombre"],
                    font=("Segoe UI", 10, "bold"),
                    justify="center",
                ).pack(fill="x")
            else:
                ctk.CTkLabel(col_frame_nombre, text=" ").pack()

            col_frame = ctk.CTkFrame(fila_materias, fg_color="transparent")
            col_frame.pack(side="left", padx=2, anchor="n")

            if col.get("tipo") == "estadia":
                mat = col["materias"][0]
                celda = CeldaEstadia(
                    col_frame,
                    materia_id=mat["id"],
                    titulo=mat["nombre"],
                    leyenda=mat.get("leyenda", ""),
                    on_change=self._on_estado_cambio,
                )
                celda.pack(pady=0)
                self.celdas[mat["id"]] = celda
            else:
                for m in col["materias"]:
                    celda = CeldaMateria(
                        col_frame,
                        materia_id=m["id"],
                        nombre=m["nombre"],
                        on_change=self._on_estado_cambio,
                    )
                    celda.pack(pady=2)
                    self.celdas[m["id"]] = celda

    def _crear_panel_derecho(self):
        derecho = ctk.CTkFrame(self.cuerpo, fg_color="transparent", width=230)
        derecho.pack(side="right", fill="y", padx=(15, 0))
        derecho.pack_propagate(False)

        ctk.CTkLabel(derecho, text="Codigo de colores", font=FUENTE_SUBT).pack(pady=(2, 6))

        for estado in [ESTADO_NO_CURSADA, ESTADO_APROBADA, ESTADO_REPROBADA, ESTADO_PENDIENTE]:
            self._crear_item_leyenda(derecho, estado)

        ss_frame = ctk.CTkFrame(derecho, fg_color="transparent")
        ss_frame.pack(pady=(20, 4), fill="x")
        ctk.CTkLabel(ss_frame, text="Servicio Social:", font=FUENTE_SUBT).pack(anchor="w")

        self.var_servicio = tk.StringVar(value="No")
        self.seg_servicio = ctk.CTkSegmentedButton(
            ss_frame,
            values=["No", "Si"],
            variable=self.var_servicio,
            command=self._on_servicio_cambio,
        )
        self.seg_servicio.pack(pady=4, fill="x")

        # TOEFL (Si/No)
        toefl_frame = ctk.CTkFrame(derecho, fg_color="transparent")
        toefl_frame.pack(pady=(12, 4), fill="x")
        ctk.CTkLabel(toefl_frame, text="TOEFL:", font=FUENTE_SUBT).pack(anchor="w")

        self.var_toefl = tk.StringVar(value="No")
        self.seg_toefl = ctk.CTkSegmentedButton(
            toefl_frame,
            values=["No", "Si"],
            variable=self.var_toefl,
            command=self._on_toefl_cambio,
        )
        self.seg_toefl.pack(pady=4, fill="x")

        cd_frame = ctk.CTkFrame(derecho, fg_color="transparent")
        cd_frame.pack(pady=(16, 4), fill="x")
        ctk.CTkLabel(cd_frame, text="Creditos deportivos:", font=FUENTE_SUBT).pack(anchor="w")

        vcmd = (self.register(self._validar_creditos), "%P")
        self.ent_creditos = ctk.CTkEntry(
            cd_frame, width=80, validate="key", validatecommand=vcmd,
            font=FUENTE_ETQ, justify="center",
        )
        self.ent_creditos.pack(pady=4, anchor="w")
        self.ent_creditos.insert(0, "0")
        self.ent_creditos.bind("<FocusOut>", lambda e: self._on_creditos_cambio())
        self.ent_creditos.bind("<Return>", lambda e: self._on_creditos_cambio())

        # Beca (Si/No) + nombre de la beca
        beca_frame = ctk.CTkFrame(derecho, fg_color="transparent")
        beca_frame.pack(pady=(16, 4), fill="x")
        ctk.CTkLabel(beca_frame, text="Beca:", font=FUENTE_SUBT).pack(anchor="w")

        self.var_beca = tk.StringVar(value="No")
        self.seg_beca = ctk.CTkSegmentedButton(
            beca_frame,
            values=["No", "Si"],
            variable=self.var_beca,
            command=self._on_beca_cambio,
        )
        self.seg_beca.pack(pady=4, fill="x")

        ctk.CTkLabel(beca_frame, text="Nombre de la Beca:", font=FUENTE_SUBT).pack(anchor="w", pady=(8, 0))
        self.ent_nombre_beca = ctk.CTkEntry(
            beca_frame, font=FUENTE_ETQ,
            placeholder_text="(seleccione 'Si' para activar)",
        )
        self.ent_nombre_beca.pack(pady=4, fill="x")
        self.ent_nombre_beca.configure(state="disabled")
        self.ent_nombre_beca.bind("<FocusOut>", lambda e: self._on_nombre_beca_cambio())
        self.ent_nombre_beca.bind("<Return>", lambda e: self._on_nombre_beca_cambio())

        self.progreso_label = ctk.CTkLabel(derecho, text="", font=("Segoe UI", 10), justify="left")
        self.progreso_label.pack(pady=(20, 0), anchor="w")

    def _crear_item_leyenda(self, parent, estado):
        fila = ctk.CTkFrame(parent, fg_color="transparent")
        fila.pack(fill="x", pady=3, padx=4)
        swatch = ctk.CTkFrame(
            fila, width=32, height=22,
            corner_radius=3,
            border_width=1,
            border_color=COLOR_BORDE,
            fg_color=ESTADO_COLOR[estado][0],
        )
        swatch.pack(side="left")
        swatch.pack_propagate(False)
        ctk.CTkLabel(fila, text="  " + ESTADO_NOMBRE[estado], font=FUENTE_ETQ).pack(side="left")

    def _crear_barra_inferior(self):
        barra = ctk.CTkFrame(self, height=34, fg_color="#EAEAEA", corner_radius=0)
        barra.pack(side="bottom", fill="x")
        self.lbl_estado = ctk.CTkLabel(
            barra,
            text="Ingresa una matricula para comenzar. Click izquierdo: avanza estado. Click derecho: vuelve a 'No cursada'.",
            font=("Segoe UI", 12),
            anchor="w",
        )
        self.lbl_estado.pack(side="left", padx=10)

    @staticmethod
    def _validar_creditos(nuevo_valor):
        if nuevo_valor == "":
            return True
        if not nuevo_valor.isdigit():
            return False
        return len(nuevo_valor) <= 3

    def _bloquear_interaccion(self, bloquear):
        for celda in self.celdas.values():
            celda.set_interactivo(not bloquear)
            celda.on_change = None if bloquear else self._on_estado_cambio
        estado = "disabled" if bloquear else "normal"
        self.seg_servicio.configure(state=estado)
        self.seg_toefl.configure(state=estado)
        self.ent_creditos.configure(state=estado)
        self.seg_beca.configure(state=estado)
        self.btn_actividades.configure(state=estado)
        self.btn_comentarios.configure(state=estado)
        self.btn_datos.configure(state=estado)
        # La caja de nombre de beca solo se activa si ademas beca == 'Si'
        if bloquear:
            self.ent_nombre_beca.configure(state="disabled")
        else:
            if self.var_beca.get() == "Si":
                self.ent_nombre_beca.configure(state="normal")
            else:
                self.ent_nombre_beca.configure(state="disabled")

    def _cargar_estado_alumno(self, matricula):
        alumno = db.obtener_alumno(matricula)
        if not alumno:
            return False

        self.matricula_actual = alumno["matricula"]

        self.ent_nombre.configure(state="normal")
        self.ent_nombre.delete(0, "end")
        self.ent_nombre.insert(0, alumno["nombre"])
        self.ent_nombre.configure(state="disabled")

        estados = db.obtener_estados_materias(matricula)
        for mid, celda in self.celdas.items():
            celda.set_estado(estados.get(mid, ESTADO_NO_CURSADA))

        self.var_servicio.set("Si" if alumno["servicio_social"] else "No")
        self.var_toefl.set("Si" if alumno.get("toefl", 0) else "No")

        self.ent_creditos.configure(state="normal")
        self.ent_creditos.delete(0, "end")
        self.ent_creditos.insert(0, str(alumno["creditos_deportivos"]))

        # Beca y nombre de beca
        tiene_beca = bool(alumno.get("beca", 0))
        self.var_beca.set("Si" if tiene_beca else "No")
        self.ent_nombre_beca.configure(state="normal")
        self.ent_nombre_beca.delete(0, "end")
        self.ent_nombre_beca.insert(0, alumno.get("nombre_beca", "") or "")

        self._bloquear_interaccion(False)
        self._actualizar_progreso()
        self.lbl_estado.configure(
            text="Alumno cargado: {} ({}).".format(alumno['nombre'], matricula)
        )
        return True

    def _limpiar_vista(self):
        self.matricula_actual = None
        self.ent_nombre.configure(state="normal")
        self.ent_nombre.delete(0, "end")
        self.ent_nombre.configure(state="disabled")
        for celda in self.celdas.values():
            celda.set_estado(ESTADO_NO_CURSADA)
        self.var_servicio.set("No")
        self.var_toefl.set("No")
        self.ent_creditos.configure(state="normal")
        self.ent_creditos.delete(0, "end")
        self.ent_creditos.insert(0, "0")
        self.var_beca.set("No")
        self.ent_nombre_beca.configure(state="normal")
        self.ent_nombre_beca.delete(0, "end")
        self._bloquear_interaccion(True)
        self._actualizar_progreso()

    def _buscar_alumno(self, silencioso=False):
        matricula = self.ent_matricula.get().strip()
        if not matricula:
            self._limpiar_vista()
            return
        if self._cargar_estado_alumno(matricula):
            return
        self._limpiar_vista()
        if not silencioso:
            if messagebox.askyesno(
                "Alumno no encontrado",
                "La matricula '{}' no esta registrada.\n"
                "Deseas registrarla ahora?".format(matricula),
            ):
                self._abrir_registro(matricula_sugerida=matricula)
        else:
            self.lbl_estado.configure(text="Matricula '{}' no registrada.".format(matricula))

    def _abrir_registro(self, matricula_sugerida=None):
        dlg = DialogoRegistro(self)
        if matricula_sugerida:
            dlg.ent_matricula.insert(0, matricula_sugerida)
            dlg.ent_nombre.focus()
        self.wait_window(dlg)
        if not dlg.resultado:
            return
        mat, nom = dlg.resultado
        try:
            db.registrar_alumno(mat, nom)
        except sqlite3.IntegrityError:
            messagebox.showerror(
                "Matricula duplicada",
                "Ya existe un alumno con la matricula '{}'.".format(mat),
            )
            return

        self.ent_matricula.delete(0, "end")
        self.ent_matricula.insert(0, mat)
        self._cargar_estado_alumno(mat)
        messagebox.showinfo("Registro exitoso", "Alumno '{}' registrado correctamente.".format(nom))

    def _eliminar_alumno(self):
        alumnos = db.listar_alumnos()
        if not alumnos:
            messagebox.showinfo("Sin alumnos", "No hay alumnos registrados.")
            return
        dlg = DialogoSeleccionAlumno(self, alumnos, titulo="Eliminar alumno")
        self.wait_window(dlg)
        if not dlg.seleccion:
            return
        mat = dlg.seleccion
        if not messagebox.askyesno(
            "Confirmar eliminacion",
            "Seguro que deseas eliminar al alumno con matricula '{}'?\n"
            "Esto borrara tambien todo su historial academico.".format(mat),
        ):
            return
        db.eliminar_alumno(mat)
        if self.matricula_actual == mat:
            self.ent_matricula.delete(0, "end")
            self._limpiar_vista()
        messagebox.showinfo("Alumno eliminado", "Se elimino el alumno '{}'.".format(mat))

    def _reiniciar_estados(self):
        if not self.matricula_actual:
            return
        if not messagebox.askyesno(
            "Reiniciar",
            "Seguro que deseas reiniciar todas las materias, servicio social y "
            "creditos del alumno actual?",
        ):
            return
        db.reiniciar_estados(self.matricula_actual)
        self._cargar_estado_alumno(self.matricula_actual)

    def _on_estado_cambio(self, materia_id, estado):
        if not self.matricula_actual:
            return
        db.actualizar_estado_materia(self.matricula_actual, materia_id, estado)
        self._actualizar_progreso()

    def _leer_creditos(self):
        """Lee y normaliza el valor actual del campo creditos deportivos."""
        valor = self.ent_creditos.get().strip() or "0"
        try:
            return max(0, min(999, int(valor)))
        except ValueError:
            return 0

    def _guardar_datos_extra(self):
        """Persiste en la DB el estado actual de los campos extra del alumno
        (servicio social, creditos, beca, nombre de beca y TOEFL)."""
        if not self.matricula_actual:
            return
        servicio = 1 if self.var_servicio.get() == "Si" else 0
        toefl = 1 if self.var_toefl.get() == "Si" else 0
        creditos = self._leer_creditos()
        beca = 1 if self.var_beca.get() == "Si" else 0
        nombre_beca = self.ent_nombre_beca.get().strip() if beca else ""
        db.actualizar_datos_extra(
            self.matricula_actual,
            servicio_social=servicio,
            creditos_deportivos=creditos,
            beca=beca,
            nombre_beca=nombre_beca,
            toefl=toefl,
        )

    def _on_servicio_cambio(self, valor):
        if not self.matricula_actual:
            return
        self._guardar_datos_extra()

    def _on_toefl_cambio(self, valor):
        if not self.matricula_actual:
            return
        self._guardar_datos_extra()

    def _abrir_actividades(self):
        if not self.matricula_actual:
            return
        dlg = DialogoActividades(self, self.matricula_actual)
        self.wait_window(dlg)

    def _abrir_comentarios(self):
        if not self.matricula_actual:
            return
        alumno = db.obtener_alumno(self.matricula_actual)
        if not alumno:
            return
        dlg = DialogoComentarios(
            self,
            matricula=self.matricula_actual,
            nombre_alumno=alumno.get("nombre", ""),
            texto_inicial=alumno.get("comentarios", "") or "",
        )
        self.wait_window(dlg)

    def _abrir_datos(self):
        if not self.matricula_actual:
            return
        alumno = db.obtener_alumno(self.matricula_actual)
        if not alumno:
            return
        dlg = DialogoDatos(
            self,
            matricula=self.matricula_actual,
            nombre_alumno=alumno.get("nombre", ""),
            alumno_data=alumno,
        )
        self.wait_window(dlg)

    def _on_creditos_cambio(self):
        if not self.matricula_actual:
            return
        creditos = self._leer_creditos()
        self.ent_creditos.delete(0, "end")
        self.ent_creditos.insert(0, str(creditos))
        self._guardar_datos_extra()

    def _on_beca_cambio(self, valor):
        # Habilita o deshabilita el campo de nombre de beca segun la seleccion
        if valor == "Si":
            self.ent_nombre_beca.configure(state="normal")
            self.ent_nombre_beca.focus_set()
        else:
            # Al cambiar a 'No', limpiamos el nombre y deshabilitamos el campo
            self.ent_nombre_beca.configure(state="normal")
            self.ent_nombre_beca.delete(0, "end")
            self.ent_nombre_beca.configure(state="disabled")
        if not self.matricula_actual:
            return
        self._guardar_datos_extra()

    def _on_nombre_beca_cambio(self):
        if not self.matricula_actual:
            return
        self._guardar_datos_extra()

    def _actualizar_progreso(self):
        total = len(todos_los_ids())
        conteo = {ESTADO_APROBADA: 0, ESTADO_REPROBADA: 0, ESTADO_PENDIENTE: 0, ESTADO_NO_CURSADA: 0}
        for celda in self.celdas.values():
            conteo[celda.estado] += 1
        if not self.matricula_actual:
            self.progreso_label.configure(text="")
            return
        texto = (
            "Avance del alumno:\n"
            " - Aprobadas:   {} / {}\n"
            " - Pendientes:  {}\n"
            " - Reprobadas:  {}\n"
            " - No cursadas: {}"
        ).format(
            conteo[ESTADO_APROBADA], total,
            conteo[ESTADO_PENDIENTE],
            conteo[ESTADO_REPROBADA],
            conteo[ESTADO_NO_CURSADA],
        )
        self.progreso_label.configure(text=texto)


def main():
    app = AppMapaCurricular()
    app.mainloop()


if __name__ == "__main__":
    main()

