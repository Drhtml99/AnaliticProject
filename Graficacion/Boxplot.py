from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from ._utilidades import (
    VARIABLES_GRAFICAS as VARIABLES,
    ETIQUETAS_GRAFICAS as ETIQUETAS,
)

def boxplot_estaciones(
    df,
    codigo_estacion,
    guardar=True,
    directorio="Graficas",
    mostrar=False,
):
    """
    Genera un Boxplot comparativo de variablespara una estación usando datos YA LIMPIOS.
    """
    df_est = df[df["codigoSerial"] == codigo_estacion]

    # Variables presentes realmente en el DataFrame
    vars_presentes = [
        v for v in VARIABLES
        if v in df_est.columns
    ]

    if not vars_presentes:
        return

    datos_grafico = [
        df_est[v].dropna()
        for v in vars_presentes
    ]

    labels_grafico = [
        ETIQUETAS[VARIABLES.index(v)]
        for v in vars_presentes
    ]

    fig, ax = plt.subplots(
        figsize=(14, 6),
        facecolor="#F7F7F7",
    )

    ax.boxplot(
        datos_grafico,
        labels=labels_grafico,
        patch_artist=True,
        showmeans=True,
        showfliers=False,
        boxprops=dict(
            facecolor="#4C72B0",
            color="#222222",
            alpha=0.6,
        ),
        medianprops=dict(
            color="#E24A33",
            linewidth=1.5,
        ),
        meanprops=dict(
            marker="D",
            markeredgecolor="black",
            markerfacecolor="#55A868",
            markersize=5,
        ),
    )

    ax.set_ylabel(
        "Valores originales",
        fontsize=10,
        fontweight="bold",
    )

    ax.set_title(
        f"Distribución de Variables — Estación {codigo_estacion}",
        fontsize=12,
        fontweight="bold",
        pad=12,
    )

    ax.tick_params(
        axis="x",
        labelsize=9,
        rotation=30,
    )

    ax.tick_params(
        axis="y",
        labelsize=9,
    )

    ax.grid(
        axis="y",
        linestyle=":",
        alpha=0.5,
        color="#AAAAAA",
    )

    ax.set_facecolor("#FFFFFF")

    ax.spines[["top", "right"]].set_visible(False)

    plt.tight_layout()

    if guardar:

        ruta = (
            Path(directorio)
            / "Boxplot_por_estacion"
            / f"boxplot_estacion_{codigo_estacion}.png"
        )

        ruta.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        fig.savefig(
            ruta,
            dpi=130,
            bbox_inches="tight",
        )

        plt.close(fig)

    elif mostrar:
        plt.show()

    else:
        plt.close(fig)

def ejecutar_graficos(
    df,
    directorio="Graficas",
    mostrar=False,
    guardar=True,
):
    estaciones = sorted(
        df["codigoSerial"]
        .dropna()
        .unique()
        .tolist()
    )

    for est in estaciones:

        boxplot_estaciones(
            df,
            codigo_estacion=est,
            guardar=guardar,
            directorio=directorio,
            mostrar=mostrar,
        )