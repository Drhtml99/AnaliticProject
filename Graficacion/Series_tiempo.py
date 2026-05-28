# Series_tiempo.py
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import pandas as pd

from ._utilidades import VARIABLES_GRAFICAS as VARIABLES, ETIQUETAS_GRAFICAS as ETIQUETAS

PALETA = ["#4C72B0","#DD8452","#55A868","#C44E52","#8172B2","#937860","#DA8BC3","#8C8C8C","#CCB974","#64B5CD","#FF9F9B","#B9DDF1","#FFBE7D"]


def serie_tiempo_estacion_completa(df, codigo_estacion, frecuencia_resample="D", guardar=True, directorio="Graficas", mostrar=False):
    """
    Genera gráfico de series de tiempo para una estación específica usando los valores reales.
    
    Parámetros:
    -----------
    df : DataFrame
        Datos imputados con columna 'Fecha_Hora' y variables a graficar
    codigo_estacion : str
        Código de la estación a filtrar
    frecuencia_resample : str
        Frecuencia de remuestreo ('D' diario, 'W' semanal, 'M' mensual, 'H' horario)
    guardar : bool
        Si True guarda la imagen en disco
    directorio : str
        Directorio base donde guardar las gráficas
    mostrar : bool
        Si True muestra la gráfica en pantalla
    """
    # Filtrar datos de la estación
    df_est = df[df["codigoSerial"] == codigo_estacion].copy()
    
    if df_est.empty:
        print(f"[ADVERTENCIA] Estación {codigo_estacion} no tiene datos")
        return
    
    # Asegurar formato de fecha
    df_est["Fecha_Hora"] = pd.to_datetime(df_est["Fecha_Hora"])
    df_est.set_index("Fecha_Hora", inplace=True)
    
    # Variables presentes en el DataFrame
    vars_presentes = [v for v in VARIABLES if v in df_est.columns]
    
    if not vars_presentes:
        print(f"[ADVERTENCIA] Estación {codigo_estacion} no tiene variables válidas para graficar")
        return
    
    # Remuestrear (promedio) según frecuencia
    df_resampled = df_est[vars_presentes].resample(frecuencia_resample).mean()
    
    # Eliminar filas completamente vacías
    df_resampled = df_resampled.dropna(how='all')
    
    if df_resampled.empty:
        print(f"[ADVERTENCIA] Estación {codigo_estacion} no tiene datos después del remuestreo")
        return
    
    # Crear figura con subplots (una variable por subplot, como en histogramas)
    n_vars = len(vars_presentes)
    fig, axes = plt.subplots(n_vars, 1, figsize=(14, max(6, n_vars * 2.5)), 
                              sharex=True, facecolor="#F7F7F7")
    
    # Si solo hay una variable, axes no es una lista
    if n_vars == 1:
        axes = [axes]
    
    # Graficar cada variable en su propio subplot
    for idx, var in enumerate(vars_presentes):
        ax = axes[idx]
        color = PALETA[idx % len(PALETA)]
        etiqueta = ETIQUETAS[VARIABLES.index(var)] if var in VARIABLES else var
        
        ax.plot(df_resampled.index, df_resampled[var], 
                color=color, linewidth=1.2, alpha=0.85)
        
        # Etiqueta del eje Y con la unidad correspondiente
        if var in ['co']:
            unidad = "mg/m³"
        elif var in ['haire10_ssr']:
            unidad = "%"
        elif var in ['taire10_ssr']:
            unidad = "°C"
        elif var in ['dviento_ssr']:
            unidad = "°"
        elif var in ['vviento_ssr']:
            unidad = "m/s"
        elif var in ['rglobal_ssr']:
            unidad = "W/m²"
        else:
            unidad = "µg/m³"
        
        ax.set_ylabel(f"{etiqueta}", fontsize=9, fontweight="bold")
        ax.grid(axis="both", linestyle=":", alpha=0.4)
        ax.spines[["top", "right"]].set_visible(False)
        ax.set_facecolor("#FFFFFF")
    
    # Configurar el eje X (solo para el último subplot)
    axes[-1].xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    axes[-1].xaxis.set_major_locator(mdates.MonthLocator(interval=max(1, len(df_resampled.index)//12)))
    axes[-1].set_xlabel("Fecha", fontsize=10, fontweight="bold")
    plt.setp(axes[-1].xaxis.get_majorticklabels(), rotation=30, ha='right')
    
    # Título general
    fig.suptitle(f"Series Temporales — Estación {codigo_estacion}", 
                 fontsize=12, fontweight="bold", y=1.02)
    
    plt.tight_layout()
    
    # Guardar o mostrar
    if guardar:
        ruta = Path(directorio) / "Series_temporales" / f"series_estacion_{codigo_estacion}.png"
        ruta.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(ruta, dpi=120, bbox_inches="tight")
        plt.close(fig)
    elif mostrar:
        plt.show()
    else:
        plt.close(fig)


def ejecutar_series_tiempo(df, frecuencia_resample="D", directorio="Graficas", mostrar=False, guardar=True):
    """
    Ejecuta la generación de series de tiempo para todas las estaciones del DataFrame.
    Análogo a ejecutar_graficos() y ejecutar_histogramas()
    
    Parámetros:
    -----------
    df : DataFrame
        Datos imputados con columna 'Fecha_Hora' y 'codigoSerial'
    frecuencia_resample : str
        Frecuencia de remuestreo ('D' diario, 'W' semanal, 'M' mensual)
    directorio : str
        Directorio base donde guardar las gráficas
    mostrar : bool
        Si True muestra las gráficas en pantalla (una a una)
    guardar : bool
        Si True guarda las imágenes en disco
    """
    estaciones = sorted(df["codigoSerial"].dropna().unique())
    
    print(f"\n--- Generando series de tiempo para {len(estaciones)} estaciones (frecuencia={frecuencia_resample}) ---")
    
    for est in estaciones:
        serie_tiempo_estacion_completa(
            df, est, 
            frecuencia_resample=frecuencia_resample,
            guardar=guardar, 
            directorio=directorio, 
            mostrar=mostrar
        )
    
    if guardar:
        print(f"[OK] Series de tiempo guardadas en '{directorio}/Series_temporales/'")