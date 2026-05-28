# Modulo limpieza
import pandas as pd
import numpy as np

SENTINELA_FALTANTE = -9999.0

# Columnas fijas a eliminar
COLUMNAS_A_ELIMINAR = ["pm1", "pst", "p_ssr", "pliquida_ssr"]

# Rangos lógicos para gases (µg/m³ o ppb según corresponda)
RANGOS_GASES = {
    "pm25": (0.0, 300.0),
    "pm10": (0.0, 400.0),
    "no": (0.0, 300.0),
    "no2": (0.0, 250.0),
    "nox": (0.0, 400.0),
    "ozono": (0.0, 250.0),
    "co": (0.0, 20.0),
    "so2": (0.0, 200.0),
}

def limpiar_datos(df: pd.DataFrame) -> pd.DataFrame:
    """
    Limpieza modular:
    - Reemplaza -9999 por NaN
    - Elimina columnas pm1, pst, p_ssr, pliquida_ssr y todas las de calidad
    - Filtra y limpia rangos de gases inverosímiles
    - Ordena por Fecha_Hora
    """
    print("\n--- Iniciando limpieza de datos ---")
    df_limpio = df.copy()

    # 1. Ordenar por fecha si existe la columna
    if "Fecha_Hora" in df_limpio.columns:
        print("Ordenando por Fecha_Hora...")
        df_limpio["Fecha_Hora"] = pd.to_datetime(df_limpio["Fecha_Hora"])
        df_limpio = df_limpio.sort_values("Fecha_Hora").reset_index(drop=True)

    # 2. Reemplazar centinelas por NaN
    print(f"Reemplazando {SENTINELA_FALTANTE} por NaN...")
    df_limpio.replace(SENTINELA_FALTANTE, np.nan, inplace=True)

    # 3. Eliminar columnas de calidad y fijas no deseadas
    cols_calidad = [col for col in df_limpio.columns if col.startswith("calidad_")]
    cols_a_borrar = [col for col in COLUMNAS_A_ELIMINAR if col in df_limpio.columns] + cols_calidad
    
    if cols_a_borrar:
        df_limpio = df_limpio.drop(columns=cols_a_borrar)
        print(f"Columnas eliminadas: {cols_a_borrar}")

    # 4. Ajustar parámetros de los gases (filtrado por rangos lógicos)
    print("Ajustando rangos de gases e invalidando valores fuera de parámetro...")
    for gas, (min_val, max_val) in RANGOS_GASES.items():
        if gas in df_limpio.columns:
            fuera_rango = ((df_limpio[gas] < min_val) | (df_limpio[gas] > max_val)).sum()
            if fuera_rango > 0:
                print(f"   {gas}: Reemplazando {fuera_rango} valores fuera de rango ({min_val} - {max_val}) por NaN.")
                df_limpio.loc[(df_limpio[gas] < min_val) | (df_limpio[gas] > max_val), gas] = np.nan

    print(f"Shape después limpieza: {df_limpio.shape}")
    print("Limpieza finalizada.")
    
    return df_limpio