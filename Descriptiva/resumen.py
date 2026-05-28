import pandas as pd

from ._utilidades import PERCENTILES, VARIABLE_PRINCIPAL, imprimir_seccion
from .dispersion import calcular_dispersion
from .forma import calcular_forma
from .posicion import calcular_posicion
from .tendencia_central import calcular_tendencia_central

def describe_guia(
    df: pd.DataFrame,
    columna: str = VARIABLE_PRINCIPAL,
) -> pd.Series:
    
    imprimir_seccion(f"DESCRIBE (guia) - {columna}")
    tabla = df[columna].describe(percentiles=PERCENTILES)
    print(tabla.to_string())
    return tabla

def resumen_global(
    df: pd.DataFrame,
    columna: str = VARIABLE_PRINCIPAL,
) -> dict:
    
    imprimir_seccion(f"RESUMEN DESCRIPTIVO GLOBAL - {columna}", ancho=55)

    tabla_describe = df[columna].describe(percentiles=PERCENTILES)
    print("\n--- Describe (guia) ---")
    print(tabla_describe.to_string())

    return {
        "describe": tabla_describe,
        "tendencia_central": calcular_tendencia_central(df, columna),
        "dispersion": calcular_dispersion(df, columna),
        "forma": calcular_forma(df, columna),
        "posicion": calcular_posicion(df, columna),
    }

def resumen_por_estacion(
    df: pd.DataFrame,
    columna: str = VARIABLE_PRINCIPAL,
) -> pd.DataFrame:
    
    if "codigoSerial" not in df.columns:
        raise ValueError("Se requiere la columna 'codigoSerial'.")

    imprimir_seccion(f"RESUMEN POR ESTACION - {columna}")

    tabla = (
        df.groupby("codigoSerial")[columna]
        .agg(count="count", mean="mean", std="std", min="min", max="max")
        .round(4)
        .sort_index()
    )
    print(tabla.to_string())
    return tabla

# En resumen.py

def resumen_promedios_mensuales(
    df_resumen: pd.DataFrame,
    columna_media: str = "mean",
) -> dict:
    """
    Calcula estadísticas descriptivas de los promedios mensuales.
    Retorna un diccionario con DataFrames formateados para cada grupo.
    """
    if columna_media not in df_resumen.columns:
        raise ValueError(f"La columna '{columna_media}' no existe.")

    # Diccionario para almacenar resultados
    stats = {}

    for var in df_resumen["variable"].unique():
        df_var = df_resumen[df_resumen["variable"] == var][[columna_media]].dropna()
        if df_var.empty:
            continue

        # Calculamos cada estadística y redondeamos
        stats[var] = {
            "tendencia": calcular_tendencia_central(df_var, columna_media).round(4),
            "dispersion": calcular_dispersion(df_var, columna_media).round(4),
            "forma": calcular_forma(df_var, columna_media, incluir_normalidad=len(df_var) <= 5000).round(4),
            "posicion": calcular_posicion(df_var, columna_media).round(4)
        }
    return stats