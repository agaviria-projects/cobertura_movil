import mysql.connector
from mysql.connector import Error

try:
    conexion = mysql.connector.connect(
        host="localhost",
        port=1433,
        user="root",
        password=""   # o tu contraseña
    )
    if conexion.is_connected():
        print("✅ Conexión exitosa a MySQL")
except Error as e:
    print("❌ Error de conexión:", e)
