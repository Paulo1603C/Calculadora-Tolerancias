"""
Script mejorado para generar datos de tolerancias ISO 286
Usa valores de referencia conocidos y fórmulas más precisas
"""

import pandas as pd
import math

# Rangos de diámetros nominales según ISO 286 (en mm)
RANGOS_DIAMETROS = [
    (0, 3), (3, 6), (6, 10), (10, 18), (18, 30), (30, 50),
    (50, 80), (80, 120), (120, 180), (180, 250), (250, 315),
    (315, 400), (400, 500), (500, 630), (630, 800), (800, 1000),
    (1000, 1250), (1250, 1600), (1600, 2000), (2000, 2500), (2500, 3150)
]

# Tablas de tolerancias IT (International Tolerance) en micrómetros
# Valores aproximados basados en ISO 286-1
TOLERANCIAS_IT = {
    # Formato: (rango_min, rango_max): {IT1: valor, IT2: valor, ...}
    (0, 3): {
        1: 0.8, 2: 1.2, 3: 2, 4: 3, 5: 4, 6: 6, 7: 10, 8: 14,
        9: 25, 10: 40, 11: 60, 12: 100, 13: 140, 14: 250, 15: 400,
        16: 600, 17: 1000, 18: 1400
    },
    (3, 6): {
        1: 1, 2: 1.5, 3: 2.5, 4: 4, 5: 5, 6: 8, 7: 12, 8: 18,
        9: 30, 10: 48, 11: 75, 12: 120, 13: 180, 14: 300, 15: 480,
        16: 750, 17: 1200, 18: 1800
    },
    (6, 10): {
        1: 1, 2: 1.5, 3: 2.5, 4: 4, 5: 6, 6: 9, 7: 15, 8: 22,
        9: 36, 10: 58, 11: 90, 12: 150, 13: 220, 14: 360, 15: 580,
        16: 900, 17: 1500, 18: 2200
    },
    (10, 18): {
        1: 1.2, 2: 2, 3: 3, 4: 5, 5: 8, 6: 11, 7: 18, 8: 27,
        9: 43, 10: 70, 11: 110, 12: 180, 13: 270, 14: 430, 15: 700,
        16: 1100, 17: 1800, 18: 2700
    },
    (18, 30): {
        1: 1.5, 2: 2.5, 3: 4, 4: 6, 5: 9, 6: 13, 7: 21, 8: 33,
        9: 52, 10: 84, 11: 130, 12: 210, 13: 330, 14: 520, 15: 840,
        16: 1300, 17: 2100, 18: 3300
    },
    (30, 50): {
        1: 1.5, 2: 2.5, 3: 4, 4: 7, 5: 11, 6: 16, 7: 25, 8: 39,
        9: 62, 10: 100, 11: 160, 12: 250, 13: 390, 14: 620, 15: 1000,
        16: 1600, 17: 2500, 18: 3900
    },
    (50, 80): {
        1: 2, 2: 3, 3: 5, 4: 8, 5: 13, 6: 19, 7: 30, 8: 46,
        9: 74, 10: 120, 11: 190, 12: 300, 13: 460, 14: 740, 15: 1200,
        16: 1900, 17: 3000, 18: 4600
    },
    (80, 120): {
        1: 2.5, 2: 4, 3: 6, 4: 10, 5: 15, 6: 22, 7: 35, 8: 54,
        9: 87, 10: 140, 11: 220, 12: 350, 13: 540, 14: 870, 15: 1400,
        16: 2200, 17: 3500, 18: 5400
    },
    (120, 180): {
        1: 3.5, 2: 5, 3: 8, 4: 12, 5: 18, 6: 25, 7: 40, 8: 63,
        9: 100, 10: 160, 11: 250, 12: 400, 13: 630, 14: 1000, 15: 1600,
        16: 2500, 17: 4000, 18: 6300
    },
    (180, 250): {
        1: 4.5, 2: 7, 3: 10, 4: 14, 5: 20, 6: 29, 7: 46, 8: 72,
        9: 115, 10: 185, 11: 290, 12: 460, 13: 720, 14: 1150, 15: 1850,
        16: 2900, 17: 4600, 18: 7200
    },
    (250, 315): {
        1: 6, 2: 8, 3: 12, 4: 16, 5: 23, 6: 32, 7: 52, 8: 81,
        9: 130, 10: 210, 11: 320, 12: 520, 13: 810, 14: 1300, 15: 2100,
        16: 3200, 17: 5200, 18: 8100
    },
    (315, 400): {
        1: 7, 2: 9, 3: 13, 4: 18, 5: 25, 6: 36, 7: 57, 8: 89,
        9: 140, 10: 230, 11: 360, 12: 570, 13: 890, 14: 1400, 15: 2300,
        16: 3600, 17: 5700, 18: 8900
    },
    (400, 500): {
        1: 8, 2: 10, 3: 15, 4: 20, 5: 27, 6: 40, 7: 63, 8: 97,
        9: 155, 10: 250, 11: 400, 12: 630, 13: 970, 14: 1550, 15: 2500,
        16: 4000, 17: 6300, 18: 9700
    }
}

def obtener_tolerancia_it(rango, calidad_it):
    """Obtiene la tolerancia IT para un rango y calidad dados (en micrómetros)"""
    for rango_tabla, valores in TOLERANCIAS_IT.items():
        if rango[0] >= rango_tabla[0] and rango[1] <= rango_tabla[1]:
            return valores.get(calidad_it, None)
    return None

# Desviaciones fundamentales para ejes (en micrómetros)
# Valores aproximados - la norma ISO 286 tiene fórmulas específicas
DESVIACIONES_EJES_UM = {
    'a': lambda D: -(265 + 1.3*D),
    'b': lambda D: -(140 + 0.85*D),
    'c': lambda D: -(52 + 0.6*D),
    'd': lambda D: -(16 + 0.44*D),
    'e': lambda D: -(11 + 0.41*D),
    'f': lambda D: -(5.5 + 0.41*D),
    'g': lambda D: -(2.5 + 0.34*D),
    'h': lambda D: 0,
    'js': lambda D, IT: IT/2,
    'j': lambda D, IT: IT/2 - 0.5,
    'k': lambda D, IT: 0 if IT <= 3 else 0.6*D**(1/3),
    'm': lambda D: 0.024*D + 12.6,
    'n': lambda D: 0.04*D + 6.3,
    'p': lambda D: 0.072*D + 12.6,
    'r': lambda D: (0.072*D + 12.6) if D <= 50 else (0.072*D + 12.6),
    's': lambda D: (0.072*D + 12.6) if D <= 50 else (0.072*D + 12.6),
    't': lambda D: 0.072*D + 12.6,
    'u': lambda D: 0.072*D + 12.6,
    'v': lambda D: 0.072*D + 12.6,
    'x': lambda D: 0.072*D + 12.6,
    'y': lambda D: 0.072*D + 12.6,
    'z': lambda D: 0.072*D + 12.6,
}

def calcular_desviaciones_eje(simbolo, diametro_medio, IT_um):
    """
    Calcula desviaciones superior (es) e inferior (ei) para un eje
    IT_um está en micrómetros
    """
    simbolo_lower = simbolo.lower()
    
    # Extraer letra y número
    if len(simbolo_lower) >= 2:
        letra = simbolo_lower[0]
        if simbolo_lower[:2] == 'js':
            letra = 'js'
        elif simbolo_lower[:2] in ['za', 'zb', 'zc']:
            letra = simbolo_lower[:2]
    else:
        letra = simbolo_lower[0]
    
    D = diametro_medio
    
    if letra == 'h':
        es_um = 0
        ei_um = -IT_um
    elif letra == 'js':
        es_um = IT_um / 2
        ei_um = -IT_um / 2
    elif letra in ['a', 'b', 'c', 'd', 'e', 'f', 'g']:
        # Desviaciones negativas
        if letra in DESVIACIONES_EJES_UM:
            ei_um = DESVIACIONES_EJES_UM[letra](D)
            es_um = ei_um + IT_um
        else:
            return None, None
    elif letra in ['j', 'k', 'm', 'n', 'p', 'r', 's', 't', 'u', 'v', 'x', 'y', 'z', 'za', 'zb', 'zc']:
        # Desviaciones positivas o especiales
        if letra == 'j':
            es_um = IT_um / 2 - 0.5
            ei_um = es_um - IT_um
        elif letra == 'k':
            es_um = 0 if IT_um <= 3 else 0.6 * (D ** (1/3))
            ei_um = es_um - IT_um
        elif letra in DESVIACIONES_EJES_UM:
            es_um = DESVIACIONES_EJES_UM[letra](D)
            ei_um = es_um - IT_um
        else:
            # Aproximación para otros casos
            es_um = 0.072*D + 12.6
            ei_um = es_um - IT_um
    else:
        return None, None
    
    # Convertir a mm
    return es_um / 1000.0, ei_um / 1000.0

def calcular_desviaciones_agujero(simbolo, diametro_medio, IT_um):
    """
    Calcula desviaciones superior (ES) e inferior (EI) para un agujero
    IT_um está en micrómetros
    """
    simbolo_upper = simbolo.upper()
    
    # Extraer letra
    if len(simbolo_upper) >= 2:
        if simbolo_upper[:2] == 'JS':
            letra = 'JS'
        elif simbolo_upper[:2] in ['ZA', 'ZB', 'ZC']:
            letra = simbolo_upper[:2]
        else:
            letra = simbolo_upper[0]
    else:
        letra = simbolo_upper[0]
    
    D = diametro_medio
    
    if letra == 'H':
        ES_um = IT_um
        EI_um = 0
    elif letra == 'JS':
        ES_um = IT_um / 2
        EI_um = -IT_um / 2
    elif letra in ['A', 'B', 'C', 'D', 'E', 'F', 'G']:
        # Desviaciones positivas (opuestas a ejes)
        letra_eje = letra.lower()
        if letra_eje in DESVIACIONES_EJES_UM:
            desviacion_base = -DESVIACIONES_EJES_UM[letra_eje](D)
            ES_um = desviacion_base
            EI_um = ES_um - IT_um
        else:
            return None, None
    else:
        # Para otros casos, usar lógica similar pero invertida
        # Simplificado - en la práctica hay tablas específicas
        ES_um = IT_um
        EI_um = 0
    
    # Convertir a mm
    return ES_um / 1000.0, EI_um / 1000.0

def generar_datos_completos():
    """Genera DataFrame completo con tolerancias ISO 286"""
    datos = []
    
    # Símbolos comunes (expandir según necesidad)
    simbolos_ejes = [
        'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'h7', 'h8', 'h9', 'h10', 
        'h11', 'h12', 'h13', 'h14', 'h15', 'h16', 'h17', 'h18',
        'g6', 'f7', 'e8', 'd9', 'c10', 'b11', 'a12', 'a13',
        'k6', 'm6', 'n6', 'p6', 'r6', 's6', 't6', 'u6', 'v6', 'x6',
        'js6', 'js7', 'js8', 'js9', 'js10'
    ]
    
    simbolos_agujeros = [
        'H1', 'H2', 'H3', 'H4', 'H5', 'H6', 'H7', 'H8', 'H9', 'H10',
        'H11', 'H12', 'H13', 'H14', 'H15', 'H16', 'H17', 'H18',
        'G6', 'F7', 'E8', 'D9', 'C10', 'B11', 'A12', 'A13',
        'K6', 'M6', 'N6', 'P6', 'R6', 'S6', 'T6', 'U6', 'V6', 'X6',
        'JS6', 'JS7', 'JS8', 'JS9', 'JS10'
    ]
    
    for rango in RANGOS_DIAMETROS:
        diametro_medio = (rango[0] + rango[1]) / 2.0
        rango_str = f"{rango[0]}-{rango[1]}"
        
        # Procesar ejes
        for simbolo in simbolos_ejes:
            try:
                # Extraer calidad IT del símbolo
                if simbolo[:2].lower() == 'js':
                    calidad_it = int(simbolo[2:]) if len(simbolo) > 2 and simbolo[2:].isdigit() else None
                else:
                    calidad_it = int(simbolo[1:]) if len(simbolo) > 1 and simbolo[1:].isdigit() else None
                
                if calidad_it:
                    IT_um = obtener_tolerancia_it(rango, calidad_it)
                    if IT_um:
                        es, ei = calcular_desviaciones_eje(simbolo, diametro_medio, IT_um)
                        
                        if es is not None and ei is not None:
                            IT_mm = IT_um / 1000.0
                            datos.append({
                                'Type': 'Shaft',
                                'Range': rango_str,
                                'Symbol': simbolo,
                                'IT': f'IT{calidad_it}',
                                'Tolerance(mm)': round(IT_mm, 6),
                                'Upper(mm)': round(es, 6),
                                'Lower(mm)': round(ei, 6)
                            })
            except Exception as e:
                print(f"Error en {simbolo} rango {rango_str}: {e}")
        
        # Procesar agujeros
        for simbolo in simbolos_agujeros:
            try:
                if simbolo[:2].upper() == 'JS':
                    calidad_it = int(simbolo[2:]) if len(simbolo) > 2 and simbolo[2:].isdigit() else None
                else:
                    calidad_it = int(simbolo[1:]) if len(simbolo) > 1 and simbolo[1:].isdigit() else None
                
                if calidad_it:
                    IT_um = obtener_tolerancia_it(rango, calidad_it)
                    if IT_um:
                        ES, EI = calcular_desviaciones_agujero(simbolo, diametro_medio, IT_um)
                        
                        if ES is not None and EI is not None:
                            IT_mm = IT_um / 1000.0
                            datos.append({
                                'Type': 'Hole',
                                'Range': rango_str,
                                'Symbol': simbolo,
                                'IT': f'IT{calidad_it}',
                                'Tolerance(mm)': round(IT_mm, 6),
                                'Upper(mm)': round(ES, 6),
                                'Lower(mm)': round(EI, 6)
                            })
            except Exception as e:
                print(f"Error en {simbolo} rango {rango_str}: {e}")
    
    return pd.DataFrame(datos)

if __name__ == "__main__":
    print("Generando datos completos de tolerancias ISO 286 (versión mejorada)...")
    df = generar_datos_completos()
    print(f"\nGenerados {len(df)} registros")
    
    # Guardar en CSV
    output_file = "ISO286_Tolerances_Mejorado.csv"
    df.to_csv(output_file, index=False)
    print(f"Datos guardados en {output_file}")
    
    # Estadísticas
    print(f"\nEstadísticas:")
    print(f"  - Ejes: {len(df[df['Type'] == 'Shaft'])} registros")
    print(f"  - Agujeros: {len(df[df['Type'] == 'Hole'])} registros")
    print(f"  - Símbolos únicos de ejes: {df[df['Type'] == 'Shaft']['Symbol'].nunique()}")
    print(f"  - Símbolos únicos de agujeros: {df[df['Type'] == 'Hole']['Symbol'].nunique()}")
    
    # Mostrar muestra
    print("\nMuestra de datos generados:")
    print(df.head(10))

