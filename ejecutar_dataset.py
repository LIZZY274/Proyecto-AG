#!/usr/bin/env python3
"""
EJECUTOR COMPLETO DEL DATASET DE PRUEBA
Genera el Excel y prueba inmediatamente el algoritmo genético

Uso:
    python ejecutar_dataset.py

Desarrollado por: MONTEJO SIMUTA LIZZY - 8A
"""

import os
import sys
import time
import json

def main():
    print("🚀 EJECUTOR COMPLETO - DATASET DE PRUEBA")
    print("=" * 60)
    print("👤 Desarrollado por: MONTEJO SIMUTA LIZZY - 8A")
    print("🎯 Sistema de Asignación Inteligente con Anti-Fragmentación")
    print("=" * 60)
    
    # PASO 1: Generar dataset
    print("\n📊 PASO 1: Generando dataset de prueba...")
    try:
        # Importar y ejecutar el generador del dataset
        from dataset_generator import generar_excel_completo, analizar_dataset_generado, crear_instrucciones_uso
        
        archivo_excel, desarrolladores, actividades = generar_excel_completo()
        crear_instrucciones_uso()
        
        print(f"✅ Dataset generado exitosamente")
        print(f"   📁 Archivo: {archivo_excel}")
        print(f"   👨‍💻 Desarrolladores: {len(desarrolladores)}")
        print(f"   📋 Actividades: {len(actividades)}")
        
    except ImportError as e:
        print(f"❌ Error: No se puede importar el generador del dataset")
        print(f"   Asegúrate de que 'dataset_generator.py' esté en el directorio actual")
        return False
    except Exception as e:
        print(f"❌ Error generando dataset: {e}")
        return False
    
    # PASO 2: Verificar que el archivo Excel existe
    if not os.path.exists(archivo_excel):
        print(f"❌ Error: Archivo Excel no encontrado: {archivo_excel}")
        return False
    
    # PASO 3: Probar carga de datos
    print(f"\n🔍 PASO 2: Probando carga de datos...")
    try:
        from cargar_datos_excel import obtener_datos_sistema, verificar_datos_excel
        
        # Verificar estructura del Excel
        verificacion = verificar_datos_excel(archivo_excel)
        if verificacion['existe_archivo'] and verificacion['estructura_valida']:
            print(f"✅ Estructura del Excel validada")
            print(f"   📊 Desarrolladores en Excel: {verificacion['desarrolladores_count']}")
            print(f"   📋 Actividades en Excel: {verificacion['actividades_count']}")
        else:
            print(f"❌ Error en estructura del Excel: {verificacion}")
            return False
        
        # Cargar datos
        devs_cargados, acts_cargadas = obtener_datos_sistema(archivo_excel)
        if devs_cargados and acts_cargadas:
            print(f"✅ Datos cargados correctamente desde Excel")
            print(f"   👨‍💻 {len(devs_cargados)} desarrolladores procesados")
            print(f"   📋 {len(acts_cargadas)} actividades procesadas")
        else:
            print(f"❌ Error cargando datos desde Excel")
            return False
            
    except ImportError:
        print(f"⚠️ cargar_datos_excel.py no disponible, continuando...")
    except Exception as e:
        print(f"❌ Error probando carga: {e}")
        return False
    
    # PASO 4: Probar algoritmo genético
    print(f"\n🧬 PASO 3: Probando algoritmo genético...")
    try:
        from skillflow_gui import APIBackend
        
        # Crear instancia del backend
        backend = APIBackend()
        
        # Configurar sistema
        print(f"   🔧 Configurando sistema...")
        config_result = backend.configurar_sistema(devs_cargados, acts_cargadas)
        
        if config_result['status'] != 'success':
            print(f"❌ Error configurando sistema: {config_result['message']}")
            return False
        
        print(f"✅ Sistema configurado exitosamente")
        print(f"   📊 Parámetros anti-fragmentación:")
        params = config_result.get('parametros_anti_fragmentacion', {})
        for param, valor in params.items():
            print(f"      • {param}: {valor}")
        
        # Ejecutar optimización
        print(f"   🚀 Ejecutando optimización genética...")
        inicio_tiempo = time.time()
        
        resultado = backend.ejecutar_optimizacion()
        
        tiempo_total = time.time() - inicio_tiempo
        
        if resultado['status'] != 'success':
            print(f"❌ Error en optimización: {resultado['message']}")
            return False
        
        print(f"✅ Optimización completada exitosamente")
        
        # MOSTRAR RESULTADOS
        print(f"\n📈 RESULTADOS DE LA OPTIMIZACIÓN:")
        print(f"=" * 50)
        
        fitness = resultado['resultado_optimizacion']['fitness_score']
        tiempo_ejecucion = resultado['resultado_optimizacion']['tiempo_ejecucion_segundos']
        generaciones = resultado['resultado_optimizacion']['generaciones_ejecutadas']
        
        print(f"🎯 FITNESS SCORE: {fitness:.2f}%")
        print(f"⏱️ TIEMPO: {tiempo_ejecucion:.1f} segundos")
        print(f"🔄 GENERACIONES: {generaciones}")
        
        # Métricas detalladas
        metricas = resultado['metricas_detalladas']
        print(f"\n📊 MÉTRICAS DETALLADAS:")
        print(f"   🔧 Compatibilidad técnica: {metricas['compatibilidad_tecnica']:.3f}")
        print(f"   🚨 Eficiencia alta prioridad: {metricas['eficiencia_alta_prioridad']:.3f}")
        print(f"   ⚖️ Balance de carga: {metricas['balance_carga']:.3f}")
        print(f"   📋 Cobertura actividades: {metricas['cobertura_actividades']:.3f}")
        print(f"   🧩 Anti-fragmentación: {metricas['anti_fragmentacion']:.3f}")
        
        # Análisis de fragmentación
        frag = resultado['analisis_fragmentacion']
        print(f"\n🧩 ANÁLISIS ANTI-FRAGMENTACIÓN:")
        print(f"   ✅ Desarrolladores optimizados: {frag['desarrolladores_optimizados']}")
        print(f"   ⚠️ Desarrolladores fragmentados: {frag['desarrolladores_con_fragmentacion']}")
        print(f"   ✅ Actividades optimizadas: {frag['actividades_optimizadas']}")
        print(f"   ⚠️ Actividades con muchos devs: {frag['actividades_con_muchos_desarrolladores']}")
        print(f"   📊 Promedio actividades/dev: {frag['promedio_actividades_por_dev']:.1f}")
        print(f"   📊 Promedio devs/actividad: {frag['promedio_desarrolladores_por_actividad']:.1f}")
        print(f"   🎯 Distribución ideal: {frag['distribucion_ideal']:.1f}%")
        
        # Validación de éxito
        validacion = resultado['validacion_metricas_exito']
        print(f"\n✅ VALIDACIÓN DE CRITERIOS:")
        criterios_exitosos = sum(1 for v in validacion.values() if v)
        total_criterios = len(validacion)
        
        for criterio, exitoso in validacion.items():
            estado = "✅" if exitoso else "❌"
            print(f"   {estado} {criterio.replace('_', ' ').title()}")
        
        print(f"\n🏆 RESUMEN FINAL:")
        print(f"   📊 Criterios exitosos: {criterios_exitosos}/{total_criterios}")
        print(f"   🎯 Porcentaje de éxito: {criterios_exitosos/total_criterios*100:.1f}%")
        
        if fitness >= 85:
            print(f"   🌟 RESULTADO: EXCELENTE (Fitness ≥ 85%)")
        elif fitness >= 75:
            print(f"   ✅ RESULTADO: BUENO (Fitness ≥ 75%)")
        elif fitness >= 65:
            print(f"   ⚠️ RESULTADO: ACEPTABLE (Fitness ≥ 65%)")
        else:
            print(f"   ❌ RESULTADO: NECESITA MEJORAS (Fitness < 65%)")
        
        # Guardar resultados
        print(f"\n💾 Guardando resultados...")
        with open('datos/ultimo_resultado.json', 'w', encoding='utf-8') as f:
            # Convertir numpy arrays a listas para JSON
            resultado_json = resultado.copy()
            json.dump(resultado_json, f, indent=2, ensure_ascii=False, default=str)
        
        print(f"✅ Resultados guardados en: datos/ultimo_resultado.json")
        
        return True
        
    except ImportError as e:
        print(f"❌ Error: No se puede importar el algoritmo genético")
        print(f"   Asegúrate de que 'skillflow_gui.py' esté disponible")
        print(f"   Error específico: {e}")
        return False
    except Exception as e:
        print(f"❌ Error probando algoritmo: {e}")
        import traceback
        print(f"📝 Traceback completo:")
        traceback.print_exc()
        return False

def mostrar_recomendaciones():
    """Muestra recomendaciones para optimizar el algoritmo"""
    print(f"\n💡 RECOMENDACIONES PARA OPTIMIZACIÓN:")
    print(f"   1. 📊 Si fitness < 75%:")
    print(f"      • Aumentar población a 150-200")
    print(f"      • Aumentar generaciones a 300-500")
    print(f"      • Ajustar peso anti-fragmentación a 25%")
    print(f"   2. 🧩 Si alta fragmentación:")
    print(f"      • Reducir max_actividades_por_dev a 2")
    print(f"      • Aumentar umbral_minimo_horas a 3.0")
    print(f"      • Reducir max_desarrolladores_por_act a 2")
    print(f"   3. ⚖️ Si desbalance alto:")
    print(f"      • Aumentar peso balance_carga a 25%")
    print(f"      • Verificar horas disponibles vs demanda")
    print(f"   4. 🎯 Si baja compatibilidad:")
    print(f"      • Verificar match tecnológico en dataset")
    print(f"      • Ajustar niveles de habilidades")

if __name__ == "__main__":
    try:
        exito = main()
            
        if exito:
            print(f"\n🎉 ¡PRUEBA COMPLETADA EXITOSAMENTE!")
            print(f"🚀 Tu algoritmo genético está funcionando correctamente")
            print(f"📁 Revisa los archivos generados en la carpeta 'datos/'")
        else:
            print(f"\n❌ PRUEBA FALLÓ")
            print(f"🔧 Revisa los errores anteriores y corrige los problemas")
        
        mostrar_recomendaciones()
        
    except KeyboardInterrupt:
        print(f"\n⚠️ Ejecución interrumpida por el usuario")
    except Exception as e:
        print(f"\n💥 Error inesperado: {e}")
        import traceback
        traceback.print_exc()
    
    print(f"\n👤 Desarrollado por: MONTEJO SIMUTA LIZZY - 8A")
    print(f"🎓 Sistema de Asignación Inteligente de Desarrolladores")
    print(f"=" * 60)