import time 
from datetime import datetime
import sqlite3

def recibirDatos(cpu, gpu, fecha_texto):
    print(cpu)
    print(gpu)
    print(fecha_texto)

def preparar_base_datos():
    conexion = sqlite3.connect("jitler_monitor.db")
    cursor = conexion.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sesiones (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            inicio TEXT,
            cpu_max REAL DEFAULT 0,
            gpu_max REAL DEFAULT 0
        )
    ''')
    conexion.commit()
    conexion.close()


preparar_base_datos()