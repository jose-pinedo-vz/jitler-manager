import sqlite3

def leer_historial_completo():
    conexion = sqlite3.connect("jitler_monitor.db")
    cursor = conexion.cursor()
    
    # Encabezado más ancho para incluir la GPU
    print("\n" + "="*110)
    print(f"{'ID':<3} | {'INICIO':<20} | {'FIN':<20} | {'CPU MAX':<8} | {'CPU AVG':<8} | {'GPU MAX':<8} | {'GPU AVG':<8}")
    print("-" * 110)
    
    # AHORA pedimos todas las columnas necesarias
    cursor.execute("SELECT id, fecha_inicio, fecha_fin, cpu_max, cpu_avg, gpu_max, gpu_avg FROM Sessions")
    filas = cursor.fetchall()
    
    for fila in filas:
        # Fila[5] y Fila[6] son GPU Max y GPU Avg
        print(f"{fila[0]:<3} | {str(fila[1]):<20} | {str(fila[2]):<20} | {fila[3]:<8.1f} | {fila[4]:<8.1f} | {fila[5]:<8.1f} | {fila[6]:<8.1f}")
    
    print("="*110 + "\n")
    conexion.close()

if __name__ == "__main__":
    leer_historial_completo()