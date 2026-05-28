# Módulo lectura y concatenacion
import glob
import os
import pandas as pd

def concatenar_archivos(workspace: str) -> pd.DataFrame:
    """
    Recorre subcarpetas de 'workspace', lee cada CSV con pandas,
    parsea la columna 'Fecha_Hora', concatena todos los DataFrames
    y ordena el resultado por 'Fecha_Hora'.
    """
    if not os.path.isdir(workspace):
        raise FileNotFoundError(f"No existe el directorio: {workspace}")

    # Listar subcarpetas
    subfolders = [
        nombre for nombre in os.listdir(workspace)
        if os.path.isdir(os.path.join(workspace, nombre))
    ]

    df_list = []
    print(f"Buscando carpetas de meses... Encontradas {len(subfolders)}.")

    for carpeta in subfolders:
        ruta_mes = os.path.join(workspace, carpeta)
        archivos_csv = glob.glob(os.path.join(ruta_mes, "*.csv"))

        for archivo in archivos_csv:
            df = pd.read_csv(
                archivo,
                parse_dates=['Fecha_Hora'],
                low_memory=False
            )
            df_list.append(df)

    if not df_list:
        print("Error: no se encontró ningún CSV para concatenar.")
        return pd.DataFrame()

    df_calidadaire = pd.concat(df_list, ignore_index=True)
    df_calidadaire = df_calidadaire.sort_values("Fecha_Hora")

    print(f"Concatenación finalizada: {len(df_list)} archivos, shape {df_calidadaire.shape}")
    return df_calidadaire