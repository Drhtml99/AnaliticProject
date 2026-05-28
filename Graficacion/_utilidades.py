import os
import pandas as pd

VARIABLE_PRINCIPAL = "pm25"
UNIDAD_CONTAMINANTE = "ug/m3"

# VARIABLES DE GRAFICACIÓN

VARIABLES_GRAFICAS = [ "pm25", "pm10", "no", "no2", "nox", "ozono", "co", "so2", "dviento_ssr", "haire10_ssr", "rglobal_ssr", "taire10_ssr", "vviento_ssr"]

ETIQUETAS_GRAFICAS = [ "PM2.5 (µg/m³)", "PM10 (µg/m³)", "NO (µg/m³)", "NO2 (µg/m³)", "NOx (µg/m³)", "O3 (µg/m³)", "CO (mg/m³)", "SO2 (µg/m³)", "Dir. Viento (°)", "Humedad (%)", "Rad. Global (W/m²)", "Temp. (°C)","Vel. Viento (m/s)", ]

def filtrar_columnas(df: pd.DataFrame, columnas: list[str]) -> list[str]:
    return [c for c in columnas if c in df.columns]

def validar_columna(df: pd.DataFrame, columna: str) -> None:
    if columna not in df.columns:
        raise ValueError(f"La columna '{columna}' no existe en el DataFrame.")

def asegurar_directorio(ruta: str) -> str:
    os.makedirs(ruta, exist_ok=True)
    return ruta