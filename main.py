import customtkinter as ctk

import interfazprincipal as ip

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

        # 3. CREAR CONTENEDOR DE CONTENIDO
        self.content_frame = ctk.CTkFrame(self, corner_radius=15, fg_color="#121212")
        self.content_frame.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")

        # Mostrar Home por defecto
        self.mostrar_home()

    def limpiar_contenido(self):
        """Elimina todo lo que hay en el frame de contenido para dibujar lo nuevo"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()

    def mostrar_home(self):
        self.limpiar_contenido()
        label = ctk.CTkLabel(self.content_frame, text="BIENVENIDO AL SISTEMA JITLER", 
                             font=("Monospace", 40, "bold"), text_color=self.VERDE)
        label.pack(pady=50)
        info = ctk.CTkLabel(self.content_frame, text="Estado del Monitoreo: ACTIVO", text_color="white")
        info.pack()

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
        self.btn_ventanaMonitoreo.place(relx=0.80, rely=0.95, anchor="sw")


    def mostrar_settings(self):
        self.limpiar_contenido()
        label = ctk.CTkLabel(self.content_frame, text="CONFIGURACIÓN", 
                             font=("Monospace", 22, "bold"), text_color=self.AMBAR)
        label.pack(pady=50)
        # Aquí irán tus futuros ajustes
        ctk.CTkSwitch(self.content_frame, text="Guardar en Base de Datos", progress_color=self.VERDE).pack(pady=10)
        ctk.CTkSwitch(self.content_frame, text="Iniciar con Windows", progress_color=self.VERDE).pack(pady=10)


    def controlar_hud(self):
        # ¿La ventana no existe o ya fue destruida?
        if self.hud_ventana is None or not self.hud_ventana.winfo_exists():
            
            # Ejecutamos la función y guardamos el objeto retornado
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
    app = PanelControl()
    app.mainloop()