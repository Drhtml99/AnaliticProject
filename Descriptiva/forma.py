import pandas as pd
from scipy.stats import shapiro
from Descriptiva._utilidades import COLUMNAS_NUMERICAS, validar_columnas

def calcular_forma(
    df: pd.DataFrame, 
    columna: str = None,
    incluir_normalidad: bool = True
) -> pd.DataFrame:

    columnas = [columna] if columna else COLUMNAS_NUMERICAS
    columnas = validar_columnas(df, columnas)

    resultados = []
    for col in columnas:
        datos = df[col].dropna()
        stat, p = None, None

        if incluir_normalidad and len(datos) >= 3:
            # Shapiro-Wilk está limitado en SciPy a un máximo de 5000 muestras
            stat, p = shapiro(datos.sample(min(len(datos), 5000), random_state=42))

        resultados.append({
            "variable": col,
            "asimetria": datos.skew(),
            "curtosis": datos.kurt(),
            "shapiro_stat": stat,
            "p_value": p,
            "normal": p > 0.05 if p is not None else None
        })

    return pd.DataFrame(resultados)