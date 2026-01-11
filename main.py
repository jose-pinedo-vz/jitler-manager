import customtkinter as ctk
from datetime import datetime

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

        self.btn_settings = ctk.CTkButton(self.sidebar_frame, text="AJUSTES", 
                                          fg_color="transparent", text_color="white",
                                          hover_color=self.VERDE, command=self.mostrar_settings,
                                          font=FUENTE_BOTONES, height=40)
        self.btn_settings.pack(pady=10, padx=10)

        self.content_frame = ctk.CTkFrame(self, corner_radius=15, fg_color="#121212")
        self.content_frame.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")

        self.mostrar_home()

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

if __name__ == "__main__":
    gdb.preparar_base_datos()
    app = PanelControl()
    app.mainloop()