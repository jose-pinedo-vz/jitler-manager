import customtkinter as ctk
import time

import monitor as mn
import GestioDB as gdb

class JitlerHUD(ctk.CTk):
    def __init__(self):
        super().__init__()

        # transpatente
        self.overrideredirect(True)
        self.attributes("-topmost", True)
        
        self.wait_visibility(self) 
        
        self.attributes("-alpha", 0.8) 

        self.config(bg='black')
        
        

        ancho_v, alto_v = 500, 250
        margen_y = int(self.winfo_screenheight() * 0.05)
        self.geometry(f"{ancho_v}x{alto_v}+0+{margen_y}")

        COLOR_AMBAR = "#FFB000"   
        COLOR_NARANJA = "#FF7000" 
        FUENTE_CUADRADA = ("Monospace", 25, "bold") 


        self.frame = ctk.CTkFrame(self, fg_color="transparent")
        self.frame.pack(padx=10, pady=10, fill="both", expand=True)

        self.label_titulo = ctk.CTkLabel(
            self.frame, 
            text="> JITLER_MNGR_V1", 
            text_color=COLOR_NARANJA,
            font=("Monospace", 25, "bold")
        )
        self.label_titulo.pack(anchor="w")

        self.linea = ctk.CTkFrame(self.frame, height=2, fg_color=COLOR_AMBAR)
        self.linea.pack(fill="x", pady=5)

        self.info_cpu = ctk.CTkLabel(
            self.frame, 
            text="CPU TEMP: --°C | USED: --%", 
            text_color=COLOR_AMBAR,
            font=FUENTE_CUADRADA
        )
        self.info_cpu.pack(anchor="w", pady=2)

        self.info_gpu = ctk.CTkLabel(
            self.frame, 
            text="GPU TEMP: --°C", 
            text_color=COLOR_AMBAR,
            font=FUENTE_CUADRADA
        )
        self.info_gpu.pack(anchor="w", pady=2)

        # Lectura RAM
        self.info_ram = ctk.CTkLabel(
            self.frame, 
            text="RAM LOAD: --%  | USED: --GB", 
            text_color=COLOR_AMBAR,
            font=FUENTE_CUADRADA
        )
        self.info_ram.pack(anchor="w", pady=2)

        self.info_Vram = ctk.CTkLabel(
            self.frame, 
            text="VRAM USED: --GB", 
            text_color=COLOR_AMBAR,
            font=FUENTE_CUADRADA
        )
        self.info_Vram.pack(anchor="w", pady=2)

        # self.btn_exit = ctk.CTkButton(
        #     self, text="[X]", width=30, height=20, 
        #     fg_color="transparent", text_color="gray",
        #     hover_color="#333333", command=self.destroy
        # )
        # self.btn_exit.place(relx=0.85, rely=0.05)

        self.actualizar_interfaz()


    def actualizar_interfaz(self):
        try:
            datos_cr = mn.obtener_metricas_cpu_ram()
            datos_g = mn.obtener_metricas_gpu()

            self.info_cpu.configure(
                text=f"CPU TEMP: {datos_cr['cpu_temp']}°C | USED: {datos_cr['cpu_uso']}%"
            )
            
            self.info_gpu.configure(
                text=f"GPU TEMP: {datos_g['gpu_temp']}°C | USED: {datos_g['gpu_uso']}%"
            )
            
            self.info_ram.configure(
                text=f"RAM LOAD: {datos_cr['ram_porcentaje']}% | USED: {datos_cr['ram_usada']:.2f}GB"
            )
            
            self.info_Vram.configure(
                text=f"VRAM USED: {datos_g['vram_usada']:.2f}MB"
            )

            # 3. EL TRUCO MAESTRO: Programar la siguiente actualización
            # 1000 milisegundos = 1 segundos. 
            # Esto le dice a Python: "Dibuja la ventana y en 1 seg vuelve aquí"
            self.update_id = self.after(1000, self.actualizar_interfaz)
            gdb.recibirDatos(datos_cr['cpu_temp'], datos_g['gpu_temp'])


        except Exception as e:
            print(f"Error al actualizar el HUD: {e}")

    def destroy(self):
        # Si el reloj está activo, lo apagamos antes de destruir la ventana
        if hasattr(self, 'update_id'):
            self.after_cancel(self.update_id)
        super().destroy()
        gdb.mostrar_reporte_debug()


def HUD():
    app = JitlerHUD()
    app.config(bg='black')
    return app