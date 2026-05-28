import pandas as pd
from Descriptiva._utilidades import COLUMNAS_NUMERICAS, validar_columnas, PERCENTILES, DECILES

def calcular_posicion(
    df: pd.DataFrame, 
    columna: str = None
) -> pd.DataFrame:

    columnas = [columna] if columna else COLUMNAS_NUMERICAS
    columnas = validar_columnas(df, columnas)

    resultados = []
    for col in columnas:
        resultado = {"variable": col}

        # Percentiles
        for p in PERCENTILES:
            resultado[f"P{int(p*100)}"] = df[col].quantile(p)

        # Cuartiles e IQR
        q1 = df[col].quantile(0.25)
        q3 = df[col].quantile(0.75)
        resultado["IQR"] = q3 - q1

        # Deciles
        for d in DECILES:
            resultado[f"D{int(d*10)}"] = df[col].quantile(d)

        resultados.append(resultado)

    return pd.DataFrame(resultados)