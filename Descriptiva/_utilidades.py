import pandas as pd

VARIABLE_PRINCIPAL = "pm25"

COLUMNAS_NUMERICAS = [
    "pm25",
    "pm10",
    "no",
    "no2",
    "nox",
    "ozono",
    "co",
    "so2"
]

PERCENTILES = [0.05, 0.25, 0.50, 0.75, 0.95] 
DECILES = [i / 10 for i in range(1, 10)]


def validar_columnas(df: pd.DataFrame, columnas: list[str]) -> list[str]:
    """
    Retorna únicamente las columnas existentes en el DataFrame.
    """
    return [col for col in columnas if col in df.columns]


def imprimir_seccion(titulo: str, ancho: int = 50) -> None:
    """
    Imprime un encabezado formateado para las secciones de los reportes.
    """
    print("\n" + "=" * ancho)
    print(f" {titulo} ".center(ancho, "="))
    print("=" * ancho)