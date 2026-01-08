import psutil
import pynvml
import os
import time

# --- CONFIGURACIÓN Y CONSTANTES ---
# conbiente de bytes a gigabytes o megabites segun la potencia ya sea al ^2 o al ^3
CONVERSION_GB = 1024**3
CONVERSION_MB = 1024**2

def limpiar_pantalla():
    """Limpia la terminal según el sistema operativo."""
    os.system('cls' if os.name == 'nt' else 'clear')

def obtener_metricas_cpu_ram():
    """Recolecta datos de procesador y memoria RAM."""
    mem = psutil.virtual_memory()
    uso_cpu = psutil.cpu_percent(interval=1)
    
    # Intentar obtener temperatura
    temps = psutil.sensors_temperatures()
    temp_cpu = temps['coretemp'][0].current if 'coretemp' in temps else 0
    
    return {
        "cpu_uso": uso_cpu,
        "cpu_temp": temp_cpu,
        "ram_total": mem.total / CONVERSION_GB,
        "ram_usada": mem.used / CONVERSION_GB,
        "ram_porcentaje": mem.percent
    }

def obtener_metricas_gpu():
    """Recolecta datos de la NVIDIA GTX 1650."""
    datos_gpu = {}
    try:
        pynvml.nvmlInit()
        handle = pynvml.nvmlDeviceGetHandleByIndex(0)
        
        util = pynvml.nvmlDeviceGetUtilizationRates(handle)
        temp = pynvml.nvmlDeviceGetTemperature(handle, pynvml.NVML_TEMPERATURE_GPU)
        mem_gpu = pynvml.nvmlDeviceGetMemoryInfo(handle)
        
        datos_gpu = {
            "gpu_temp": temp,
            "gpu_uso": util.gpu,
            "vram_usada": mem_gpu.used / CONVERSION_MB
        }
    except Exception as e:
        datos_gpu = {"error": str(e)}
    finally:
        pynvml.nvmlShutdown()
    return datos_gpu

def mostrar_tablero(cpu_ram, gpu):
    """Imprime los datos de forma armónica y limpia."""
    limpiar_pantalla()
    print("="*40)
    print(f"{'JITLER MANAGER - VICTUS HEALTH':^40}")
    print("="*40)
    
    # Sección CPU/RAM
    print(f" CPU: {cpu_ram['cpu_uso']:>5}%  |  Temp: {cpu_ram['cpu_temp']}°C")
    print(f" RAM: {cpu_ram['ram_porcentaje']:>5}%  |  Uso:  {cpu_ram['ram_usada']:.2f}/{cpu_ram['ram_total']:.2f} GB")
    
    print("-"*40)

    if "error" not in gpu:
        print(f" GPU: {gpu['gpu_uso']:>5}%  |  Temp: {gpu['gpu_temp']}°C")
        print(f" VRAM: {gpu['vram_usada']:.2f} MB")
    else:
        print(f" GPU: No detectada ({gpu['error']})")
    
    print("="*40)
    print(" Presiona Ctrl+C para salir...")

if __name__ == "__main__":
    try:
        while True:
            datos_cr = obtener_metricas_cpu_ram()
            datos_g = obtener_metricas_gpu()
            mostrar_tablero(datos_cr, datos_g)
            time.sleep(2) # Pausa armónica
    except KeyboardInterrupt:
        print("\n[!] Monitoreo detenido por el usuario.")