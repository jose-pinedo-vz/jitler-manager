import customtkinter as ctk
from datetime import datetime
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import sqlite3
from matplotlib.figure import Figure
import plotly.graph_objects as go
import pandas as pd
import matplotlib.ticker as ticker

import interfazprincipal as ip
import GestioDB as gdb
import selccion_de_db as sld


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

        self.btn_cpu = ctk.CTkButton(self.sidebar_frame, text="CPU HISTORIAL", 
                                          fg_color="transparent", text_color="white",
                                          hover_color=self.VERDE, command=self.mostrar_historial_cpu,
                                          font=FUENTE_BOTONES, height=40)
        self.btn_cpu.pack(pady=10, padx=10)

        self.btn_gpu = ctk.CTkButton(self.sidebar_frame, text="GPU HISTORIAL", 
                                          fg_color="transparent", text_color="white",
                                          hover_color=self.VERDE, command=self.mostrar_historial_gpu,
                                          font=FUENTE_BOTONES, height=40)
        self.btn_gpu.pack(pady=10, padx=10)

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

        # 1. TÍTULO
        self.label_bienvenida = ctk.CTkLabel(
            self.content_frame, text="RESUMEN DE SESIÓN", 
            font=("Monospace", 28, "bold"), text_color=self.VERDE
        )
        self.label_bienvenida.pack(pady=(20, 20), padx=30, anchor="w")

        # 2. TARJETAS (CPU, GPU, ESTADO)
        self.cards_container = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        self.cards_container.pack(fill="x", padx=20)
        self.cards_container.columnconfigure((0, 1, 2), weight=1)

        cpumax, gpumax = sld.obtener_records_historicos()
        self.card_cpu = self.crear_tarjeta(self.cards_container, "MAX CPU TEMP", f"{cpumax} °C", self.AMBAR)
        self.card_cpu.grid(row=0, column=0, padx=10, sticky="nsew")

        self.card_gpu = self.crear_tarjeta(self.cards_container, "MAX GPU TEMP", f"{gpumax} °C", self.AMBAR)
        self.card_gpu.grid(row=0, column=1, padx=10, sticky="nsew")

        self.card_status = self.crear_tarjeta(self.cards_container, "ESTADO", "STANDBY", self.VERDE)
        self.card_status.grid(row=0, column=2, padx=10, sticky="nsew")



        # 3. RELOJ DE ACTIVIDAD
        self.lbl_timer = ctk.CTkLabel(
            self.content_frame, text="Tiempo de monitoreo: 00:00:00", 
            font=("Monospace", 14), text_color="gray"
        )
        self.lbl_timer.pack(pady=(20, 10))



        # --- 4. TABLA DE ALERTAS (EL NUEVO COMPONENTE) ---
        ctk.CTkLabel(self.content_frame, text="REGISTRO DE ALERTAS TÉRMICAS", 
                     font=("Monospace", 20, "bold"), text_color="#ff5555").pack(pady=(10, 5), padx=40, anchor="w")

        # Crear el contenedor con scroll para las alertas
        self.tabla_alertas = ctk.CTkScrollableFrame(self.content_frame, fg_color="#1a1a1a", border_width=1, border_color="#333333")
        # Al empaquetar, usamos 'expand=True' y 'fill="both"'
        # Pero para que solo ocupe un porcentaje, jugamos con el PADDING
        self.tabla_alertas.pack(
            fill="both", 
            expand=True, 
            padx=40, 
            pady=(10, 150) # El 100 abajo obliga a la tabla a dejar espacio libre
        )

        # Consultar la base de datos para llenar la tabla
        self.cargar_alertas_en_tabla()

        self.btn_ventanaMonitoreo.master = self.content_frame 
        self.btn_ventanaMonitoreo.place(relx=0.05, rely=0.95, anchor="sw")
    

    def mostrar_historial_cpu(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()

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

        self.update_idletasks() 
        
        ancho_real = self.content_frame.winfo_width()
        alto_real = self.content_frame.winfo_height()
        # Bajamos un poco el multiplicador para asegurar que no toque bordes
        ancho_px = int(ancho_real * 1)
        alto_px = int(alto_real * 0.90) 

        if ancho_px <= 1: ancho_px, alto_px = 500, 200

        f_ancho = (ancho_px - 60) / 99
        f_alto = (alto_px - 60) / 99

        fig, ax = plt.subplots(figsize=(f_ancho, f_alto), dpi=100, facecolor='#242424')
        ax.set_facecolor('#242424') 

        ax.plot(ids, cpu_max, label="CPU Máxima", color="#ff5555", linewidth=2, marker='o', markersize=4)
        ax.plot(ids, cpu_avg, label="CPU Promedio", color="#50fa7b", linewidth=2, marker='s', markersize=4)

        # --- MEJORA 1: ESCALA DE 10 EN 10 ---
        # Esto fuerza al eje Y a saltar de 10 en 10
        ax.yaxis.set_major_locator(ticker.MultipleLocator(10))
        # Para el eje X (Sesiones), forzamos que sean enteros
        ax.xaxis.set_major_locator(ticker.MaxNLocator(integer=True))

        ax.set_title("Historial de Temperatura CPU", color="white", fontsize=12, pad=10)
        ax.set_xlabel("ID de Sesión", color="white", fontsize=10)
        ax.set_ylabel("Temperatura (°C)", color="white", fontsize=10)
        ax.set_ylim(10, 110) # Subimos a 110 para que el 100 se vea cómodo
        
        ax.grid(True, linestyle="--", alpha=0.3, color="gray")
        ax.tick_params(colors='white', labelsize=9)

        leg = ax.legend(facecolor='#242424', edgecolor='white', labelcolor='white', fontsize=9)
        leg.get_frame().set_alpha(0.5)

        # --- MEJORA 2: AJUSTE DE MÁRGENES MANUAL ---
        # subplots_adjust es más potente que tight_layout en estos casos.
        # left=0.12 le da un 12% de espacio a la izquierda para los números.
        fig.subplots_adjust(left=0.12, right=0.95, top=0.90, bottom=0.15)

        canvas = FigureCanvasTkAgg(fig, master=self.content_frame)
        canvas.draw()
        
        widget_canvas = canvas.get_tk_widget()
        widget_canvas.pack(
            side="top",     
            anchor="nw",    
            padx=20,         
            pady=10,
            expand=True,    
            fill="none"   
        )
        plt.close(fig)

    def mostrar_historial_gpu(self):
        # 1. Limpieza idéntica
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        import sqlite3
        import matplotlib.pyplot as plt
        import matplotlib.ticker as ticker
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        import customtkinter as ctk

        # 2. Obtención de datos (Cambiamos solo los campos a GPU)
        try:
            conexion = sqlite3.connect("jitler_monitor.db")
            cursor = conexion.cursor()
            cursor.execute("""
                SELECT id, gpu_max, gpu_avg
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

        # Variables de datos para GPU
        ids = [r[0] for r in registros]
        gpu_max = [r[1] for r in registros]
        gpu_avg = [r[2] for r in registros]

        # 3. Lógica de dimensiones (Exactamente igual a tu CPU)
        self.update_idletasks() 
        
        ancho_real = self.content_frame.winfo_width()
        alto_real = self.content_frame.winfo_height()
        
        # Usamos tus mismos multiplicadores probados
        ancho_px = int(ancho_real * 1)
        alto_px = int(alto_real * 0.90) 

        if ancho_px <= 1: ancho_px, alto_px = 500, 200

        f_ancho = (ancho_px - 60) / 99
        f_alto = (alto_px - 60) / 99

        # 4. Creación de figura y estilo
        fig, ax = plt.subplots(figsize=(f_ancho, f_alto), dpi=100, facecolor='#242424')
        ax.set_facecolor('#242424') 

        # Colores para GPU (Cian y Morado para diferenciar)
        ax.plot(ids, gpu_max, label="GPU Máxima", color="#8be9fd", linewidth=2, marker='o', markersize=4)
        ax.plot(ids, gpu_avg, label="GPU Promedio", color="#bd93f9", linewidth=2, marker='s', markersize=4)

        # Mismas mejoras de escala que CPU
        ax.yaxis.set_major_locator(ticker.MultipleLocator(10))
        ax.xaxis.set_major_locator(ticker.MaxNLocator(integer=True))

        ax.set_title("Historial de Temperatura GPU", color="white", fontsize=12, pad=10)
        ax.set_xlabel("ID de Sesión", color="white", fontsize=10)
        ax.set_ylabel("Temperatura (°C)", color="white", fontsize=10)
        ax.set_ylim(10, 110) 
        
        ax.grid(True, linestyle="--", alpha=0.3, color="gray")
        ax.tick_params(colors='white', labelsize=9)

        leg = ax.legend(facecolor='#242424', edgecolor='white', labelcolor='white', fontsize=9)
        leg.get_frame().set_alpha(0.5)

        # --- EL SELLO DE CALIDAD: AJUSTE DE MÁRGENES ---
        fig.subplots_adjust(left=0.12, right=0.95, top=0.90, bottom=0.15)

        # 5. Integración final
        canvas = FigureCanvasTkAgg(fig, master=self.content_frame)
        canvas.draw()
        
        widget_canvas = canvas.get_tk_widget()
        widget_canvas.pack(
            side="top",     
            anchor="nw",    
            padx=20,         
            pady=10,
            expand=True,    
            fill="none"   
        )
        plt.close(fig)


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

    def cargar_alertas_en_tabla(self):
        """
        Docstring for cargar_alertas_en_tabla
            tabal que muestra dodo lo que contiene la tabla de alert en home
        :param self: Description
        """
        try:
            conexion = sqlite3.connect("jitler_monitor.db")
            cursor = conexion.cursor()
            # Traemos las últimas 20 alertas para no saturar
            cursor.execute("SELECT componente, temperatura_alcanzada, timestamp FROM Alerts ORDER BY id DESC LIMIT 20")
            alertas = cursor.fetchall()
            conexion.close()

            if not alertas:
                ctk.CTkLabel(self.tabla_alertas, text="No hay alertas registradas. Sistema estable.", text_color="gray").pack(pady=20)
                return

            # Cabecera de la tabla (opcional)
            header = f"{'COMPONENTE':<15} | {'TEMP':<10} | {'FECHA Y HORA':<20}"
            ctk.CTkLabel(self.tabla_alertas, text=header, font=("Monospace", 12, "bold"), text_color="white").pack(fill="x", padx=10)

            # Insertar cada alerta como una fila
            for comp, temp, time in alertas:
                fila_texto = f"{comp:<15} | {temp:>5}°C     | {time}"
                # Usamos un color rojizo para resaltar que es una alerta
                label_fila = ctk.CTkLabel(self.tabla_alertas, text=fila_texto, font=("Monospace", 12), 
                                          text_color="#ffb86c", anchor="w", justify="left")
                label_fila.pack(fill="x", padx=10, pady=2)

        except Exception as e:
            print(f"Error al cargar tabla de alertas: {e}")

if __name__ == "__main__":
    gdb.inicializar_base_de_datos()
    app = PanelControl()
    app.mainloop()