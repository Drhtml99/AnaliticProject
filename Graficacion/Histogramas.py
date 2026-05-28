# Histogramas.py
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
import scipy.stats as stats
import pandas as pd

from ._utilidades import (
    VARIABLES_GRAFICAS as VARIABLES,
    ETIQUETAS_GRAFICAS as ETIQUETAS,
)

def _configurar_ax(ax, datos, titulo):
    """
    Configura un subplot individual:
    - Si no hay datos suficientes, muestra 'Sin Datos'
    - Dibuja histograma + KDE + curva normal ajustada
    """
    if datos.empty or len(datos) < 3:
        ax.text(0.5, 0.5, "Sin Datos", ha="center", va="center", color="gray")
        ax.set_title(titulo, fontsize=8, fontweight="bold")
        return

    # Histograma con densidad
    ax.hist(datos, bins="auto", density=True, alpha=0.5,
            color="#4C72B0", edgecolor="#FFFFFF", linewidth=0.3)
    
    # KDE
    try:
        kde = stats.gaussian_kde(datos)
        x = np.linspace(datos.min(), datos.max(), 100)
        ax.plot(x, kde(x), color="#E24A33", linewidth=1.2)
    except:
        pass

    # Curva normal teórica
    try:
        mu, sigma = stats.norm.fit(datos)
        x = np.linspace(datos.min(), datos.max(), 100)
        ax.plot(x, stats.norm.pdf(x, mu, sigma),
                color="#222222", linewidth=1.0, linestyle="--")
    except:
        pass

    ax.set_title(titulo, fontsize=8, fontweight="bold", pad=3)
    ax.tick_params(axis="both", labelsize=7)
    ax.grid(axis="both", linestyle=":", alpha=0.4)
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_facecolor("#FFFFFF")


def histograma_estacion_completa(
    df,
    codigo_estacion,
    guardar=True,
    directorio="Graficas",
    mostrar=False,
):
    """
    Genera una sola imagen con la matriz de histogramas
    para todas las variables de la estación.
    """
    df_est = df[df["codigoSerial"] == codigo_estacion]
    
    # Determinar número de filas y columnas para la grilla
    n_vars = len(VARIABLES)
    n_cols = 3
    n_rows = int(np.ceil(n_vars / n_cols))
    
    fig, axes = plt.subplots(
        n_rows, n_cols,
        figsize=(14, max(4, n_rows * 2.5)),
        facecolor="#F7F7F7"
    )
    axes_flat = axes.flatten() if n_rows > 1 else axes

    for idx, var in enumerate(VARIABLES):
        ax = axes_flat[idx]
        if var in df_est.columns:
            datos_var = df_est[var].dropna()
        else:
            datos_var = pd.Series()
        _configurar_ax(ax, datos_var, ETIQUETAS[idx])

    # Título general
    fig.suptitle(
        f"Histogramas de Distribución — Estación {codigo_estacion}",
        fontsize=14, fontweight="bold", y=1.01
    )

    # Ocultar subplots sobrantes
    for idx in range(n_vars, len(axes_flat)):
        axes_flat[idx].set_visible(False)

    fig.tight_layout(h_pad=1.5, w_pad=1.5)

    if guardar:
        ruta = (
            Path(directorio)
            / "Histogramas_por_estacion"
            / f"histogramas_todas_variables_estacion_{codigo_estacion}.png"
        )
        ruta.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(ruta, dpi=120, bbox_inches="tight")
        plt.close(fig)
    elif mostrar:
        plt.show()
    else:
        plt.close(fig)


def ejecutar_histogramas(
    df,
    directorio="Graficas",
    mostrar=False,
    guardar=True,
):
    """
    Itera sobre todas las estaciones del DataFrame
    y genera los histogramas para cada una.
    """
    estaciones = sorted(df["codigoSerial"].dropna().unique().tolist())
    for est in estaciones:
        histograma_estacion_completa(
            df,
            codigo_estacion=est,
            guardar=guardar,
            directorio=directorio,
            mostrar=mostrar,
        )