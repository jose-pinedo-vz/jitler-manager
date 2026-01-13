import customtkinter as ctk
from datetime import datetime
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import sqlite3
from matplotlib.figure import Figure

import plotly.graph_objects as go
import pandas as pd

import interfazprincipal as ip
import GestioDB as gdb


class PanelControl(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.hud_ventana = None

        FUENTE_BOTONES = ("Monospace", 30, "bold")
        self.FUENTE_BOTONES = ("Monospace", 30, "bold")

        # --- CONFIGURACIÓN BÁSICA ---
        self.title("JITLER MANAGER - CONTROL PANEL")
        self.geometry("1400x800")
        self.configure(fg_color="#0A0A0A") 

        # Colores del Sistema
        self.AMBAR = "#FFB000"
        self.VERDE = "#2ECC71"
        self.GRIS_OSCURO = "#1A1A1A"
        self.ROJO = "#E74C3C"

        # 1. Configurar el Grid (Columna 0: Sidebar, Columna 1: Contenido)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # 2. CREAR BARRA LATERAL
        self.sidebar_frame = ctk.CTkFrame(self, width=170, corner_radius=0, fg_color=self.GRIS_OSCURO)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        
        self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="JITLER", font=("Monospace", 40, "bold"), text_color=self.AMBAR)
        self.logo_label.pack(pady=20, padx=10)

        # Botones de Navegación
        self.btn_home = ctk.CTkButton(self.sidebar_frame, text="HOME", 
                                      fg_color="transparent", text_color="white",
                                      hover_color=self.VERDE, command=self.mostrar_home,
                                      font=FUENTE_BOTONES, height=40)
        self.btn_home.pack(pady=10, padx=10)

        self.btn_settings = ctk.CTkButton(self.sidebar_frame, text="CPU HISTORIAL", 
                                          fg_color="transparent", text_color="white",
                                          hover_color=self.VERDE, command=self.mostrar_historial_cpu,
                                          font=FUENTE_BOTONES, height=40)
        self.btn_settings.pack(pady=10, padx=10)

        self.btn_settings = ctk.CTkButton(self.sidebar_frame, text="AJUSTES", 
                                          fg_color="transparent", text_color="white",
                                          hover_color=self.VERDE, command=self.mostrar_settings,
                                          font=FUENTE_BOTONES, height=40)
        self.btn_settings.pack(pady=10, padx=10)

        self.content_frame = ctk.CTkFrame(self, corner_radius=15, fg_color="#121212")
        self.content_frame.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")

        self.mostrar_home()

        self.protocol("WM_DELETE_WINDOW", self.on_closing)


    def limpiar_contenido(self):
        """Elimina todo lo que hay en el frame de contenido para dibujar lo nuevo"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()
    
    def crear_tarjeta(self, contenedor, titulo, valor, color_borde):
        """Función maestra para crear tarjetas uniformes"""
        tarjeta = ctk.CTkFrame(
            contenedor, 
            fg_color="#1A1A1A", 
            border_width=2, 
            border_color=color_borde,
            corner_radius=15
        )
        
        lbl_titulo = ctk.CTkLabel(tarjeta, text=titulo, font=("Monospace", 12, "bold"), text_color="gray")
        lbl_titulo.pack(pady=(10, 0), padx=15)
        
        lbl_valor = ctk.CTkLabel(tarjeta, text=valor, font=("Monospace", 24, "bold"), text_color="white")
        lbl_valor.pack(pady=(5, 15), padx=15)

        import datetime
        gdb.stats_sesion["inicio_objeto"] = datetime.datetime.now()

        self.btn_ventanaMonitoreo = ctk.CTkButton(
                                self.content_frame, 
                                text="MONITOREAR",        # Texto inicial
                                fg_color=self.AMBAR,   
                                text_color="black",       
                                hover_color=self.VERDE,   
                                command=self.controlar_hud, # <--- Apunta a la función de abajo, sin lambda
                                font=self.FUENTE_BOTONES, 
                                height=40,
                                corner_radius=10          
                            )
        # self.btn_ventanaMonitoreo.place(relx=0.80, rely=0.95, anchor="sw")
        
        return tarjeta

    def mostrar_home(self):
        
        self.limpiar_contenido()
        # label = ctk.CTkLabel(self.content_frame, text="BIENVENIDO AL SISTEMA JITLER", 
        #                      font=("Monospace", 40, "bold"), text_color=self.VERDE)
        # label.pack(pady=50)
        # info = ctk.CTkLabel(self.content_frame, text="Estado del Monitoreo: ACTIVO", text_color="white")
        # info.pack()

        # self.limpiar_contenido()

        # 1. TÍTULO DE LA SECCIÓN
        self.label_bienvenida = ctk.CTkLabel(
            self.content_frame, text="RESUMEN DE SESIÓN", 
            font=("Monospace", 28, "bold"), text_color=self.VERDE
        )
        self.label_bienvenida.pack(pady=(20, 20), padx=30, anchor="w")

        # 2. CONTENEDOR PARA LAS TARJETAS (Usamos un frame invisible para agruparlas)
        self.cards_container = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        self.cards_container.pack(fill="x", padx=20)
        
        # Configuramos 3 columnas iguales
        self.cards_container.columnconfigure((0, 1, 2), weight=1)

        # 3. CREACIÓN DE TARJETAS (Llamando a nuestra función maestra)
        self.card_cpu = self.crear_tarjeta(self.cards_container, "MAX CPU TEMP", "0°C", self.AMBAR)
        self.card_cpu.grid(row=0, column=0, padx=10, sticky="nsew")

        self.card_gpu = self.crear_tarjeta(self.cards_container, "MAX GPU TEMP", "0°C", self.AMBAR)
        self.card_gpu.grid(row=0, column=1, padx=10, sticky="nsew")

        self.card_status = self.crear_tarjeta(self.cards_container, "ESTADO", "STANDBY", self.VERDE)
        self.card_status.grid(row=0, column=2, padx=10, sticky="nsew")

        # 4. RELOJ DE ACTIVIDAD
        self.lbl_timer = ctk.CTkLabel(
            self.content_frame, text="Tiempo de monitoreo: 00:00:00", 
            font=("Monospace", 14), text_color="gray"
        )
        self.lbl_timer.pack(pady=20)

        # 5. EL BOTÓN MAESTRO (Ya lo tienes, solo asegúrate de que se dibuje aquí)
        self.btn_ventanaMonitoreo.master = self.content_frame # Re-asignamos el padre si es necesario
        self.btn_ventanaMonitoreo.place(relx=0.05, rely=0.95, anchor="sw")
    

    def mostrar_historial_cpu(self):
        # 1. Limpieza total del contenedor
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        import sqlite3
        import matplotlib.pyplot as plt
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        import customtkinter as ctk

        # 2. Obtención de datos (Tu lógica original)
        try:
            conexion = sqlite3.connect("jitler_monitor.db")
            cursor = conexion.cursor()
            cursor.execute("""
                SELECT id, cpu_max, cpu_avg
                FROM Sessions
                ORDER BY id ASC
            """)
            registros = cursor.fetchall()
            conexion.close()
        except sqlite3.Error as e:
            ctk.CTkLabel(self.content_frame, text=f"Error: {e}", text_color="red").pack(pady=20)
            return

        if not registros:
            ctk.CTkLabel(self.content_frame, text="No hay datos para mostrar.").pack(pady=30)
            return

        ids = [r[0] for r in registros]
        cpu_max = [r[1] for r in registros]
        cpu_avg = [r[2] for r in registros]

        # --- 🛠️ INGENIERÍA DE AJUSTE PARA EVITAR CORTES ---
        
        # Forzamos a la interfaz a calcular su tamaño real antes de seguir
        self.update_idletasks() 
        
        # Medimos el espacio disponible en píxeles
        ancho_px = self.content_frame.winfo_width()
        alto_px = self.content_frame.winfo_height()

        # Si la ventana aún no se renderiza (valor <= 1), usamos un tamaño seguro por defecto
        if ancho_px <= 1: ancho_px, alto_px = 800, 400

        # Convertimos píxeles a pulgadas (DPI 100) restando márgenes de seguridad (padx/pady)
        f_ancho = (ancho_px - 60) / 100
        f_alto = (alto_px - 60) / 100

        # 3. Creación de la figura con el tamaño exacto del marco
        fig, ax = plt.subplots(figsize=(f_ancho, f_alto), dpi=100, facecolor='#242424')
        ax.set_facecolor('#242424') 

        # Tu estilo de gráfica
        ax.plot(ids, cpu_max, label="CPU Máxima", color="#ff5555", linewidth=2, marker='o', markersize=4)
        ax.plot(ids, cpu_avg, label="CPU Promedio", color="#50fa7b", linewidth=2, marker='s', markersize=4)

        # Configuración de textos (Colores para tema oscuro)
        ax.set_title("Historial de Temperatura CPU", color="white", fontsize=12, pad=10)
        ax.set_xlabel("ID de Sesión", color="white", fontsize=10)
        ax.set_ylabel("Temperatura (°C)", color="white", fontsize=10)
        ax.set_ylim(10, 105)
        ax.grid(True, linestyle="--", alpha=0.3, color="gray")
        ax.tick_params(colors='white', labelsize=9)

        # Leyenda
        leg = ax.legend(facecolor='#242424', edgecolor='white', labelcolor='white', fontsize=9)
        leg.get_frame().set_alpha(0.5)

        # 4. Ajuste final automático de márgenes internos
        fig.tight_layout()

        # 5. Renderizado en CustomTkinter
        canvas = FigureCanvasTkAgg(fig, master=self.content_frame)
        canvas.draw()
        
        widget_canvas = canvas.get_tk_widget()
        # Quitamos el expand=True si queremos control absoluto, 
        # pero con fill="both" y expand=True se adapta mejor
        widget_canvas.pack(fill="both", expand=True, padx=10, pady=10)

        # Liberar memoria
        plt.close(fig)


        # ancho = self.winfo_width()
        # alto = self.winfo_height()

        # # 2. Forzamos un redibujado interno de Tkinter
        # self.update_idletasks()

        # # 3. Agrandamos un píxel y luego volvemos (o lo dejamos así)
        # # Esto 'despierta' al gestor de ventanas de Fedora
        # self.geometry(f"{ancho + 1}x{alto + 1}")

    def mostrar_settings(self):
        self.limpiar_contenido()
        label = ctk.CTkLabel(self.content_frame, text="CONFIGURACIÓN", 
                             font=("Monospace", 22, "bold"), text_color=self.AMBAR)
        label.pack(pady=50)
        # Aquí irán tus futuros ajustes
        ctk.CTkSwitch(self.content_frame, text="Guardar en Base de Datos", progress_color=self.VERDE).pack(pady=10)
        ctk.CTkSwitch(self.content_frame, text="Iniciar con Windows", progress_color=self.VERDE).pack(pady=10)


    def controlar_hud(self):
        """
        Docstring for controlar_hud: se encarga de verificar si existe ya la ventana de monitoreo y si esto
        es asi, se encarga de modificar el estado ddel voton para canselar 
        
        :param self: Description: usa la ventana de interfazprincipal como parametro ya sea para habrir o serrar 

        """
        # ¿La ventana no existe o ya fue destruida?
        if self.hud_ventana is None or not self.hud_ventana.winfo_exists():
            
            self.hud_ventana = ip.HUD() 
            
            self.btn_ventanaMonitoreo.configure(
                text="CANCELAR", 
                fg_color="#E74C3C"
            )
        else:

            self.hud_ventana.destroy()
            self.hud_ventana = None
            
            self.btn_ventanaMonitoreo.configure(
                text="MONITOREAR", 
                fg_color=self.AMBAR
            )

    def on_closing(self):
        # Detenemos cualquier bucle de monitoreo que tengas
        # Guardamos en DB si es necesario
        self.destroy() # Cierra la ventana
        import os
        os._exit(0) # Mata el proceso de Python por completo (Solución radical)

if __name__ == "__main__":
    gdb.inicializar_base_de_datos()
    app = PanelControl()
    app.mainloop()