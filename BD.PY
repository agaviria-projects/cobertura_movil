# -*- coding: utf-8 -*-
"""
============================================
 Script: crear_y_cargar_cobertura_colombia.py
 Autor: ChatGPT (GPT-5)
 Fecha: 2025-11-02
 Descripción:
    Crea la base de datos 'cobertura_colombia' en MySQL,
    genera todas las tablas normalizadas e inserta los
    datos desde el archivo CSV original
    'cobertura_colombia_2017_2024.csv'.
============================================
"""

# ============================================================
# 1️⃣ Importar librerías
# ============================================================
import pandas as pd
import mysql.connector
from mysql.connector import Error

# ============================================================
# 2️⃣ Conexión inicial a MySQL (sin seleccionar base)
# ============================================================
try:
    conexion = mysql.connector.connect(
        host="localhost",
        port=1433,
        user="root",               # ⚠️ Cambia según tu usuario MySQL
        password=""   # ⚠️ Cambia según tu contraseña
    )
    cursor = conexion.cursor()
    print("✅ Conexión exitosa a MySQL.")
except Error as e:
    print("❌ Error de conexión:", e)
    exit()

# ============================================================
# 3️⃣ Crear base de datos
# ============================================================
cursor.execute("""
CREATE DATABASE IF NOT EXISTS cobertura_colombia
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;
""")
cursor.execute("USE cobertura_colombia;")
print("📦 Base de datos 'cobertura_colombia' creada o existente.")

# ============================================================
# 4️⃣ Crear tablas
# ============================================================
script_sql = """
-- ============================================
-- 1️⃣ Tabla: Departamentos
-- ============================================
CREATE TABLE IF NOT EXISTS departamentos (
    cod_departamento INT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL
) ENGINE=InnoDB;

-- ============================================
-- 2️⃣ Tabla: Municipios
-- ============================================
CREATE TABLE IF NOT EXISTS municipios (
    cod_municipio INT PRIMARY KEY,
    nombre VARCHAR(150) NOT NULL,
    cabecera_municipal VARCHAR(5),
    cod_departamento INT NOT NULL,
    FOREIGN KEY (cod_departamento) REFERENCES departamentos(cod_departamento)
        ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;

-- ============================================
-- 3️⃣ Tabla: Centros Poblados
-- ============================================
CREATE TABLE IF NOT EXISTS centros_poblados (
    cod_centro_poblado INT PRIMARY KEY,
    nombre VARCHAR(150) NOT NULL,
    cod_municipio INT NOT NULL,
    altitud_msnm INT,
    precipitacion_media DECIMAL(8,2),
    FOREIGN KEY (cod_municipio) REFERENCES municipios(cod_municipio)
        ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;

-- ============================================
-- 4️⃣ Tabla: Proveedores
-- ============================================
CREATE TABLE IF NOT EXISTS proveedores (
    id_proveedor INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(150) UNIQUE NOT NULL
) ENGINE=InnoDB;

-- ============================================
-- 5️⃣ Tabla: Indicadores Socioeconómicos
-- ============================================
CREATE TABLE IF NOT EXISTS indicadores_socioeconomicos (
    id_indicador INT AUTO_INCREMENT PRIMARY KEY,
    cod_municipio INT NOT NULL,
    anio INT NOT NULL,
    estrato_promedio DECIMAL(3,1),
    ingreso_promedio_hogar DECIMAL(12,2),
    tasa_pobreza DECIMAL(5,2),
    indice_nbi DECIMAL(5,2),
    tasa_desempleo DECIMAL(5,2),
    tasa_electrificacion DECIMAL(5,2),
    pct_hogares_internet DECIMAL(5,2),
    inv_publica_per_capita DECIMAL(12,2),
    FOREIGN KEY (cod_municipio) REFERENCES municipios(cod_municipio)
        ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;

-- ============================================
-- 6️⃣ Tabla: Cobertura Móvil
-- ============================================
CREATE TABLE IF NOT EXISTS cobertura_movil (
    id_cobertura INT AUTO_INCREMENT PRIMARY KEY,
    anio INT NOT NULL,
    trimestre INT,
    id_proveedor INT NOT NULL,
    cod_departamento INT NOT NULL,
    cod_municipio INT NOT NULL,
    cod_centro_poblado INT,
    cobertura_2g DECIMAL(5,2),
    cobertura_3g DECIMAL(5,2),
    cobertura_hspa_hspa_dc DECIMAL(5,2),
    cobertura_4g DECIMAL(5,2),
    cobertura_lte DECIMAL(5,2),
    cobertura_5g DECIMAL(5,2),
    FOREIGN KEY (id_proveedor) REFERENCES proveedores(id_proveedor)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    FOREIGN KEY (cod_departamento) REFERENCES departamentos(cod_departamento)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    FOREIGN KEY (cod_municipio) REFERENCES municipios(cod_municipio)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    FOREIGN KEY (cod_centro_poblado) REFERENCES centros_poblados(cod_centro_poblado)
        ON UPDATE CASCADE ON DELETE SET NULL
) ENGINE=InnoDB;
"""

for statement in script_sql.split(";"):
    if statement.strip():
        cursor.execute(statement)
print("🧱 Tablas creadas correctamente.")

# ============================================================
# 5️⃣ Cargar CSV y preparar DataFrames
# ============================================================
ruta_csv = r"cobertura_colombia_2017_2024.csv"
df = pd.read_csv(ruta_csv)
df.columns = df.columns.str.strip().str.upper()

departamentos = df[['COD_DEPARTAMENTO', 'DEPARTAMENTO']].drop_duplicates()
municipios = df[['COD_MUNICIPIO', 'MUNICIPIO', 'CABECERA_MUNICIPAL', 'COD_DEPARTAMENTO']].drop_duplicates()
centros_poblados = df[['COD_CENTRO_POBLADO', 'CENTRO_POBLADO', 'COD_MUNICIPIO', 'ALTITUD_MSNM', 'PRECIPITACION_MEDIA']].drop_duplicates()
proveedores = df[['PROVEEDOR']].drop_duplicates()
indicadores = df[['COD_MUNICIPIO', 'AÑO', 'ESTRATO_PROMEDIO', 'INGRESO_PROMEDIO_HOGAR',
                  'TASA_POBREZA', 'INDICE_NBI', 'TASA_DESEMPLEO',
                  'TASA_ELECTRIFICACION', 'PCT_HOGARES_INTERNET', 'INV_PUBLICA_PER_CAPITA']].drop_duplicates()
cobertura = df[['AÑO', 'TRIMESTRE', 'PROVEEDOR', 'COD_DEPARTAMENTO', 'COD_MUNICIPIO',
                'COD_CENTRO_POBLADO', 'COBERTURA_2G', 'COBERTURA_3G',
                'COBERTURA_HSPA_HSPA_DC', 'COBERTUTA_4G', 'COBERTURA_LTE', 'COBERTURA_5G']]

# ============================================================
# 6️⃣ Función auxiliar para inserciones
# ============================================================
def insertar(query, valores):
    try:
        cursor.execute(query, valores)
    except Error as e:
        if "Duplicate entry" not in str(e):
            print("⚠️ Error:", e)

# ============================================================
# 7️⃣ Insertar datos
# ============================================================
print("➡ Insertando Departamentos...")
for _, f in departamentos.iterrows():
    insertar("INSERT INTO departamentos VALUES (%s,%s)", (int(f['COD_DEPARTAMENTO']), f['DEPARTAMENTO']))

print("➡ Insertando Municipios...")
for _, f in municipios.iterrows():
    insertar("""INSERT INTO municipios VALUES (%s,%s,%s,%s)""",
             (int(f['COD_MUNICIPIO']), f['MUNICIPIO'], str(f['CABECERA_MUNICIPAL']), int(f['COD_DEPARTAMENTO'])))

print("➡ Insertando Centros Poblados...")
for _, f in centros_poblados.iterrows():
    insertar("""INSERT INTO centros_poblados VALUES (%s,%s,%s,%s,%s)""",
             (int(f['COD_CENTRO_POBLADO']), f['CENTRO_POBLADO'], int(f['COD_MUNICIPIO']),
              f['ALTITUD_MSNM'] if not pd.isna(f['ALTITUD_MSNM']) else None,
              f['PRECIPITACION_MEDIA'] if not pd.isna(f['PRECIPITACION_MEDIA']) else None))

print("➡ Insertando Proveedores...")
for _, f in proveedores.iterrows():
    insertar("INSERT INTO proveedores (nombre) VALUES (%s)", (f['PROVEEDOR'],))

# Diccionario de proveedores
cursor.execute("SELECT id_proveedor, nombre FROM proveedores")
proveedor_dict = {nombre: id_prov for id_prov, nombre in cursor.fetchall()}

print("➡ Insertando Indicadores...")
for _, f in indicadores.iterrows():
    insertar("""INSERT INTO indicadores_socioeconomicos
        (cod_municipio, anio, estrato_promedio, ingreso_promedio_hogar, tasa_pobreza,
         indice_nbi, tasa_desempleo, tasa_electrificacion, pct_hogares_internet, inv_publica_per_capita)
         VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
        (int(f['COD_MUNICIPIO']), int(f['AÑO']), f['ESTRATO_PROMEDIO'], f['INGRESO_PROMEDIO_HOGAR'],
         f['TASA_POBREZA'], f['INDICE_NBI'], f['TASA_DESEMPLEO'], f['TASA_ELECTRIFICACION'],
         f['PCT_HOGARES_INTERNET'], f['INV_PUBLICA_PER_CAPITA']))

print("➡ Insertando Cobertura Móvil...")
for _, f in cobertura.iterrows():
    proveedor_id = proveedor_dict.get(f['PROVEEDOR'])
    insertar("""INSERT INTO cobertura_movil
        (anio, trimestre, id_proveedor, cod_departamento, cod_municipio, cod_centro_poblado,
         cobertura_2g, cobertura_3g, cobertura_hspa_hspa_dc, cobertura_4g, cobertura_lte, cobertura_5g)
         VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
        (int(f['AÑO']), int(f['TRIMESTRE']), proveedor_id, int(f['COD_DEPARTAMENTO']),
         int(f['COD_MUNICIPIO']), int(f['COD_CENTRO_POBLADO']) if not pd.isna(f['COD_CENTRO_POBLADO']) else None,
         f['COBERTURA_2G'], f['COBERTURA_3G'], f['COBERTURA_HSPA_HSPA_DC'],
         f['COBERTUTA_4G'], f['COBERTURA_LTE'], f['COBERTURA_5G']))

# ============================================================
# 8️⃣ Finalizar
# ============================================================
conexion.commit()
cursor.close()
conexion.close()
print("✅ Proceso completado con éxito.")
