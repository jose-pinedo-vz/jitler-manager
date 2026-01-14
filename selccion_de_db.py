import sqlite3

def obtener_records_historicos():
    try:
        conexion = sqlite3.connect("jitler_monitor.db")
        cursor = conexion.cursor()
            
        # Consultamos el valor máximo de ambas columnas
        cursor.execute("SELECT MAX(cpu_max), MAX(gpu_max) FROM Sessions")
        resultado = cursor.fetchone()
        conexion.close()

        # resultado[0] es el CPU, resultado[1] es la GPU
        cpu_top = resultado[0] if resultado[0] is not None else 0
        gpu_top = resultado[1] if resultado[1] is not None else 0

        # print(f"Récord histórico CPU: {cpu_top}°C")
        # print(f"Récord histórico GPU: {gpu_top}°C")
            
        return cpu_top, gpu_top

    except sqlite3.Error as e:
        print(f"Error al consultar récords: {e}")
        return 0, 0