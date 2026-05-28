# Módulo imputacion
import pandas as pd

COLUMNAS_IMPUTABLES = [
    "pm25", "pm10", "no", "no2",
    "nox", "ozono", "co", "so2"
]

def imputar_datos(df: pd.DataFrame) -> pd.DataFrame:

    print("\n--- Iniciando imputación de datos ---")

    df_imputado = df.copy()

    # Orden temporal
    if "Fecha_Hora" in df_imputado.columns:

        df_imputado["Fecha_Hora"] = pd.to_datetime(
            df_imputado["Fecha_Hora"]
        )

        df_imputado = (
            df_imputado
            .sort_values("Fecha_Hora")
        )

    for columna in COLUMNAS_IMPUTABLES:

        if columna in df_imputado.columns:

            # Convertir a numérico
            df_imputado[columna] = pd.to_numeric(
                df_imputado[columna],
                errors="coerce"
            )

            faltantes_antes = (
                df_imputado[columna]
                .isna()
                .sum()
            )

            # Interpolación
            df_imputado[columna] = (
                df_imputado[columna]
                .interpolate(
                    method="linear",
                    limit_direction="both"
                )
            )

            faltantes_despues = (
                df_imputado[columna]
                .isna()
                .sum()
            )

            print(
                f"{columna}: "
                f"{faltantes_antes} → "
                f"{faltantes_despues} NaN"
            )

    print("Imputación finalizada.")

    return df_imputado