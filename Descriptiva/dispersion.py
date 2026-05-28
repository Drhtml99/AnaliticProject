import pandas as pd
import numpy as np
from Descriptiva._utilidades import COLUMNAS_NUMERICAS, validar_columnas

def calcular_dispersion(
    df: pd.DataFrame, 
    columna: str = None
) -> pd.DataFrame:

    columnas = [columna] if columna else COLUMNAS_NUMERICAS
    columnas = validar_columnas(df, columnas)

    resultados = []
    for col in columnas:
        media = df[col].mean()
        desviacion = df[col].std()
        cv = (desviacion / media * 100) if media != 0 else np.nan

        resultados.append({
            "variable": col,
            "rango": df[col].max() - df[col].min(),
            "varianza": df[col].var(),
            "desviacion_std": desviacion,
            "coef_variacion_%": cv
        })

    return pd.DataFrame(resultados)