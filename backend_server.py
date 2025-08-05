"""
Servidor Flask para conectar tu backend Python con el frontend React
CORREGIDO: Sin importaciones circulares ni recursión
Ejecutar con: python backend_server.py
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import traceback
import numpy as np
import json
import os


try:
    from skillflow_gui import APIBackend, obtener_datos_ejemplo_corregidos
    ALGORITMO_DISPONIBLE = True
except ImportError as e:
    print(f"❌ Error importando algoritmo: {e}")
    ALGORITMO_DISPONIBLE = False

try:
    from cargar_datos_excel import obtener_datos_sistema, verificar_datos_excel
    EXCEL_DISPONIBLE = True
    print("📊 Excel disponible - se puede usar 'Cargar Datos de Ejemplo'")
except ImportError:
    EXCEL_DISPONIBLE = False
    print("⚠️ Excel no disponible - solo modo manual")

app = Flask(__name__)
CORS(app)  # Permitir requests desde el frontend React

# Instancia global del backend
backend_api = None

def convertir_numpy_a_json(obj):
    """Convierte recursivamente objetos numpy a tipos nativos de Python para JSON"""
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    elif isinstance(obj, (np.integer, np.int8, np.int16, np.int32, np.int64)):
        return int(obj)
    elif isinstance(obj, (np.floating, np.float16, np.float32, np.float64)):
        return float(obj)
    elif isinstance(obj, np.bool_):
        return bool(obj)
    elif hasattr(np, 'bool8') and isinstance(obj, np.bool8):
        return bool(obj)
    elif isinstance(obj, (bool, np.bool)):
        return bool(obj)
    elif isinstance(obj, np.complexfloating):
        return {'real': float(obj.real), 'imag': float(obj.imag)}
    elif isinstance(obj, dict):
        return {key: convertir_numpy_a_json(value) for key, value in obj.items()}
    elif isinstance(obj, (list, tuple)):
        return [convertir_numpy_a_json(item) for item in obj]
    else:
        return obj

def validar_y_corregir_datos(desarrolladores_data, actividades_data):
    """Valida y corrige la estructura de datos antes de enviar al backend"""
    
    # Corregir desarrolladores
    for dev in desarrolladores_data:
        if 'habilidades' in dev:
            habilidades_corregidas = []
            for hab in dev['habilidades']:
                # Asegurar que todas las habilidades tengan nivel
                if isinstance(hab, dict):
                    hab_corregida = {
                        'tecnologia': hab.get('tecnologia', ''),
                        'nivel': float(hab.get('nivel', 0)),
                        'importancia': float(hab.get('importancia', 1.0))
                    }
                    habilidades_corregidas.append(hab_corregida)
            dev['habilidades'] = habilidades_corregidas
        
        # Asegurar tipos correctos
        dev['nivel_experiencia'] = int(dev.get('nivel_experiencia', 1))
        dev['horas_disponibles'] = int(dev.get('horas_disponibles', 40))
        dev['carga_actual'] = int(dev.get('carga_actual', 0))
    
    # Corregir actividades
    for act in actividades_data:
        if 'tecnologias_requeridas' in act:
            techs_corregidas = []
            for tech in act['tecnologias_requeridas']:
                # Para actividades, nivel puede ser 0 (solo importa la importancia)
                if isinstance(tech, dict):
                    tech_corregida = {
                        'tecnologia': tech.get('tecnologia', ''),
                        'nivel': float(tech.get('nivel', 0)),
                        'importancia': float(tech.get('importancia', 1.0))
                    }
                    techs_corregidas.append(tech_corregida)
            act['tecnologias_requeridas'] = techs_corregidas
        
        # Asegurar tipos correctos
        act['horas_estimadas_totales'] = int(act.get('horas_estimadas_totales', 40))
        act['prioridad'] = int(act.get('prioridad', 3))
        act['duracion_semanas'] = int(act.get('duracion_semanas', 4))
    
    return desarrolladores_data, actividades_data

@app.route('/health', methods=['GET'])
def health_check():
    """Endpoint para verificar que el servidor está funcionando"""
    return jsonify({
        'status': 'success',
        'message': 'Backend Python está funcionando correctamente',
        'version': '2.1.0',
        'algorithm': 'Algoritmo Genético - MONTEJO SIMUTA LIZZY',
        'numpy_version': np.__version__,
        'excel_disponible': EXCEL_DISPONIBLE,
        'algoritmo_disponible': ALGORITMO_DISPONIBLE,
        'features': {
            'carga_manual': True,
            'carga_excel': EXCEL_DISPONIBLE,
            'top_3_soluciones': True,
            'compatibilidad_individual': True,
            'analisis_prioridades': True
        }
    })

@app.route('/configurar-sistema', methods=['POST'])
def configurar_sistema():
    """Configurar el sistema con desarrolladores y actividades (MANUAL)"""
    global backend_api
    
    try:
        if not ALGORITMO_DISPONIBLE:
            return jsonify({
                'status': 'error',
                'message': 'Algoritmo no disponible. Verificar importación de skillflow_gui.py'
            }), 500
        
        data = request.get_json()
        desarrolladores_data = data.get('desarrolladores_data', [])
        actividades_data = data.get('actividades_data', [])
        
        print(f"📥 Datos recibidos (MANUAL):")
        print(f"   - {len(desarrolladores_data)} desarrolladores")
        print(f"   - {len(actividades_data)} actividades")
        
        # VALIDAR Y CORREGIR DATOS
        desarrolladores_data, actividades_data = validar_y_corregir_datos(
            desarrolladores_data, actividades_data
        )
        
        print(f"✅ Datos validados y corregidos")
        
        # Usar tu clase APIBackend existente
        backend_api = APIBackend()
        resultado = backend_api.configurar_sistema(desarrolladores_data, actividades_data)
        
        if resultado['status'] == 'success':
            resultado['fuente_datos'] = 'manual'
            resultado['modo'] = 'Configuración manual desde frontend'
        
        print(f"✅ Sistema configurado: {resultado}")
        return jsonify(resultado)
        
    except Exception as e:
        error_msg = f'Error al configurar sistema: {str(e)}'
        print(f"❌ {error_msg}")
        print(f"📝 Traceback: {traceback.format_exc()}")
        return jsonify({
            'status': 'error',
            'message': error_msg,
            'debug_info': str(e)
        }), 500

@app.route('/cargar-datos-ejemplo', methods=['POST'])
def cargar_datos_ejemplo():
    """CORREGIDO: Cargar datos de ejemplo desde Excel o fallback"""
    global backend_api
    
    try:
        if not ALGORITMO_DISPONIBLE:
            return jsonify({
                'status': 'error',
                'message': 'Algoritmo no disponible. Verificar importación de skillflow_gui.py'
            }), 500
        
        print("📥 Cargando datos de ejemplo...")
        
        # CORREGIDO: Cargar datos usando función segura
        if EXCEL_DISPONIBLE:
            print("📊 Intentando cargar desde Excel...")
            try:
                desarrolladores_data, actividades_data = obtener_datos_sistema()
                fuente = 'Excel'
            except Exception as e:
                print(f"⚠️ Error con Excel, usando fallback: {e}")
                desarrolladores_data, actividades_data = obtener_datos_ejemplo_corregidos()
                fuente = 'Fallback básico'
        else:
            print("📋 Excel no disponible, usando datos básicos...")
            desarrolladores_data, actividades_data = obtener_datos_ejemplo_corregidos()
            fuente = 'Datos básicos'
        
        if not desarrolladores_data or not actividades_data:
            return jsonify({
                'status': 'error',
                'message': 'Error obteniendo datos de ejemplo'
            }), 400
        
        # Validar y corregir datos
        desarrolladores_data, actividades_data = validar_y_corregir_datos(
            desarrolladores_data, actividades_data
        )
        
        # Configurar sistema automáticamente
        backend_api = APIBackend()
        config_result = backend_api.configurar_sistema(desarrolladores_data, actividades_data)
        
        if config_result['status'] == 'success':
            config_result['fuente_datos'] = fuente.lower()
            config_result['archivo_origen'] = 'datos/datos_proyecto.xlsx' if fuente == 'Excel' else 'Hardcoded'
            config_result['modo'] = f'Carga automática desde {fuente}'
            config_result['datos_cargados'] = {
                'desarrolladores': desarrolladores_data,
                'actividades': actividades_data
            }
        
        print(f"✅ Datos de ejemplo cargados desde: {fuente}")
        print(f"   - {len(desarrolladores_data)} desarrolladores")
        print(f"   - {len(actividades_data)} actividades")
        
        return jsonify(config_result)
        
    except Exception as e:
        error_msg = f'Error cargando datos de ejemplo: {str(e)}'
        print(f"❌ {error_msg}")
        print(f"📝 Traceback: {traceback.format_exc()}")
        return jsonify({
            'status': 'error',
            'message': error_msg
        }), 500

@app.route('/cargar-datos-basicos', methods=['GET'])
def cargar_datos_basicos():
    """
    CORREGIDO: Endpoint para cargar los datos básicos Y configurar el sistema automáticamente
    """
    global backend_api
    
    try:
        if not ALGORITMO_DISPONIBLE:
            return jsonify({
                'status': 'error',
                'message': 'Algoritmo no disponible. Verificar importación de skillflow_gui.py'
            }), 500
        
        print("📥 Cargando datos básicos desde skillflow_gui.py...")
        
        # Obtener datos básicos desde el archivo Python
        desarrolladores_data, actividades_data = obtener_datos_ejemplo_corregidos()
        
        if not desarrolladores_data or not actividades_data:
            return jsonify({
                'status': 'error',
                'message': 'Error obteniendo datos básicos'
            }), 400
        
        # Validar y corregir datos
        desarrolladores_data, actividades_data = validar_y_corregir_datos(
            desarrolladores_data, actividades_data
        )
        
        print(f"✅ Datos básicos obtenidos:")
        print(f"   - {len(desarrolladores_data)} desarrolladores")
        print(f"   - {len(actividades_data)} actividades")
        print(f"   - Fuente: skillflow_gui.py - función obtener_datos_ejemplo_corregidos()")
        
        # CORREGIDO: Configurar sistema automáticamente como hace cargar-datos-ejemplo
        backend_api = APIBackend()
        config_result = backend_api.configurar_sistema(desarrolladores_data, actividades_data)
        
        if config_result['status'] == 'success':
            config_result['fuente_datos'] = 'datos_basicos'
            config_result['archivo_origen'] = 'skillflow_gui.py - obtener_datos_ejemplo_corregidos()'
            config_result['modo'] = 'Carga directa desde Python con configuración automática'
            config_result['datos_cargados'] = {
                'desarrolladores': desarrolladores_data,
                'actividades': actividades_data
            }
            
            print(f"✅ Sistema configurado automáticamente con datos básicos")
            print(f"   - Backend listo para ejecutar optimización")
        
        return jsonify(config_result)
        
    except Exception as e:
        error_msg = f'Error cargando datos básicos: {str(e)}'
        print(f"❌ {error_msg}")
        print(f"📝 Traceback: {traceback.format_exc()}")
        return jsonify({
            'status': 'error',
            'message': error_msg
        }), 500

@app.route('/ejecutar-optimizacion', methods=['POST'])
def ejecutar_optimizacion():
    """Ejecutar la optimización del algoritmo genético"""
    global backend_api
    
    try:
        if not ALGORITMO_DISPONIBLE:
            return jsonify({
                'status': 'error',
                'message': 'Algoritmo no disponible. Verificar importación de skillflow_gui.py'
            }), 500
        
        if backend_api is None:
            return jsonify({
                'status': 'error',
                'message': 'Sistema no configurado. Cargar datos primero (manual o desde Excel)'
            }), 400
        
        print("🚀 Iniciando optimización del algoritmo genético...")
        resultado = backend_api.ejecutar_optimizacion()
        
        # CONVERTIR NUMPY A JSON ANTES DE ENVIAR
        resultado = convertir_numpy_a_json(resultado)
        
        if resultado.get('status') == 'success':
            fitness = resultado['resultado_optimizacion']['fitness_score']
            tiempo = resultado['resultado_optimizacion']['tiempo_ejecucion_segundos']
            generaciones = resultado['resultado_optimizacion']['generaciones_ejecutadas']
            print(f"✅ Optimización completada: Fitness={fitness:.1f}%, Tiempo={tiempo:.1f}s, Gen={generaciones}")
        
        return jsonify(resultado)
        
    except Exception as e:
        error_msg = f'Error durante optimización: {str(e)}'
        print(f"❌ {error_msg}")
        print(f"📝 Traceback: {traceback.format_exc()}")
        return jsonify({
            'status': 'error',
            'message': error_msg
        }), 500

@app.route('/obtener-matriz', methods=['GET'])
def obtener_matriz():
    """Obtener solo la matriz de asignación"""
    global backend_api
    
    try:
        if not ALGORITMO_DISPONIBLE:
            return jsonify({
                'status': 'error',
                'message': 'Algoritmo no disponible'
            }), 500
        
        if backend_api is None:
            return jsonify({
                'status': 'error',
                'message': 'Sistema no configurado'
            }), 400
        
        resultado = backend_api.obtener_matriz_asignacion()
        
        # CONVERTIR NUMPY A JSON
        resultado = convertir_numpy_a_json(resultado)
        
        return jsonify(resultado)
        
    except Exception as e:
        error_msg = f'Error al obtener matriz: {str(e)}'
        print(f"❌ {error_msg}")
        return jsonify({
            'status': 'error',
            'message': error_msg
        }), 500

@app.route('/datos-ejemplo', methods=['GET'])
def obtener_datos_ejemplo_endpoint():
    """Obtener datos de ejemplo básicos (fallback si no hay Excel)"""
    try:
        if not ALGORITMO_DISPONIBLE:
            return jsonify({
                'status': 'error',
                'message': 'Algoritmo no disponible'
            }), 500
        
        if EXCEL_DISPONIBLE:
            # Si Excel está disponible, cargar desde ahí
            try:
                desarrolladores, actividades = obtener_datos_sistema()
                fuente = 'Excel'
            except:
                desarrolladores, actividades = obtener_datos_ejemplo_corregidos()
                fuente = 'Fallback'
        else:
            # Fallback a datos básicos hardcodeados
            desarrolladores, actividades = obtener_datos_ejemplo_corregidos()
            fuente = 'Hardcoded'
        
        return jsonify({
            'status': 'success',
            'desarrolladores': desarrolladores,
            'actividades': actividades,
            'message': f'Datos de ejemplo obtenidos desde {fuente}',
            'fuente': fuente.lower()
        })
        
    except Exception as e:
        error_msg = f'Error al obtener datos ejemplo: {str(e)}'
        print(f"❌ {error_msg}")
        return jsonify({
            'status': 'error',
            'message': error_msg
        }), 500

@app.route('/test-algoritmo', methods=['POST'])
def test_algoritmo():
    """Endpoint para probar el algoritmo con datos de ejemplo"""
    try:
        if not ALGORITMO_DISPONIBLE:
            return jsonify({
                'status': 'error',
                'message': 'Algoritmo no disponible. Verificar skillflow_gui.py'
            }), 500
        
        print("🧪 Ejecutando test completo del algoritmo...")
        
        # Obtener datos usando función segura
        if EXCEL_DISPONIBLE:
            try:
                desarrolladores_data, actividades_data = obtener_datos_sistema()
                fuente = 'Excel'
            except:
                desarrolladores_data, actividades_data = obtener_datos_ejemplo_corregidos()
                fuente = 'Fallback'
        else:
            desarrolladores_data, actividades_data = obtener_datos_ejemplo_corregidos()
            fuente = 'Hardcoded'
        
        # Validar y corregir datos
        desarrolladores_data, actividades_data = validar_y_corregir_datos(
            desarrolladores_data, actividades_data
        )
        
        # Configurar sistema
        global backend_api
        backend_api = APIBackend()
        config_result = backend_api.configurar_sistema(desarrolladores_data, actividades_data)
        
        if config_result['status'] != 'success':
            return jsonify(config_result), 400
        
        # Ejecutar optimización
        resultado = backend_api.ejecutar_optimizacion()
        
        # CONVERTIR NUMPY A JSON
        config_result = convertir_numpy_a_json(config_result)
        resultado = convertir_numpy_a_json(resultado)
        
        return jsonify({
            'status': 'success',
            'message': f'Test del algoritmo completado exitosamente (fuente: {fuente})',
            'configuracion': config_result,
            'optimizacion': resultado,
            'fuente_datos': fuente
        })
        
    except Exception as e:
        error_msg = f'Error en test del algoritmo: {str(e)}'
        print(f"❌ {error_msg}")
        print(f"📝 Traceback: {traceback.format_exc()}")
        return jsonify({
            'status': 'error',
            'message': error_msg
        }), 500

@app.route('/estado-sistema', methods=['GET'])
def estado_sistema():
    """NUEVO: Endpoint para verificar el estado del sistema"""
    global backend_api
    
    archivo_excel = 'datos/datos_proyecto.xlsx'
    
    estado = {
        'backend_configurado': backend_api is not None,
        'excel_disponible': EXCEL_DISPONIBLE,
        'algoritmo_disponible': ALGORITMO_DISPONIBLE,
        'archivo_excel_existe': os.path.exists(archivo_excel),
        'puede_cargar_manual': ALGORITMO_DISPONIBLE,
        'puede_cargar_excel': EXCEL_DISPONIBLE and os.path.exists(archivo_excel) and ALGORITMO_DISPONIBLE
    }
    
    if backend_api:
        estado['ultimo_resultado_disponible'] = backend_api.ultimo_resultado is not None
    else:
        estado['ultimo_resultado_disponible'] = False
    
    # Verificar Excel si está disponible
    if EXCEL_DISPONIBLE and os.path.exists(archivo_excel):
        try:
            verificacion = verificar_datos_excel(archivo_excel)
            estado['excel_info'] = verificacion
        except:
            estado['excel_info'] = {'error': 'Error verificando Excel'}
    
    return jsonify({
        'status': 'success',
        'estado': estado
    })

@app.route('/verificar-excel', methods=['GET'])
def verificar_excel():
    """NUEVO: Endpoint específico para verificar el estado del archivo Excel"""
    try:
        if not EXCEL_DISPONIBLE:
            return jsonify({
                'status': 'error',
                'message': 'Excel no disponible. Instalar: pip install pandas openpyxl'
            }), 400
        
        archivo_excel = 'datos/datos_proyecto.xlsx'
        verificacion = verificar_datos_excel(archivo_excel)
        
        return jsonify({
            'status': 'success',
            'verificacion': verificacion
        })
        
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Error verificando Excel: {str(e)}'
        }), 500

if __name__ == '__main__':
    print("🚀 Iniciando servidor Flask - VERSIÓN CORREGIDA")
    print("📡 Servidor disponible en: http://localhost:8000")
    print("🔗 Frontend debe apuntar a esta URL")
    print("👤 Desarrollado por: MONTEJO SIMUTA LIZZY - 8A")
    print("🔧 VERSIÓN 2.1 - Sin recursión ni importaciones circulares")
    print(f"📦 NumPy version: {np.__version__}")
    
    # Estado de dependencias
    if ALGORITMO_DISPONIBLE:
        print("✅ Algoritmo disponible - skillflow_gui.py")
    else:
        print("❌ Algoritmo NO disponible - verificar skillflow_gui.py")
    
    if EXCEL_DISPONIBLE:
        print("✅ Excel disponible - modo completo")
        archivo_excel = 'datos/datos_proyecto.xlsx'
        if os.path.exists(archivo_excel):
            print(f"📊 Archivo de datos encontrado: {archivo_excel}")
        else:
            print("⚠️ Archivo Excel no encontrado - ejecutar: python datos_excel_generator.py")
    else:
        print("⚠️ Excel no disponible - solo modo manual")
        print("💡 Para habilitar Excel: pip install pandas openpyxl")
    
    if not ALGORITMO_DISPONIBLE:
        print("\n❌ ADVERTENCIA: Algoritmo no disponible")
        print("   Verificar que skillflow_gui.py esté en el directorio")
        print("   El servidor iniciará pero no funcionará correctamente")
    
    print("-" * 80)
    
    app.run(
        host='0.0.0.0',
        port=8000,
        debug=True
    )