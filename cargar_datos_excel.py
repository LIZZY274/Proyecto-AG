import pandas as pd
import json
import ast
import os
from typing import List, Dict, Tuple

def cargar_datos_desde_excel(archivo_excel: str = 'datos/datos_proyecto.xlsx') -> Tuple[List[Dict], List[Dict]]:
    """
    Carga desarrolladores y actividades desde archivo Excel
    CORREGIDO: Sin importaciones circulares
    """
    try:
        print(f"📊 Cargando datos desde: {archivo_excel}")
        
        if not os.path.exists(archivo_excel):
            print(f"❌ Archivo no encontrado: {archivo_excel}")
            return [], []
        
        # Cargar hojas del Excel
        df_desarrolladores = pd.read_excel(archivo_excel, sheet_name='Desarrolladores')
        df_actividades = pd.read_excel(archivo_excel, sheet_name='Actividades')
        
        print(f"✅ Excel cargado: {len(df_desarrolladores)} devs, {len(df_actividades)} acts")
        
        # Procesar desarrolladores
        desarrolladores = []
        for _, row in df_desarrolladores.iterrows():
            try:
                # Parsear habilidades JSON
                habilidades_json = row['habilidades_json']
                if isinstance(habilidades_json, str):
                    habilidades = ast.literal_eval(habilidades_json)
                else:
                    print(f"⚠️ Habilidades no es string para {row.get('nombre', 'N/A')}")
                    habilidades = []
                
                desarrollador = {
                    'id': str(row['id']),
                    'nombre': str(row['nombre']),
                    'nivel_experiencia': int(row['nivel_experiencia']),
                    'horas_disponibles': int(row['horas_disponibles']),
                    'carga_actual': int(row.get('carga_actual', 0)),
                    'habilidades': habilidades
                }
                desarrolladores.append(desarrollador)
                
            except Exception as e:
                print(f"❌ Error procesando desarrollador {row.get('nombre', 'N/A')}: {e}")
                continue
        
        # Procesar actividades
        actividades = []
        for _, row in df_actividades.iterrows():
            try:
                # Parsear tecnologías requeridas JSON
                tecnologias_json = row['tecnologias_requeridas_json']
                if isinstance(tecnologias_json, str):
                    tecnologias_requeridas = ast.literal_eval(tecnologias_json)
                else:
                    print(f"⚠️ Tecnologías no es string para {row.get('nombre', 'N/A')}")
                    tecnologias_requeridas = []
                
                actividad = {
                    'id': str(row['id']),
                    'nombre': str(row['nombre']),
                    'horas_estimadas_totales': int(row['horas_estimadas_totales']),
                    'prioridad': int(row['prioridad']),
                    'duracion_semanas': int(row['duracion_semanas']),
                    'fecha_inicio': str(row.get('fecha_inicio', '')),
                    'fecha_fin': str(row.get('fecha_fin', '')),
                    'tecnologias_requeridas': tecnologias_requeridas
                }
                actividades.append(actividad)
                
            except Exception as e:
                print(f"❌ Error procesando actividad {row.get('nombre', 'N/A')}: {e}")
                continue
        
        print(f"✅ Procesados: {len(desarrolladores)} desarrolladores, {len(actividades)} actividades")
        return desarrolladores, actividades
        
    except FileNotFoundError:
        print(f"❌ Archivo Excel no encontrado: {archivo_excel}")
        return [], []
    except Exception as e:
        print(f"❌ Error general cargando Excel: {e}")
        return [], []

def verificar_datos_excel(archivo_excel: str = 'datos/datos_proyecto.xlsx') -> Dict:
    """
    Verifica la estructura y calidad de los datos en Excel
    """
    try:
        if not os.path.exists(archivo_excel):
            return {
                'existe_archivo': False,
                'error': f'Archivo no encontrado: {archivo_excel}'
            }
        
        # Verificar hojas
        excel_info = pd.ExcelFile(archivo_excel)
        hojas_disponibles = excel_info.sheet_names
        
        resultado = {
            'existe_archivo': True,
            'hojas_disponibles': hojas_disponibles,
            'hojas_requeridas': ['Desarrolladores', 'Actividades'],
            'estructura_valida': all(hoja in hojas_disponibles for hoja in ['Desarrolladores', 'Actividades'])
        }
        
        if resultado['estructura_valida']:
            # Cargar y verificar datos básicos
            df_devs = pd.read_excel(archivo_excel, sheet_name='Desarrolladores')
            df_acts = pd.read_excel(archivo_excel, sheet_name='Actividades')
            
            resultado.update({
                'desarrolladores_count': len(df_devs),
                'actividades_count': len(df_acts),
                'columnas_desarrolladores': list(df_devs.columns),
                'columnas_actividades': list(df_acts.columns)
            })
        
        return resultado
        
    except Exception as e:
        return {
            'existe_archivo': False,
            'error': f'Error verificando Excel: {str(e)}'
        }

def crear_datos_ejemplo_basicos() -> Tuple[List[Dict], List[Dict]]:
    """
    FALLBACK: Crear datos de ejemplo básicos sin Excel
    """
    desarrolladores = [
        {
            "id": "DEV001",
            "nombre": "Ana García López",
            "habilidades": [
                {"tecnologia": "Python", "nivel": 4.0, "importancia": 1.0},
                {"tecnologia": "Django", "nivel": 3.5, "importancia": 1.0},
                {"tecnologia": "PostgreSQL", "nivel": 4.0, "importancia": 1.0},
                {"tecnologia": "React", "nivel": 2.5, "importancia": 1.0}
            ],
            "nivel_experiencia": 4,
            "horas_disponibles": 40,
            "carga_actual": 10
        },
        {
            "id": "DEV002",
            "nombre": "Carlos Martínez Silva",
            "habilidades": [
                {"tecnologia": "JavaScript", "nivel": 4.5, "importancia": 1.0},
                {"tecnologia": "React", "nivel": 5.0, "importancia": 1.0},
                {"tecnologia": "Node.js", "nivel": 3.5, "importancia": 1.0},
                {"tecnologia": "MongoDB", "nivel": 3.0, "importancia": 1.0}
            ],
            "nivel_experiencia": 4,
            "horas_disponibles": 35,
            "carga_actual": 5
        },
        {
            "id": "DEV003",
            "nombre": "María Rodríguez Cruz",
            "habilidades": [
                {"tecnologia": "Java", "nivel": 4.0, "importancia": 1.0},
                {"tecnologia": "Spring", "nivel": 3.5, "importancia": 1.0},
                {"tecnologia": "MySQL", "nivel": 4.0, "importancia": 1.0},
                {"tecnologia": "Docker", "nivel": 3.0, "importancia": 1.0}
            ],
            "nivel_experiencia": 5,
            "horas_disponibles": 40,
            "carga_actual": 0
        },
        {
            "id": "DEV004",
            "nombre": "Luis Torres Vargas",
            "habilidades": [
                {"tecnologia": "Python", "nivel": 3.0, "importancia": 1.0},
                {"tecnologia": "Flask", "nivel": 3.5, "importancia": 1.0},
                {"tecnologia": "PostgreSQL", "nivel": 2.5, "importancia": 1.0},
                {"tecnologia": "Git", "nivel": 4.0, "importancia": 1.0}
            ],
            "nivel_experiencia": 2,
            "horas_disponibles": 30,
            "carga_actual": 0
        },
        {
            "id": "DEV005",
            "nombre": "Elena Jiménez Vega",
            "habilidades": [
                {"tecnologia": "React", "nivel": 4.5, "importancia": 1.0},
                {"tecnologia": "TypeScript", "nivel": 4.0, "importancia": 1.0},
                {"tecnologia": "CSS", "nivel": 5.0, "importancia": 1.0},
                {"tecnologia": "JavaScript", "nivel": 4.5, "importancia": 1.0}
            ],
            "nivel_experiencia": 3,
            "horas_disponibles": 35,
            "carga_actual": 0
        }
    ]
    
    actividades = [
        {
            "id": "ACT001",
            "nombre": "API Backend Principal",
            "tecnologias_requeridas": [
                {"tecnologia": "Python", "nivel": 0, "importancia": 5.0},
                {"tecnologia": "Django", "nivel": 0, "importancia": 4.0},
                {"tecnologia": "PostgreSQL", "nivel": 0, "importancia": 3.0}
            ],
            "horas_estimadas_totales": 240,
            "prioridad": 1,
            "duracion_semanas": 12,
            "fecha_inicio": "2025-07-01",
            "fecha_fin": "2025-09-30"
        },
        {
            "id": "ACT002",
            "nombre": "Frontend React Moderno",
            "tecnologias_requeridas": [
                {"tecnologia": "React", "nivel": 0, "importancia": 5.0},
                {"tecnologia": "JavaScript", "nivel": 0, "importancia": 4.0},
                {"tecnologia": "TypeScript", "nivel": 0, "importancia": 3.0}
            ],
            "horas_estimadas_totales": 200,
            "prioridad": 1,
            "duracion_semanas": 10,
            "fecha_inicio": "2025-07-15",
            "fecha_fin": "2025-09-30"
        },
        {
            "id": "ACT003",
            "nombre": "Sistema de Pagos",
            "tecnologias_requeridas": [
                {"tecnologia": "Java", "nivel": 0, "importancia": 5.0},
                {"tecnologia": "Spring", "nivel": 0, "importancia": 4.0},
                {"tecnologia": "MySQL", "nivel": 0, "importancia": 3.0}
            ],
            "horas_estimadas_totales": 160,
            "prioridad": 2,
            "duracion_semanas": 8,
            "fecha_inicio": "2025-08-01",
            "fecha_fin": "2025-09-30"
        },
        {
            "id": "ACT004",
            "nombre": "Microservicio de Notificaciones",
            "tecnologias_requeridas": [
                {"tecnologia": "Python", "nivel": 0, "importancia": 4.0},
                {"tecnologia": "Flask", "nivel": 0, "importancia": 3.0}
            ],
            "horas_estimadas_totales": 120,
            "prioridad": 2,
            "duracion_semanas": 6,
            "fecha_inicio": "2025-08-15",
            "fecha_fin": "2025-09-30"
        },
        {
            "id": "ACT005",
            "nombre": "Optimización UI/UX",
            "tecnologias_requeridas": [
                {"tecnologia": "React", "nivel": 0, "importancia": 4.0},
                {"tecnologia": "CSS", "nivel": 0, "importancia": 5.0},
                {"tecnologia": "JavaScript", "nivel": 0, "importancia": 3.0}
            ],
            "horas_estimadas_totales": 100,
            "prioridad": 3,
            "duracion_semanas": 5,
            "fecha_inicio": "2025-09-01",
            "fecha_fin": "2025-10-15"
        }
    ]
    
    return desarrolladores, actividades

# Función principal de carga con fallback automático
def obtener_datos_sistema(archivo_excel: str = 'datos/datos_proyecto.xlsx') -> Tuple[List[Dict], List[Dict]]:
    """
    Función principal que intenta cargar desde Excel y hace fallback a datos básicos
    """
    try:
        # Intentar cargar desde Excel
        if os.path.exists(archivo_excel):
            print(f"📊 Intentando cargar desde Excel: {archivo_excel}")
            desarrolladores, actividades = cargar_datos_desde_excel(archivo_excel)
            
            if desarrolladores and actividades:
                print(f"✅ Datos Excel cargados exitosamente")
                return desarrolladores, actividades
            else:
                print(f"⚠️ Excel existe pero datos vacíos, usando fallback")
        else:
            print(f"⚠️ Excel no encontrado: {archivo_excel}, usando fallback")
        
        # Fallback a datos básicos
        print(f"📋 Usando datos de ejemplo básicos")
        return crear_datos_ejemplo_basicos()
        
    except Exception as e:
        print(f"❌ Error en obtener_datos_sistema: {e}")
        print(f"📋 Usando datos de ejemplo básicos como último recurso")
        return crear_datos_ejemplo_basicos()

if __name__ == "__main__":
    # Test del cargador
    print("🧪 Probando cargador de Excel...")
    
    # Verificar archivo
    resultado_verificacion = verificar_datos_excel()
    print(f"📋 Verificación: {resultado_verificacion}")
    
    # Cargar datos
    desarrolladores, actividades = obtener_datos_sistema()
    print(f"✅ Resultado final: {len(desarrolladores)} devs, {len(actividades)} acts")
    
    if desarrolladores:
        print(f"👨‍💻 Primer desarrollador: {desarrolladores[0]['nombre']}")
    if actividades:
        print(f"📝 Primera actividad: {actividades[0]['nombre']}")