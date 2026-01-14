import time 
from datetime import datetime
import sqlite3

stats_sesion = {
    "cpu_max": 0.0,
    "cpu_suma": 0.0,
    "gpu_max": 0.0,
    "gpu_suma": 0.0,
    "conteo_lecturas": 0,
    "id_sesion": None,
    "inicio_objeto": None
}

def recibirDatos(cpu, gpu):
    if cpu > stats_sesion["cpu_max"]:
        stats_sesion["cpu_max"] = cpu
        
    if gpu > stats_sesion["gpu_max"]:
        stats_sesion["gpu_max"] = gpu

    # 2. Acumular para el promedio (Matemáticas de Master)
    stats_sesion["cpu_suma"] += cpu
    stats_sesion["gpu_suma"] += gpu
    stats_sesion["conteo_lecturas"] += 1

    # 3. Lógica de Alerta Crítica (Disparo inmediato al disco)
    if gpu >= 90 or cpu >= 80:
        # Aquí llamaríamos a la función que inserta en la tabla 'Alerts'
        # Porque las emergencias sí se graban al momento, no al final.
        registrar_alerta_db(cpu, gpu)

    # Solo para debug en consola
    # print(f"CPU: {cpu}°C | Max: {stats_sesion['cpu_max']}°C")
    # print(f"GPU: {gpu}°C | Max: {stats_sesion['gpu_max']}°C")


def mostrar_reporte_debug():
    if stats_sesion["conteo_lecturas"] == 0:
        print("\n[DEBUG] Sesión vacía. No se guardará nada en la DB.")
        return

    # 2. Cálculos finales (Promedios y Tiempo)
    cpu_avg = stats_sesion["cpu_suma"] / stats_sesion["conteo_lecturas"]
    gpu_avg = stats_sesion["gpu_suma"] / stats_sesion["conteo_lecturas"]
    
    fecha_fin_obj = datetime.now()
    fecha_inicio_texto = stats_sesion["inicio_objeto"].strftime("%Y-%m-%d %H:%M:%S")
    fecha_fin_texto = fecha_fin_obj.strftime("%Y-%m-%d %H:%M:%S")
    
    # Calculamos la duración (en minutos)
    diferencia = fecha_fin_obj - stats_sesion["inicio_objeto"]
    duracion_min = int(diferencia.total_seconds() / 60)

    # 3. Guardado en SQLite (Un solo INSERT con todo)
    try:
        conexion = sqlite3.connect("jitler_monitor.db")
        cursor = conexion.cursor()
        
        cursor.execute('''
            INSERT INTO Sessions (
                fecha_inicio, fecha_fin, cpu_max, cpu_avg, 
                gpu_max, gpu_avg, duracion_minutos
            ) VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (
            fecha_inicio_texto, 
            fecha_fin_texto, 
            stats_sesion["cpu_max"], 
            cpu_avg, 
            stats_sesion["gpu_max"], 
            gpu_avg, 
            duracion_min
        ))
        
        # Obtenemos el ID de esta sesión por si hubo alertas previas
        stats_sesion["id_sesion"] = cursor.lastrowid
        
        conexion.commit()
        conexion.close()
        
        # print("\n" + "="*40)
        # print(f"   SESIÓN #{stats_sesion['id_sesion']} GUARDADA EN DISCO")
        # print(f"   Duración: {duracion_min} min | Registros: {stats_sesion['conteo_lecturas']}")
        # print("="*40)
        
    except sqlite3.Error as e:
        print(f"Error al guardar en la base de datos: {e}")



def inicializar_base_de_datos():
    conexion = sqlite3.connect("jitler_monitor.db")
    cursor = conexion.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha_inicio TEXT,
            fecha_fin TEXT,
            cpu_max REAL,
            gpu_max REAL,
            cpu_avg REAL,
            gpu_avg REAL,
            duracion_minutos INTEGER
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS Alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id INTEGER,
            componente TEXT,
            temperatura_alcanzada REAL,
            timestamp TEXT,
            FOREIGN KEY (session_id) REFERENCES Sessions (id)
        )
    ''')

    conexion.commit()
    conexion.close()
    # print("--- Base de datos 'jitler_monitor.db' lista y verificada ---")



def registrar_alerta_db(cpu, gpu):
    """
    Registra una emergencia térmica en la tabla Alerts.
    Se ejecuta en tiempo real cuando se cruzan los umbrales.
    """
    try:
        conexion = sqlite3.connect("jitler_monitor.db")
        cursor = conexion.cursor()
        
        timestamp_actual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Nota de Master: session_id puede ser None si la sesión aún no se guarda.
        # Guardamos el ID actual o un marcador de 'Sesión en curso' (0 o None)
        session_id = stats_sesion.get("id_sesion", None)

        # Lógica para registrar qué componente disparó la alerta
        if cpu >= 80:
            cursor.execute('''
                INSERT INTO Alerts (session_id, componente, temperatura_alcanzada, timestamp)
                VALUES (?, ?, ?, ?)
            ''', (session_id, "CPU", cpu, timestamp_actual))
            
        if gpu >= 90:
            cursor.execute('''
                INSERT INTO Alerts (session_id, componente, temperatura_alcanzada, timestamp)
                VALUES (?, ?, ?, ?)
            ''', (session_id, "GPU", gpu, timestamp_actual))

        conexion.commit()
        conexion.close()
    except sqlite3.Error as e:
        print(f"Error crítico al registrar alerta: {e}")