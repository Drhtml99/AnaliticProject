import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from ._utilidades import UNIDAD_CONTAMINANTE, asegurar_directorio

def correlacion_variable(
    df: pd.DataFrame,
    var1: str,
    var2: str,
    mostrar_valor: bool = True,
) -> float | None:
    # Calcula el coeficiente de correlación de Pearson entre dos variables.
    if var1 not in df.columns or var2 not in df.columns:
        print(f"Error: Una o ambas columnas ('{var1}', '{var2}') no existen.")
        return None

    datos = df[[var1, var2]].dropna()
    if len(datos) < 2:
        print(f"No hay suficientes datos para correlacionar {var1} y {var2}")
        return None

    corr = datos[var1].corr(datos[var2], method="pearson")

    if mostrar_valor:
        print(f"Correlación {var1} vs {var2}: {corr:.4f}")
    return corr

def lmplot_correlacion(
    df: pd.DataFrame,
    var1: str,
    var2: str,
    height: int = 7,
    color: str = "indigo",
    titulo: str | None = None,
    mostrar: bool = True,
    guardar: bool = False,
    ruta_salida: str | None = None,
) -> None:
    # Gráfico lmplot con regresión lineal y dispersión.
    if var1 not in df.columns or var2 not in df.columns:
        return

    datos = df[[var1, var2]].dropna()
    if len(datos) < 2:
        return

    corr = datos[var1].corr(datos[var2])

    sns.set_style("whitegrid")
    sns.set_context("talk")

    g = sns.lmplot(
        data=datos,
        x=var1,
        y=var2,
        height=height,
        scatter_kws={"alpha": 0.5, "color": color},
        line_kws={"color": "red", "linewidth": 2},
    )

    titulo_final = titulo or f"{var1} vs {var2} (Correlación: {corr:.3f})"
    g.fig.suptitle(titulo_final, y=1.02)
    u_var1 = UNIDAD_CONTAMINANTE if var1 in ["pm25", "pm10"] else ""
    u_var2 = UNIDAD_CONTAMINANTE if var2 in ["pm25", "pm10"] else ""
    g.set_axis_labels(f"{var1} {u_var1}".strip(), f"{var2} {u_var2}".strip())
    plt.tight_layout()

    if guardar and ruta_salida:
        g.savefig(ruta_salida, dpi=120, bbox_inches="tight")
        print(f"  Guardado: {ruta_salida}")
    
    if mostrar:
        plt.show()
    else:
        plt.close()

def ejecutar_correlacion(
    df: pd.DataFrame,
    directorio: str = "Graficas",
    mostrar: bool = False,
    guardar: bool = True,
) -> None:
    # Genera los análisis y la matriz de correlación completa.
    base = asegurar_directorio(directorio)

    print("\n" + "=" * 50)
    print("ANÁLISIS DE CORRELACIÓN")
    print("=" * 50)

    # 1. Impresión numérica en consola
    if "pm25" in df.columns and "pm10" in df.columns:
        correlacion_variable(df, "pm25", "pm10")

    # 2. Gráfico de dispersión con regresión (lmplot)
    if "pm25" in df.columns and "pm10" in df.columns:
        lmplot_correlacion(
            df,
            var1="pm25",
            var2="pm10",
            titulo="Correlación PM2.5 vs PM10 - Regresión Lineal",
            mostrar=False, 
            guardar=guardar,
            ruta_salida=os.path.join(base, "lmplot_pm25_pm10.png"),
        )

    # 3. MATRIZ DE CORRELACIÓN COMPLETA (Idéntica a los comandos de la Guía)
    print("Calculando y renderizando matriz de correlación completa...")
    
    # Filtrar columnas numéricas válidas para la matriz df_x
    df_x = df.select_dtypes(include=[np.number])
    columnas_validas = [col for col in df_x.columns if df_x[col].dropna().nunique() > 1]
    df_x = df_x[columnas_validas]
    
    # Generar la máscara triangular para df_x.corr()
    mask = np.zeros_like(df_x.corr(), dtype=bool)
    mask[np.triu_indices_from(mask)] = True

    # --- COMANDOS EXACTOS DE LA PROYECCIÓN DE LA GUÍA ---
    plt.figure(figsize=(26, 20))
    sns.heatmap(df_x.corr(), mask=mask, annot=True, annot_kws={"size": 9})
    sns.set_style('dark')
    plt.xticks(fontsize=14, rotation=45, ha='right')
    plt.yticks(fontsize=14)
    
    plt.title("Matriz de Correlación Completa (Calidad del Aire)", fontsize=22, weight='bold', pad=25)
    plt.tight_layout()

    # 4. Guardado de la matriz
    if guardar:
        ruta_matriz = os.path.join(base, "matriz_correlacion_completa.png")
        plt.savefig(ruta_matriz, dpi=100, bbox_inches="tight")
        print(f"  Guardado: {ruta_matriz}")

    # 5. Control de visualización
    if mostrar:
        plt.show()
    else:
        plt.close('all')

    if guardar:
        print(f"\nGráficos de correlación generados con éxito en: {os.path.abspath(base)}")