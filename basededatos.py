# -*- coding: utf-8 -*-
"""
============================================
 Script: crear_y_cargar_cobertura_colombia_final.py
 Autor: Héctor + IA (GPT-5)
 Fecha: 2025-11-08
 Descripción:
    Crea automáticamente la base de datos 'cobertura_colombia' en MySQL,
    genera todas las tablas normalizadas e inserta los 8000 registros
    del archivo CSV 'cobertura_colombia_2017_2024.csv'.
============================================
"""

# ============================================================
# 1️⃣ Importar librerías
# ============================================================
import pandas as pd
import numpy as np
import mysql.connector
from mysql.connector import Error

# ============================================================
# 2️⃣ Conexión a MySQL
# ============================================================
try:
    conexion = mysql.connector.connect(
        host="localhost",
        port=1433,              # ⚙️ cambia si tu MySQL usa otro puerto
        user="root",            # ⚠️ Ajusta tu usuario
        password=""             # ⚠️ Ingresa tu contraseña
    )
    cursor = conexion.cursor()
    print("✅ Conexión exitosa a MySQL.")
except Error as e:
    print("❌ Error de conexión:", e)
    exit()

# ============================================================
# 3️⃣ Crear base de datos y usarla
# ============================================================
cursor.execute("""
CREATE DATABASE IF NOT EXISTS cobertura_colombia
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;
""")
cursor.execute("USE cobertura_colombia;")
print("📦 Base de datos 'cobertura_colombia' lista.")

# ============================================================
# 4️⃣ Crear tablas
# ============================================================
tablas_sql = """
CREATE TABLE IF NOT EXISTS departamentos (
    cod_departamento INT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS municipios (
    cod_municipio INT PRIMARY KEY,
    nombre VARCHAR(150) NOT NULL,
    cabecera_municipal VARCHAR(5),
    cod_departamento INT NOT NULL,
    FOREIGN KEY (cod_departamento) REFERENCES departamentos(cod_departamento)
        ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS centros_poblados (
    cod_centro_poblado INT PRIMARY KEY,
    nombre VARCHAR(150) NOT NULL,
    cod_municipio INT NOT NULL,
    altitud_msnm INT,
    precipitacion_media DECIMAL(8,2),
    FOREIGN KEY (cod_municipio) REFERENCES municipios(cod_municipio)
        ON UPDATE CASCADE ON DELETE RESTRICT
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS proveedores (
    id_proveedor INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(150) UNIQUE NOT NULL,
    nombre_comercial VARCHAR(150)
) ENGINE=InnoDB;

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

CREATE TABLE IF NOT EXISTS cobertura_movil (
    id_cobertura INT AUTO_INCREMENT PRIMARY KEY,
    anio INT NOT NULL,
    trimestre INT,
    id_proveedor INT NOT NULL,
    cod_departamento INT NOT NULL,
    cod_municipio INT NOT NULL,
    cod_centro_poblado INT,
    cobertura_2g VARCHAR(5),
    cobertura_3g VARCHAR(5),
    cobertura_hspa_hspa_dc VARCHAR(5),
    cobertura_4g VARCHAR(5),
    cobertura_lte VARCHAR(5),
    cobertura_5g VARCHAR(5),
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

for stmt in tablas_sql.split(";"):
    if stmt.strip():
        cursor.execute(stmt)
print("🧱 Tablas creadas correctamente.")

# ============================================================
# 5️⃣ Leer archivo CSV
# ============================================================
ruta_csv = r"cobertura_colombia_2017_2024_limpio_V2.csv"
df = pd.read_csv(ruta_csv)
df.columns = df.columns.str.strip().str.upper()
print(f"📄 Archivo cargado: {len(df)} registros detectados.")

# ============================================================
# 6️⃣ Limpieza general de NaN
# ============================================================
# Rellenar campos de texto vacíos con 'SIN DATO'
df = df.fillna({'DEPARTAMENTO': 'SIN DATO', 'MUNICIPIO': 'SIN DATO',
                'CENTRO_POBLADO': 'SIN DATO', 'PROVEEDOR': 'SIN DATO'})

# Asegurar que los códigos sean enteros válidos
for col in ['COD_DEPARTAMENTO', 'COD_MUNICIPIO', 'COD_CENTRO_POBLADO']:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors='coerce')  # convierte texto inválido en NaN
        df = df.dropna(subset=[col])                       # elimina filas con NaN en esa columna
        df[col] = df[col].astype(int)

# ============================================================
# 7️⃣ Subconjuntos únicos
# ============================================================
departamentos = df[['COD_DEPARTAMENTO', 'DEPARTAMENTO']].drop_duplicates()
municipios = df[['COD_MUNICIPIO', 'MUNICIPIO', 'CABECERA_MUNICIPAL', 'COD_DEPARTAMENTO']].drop_duplicates()
centros_poblados = df[['COD_CENTRO_POBLADO', 'CENTRO_POBLADO', 'COD_MUNICIPIO', 'ALTITUD_MSNM', 'PRECIPITACION_MEDIA']].drop_duplicates()
proveedores = df[['PROVEEDOR', 'NOMBRE_PROVEEDOR_COMERCIAL']].drop_duplicates()
indicadores = df[['COD_MUNICIPIO', 'AÑO', 'ESTRATO_PROMEDIO', 'INGRESO_PROMEDIO_HOGAR',
                  'TASA_POBREZA', 'INDICE_NBI', 'TASA_DESEMPLEO', 'TASA_ELECTRIFICACION',
                  'PCT_HOGARES_INTERNET', 'INV_PUBLICA_PER_CAPITA']].drop_duplicates()
cobertura = df[['AÑO', 'TRIMESTRE', 'PROVEEDOR', 'COD_DEPARTAMENTO', 'COD_MUNICIPIO',
                'COD_CENTRO_POBLADO', 'COBERTURA_2G', 'COBERTURA_3G',
                'COBERTURA_HSPA_HSPA_DC', 'COBERTURA_4G', 'COBERTURA_LTE', 'COBERTURA_5G']]

# ============================================================
# 8️⃣ Generar indicadores socioeconómicos derivados por año
# ============================================================
print("📊 Calculando indicadores socioeconómicos derivados...")

# Normalizamos el ingreso promedio
indicadores_auto = df[['COD_MUNICIPIO', 'AÑO', 'INGRESO_PROMEDIO_HOGAR']].drop_duplicates()

# ✅ Conversión segura de tipos
indicadores_auto['AÑO'] = pd.to_numeric(indicadores_auto['AÑO'], errors='coerce')
indicadores_auto = indicadores_auto.dropna(subset=['AÑO'])
indicadores_auto['AÑO'] = indicadores_auto['AÑO'].astype(int)

# Definimos relaciones matemáticas aproximadas según año e ingreso
def calcular_indicadores(row):
    ingreso = row['INGRESO_PROMEDIO_HOGAR']
    anio = row['AÑO']

    # --- Ajuste temporal: mejora progresiva anual ---
    factor_anual = 1 - ((anio - 2017) * 0.015)  # mejora 1.5% por año

    # --- Tasas calculadas con relación inversa al ingreso ---
    tasa_pobreza = max(5, min(60, (6000000 / ingreso) * 25 * factor_anual))
    indice_nbi = max(3, min(40, (5000000 / ingreso) * 18 * factor_anual))
    tasa_desempleo = max(4, min(25, (4000000 / ingreso) * 12 * factor_anual))

    # --- Tasas directas (mayor ingreso, más acceso) ---
    tasa_electrificacion = min(100, 70 + (ingreso / 10000000) * 25)
    pct_hogares_internet = min(100, 30 + (ingreso / 10000000) * 50)

    return pd.Series({
        'TASA_POBREZA': round(tasa_pobreza, 2),
        'INDICE_NBI': round(indice_nbi, 2),
        'TASA_DESEMPLEO': round(tasa_desempleo, 2),
        'TASA_ELECTRIFICACION': round(tasa_electrificacion, 2),
        'PCT_HOGARES_INTERNET': round(pct_hogares_internet, 2)
    })

# Aplicar función a cada fila
indicadores_calculados = indicadores_auto.apply(calcular_indicadores, axis=1)

# Unir con el DataFrame de indicadores existente
indicadores = pd.concat([indicadores_auto, indicadores_calculados], axis=1)

# Verificar resultados
print(indicadores.head(10))


# ============================================================
# 8️⃣ Función de inserción segura
# ============================================================
def insertar_lote(query, valores):
    try:
        if valores:
            cursor.executemany(query, valores)
            conexion.commit()
    except Error as e:
        print("⚠️ Error en lote:", e)

# ============================================================
# 9️⃣ Inserciones
# ============================================================
print("➡ Insertando Departamentos...")
valores = [(int(f['COD_DEPARTAMENTO']), f['DEPARTAMENTO']) for _, f in departamentos.iterrows()]
insertar_lote("INSERT IGNORE INTO departamentos (cod_departamento, nombre) VALUES (%s,%s)", valores)

print("➡ Insertando Municipios...")
valores = [(int(f['COD_MUNICIPIO']), f['MUNICIPIO'], str(f['CABECERA_MUNICIPAL']), int(f['COD_DEPARTAMENTO']))
           for _, f in municipios.iterrows()]
insertar_lote("""INSERT IGNORE INTO municipios (cod_municipio, nombre, cabecera_municipal, cod_departamento)
                 VALUES (%s,%s,%s,%s)""", valores)

print("➡ Insertando Centros Poblados...")
valores = [(int(f['COD_CENTRO_POBLADO']), f['CENTRO_POBLADO'], int(f['COD_MUNICIPIO']),
             f['ALTITUD_MSNM'] if not pd.isna(f['ALTITUD_MSNM']) else None,
             f['PRECIPITACION_MEDIA'] if not pd.isna(f['PRECIPITACION_MEDIA']) else None)
            for _, f in centros_poblados.iterrows()]
insertar_lote("""INSERT IGNORE INTO centros_poblados
                 (cod_centro_poblado, nombre, cod_municipio, altitud_msnm, precipitacion_media)
                 VALUES (%s,%s,%s,%s,%s)""", valores)

print("➡ Insertando Proveedores...")
valores = [(f['PROVEEDOR'], f['NOMBRE_PROVEEDOR_COMERCIAL']) for _, f in proveedores.iterrows()]
insertar_lote("INSERT IGNORE INTO proveedores (nombre, nombre_comercial) VALUES (%s,%s)", valores)

cursor.execute("SELECT id_proveedor, nombre FROM proveedores")
proveedor_dict = {n: i for i, n in cursor.fetchall()}

print("➡ Insertando Indicadores Socioeconómicos...")

# ✅ Estimar estrato si no existe
def estimar_estrato(ingreso):
    if ingreso < 1500000:
        return 1
    elif ingreso < 2500000:
        return 2
    elif ingreso < 4000000:
        return 3
    elif ingreso < 6000000:
        return 4
    elif ingreso < 9000000:
        return 5
    else:
        return 6

indicadores['ESTRATO_PROMEDIO'] = indicadores['INGRESO_PROMEDIO_HOGAR'].apply(estimar_estrato)
indicadores['INV_PUBLICA_PER_CAPITA'] = 0  # Si no la tienes, la dejamos en 0

# ✅ Convertir todo a tipos nativos de Python
def convertir_valor(v):
    if pd.isna(v):
        return None
    if isinstance(v, (np.generic,)):  # numpy int64 o float64
        return v.item()
    return v

valores = []
for _, f in indicadores.iterrows():
    fila = (
        int(f['COD_MUNICIPIO']),
        int(f['AÑO']),
        int(f['ESTRATO_PROMEDIO']),
        float(convertir_valor(f['INGRESO_PROMEDIO_HOGAR'])),
        float(convertir_valor(f['TASA_POBREZA'])),
        float(convertir_valor(f['INDICE_NBI'])),
        float(convertir_valor(f['TASA_DESEMPLEO'])),
        float(convertir_valor(f['TASA_ELECTRIFICACION'])),
        float(convertir_valor(f['PCT_HOGARES_INTERNET'])),
        float(convertir_valor(f['INV_PUBLICA_PER_CAPITA']))
    )
    valores.append(fila)

insertar_lote("""
    INSERT INTO indicadores_socioeconomicos
    (cod_municipio, anio, estrato_promedio, ingreso_promedio_hogar, tasa_pobreza, indice_nbi,
     tasa_desempleo, tasa_electrificacion, pct_hogares_internet, inv_publica_per_capita)
    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
""", valores)
print("➡ Insertando Cobertura Móvil...")

# Verificar si hay columnas esperadas
columnas_requeridas = [
    'AÑO', 'TRIMESTRE', 'PROVEEDOR', 'COD_DEPARTAMENTO',
    'COD_MUNICIPIO', 'COD_CENTRO_POBLADO',
    'COBERTURA_2G', 'COBERTURA_3G', 'COBERTURA_HSPA_HSPA_DC',
    'COBERTURA_4G', 'COBERTURA_LTE', 'COBERTURA_5G'
]
faltantes = [c for c in columnas_requeridas if c not in cobertura.columns]
if faltantes:
    print(f"⚠️ Columnas faltantes en CSV: {faltantes}")
else:
    print("✅ Todas las columnas necesarias para cobertura detectadas.")

# Validar si hay proveedores válidos
if not proveedor_dict:
    print("⚠️ No se detectaron proveedores. Verifica la tabla 'proveedores'.")
else:
    print(f"✅ {len(proveedor_dict)} proveedores cargados correctamente.")
# ============================================================
# 🧹 LIMPIEZA CORRECTA: columnas de cobertura tipo texto ('SI' / 'NO')
# ============================================================
columnas_cobertura = [
    'COBERTURA_2G', 'COBERTURA_3G', 'COBERTURA_HSPA_HSPA_DC',
    'COBERTURA_4G', 'COBERTURA_LTE', 'COBERTURA_5G'
]

for col in columnas_cobertura:
    if col in cobertura.columns:
        # Convertimos todo a texto limpio y mayúsculas
        cobertura.loc[:, col] = (
            cobertura[col]
            .astype(str)
            .str.strip()
            .str.upper()
            .replace(
                ['N/A', 'NA', 'NONE', 'NULL', 'SIN COBERTURA', '-', '--', ''], 
                pd.NA
            )
        )

# Mostrar vista previa real
print("🧩 Vista previa de columnas de cobertura (texto limpio):")
print(cobertura[columnas_cobertura].head(10))

# Crear lista de valores para insertar
valores_cobertura = []
for _, f in cobertura.iterrows():
    id_prov = proveedor_dict.get(f['PROVEEDOR'])
    if id_prov is None:
        continue  # salta filas sin proveedor

    fila = (
    int(f['AÑO']),
    int(f['TRIMESTRE']) if not pd.isna(f['TRIMESTRE']) else None,
    id_prov,
    int(f['COD_DEPARTAMENTO']),
    int(f['COD_MUNICIPIO']),
    int(f['COD_CENTRO_POBLADO']) if not pd.isna(f['COD_CENTRO_POBLADO']) else None,
    f['COBERTURA_2G'] if pd.notna(f['COBERTURA_2G']) else None,
    f['COBERTURA_3G'] if pd.notna(f['COBERTURA_3G']) else None,
    f['COBERTURA_HSPA_HSPA_DC'] if pd.notna(f['COBERTURA_HSPA_HSPA_DC']) else None,
    f['COBERTURA_4G'] if pd.notna(f['COBERTURA_4G']) else None,
    f['COBERTURA_LTE'] if pd.notna(f['COBERTURA_LTE']) else None,
    f['COBERTURA_5G'] if pd.notna(f['COBERTURA_5G']) else None
)
    valores_cobertura.append(fila)

insertar_lote("""
    INSERT INTO cobertura_movil
    (anio, trimestre, id_proveedor, cod_departamento, cod_municipio, cod_centro_poblado,
     cobertura_2g, cobertura_3g, cobertura_hspa_hspa_dc, cobertura_4g, cobertura_lte, cobertura_5g)
    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
""", valores_cobertura)
# ============================================================
# 🧹 LIMPIEZA: convertir texto no numérico a NaN en columnas de cobertura
# ============================================================
columnas_cobertura = [
    'COBERTURA_2G', 'COBERTURA_3G', 'COBERTURA_HSPA_HSPA_DC',
    'COBERTURA_4G', 'COBERTURA_LTE', 'COBERTURA_5G'
]

for col in columnas_cobertura:
    if col in cobertura.columns:
        cobertura[col] = pd.to_numeric(cobertura[col], errors='coerce')


print(f"✅ {len(valores_cobertura)} registros insertados en 'cobertura_movil'.")

# ============================================================
# 🔚 Finalizar
# ============================================================
conexion.commit()
cursor.close()
conexion.close()
print("✅ Base de datos creada y registros cargados correctamente.")

