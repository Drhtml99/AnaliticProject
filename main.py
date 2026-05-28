import sys
import os
import pandas as pd
import numpy as np

# Agregar el directorio raíz del proyecto
sys.path.append(os.path.abspath(os.path.dirname(__file__)))

from Preprocesado import concatenar_archivos, limpiar_datos, imputar_datos
from Descriptiva import calcular_tendencia_central, calcular_dispersion, calcular_forma, calcular_posicion, resumen_promedios_mensuales
from Graficacion import boxplot_estaciones, ejecutar_graficos, ejecutar_histogramas, asegurar_directorio, serie_tiempo_estacion_completa, ejecutar_series_tiempo, ejecutar_correlacion
# Configuración de Pandas para terminal
pd.set_option('display.max_columns', None)
pd.set_option('display.width', 1000)

# Ruta a la carpeta DATOS
workspace = r'C:\Users\user\Downloads\Analitica666\Analitica666\Datos'

# =====================================================================
# FASE 1: PREPROCESADO Y CARGA DE DATOS
# =====================================================================

# 1. Concatenar y limpiar datos de los CSVs
df_raw = concatenar_archivos(workspace)
df_limpio = limpiar_datos(df_raw)

# 2. CARGAR INFORMACIÓN DE UBICACIONES (.xls encontrado)
ruta_estaciones = os.path.join(workspace, "Ubicacion_Estaciones_PM2.5.xls")

if os.path.exists(ruta_estaciones):
    print(f"\nCargando datos de ubicación desde: {ruta_estaciones}")
    df_estaciones = pd.read_excel(ruta_estaciones)
    
    # Limpiar los nombres de las columnas en el Excel (quitar espacios invisibles)
    df_estaciones.columns = df_estaciones.columns.str.strip()
    print(f"Columnas detectadas en el Excel de estaciones: {list(df_estaciones.columns)}")
    
    # Asegurar que el código serial sea tratado igual en ambos DataFrames (como string)
    df_limpio['codigoSerial'] = df_limpio['codigoSerial'].astype(str).str.strip()
    
    # Buscar automáticamente cómo se llama la columna identificadora en el archivo de estaciones
    col_enlace = None
    for col in df_estaciones.columns:
        if col.lower() in ['codigoserial', 'codigo_serial', 'codigo', 'id', 'serial', 'estacion_id']:
            col_enlace = col
            break
            
    if not col_enlace and len(df_estaciones.columns) > 0:
        col_enlace = df_estaciones.columns[0]
        
    if col_enlace:
        print(f"Enlazando datos usando la columna del Excel: '{col_enlace}'")
        df_estaciones[col_enlace] = df_estaciones[col_enlace].astype(str).str.strip()
        
        # Cruzar datos por las columnas identificadas
        df_limpio = pd.merge(df_limpio, df_estaciones, left_on='codigoSerial', right_on=col_enlace, how='left')
        
        # Eliminar columna duplicada si tenía otro nombre
        if col_enlace != 'codigoSerial' and col_enlace in df_limpio.columns:
            df_limpio = df_limpio.drop(columns=[col_enlace])
            print("¡Coordenadas y datos de estación integrados con éxito!")
    else:
        print("[ADVERTENCIA] El archivo se leyó pero está vacío o no tiene columnas válidas.")
else:
    print(f"\n[ADVERTENCIA] No se encontró el archivo {ruta_estaciones}. Se continuará sin coordenadas.")

# 3. Guardar datos limpios base
df_limpio.to_excel("datos_calidad_aire_limpios.xlsx", index=False)

# 4. Imputar datos
df_imputado = imputar_datos(df_limpio)
df_imputado.to_excel("datos_calidad_aire_imputados.xlsx", index=False)


# =====================================================================
# FASE 2: CRITERIO DEL 70% Y RESUMEN MENSUAL (MÉTODO DE LA GUÍA)
# =====================================================================
print("\n--- Calculando significancia y promedios mensuales ---")

df_imputado["Fecha_Hora"] = pd.to_datetime(df_imputado["Fecha_Hora"])
df_imputado["Año"] = df_imputado["Fecha_Hora"].dt.year
df_imputado["Mes"] = df_imputado["Fecha_Hora"].dt.strftime('%m') 

contaminantes = ["pm25", "pm10", "no", "no2", "nox", "ozono", "co", "so2"]
lista_reportes_gases = []

# Columnas geo-espaciales a conservar en el reporte si existen
columnas_estacion = [col for col in ['Estacion', 'Longitud', 'Latitud', 'Ciudad'] if col in df_imputado.columns]

for var in contaminantes:
    if var not in df_imputado.columns:
        continue
        
    # Agrupamos con las variables geográficas y temporales
    agrupadores = ['codigoSerial'] + columnas_estacion + ['Año', 'Mes']
    
    df_g = df_imputado.groupby(agrupadores)[var].agg(['count', 'mean', 'std', 'size']).reset_index()
    
    # Formateo de índices de la guía
    df_g = df_g.rename_axis('index').reset_index().set_index('index')
    
    # Operaciones de significancia 
    df_g['significancia'] = (df_g['count'].div(df_g['size'])).mul(100)
    df_g['significativo'] = np.where((df_g.significancia >= 70), 'SI', 'NO')
    
    # Insertar el nombre de la variable para identificarla en el Excel consolidado
    df_g.insert(0, 'variable', var)
    
    lista_reportes_gases.append(df_g)

# Consolidar todos los gases procesados en un solo DataFrame
df_reporte_mensual_final = pd.concat(lista_reportes_gases, ignore_index=True) if lista_reportes_gases else pd.DataFrame()

# Filtrar solo los registros que cumplen el criterio del 70%
df_validados_70 = df_reporte_mensual_final[df_reporte_mensual_final['significativo'] == 'SI'].copy()


# =====================================================================
# FASE 3: EXPORTACIÓN DE REPORTES COMPLETOS A EXCEL
# =====================================================================
output_reporte = "Reporte_Mensual_Significancia.xlsx"

with pd.ExcelWriter(output_reporte, engine='openpyxl') as writer:
    # Hoja 1: El desglose completo con count, size, significancia y datos geográficos
    df_reporte_mensual_final.to_excel(writer, sheet_name="Significancia Mensual", index=False)
    
    # Hoja 2: Solo los que cumplieron el 70% o más
    df_validados_70.to_excel(writer, sheet_name="Datos Validados (>=70%)", index=False)

print(f"\n[ÉXITO] Se ha creado '{output_reporte}' con las columnas de ubicación, significancia y promedios.")

# FASE 4: GENERACIÓN DE BOXPLOTS POR ESTACIÓN (nuevo)
# =====================================================================
print("\n--- Generando boxplots por estación (distribución de gases) ---")
# Esto  mostrará en la terminal cuántos datos reales (no NaN) tiene cada estación por variable
# Reemplaza la línea 137 por esta:
print(df_imputado.groupby("codigoSerial")[["pm25", "haire10_ssr", "taire10_ssr", "vviento_ssr"]].count())
try:
    
    # Usamos los datos imputados (puedes cambiar a df_limpio si prefieres los originales)
    ejecutar_graficos(
        df=df_imputado,
        directorio="Graficas",   # carpeta donde se guardarán los boxplots
        mostrar=False,           # cambia a True si quieres verlos en pantalla
        guardar=True
    )
    print("[OK] Boxplots generados y guardados en la carpeta 'Graficas/Boxplot_por_estacion/'")
except ImportError as e:
    print(f"[ERROR] No se pudo importar Boxplot: {e}. Verifica que el módulo exista.")
except Exception as e:
    print(f"[ERROR] Falló la generación de boxplots: {e}")

# FASE 5: GENERACIÓN DE HISTOGRAMAS (nueva)
print("\n--- Generando histogramas por estación ---")
ejecutar_histogramas(df_imputado, directorio="Graficas", mostrar=False, guardar=True)

# =====================================================================
# FASE 6: SERIES DE TIEMPO (NORMALIZADAS)
# =====================================================================
print("\n--- Generando series de tiempo normalizadas por estación ---")

try:
    ejecutar_series_tiempo(
        df=df_imputado,
        frecuencia_resample="D",      # Diario: "D", Semanal: "W", Mensual: "M"
        directorio="Graficas",
        mostrar=False,
        guardar=True
    )
    print("[OK] Series de tiempo generadas y guardadas en 'Graficas/Series_temporales/'")
except Exception as e:
    print(f"[ERROR] Falló la generación de series de tiempo: {e}")
    
# =====================================================================
# FASE 6.2: ANALISIS DE CORRELACION 
# =====================================================================
try:
    print("\n--- Generando matriz de correlación según especificaciones de la guía ---")
    ejecutar_correlacion(df_imputado, directorio="Graficas", mostrar=False, guardar=True)
    print("[OK] Matriz de correlación y regresión lineal completados.")
except Exception as e:
    print(f"[ERROR] Falló la generación del módulo de correlación: {e}")

# =====================================================================
# FASE 7: ESTADÍSTICA DESCRIPTIVA (Salida por Terminal)
# =====================================================================
print("\n" + "="*40)
print(" REPORTES ESTADÍSTICOS FINALES ".center(40, "="))
print("="*40)

print("\n=== TENDENCIA CENTRAL ===")
print(calcular_tendencia_central(df_imputado).to_string(index=False))

print("\n=== DISPERSIÓN ===")
print(calcular_dispersion(df_imputado).to_string(index=False))

print("\n=== FORMA ===")
print(calcular_forma(df_imputado).to_string(index=False))

print("\n=== POSICIÓN ===")
print(calcular_posicion(df_imputado).to_string(index=False))

# Ejecutar estadísticas de promedios mensuales si hay datos validados
if not df_validados_70.empty:
    stats = resumen_promedios_mensuales(df_validados_70, columna_media="mean")

    for var, medidas in stats.items():
        print(f"\n{'='*60}")
        print(f" RESUMEN DESCRIPTIVO MENSUAL (>=70%) - {var.upper()} ".center(60, '='))
        print(f"{'='*60}")
        print("\n TENDENCIA CENTRAL")
        print(medidas["tendencia"].to_string(index=False, float_format="%.4f"))
        print("\n DISPERSIÓN")
        print(medidas["dispersion"].to_string(index=False, float_format="%.4f"))