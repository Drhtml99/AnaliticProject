import os
import sys
from flask import Flask, render_template, request

# Configurar el path para que Python encuentre la carpeta "Preprocesado"
ruta_actual = os.path.abspath(os.path.dirname(__file__))
if ruta_actual not in sys.path:
    sys.path.append(ruta_actual)

# Importaciones dinámicas de TUS módulos reales
from Preprocesado.lectura_concatenacion import concatenar_archivos
from Preprocesado.limpieza import limpiar_datos
from Preprocesado.imputacion import imputar_datos

app = Flask(__name__)

# Copiamos la ruta de datos idéntica a tu main.py
WORKSPACE = r'C:\Users\user\Downloads\Analitica666\Analitica666\Datos'

@app.route('/')
def inicio():
    # Carga la interfaz limpia la primera vez
    return render_template('index.html', logs=None)

@app.route('/ejecutar_preprocesado', methods=['POST'])
def ejecutar_preprocesado():
    historial_logs = []
    historial_logs.append("[SISTEMA] Iniciando Fase 1 de Preprocesado...")

    try:
        # Paso 1: Concatenar
        historial_logs.append("[1/3] Concatenando archivos de las carpetas mensuales...")
        df_crudo = concatenar_archivos(WORKSPACE)
        historial_logs.append(f"      -> Éxito. Datos cargados: {df_crudo.shape}")

        # Paso 2: Limpiar
        historial_logs.append("[2/3] Aplicando filtros de limpieza y rangos lógicos...")
        df_limpio = limpiar_datos(df_crudo)
        historial_logs.append(f"      -> Éxito. Datos tras limpieza: {df_limpio.shape}")
        
        # Guardamos el archivo intermedio tal como en tu flujo original
        df_limpio.to_excel("datos_calidad_aire_limpios.xlsx", index=False)
        historial_logs.append("      [INFO] Guardado: 'datos_calidad_aire_limpios.xlsx'")

        # Paso 3: Imputar
        historial_logs.append("[3/3] Aplicando imputación de valores faltantes (NaN)...")
        df_imputado = imputar_datos(df_limpio)
        
        # Guardamos el archivo final del preprocesado
        df_imputado.to_excel("datos_calidad_aire_imputados.xlsx", index=False)
        historial_logs.append("      [INFO] Guardado: 'datos_calidad_aire_imputados.xlsx'")

        historial_logs.append("\n🎉 ¡Fase 1 completada con éxito desde la interfaz!")

    except Exception as error:
        historial_logs.append(f"\n❌ [ERROR en el Pipeline]: {str(error)}")

    # Regresamos a la página web enviando la lista de todo lo que pasó
    return render_template('index.html', logs=historial_logs)

if __name__ == '__main__':
    # Lanzamos el servidor en modo de pruebas
    app.run(debug=True, port=5000)