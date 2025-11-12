from flask import Flask, render_template, request
import pandas as pd
import os

app = Flask(__name__)

# Cargar CSV de manera segura
# Usar el archivo mejorado si existe, sino usar el original
ruta_csv_mejorado = os.path.join(os.path.dirname(__file__), "ISO286_Tolerances_Mejorado.csv")
ruta_csv_original = os.path.join(os.path.dirname(__file__), "ISO286_Tolerances.csv")

if os.path.exists(ruta_csv_mejorado):
    ruta_csv = ruta_csv_mejorado
else:
    ruta_csv = ruta_csv_original

tolerancias = pd.read_csv(ruta_csv)

# Preparar columnas de rango
tolerancias['RangeMin'] = tolerancias['Range'].str.extract(r'(\d+\.?\d*)').astype(float)
tolerancias['RangeMax'] = tolerancias['Range'].str.extract(r'-(\d+\.?\d*)').astype(float)

@app.route("/", methods=["GET", "POST"])
def index():
    # Valores por defecto
    diametro_nominal = 25.0
    tolerancia_eje = "h6"
    tolerancia_agujero = "H7"
    resultado = {}

    # Listas de símbolos únicos
    opciones_ejes = sorted(tolerancias[tolerancias["Type"] == "Shaft"]["Symbol"].unique())
    opciones_agujeros = sorted(tolerancias[tolerancias["Type"] == "Hole"]["Symbol"].unique())

    if request.method == "POST":
        try:
            diametro_nominal = float(request.form["diametro_nominal"])
            tolerancia_eje = request.form["tolerancia_eje"]
            tolerancia_agujero = request.form["tolerancia_agujero"]

            resultado = calcular_tolerancia(diametro_nominal, tolerancia_agujero, tolerancia_eje)
        except Exception as e:
            resultado = {"tipo_ajuste": f"Error en los datos: {str(e)}"}

    return render_template(
        "index.html",
        diametro_nominal=diametro_nominal,
        tolerancia_eje=tolerancia_eje,
        tolerancia_agujero=tolerancia_agujero,
        opciones_ejes=opciones_ejes,
        opciones_agujeros=opciones_agujeros,
        **resultado
    )

def calcular_tolerancia(diametro, simbolo_h, simbolo_e):
    # Filtrar filas por diámetro y símbolo
    hole_df = tolerancias[
        (tolerancias["Type"] == "Hole") &
        (tolerancias["RangeMin"] <= diametro) &
        (tolerancias["RangeMax"] >= diametro) &
        (tolerancias["Symbol"] == simbolo_h)
    ]

    shaft_df = tolerancias[
        (tolerancias["Type"] == "Shaft") &
        (tolerancias["RangeMin"] <= diametro) &
        (tolerancias["RangeMax"] >= diametro) &
        (tolerancias["Symbol"] == simbolo_e)
    ]

    if hole_df.empty or shaft_df.empty:
        return {"tipo_ajuste": "Datos no disponibles para este diámetro/símbolo"}

    hole = hole_df.iloc[0]
    shaft = shaft_df.iloc[0]

    # Límites
    limite_superior_eje = diametro + shaft["Upper(mm)"]
    limite_inferior_eje = diametro + shaft["Lower(mm)"]
    limite_superior_agujero = diametro + hole["Upper(mm)"]
    limite_inferior_agujero = diametro + hole["Lower(mm)"]

    # Tolerancias 
    #tolerancia_it_eje = limite_superior_eje - limite_inferior_eje
    #tolerancia_it_agujero = limite_superior_agujero - limite_inferior_agujero

    tolerancia_it_eje = diametro + ( (shaft["Upper(mm)"] + shaft["Lower(mm)"]) / 2 )
    tolerancia_it_agujero = diametro + ( (hole["Upper(mm)"] + hole["Lower(mm)"]) / 2 )

    # Juego / Apriete
    juego_max = limite_superior_agujero - limite_inferior_eje
    juego_min = limite_inferior_agujero - limite_superior_eje

    if juego_min > 0:
        tipo = "Ajuste con juego (Holgado)"
    elif juego_max < 0:
        tipo = "Ajuste con interferencia"
    else:
        tipo = "Ajuste de transición"

    return {
        "desviacion_superior_eje": shaft["Upper(mm)"],
        "desviacion_inferior_eje": shaft["Lower(mm)"],
        "limite_superior_eje_mm": round(limite_superior_eje, 4),
        "limite_inferior_eje_mm": round(limite_inferior_eje, 4),
        "tolerancia_it_eje": round(tolerancia_it_eje, 4),

        "desviacion_superior_agujero": hole["Upper(mm)"],
        "desviacion_inferior_agujero": hole["Lower(mm)"],
        "limite_superior_agujero_mm": round(limite_superior_agujero, 4),
        "limite_inferior_agujero_mm": round(limite_inferior_agujero, 4),
        "tolerancia_it_agujero": round(tolerancia_it_agujero, 4),

        "tipo_ajuste": tipo,
        "juego_apriete_max": round(juego_max, 4),
        "juego_apriete_min": round(juego_min, 4)
    }

if __name__ == "__main__":
    app.run(debug=True, port=5000)
