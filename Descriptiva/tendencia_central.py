import pandas as pd
from Descriptiva._utilidades import COLUMNAS_NUMERICAS, validar_columnas

def calcular_tendencia_central(
    df: pd.DataFrame, 
    columna: str = None
) -> pd.DataFrame:
    
    columnas = [columna] if columna else COLUMNAS_NUMERICAS
    columnas = validar_columnas(df, columnas)

    resultados = []
    for col in columnas:
        media = df[col].mean()
        mediana = df[col].median()
        moda = df[col].mode().iloc[0] if not df[col].mode().empty else None
        sesgo = media - mediana

        resultados.append({
            "variable": col,
            "media": media,
            "mediana": mediana,
            "moda": moda,
            "sesgo_media_mediana": sesgo
        })

    return pd.DataFrame(resultados)