import pandas as pd
import json
import os
from datetime import datetime, timedelta

def crear_dataset_prueba_completo():
    """
    Crea un dataset de prueba robusto para probar el algoritmo genético
    anti-fragmentación al 100% con diferentes escenarios de complejidad
    """
    
    # DESARROLLADORES: Perfiles diversos con diferentes niveles y especializaciones
    desarrolladores_data = [
        # === SENIOR DEVELOPERS (Full-Stack) ===
        {
            "id": "DEV001",
            "nombre": "Ana García López",
            "nivel_experiencia": 5,
            "horas_disponibles": 40,
            "carga_actual": 8,
            "habilidades": [
                {"tecnologia": "Python", "nivel": 5.0, "importancia": 1.0},
                {"tecnologia": "Django", "nivel": 4.5, "importancia": 1.0},
                {"tecnologia": "PostgreSQL", "nivel": 4.0, "importancia": 1.0},
                {"tecnologia": "React", "nivel": 3.5, "importancia": 1.0},
                {"tecnologia": "Docker", "nivel": 4.0, "importancia": 1.0},
                {"tecnologia": "AWS", "nivel": 3.5, "importancia": 1.0},
                {"tecnologia": "Git", "nivel": 5.0, "importancia": 1.0},
                {"tecnologia": "Linux", "nivel": 4.0, "importancia": 1.0}
            ]
        },
        {
            "id": "DEV002",
            "nombre": "Carlos Martínez Silva",
            "nivel_experiencia": 5,
            "horas_disponibles": 40,
            "carga_actual": 10,
            "habilidades": [
                {"tecnologia": "JavaScript", "nivel": 5.0, "importancia": 1.0},
                {"tecnologia": "React", "nivel": 5.0, "importancia": 1.0},
                {"tecnologia": "Node.js", "nivel": 4.5, "importancia": 1.0},
                {"tecnologia": "TypeScript", "nivel": 4.5, "importancia": 1.0},
                {"tecnologia": "MongoDB", "nivel": 4.0, "importancia": 1.0},
                {"tecnologia": "Express", "nivel": 4.5, "importancia": 1.0},
                {"tecnologia": "CSS", "nivel": 4.0, "importancia": 1.0},
                {"tecnologia": "Redux", "nivel": 4.0, "importancia": 1.0}
            ]
        },
        {
            "id": "DEV003",
            "nombre": "María Rodríguez Cruz",
            "nivel_experiencia": 4,
            "horas_disponibles": 35,
            "carga_actual": 5,
            "habilidades": [
                {"tecnologia": "Java", "nivel": 4.5, "importancia": 1.0},
                {"tecnologia": "Spring", "nivel": 4.0, "importancia": 1.0},
                {"tecnologia": "MySQL", "nivel": 4.5, "importancia": 1.0},
                {"tecnologia": "Kubernetes", "nivel": 3.5, "importancia": 1.0},
                {"tecnologia": "Docker", "nivel": 4.0, "importancia": 1.0},
                {"tecnologia": "Jenkins", "nivel": 3.0, "importancia": 1.0},
                {"tecnologia": "Git", "nivel": 4.0, "importancia": 1.0}
            ]
        },
        
        # === MID-LEVEL DEVELOPERS (Especializados) ===
        {
            "id": "DEV004",
            "nombre": "Luis Torres Vargas",
            "nivel_experiencia": 3,
            "horas_disponibles": 40,
            "carga_actual": 0,
            "habilidades": [
                {"tecnologia": "Python", "nivel": 3.5, "importancia": 1.0},
                {"tecnologia": "Flask", "nivel": 4.0, "importancia": 1.0},
                {"tecnologia": "PostgreSQL", "nivel": 3.0, "importancia": 1.0},
                {"tecnologia": "Redis", "nivel": 3.5, "importancia": 1.0},
                {"tecnologia": "Git", "nivel": 4.0, "importancia": 1.0},
                {"tecnologia": "Linux", "nivel": 3.5, "importancia": 1.0}
            ]
        },
        {
            "id": "DEV005",
            "nombre": "Elena Jiménez Vega",
            "nivel_experiencia": 3,
            "horas_disponibles": 38,
            "carga_actual": 3,
            "habilidades": [
                {"tecnologia": "React", "nivel": 4.5, "importancia": 1.0},
                {"tecnologia": "TypeScript", "nivel": 4.0, "importancia": 1.0},
                {"tecnologia": "CSS", "nivel": 5.0, "importancia": 1.0},
                {"tecnologia": "JavaScript", "nivel": 4.5, "importancia": 1.0},
                {"tecnologia": "HTML", "nivel": 5.0, "importancia": 1.0},
                {"tecnologia": "Figma", "nivel": 3.5, "importancia": 1.0},
                {"tecnologia": "Sass", "nivel": 4.0, "importancia": 1.0}
            ]
        },
        {
            "id": "DEV006",
            "nombre": "Roberto Sánchez Morales",
            "nivel_experiencia": 3,
            "horas_disponibles": 40,
            "carga_actual": 0,
            "habilidades": [
                {"tecnologia": "Java", "nivel": 3.5, "importancia": 1.0},
                {"tecnologia": "Spring", "nivel": 3.0, "importancia": 1.0},
                {"tecnologia": "MySQL", "nivel": 3.5, "importancia": 1.0},
                {"tecnologia": "Angular", "nivel": 3.0, "importancia": 1.0},
                {"tecnologia": "Git", "nivel": 3.5, "importancia": 1.0}
            ]
        },
        
        # === JUNIOR DEVELOPERS (Alta disponibilidad) ===
        {
            "id": "DEV007",
            "nombre": "Sofia Hernández Castro",
            "nivel_experiencia": 2,
            "horas_disponibles": 40,
            "carga_actual": 0,
            "habilidades": [
                {"tecnologia": "Python", "nivel": 2.5, "importancia": 1.0},
                {"tecnologia": "Django", "nivel": 2.0, "importancia": 1.0},
                {"tecnologia": "HTML", "nivel": 3.5, "importancia": 1.0},
                {"tecnologia": "CSS", "nivel": 3.0, "importancia": 1.0},
                {"tecnologia": "JavaScript", "nivel": 2.5, "importancia": 1.0},
                {"tecnologia": "Git", "nivel": 3.0, "importancia": 1.0}
            ]
        },
        {
            "id": "DEV008",
            "nombre": "Diego Ramírez Vega",
            "nivel_experiencia": 2,
            "horas_disponibles": 40,
            "carga_actual": 5,
            "habilidades": [
                {"tecnologia": "JavaScript", "nivel": 3.0, "importancia": 1.0},
                {"tecnologia": "React", "nivel": 2.5, "importancia": 1.0},
                {"tecnologia": "Node.js", "nivel": 2.0, "importancia": 1.0},
                {"tecnologia": "HTML", "nivel": 4.0, "importancia": 1.0},
                {"tecnologia": "CSS", "nivel": 3.5, "importancia": 1.0},
                {"tecnologia": "Git", "nivel": 3.0, "importancia": 1.0}
            ]
        },
        {
            "id": "DEV009",
            "nombre": "Camila López Torres",
            "nivel_experiencia": 1,
            "horas_disponibles": 35,
            "carga_actual": 0,
            "habilidades": [
                {"tecnologia": "HTML", "nivel": 3.5, "importancia": 1.0},
                {"tecnologia": "CSS", "nivel": 3.0, "importancia": 1.0},
                {"tecnologia": "JavaScript", "nivel": 2.0, "importancia": 1.0},
                {"tecnologia": "Python", "nivel": 1.5, "importancia": 1.0},
                {"tecnologia": "Git", "nivel": 2.5, "importancia": 1.0}
            ]
        },
        
        # === ESPECIALISTAS (DevOps/DB) ===
        {
            "id": "DEV010",
            "nombre": "Fernando Ruiz Delgado",
            "nivel_experiencia": 4,
            "horas_disponibles": 40,
            "carga_actual": 15,
            "habilidades": [
                {"tecnologia": "Docker", "nivel": 5.0, "importancia": 1.0},
                {"tecnologia": "Kubernetes", "nivel": 4.5, "importancia": 1.0},
                {"tecnologia": "AWS", "nivel": 4.0, "importancia": 1.0},
                {"tecnologia": "Jenkins", "nivel": 4.5, "importancia": 1.0},
                {"tecnologia": "Linux", "nivel": 5.0, "importancia": 1.0},
                {"tecnologia": "Terraform", "nivel": 3.5, "importancia": 1.0},
                {"tecnologia": "Git", "nivel": 4.0, "importancia": 1.0}
            ]
        },
        {
            "id": "DEV011",
            "nombre": "Patricia Guerrero Soto",
            "nivel_experiencia": 4,
            "horas_disponibles": 30,
            "carga_actual": 10,
            "habilidades": [
                {"tecnologia": "PostgreSQL", "nivel": 5.0, "importancia": 1.0},
                {"tecnologia": "MySQL", "nivel": 4.5, "importancia": 1.0},
                {"tecnologia": "MongoDB", "nivel": 4.0, "importancia": 1.0},
                {"tecnologia": "Redis", "nivel": 4.5, "importancia": 1.0},
                {"tecnologia": "Python", "nivel": 3.5, "importancia": 1.0},
                {"tecnologia": "SQL", "nivel": 5.0, "importancia": 1.0}
            ]
        },
        
        # === FREELANCER/PART-TIME ===
        {
            "id": "DEV012",
            "nombre": "Andrés Molina Pérez",
            "nivel_experiencia": 3,
            "horas_disponibles": 20,
            "carga_actual": 0,
            "habilidades": [
                {"tecnologia": "React", "nivel": 4.0, "importancia": 1.0},
                {"tecnologia": "JavaScript", "nivel": 4.0, "importancia": 1.0},
                {"tecnologia": "TypeScript", "nivel": 3.5, "importancia": 1.0},
                {"tecnologia": "CSS", "nivel": 4.5, "importancia": 1.0},
                {"tecnologia": "HTML", "nivel": 4.5, "importancia": 1.0}
            ]
        }
    ]
    
    # ACTIVIDADES: Mezcla de prioridades y complejidades para probar anti-fragmentación
    actividades_data = [
        # === ALTA PRIORIDAD (Críticas del negocio) ===
        {
            "id": "ACT001",
            "nombre": "API Core del Sistema",
            "horas_estimadas_totales": 320,
            "prioridad": 1,
            "duracion_semanas": 16,
            "fecha_inicio": "2025-08-01",
            "fecha_fin": "2025-11-30",
            "tecnologias_requeridas": [
                {"tecnologia": "Python", "nivel": 0, "importancia": 5.0},
                {"tecnologia": "Django", "nivel": 0, "importancia": 5.0},
                {"tecnologia": "PostgreSQL", "nivel": 0, "importancia": 4.0},
                {"tecnologia": "Redis", "nivel": 0, "importancia": 3.0},
                {"tecnologia": "Docker", "nivel": 0, "importancia": 3.0}
            ]
        },
        {
            "id": "ACT002",
            "nombre": "Dashboard Principal React",
            "horas_estimadas_totales": 280,
            "prioridad": 1,
            "duracion_semanas": 14,
            "fecha_inicio": "2025-08-15",
            "fecha_fin": "2025-11-30",
            "tecnologias_requeridas": [
                {"tecnologia": "React", "nivel": 0, "importancia": 5.0},
                {"tecnologia": "TypeScript", "nivel": 0, "importancia": 4.0},
                {"tecnologia": "JavaScript", "nivel": 0, "importancia": 4.0},
                {"tecnologia": "CSS", "nivel": 0, "importancia": 3.0},
                {"tecnologia": "Redux", "nivel": 0, "importancia": 3.0}
            ]
        },
        {
            "id": "ACT003",
            "nombre": "Sistema de Autenticación",
            "horas_estimadas_totales": 200,
            "prioridad": 1,
            "duracion_semanas": 10,
            "fecha_inicio": "2025-08-01",
            "fecha_fin": "2025-10-15",
            "tecnologias_requeridas": [
                {"tecnologia": "Java", "nivel": 0, "importancia": 5.0},
                {"tecnologia": "Spring", "nivel": 0, "importancia": 5.0},
                {"tecnologia": "MySQL", "nivel": 0, "importancia": 4.0},
                {"tecnologia": "Docker", "nivel": 0, "importancia": 3.0}
            ]
        },
        
        # === PRIORIDAD MEDIA (Funcionalidades importantes) ===
        {
            "id": "ACT004",
            "nombre": "Microservicio de Pagos",
            "horas_estimadas_totales": 180,
            "prioridad": 2,
            "duracion_semanas": 9,
            "fecha_inicio": "2025-09-01",
            "fecha_fin": "2025-11-15",
            "tecnologias_requeridas": [
                {"tecnologia": "Python", "nivel": 0, "importancia": 4.0},
                {"tecnologia": "Flask", "nivel": 0, "importancia": 4.0},
                {"tecnologia": "PostgreSQL", "nivel": 0, "importancia": 3.0},
                {"tecnologia": "Redis", "nivel": 0, "importancia": 3.0}
            ]
        },
        {
            "id": "ACT005",
            "nombre": "Portal de Administración",
            "horas_estimadas_totales": 160,
            "prioridad": 2,
            "duracion_semanas": 8,
            "fecha_inicio": "2025-09-15",
            "fecha_fin": "2025-11-15",
            "tecnologias_requeridas": [
                {"tecnologia": "React", "nivel": 0, "importancia": 4.0},
                {"tecnologia": "JavaScript", "nivel": 0, "importancia": 4.0},
                {"tecnologia": "CSS", "nivel": 0, "importancia": 3.0},
                {"tecnologia": "HTML", "nivel": 0, "importancia": 3.0}
            ]
        },
        {
            "id": "ACT006",
            "nombre": "API Gateway",
            "horas_estimadas_totales": 140,
            "prioridad": 2,
            "duracion_semanas": 7,
            "fecha_inicio": "2025-10-01",
            "fecha_fin": "2025-11-30",
            "tecnologias_requeridas": [
                {"tecnologia": "Java", "nivel": 0, "importancia": 4.0},
                {"tecnologia": "Spring", "nivel": 0, "importancia": 4.0},
                {"tecnologia": "Docker", "nivel": 0, "importancia": 3.0},
                {"tecnologia": "Kubernetes", "nivel": 0, "importancia": 3.0}
            ]
        },
        {
            "id": "ACT007",
            "nombre": "Sistema de Notificaciones",
            "horas_estimadas_totales": 120,
            "prioridad": 2,
            "duracion_semanas": 6,
            "fecha_inicio": "2025-10-15",
            "fecha_fin": "2025-12-01",
            "tecnologias_requeridas": [
                {"tecnologia": "Python", "nivel": 0, "importancia": 3.0},
                {"tecnologia": "Flask", "nivel": 0, "importancia": 3.0},
                {"tecnologia": "Redis", "nivel": 0, "importancia": 4.0}
            ]
        },
        {
            "id": "ACT008",
            "nombre": "Base de Datos Analytics",
            "horas_estimadas_totales": 100,
            "prioridad": 2,
            "duracion_semanas": 5,
            "fecha_inicio": "2025-11-01",
            "fecha_fin": "2025-12-15",
            "tecnologias_requeridas": [
                {"tecnologia": "PostgreSQL", "nivel": 0, "importancia": 5.0},
                {"tecnologia": "SQL", "nivel": 0, "importancia": 4.0},
                {"tecnologia": "Python", "nivel": 0, "importancia": 3.0}
            ]
        },
        
        # === BAJA PRIORIDAD (Mejoras y optimizaciones) ===
        {
            "id": "ACT009",
            "nombre": "Optimización UI/UX",
            "horas_estimadas_totales": 120,
            "prioridad": 3,
            "duracion_semanas": 6,
            "fecha_inicio": "2025-11-01",
            "fecha_fin": "2025-12-15",
            "tecnologias_requeridas": [
                {"tecnologia": "CSS", "nivel": 0, "importancia": 5.0},
                {"tecnologia": "HTML", "nivel": 0, "importancia": 4.0},
                {"tecnologia": "JavaScript", "nivel": 0, "importancia": 3.0},
                {"tecnologia": "Figma", "nivel": 0, "importancia": 3.0}
            ]
        },
        {
            "id": "ACT010",
            "nombre": "Documentación Técnica",
            "horas_estimadas_totales": 80,
            "prioridad": 3,
            "duracion_semanas": 4,
            "fecha_inicio": "2025-12-01",
            "fecha_fin": "2025-12-30",
            "tecnologias_requeridas": [
                {"tecnologia": "Git", "nivel": 0, "importancia": 3.0},
                {"tecnologia": "HTML", "nivel": 0, "importancia": 2.0}
            ]
        },
        {
            "id": "ACT011",
            "nombre": "Refactoring Código Legacy",
            "horas_estimadas_totales": 100,
            "prioridad": 3,
            "duracion_semanas": 5,
            "fecha_inicio": "2025-12-01",
            "fecha_fin": "2026-01-15",
            "tecnologias_requeridas": [
                {"tecnologia": "JavaScript", "nivel": 0, "importancia": 4.0},
                {"tecnologia": "Python", "nivel": 0, "importancia": 3.0},
                {"tecnologia": "Git", "nivel": 0, "importancia": 3.0}
            ]
        },
        {
            "id": "ACT012",
            "nombre": "Automatización DevOps",
            "horas_estimadas_totales": 160,
            "prioridad": 3,
            "duracion_semanas": 8,
            "fecha_inicio": "2025-11-15",
            "fecha_fin": "2026-01-31",
            "tecnologias_requeridas": [
                {"tecnologia": "Docker", "nivel": 0, "importancia": 5.0},
                {"tecnologia": "Kubernetes", "nivel": 0, "importancia": 4.0},
                {"tecnologia": "Jenkins", "nivel": 0, "importancia": 4.0},
                {"tecnologia": "AWS", "nivel": 0, "importancia": 3.0},
                {"tecnologia": "Terraform", "nivel": 0, "importancia": 3.0}
            ]
        },
        
        # === ACTIVIDADES PEQUEÑAS (Para probar fragmentación) ===
        {
            "id": "ACT013",
            "nombre": "Bug Fixes Frontend",
            "horas_estimadas_totales": 40,
            "prioridad": 2,
            "duracion_semanas": 2,
            "fecha_inicio": "2025-08-01",
            "fecha_fin": "2025-08-15",
            "tecnologias_requeridas": [
                {"tecnologia": "React", "nivel": 0, "importancia": 3.0},
                {"tecnologia": "JavaScript", "nivel": 0, "importancia": 3.0}
            ]
        },
        {
            "id": "ACT014",
            "nombre": "Configuración Inicial DB",
            "horas_estimadas_totales": 60,
            "prioridad": 1,
            "duracion_semanas": 3,
            "fecha_inicio": "2025-08-01",
            "fecha_fin": "2025-08-22",
            "tecnologias_requeridas": [
                {"tecnologia": "PostgreSQL", "nivel": 0, "importancia": 4.0},
                {"tecnologia": "MySQL", "nivel": 0, "importancia": 3.0}
            ]
        },
        {
            "id": "ACT015",
            "nombre": "Testing E2E",
            "horas_estimadas_totales": 80,
            "prioridad": 2,
            "duracion_semanas": 4,
            "fecha_inicio": "2025-11-01",
            "fecha_fin": "2025-12-01",
            "tecnologias_requeridas": [
                {"tecnologia": "JavaScript", "nivel": 0, "importancia": 4.0},
                {"tecnologia": "Node.js", "nivel": 0, "importancia": 3.0}
            ]
        }
    ]
    
    return desarrolladores_data, actividades_data

def generar_excel_completo():
    """
    Genera el archivo Excel completo con el dataset de prueba
    """
    print("🔨 Generando dataset de prueba completo para algoritmo genético...")
    
    # Crear directorio si no existe
    os.makedirs('datos', exist_ok=True)
    
    # Obtener datos
    desarrolladores_data, actividades_data = crear_dataset_prueba_completo()
    
    # Convertir habilidades y tecnologías a JSON strings para Excel
    for dev in desarrolladores_data:
        dev['habilidades_json'] = str(dev['habilidades'])
    
    for act in actividades_data:
        act['tecnologias_requeridas_json'] = str(act['tecnologias_requeridas'])
    
    # Crear DataFrames
    df_desarrolladores = pd.DataFrame(desarrolladores_data)
    df_actividades = pd.DataFrame(actividades_data)
    
    # Reordenar columnas para mejor visualización
    cols_dev = ['id', 'nombre', 'nivel_experiencia', 'horas_disponibles', 'carga_actual', 'habilidades_json']
    df_desarrolladores = df_desarrolladores[cols_dev]
    
    cols_act = ['id', 'nombre', 'horas_estimadas_totales', 'prioridad', 'duracion_semanas', 
               'fecha_inicio', 'fecha_fin', 'tecnologias_requeridas_json']
    df_actividades = df_actividades[cols_act]
    
    # Crear archivo Excel
    archivo_excel = 'datos/datos_proyecto.xlsx'
    with pd.ExcelWriter(archivo_excel, engine='openpyxl') as writer:
        df_desarrolladores.to_excel(writer, sheet_name='Desarrolladores', index=False)
        df_actividades.to_excel(writer, sheet_name='Actividades', index=False)
    
    # Estadísticas del dataset
    total_horas_disponibles = sum(dev['horas_disponibles'] - dev['carga_actual'] for dev in desarrolladores_data)
    total_horas_requeridas = sum(act['horas_estimadas_totales'] / act['duracion_semanas'] for act in actividades_data)
    
    # Análisis de tecnologías
    tecnologias_desarrolladores = set()
    tecnologias_actividades = set()
    
    for dev in desarrolladores_data:
        for hab in dev['habilidades']:
            tecnologias_desarrolladores.add(hab['tecnologia'])
    
    for act in actividades_data:
        for tech in act['tecnologias_requeridas']:
            tecnologias_actividades.add(tech['tecnologia'])
    
    print(f"✅ Dataset generado exitosamente: {archivo_excel}")
    print(f"📊 ESTADÍSTICAS DEL DATASET:")
    print(f"   👨‍💻 Desarrolladores: {len(desarrolladores_data)}")
    print(f"   📋 Actividades: {len(actividades_data)}")
    print(f"   ⏰ Horas disponibles totales: {total_horas_disponibles}")
    print(f"   📈 Horas requeridas semanales: {total_horas_requeridas:.1f}")
    print(f"   📊 Ratio disponibilidad/demanda: {total_horas_disponibles/total_horas_requeridas:.2f}")
    print(f"   🛠️ Tecnologías desarrolladores: {len(tecnologias_desarrolladores)}")
    print(f"   🔧 Tecnologías actividades: {len(tecnologias_actividades)}")
    print(f"   🎯 Match tecnológico: {len(tecnologias_desarrolladores & tecnologias_actividades)}/{len(tecnologias_actividades)}")
    
    # Análisis de prioridades
    prioridades = {}
    for act in actividades_data:
        prio = act['prioridad']
        if prio not in prioridades:
            prioridades[prio] = []
        prioridades[prio].append(act)
    
    print(f"   🚨 Prioridades:")
    for prio, acts in sorted(prioridades.items()):
        horas_semanales = sum(act['horas_estimadas_totales'] / act['duracion_semanas'] for act in acts)
        print(f"      Prioridad {prio}: {len(acts)} actividades, {horas_semanales:.1f} horas/semana")
    
    # Análisis de niveles de experiencia
    niveles = {}
    for dev in desarrolladores_data:
        nivel = dev['nivel_experiencia']
        if nivel not in niveles:
            niveles[nivel] = []
        niveles[nivel].append(dev)
    
    print(f"   👥 Distribución por experiencia:")
    for nivel, devs in sorted(niveles.items()):
        horas_disp = sum(dev['horas_disponibles'] - dev['carga_actual'] for dev in devs)
        print(f"      Nivel {nivel}: {len(devs)} desarrolladores, {horas_disp} horas disponibles")
    
    print(f"\n🎯 CARACTERÍSTICAS PARA PROBAR ANTI-FRAGMENTACIÓN:")
    print(f"   ✅ Actividades grandes (320h) que requieren concentración")
    print(f"   ✅ Actividades pequeñas (40-80h) que pueden causar fragmentación")
    print(f"   ✅ Desarrolladores con diferentes disponibilidades (20-40h)")
    print(f"   ✅ Desarrolladores con cargas actuales variadas (0-15h)")
    print(f"   ✅ Mix de tecnologías para probar compatibilidad")
    print(f"   ✅ 3 niveles de prioridad para probar asignación inteligente")
    print(f"   ✅ Desarrolladores senior y junior para probar balance")
    
    return archivo_excel, desarrolladores_data, actividades_data

def crear_instrucciones_uso():
    """
    Crea archivo con instrucciones para usar el dataset
    """
    instrucciones = """
# DATASET DE PRUEBA PARA ALGORITMO GENÉTICO ANTI-FRAGMENTACIÓN

## CARACTERÍSTICAS DEL DATASET

### DESARROLLADORES (12 total)
- **Senior (3)**: Ana, Carlos, María - Alta experiencia, múltiples tecnologías
- **Mid-level (3)**: Luis, Elena, Roberto - Especializados en áreas específicas  
- **Junior (3)**: Sofia, Diego, Camila - Menos experiencia, alta disponibilidad
- **Especialistas (2)**: Fernando (DevOps), Patricia (DB)
- **Part-time (1)**: Andrés - Solo 20 horas disponibles

### ACTIVIDADES (15 total)
- **Alta prioridad (3)**: API Core (320h), Dashboard (280h), Autenticación (200h)
- **Media prioridad (6)**: Microservicios y funcionalidades importantes
- **Baja prioridad (4)**: Optimizaciones y mejoras
- **Pequeñas (3)**: Bug fixes, configuraciones - Para probar fragmentación

### TECNOLOGÍAS INCLUIDAS
- **Backend**: Python, Django, Flask, Java, Spring
- **Frontend**: React, JavaScript, TypeScript, CSS, HTML
- **Bases de datos**: PostgreSQL, MySQL, MongoDB, Redis
- **DevOps**: Docker, Kubernetes, AWS, Jenkins, Terraform
- **Herramientas**: Git, Linux, Figma, Sass

## ESCENARIOS DE PRUEBA QUE PERMITE

### 1. ANTI-FRAGMENTACIÓN BÁSICA
- ✅ Umbral mínimo de horas (2h por asignación)
- ✅ Máximo 3 actividades por desarrollador
- ✅ Máximo 3 desarrolladores por actividad

### 2. BALANCE DE CARGA
- ✅ Desarrolladores con diferentes disponibilidades
- ✅ Algunos con carga actual alta (Fernando: 15h)
- ✅ Otros completamente libres (Luis, Roberto, Sofia: 0h)

### 3. COMPATIBILIDAD TÉCNICA
- ✅ Especialistas perfectos (Patricia para DB, Fernando para DevOps)
- ✅ Generalistas (Ana, Carlos)
- ✅ Juniors con skills limitadas

### 4. PRIORIZACIÓN INTELIGENTE
- ✅ Actividades críticas que necesitan seniors
- ✅ Tareas menores que pueden hacer juniors
- ✅ Mix de prioridades para optimizar

### 5. CASOS EXTREMOS
- ✅ Actividad muy grande (API Core: 320h) - Requiere concentración
- ✅ Desarrollador part-time (Andrés: 20h) - Limitaciones especiales
- ✅ Actividades pequeñas (40-80h) - Riesgo de fragmentación

## MÉTRICAS ESPERADAS

### VALORES OBJETIVO
- **Fitness Score**: >85 (Excelente), >75 (Bueno), <75 (Mejorable)
- **Anti-fragmentación**: >0.8 (Muy bueno), >0.6 (Aceptable)
- **Balance de carga**: Desviación <0.15
- **Cobertura**: >95% de horas cubiertas
- **Compatibilidad**: >0.7 promedio

### DISTRIBUCIÓN ESPERADA
- **Desarrolladores senior**: 2-3 actividades grandes
- **Desarrolladores mid**: 2-3 actividades medianas
- **Desarrolladores junior**: 1-2 actividades pequeñas/soporte
- **Especialistas**: Asignados a sus áreas de expertise

## INSTRUCCIONES DE USO

1. **Ejecutar el generador**:
   ```bash
   python dataset_generator.py
   ```

2. **Verificar archivo generado**:
   - Archivo: `datos/datos_proyecto.xlsx`
   - Hojas: 'Desarrolladores', 'Actividades'

3. **Usar con tu backend**:
   ```bash
   python backend_server.py
   ```

4. **Endpoint para cargar**:
   ```
   POST http://localhost:8000/cargar-datos-ejemplo
   ```

5. **Ejecutar optimización**:
   ```
   POST http://localhost:8000/ejecutar-optimizacion
   ```

## PUNTOS DE VALIDACIÓN

### ✅ EL ALGORITMO DEBE LOGRAR:
1. **No fragmentar developers**: Máximo 3 actividades por persona
2. **No fragmentar actividades**: Máximo 3 personas por actividad  
3. **Respetar umbral mínimo**: Mínimo 2 horas por asignación
4. **Priorizar correctamente**: Seniors en actividades críticas
5. **Balancear cargas**: Utilización equilibrada entre equipos
6. **Maximizar compatibilidad**: Match tecnológico alto

### ❌ SEÑALES DE PROBLEMAS:
1. **Alta fragmentación**: >4 actividades por developer
2. **Asignaciones pequeñas**: <2 horas frecuentes
3. **Sobrecarga**: Actividades con >3 developers
4. **Mal match**: Juniors en actividades complejas
5. **Desbalance**: Algunos 100% ocupados, otros libres

## ANÁLISIS POST-OPTIMIZACIÓN

Revisar en el reporte:
- `analisis_fragmentacion`: Métricas detalladas
- `asignaciones_por_desarrollador`: Distribución individual
- `cobertura_por_actividad`: Estado de cada proyecto
- `validacion_metricas_exito`: Criterios de éxito

## AJUSTES RECOMENDADOS

Si el fitness es bajo (<75):
1. **Aumentar población**: 150-200 individuos
2. **Más generaciones**: 300-500
3. **Ajustar pesos**: Más peso a anti-fragmentación (25%)
4. **Afinar parámetros**: Umbral mínimo, límites de asignación
"""
    
    with open('datos/INSTRUCCIONES_DATASET.md', 'w', encoding='utf-8') as f:
        f.write(instrucciones)
    
    print(f"📝 Instrucciones creadas: datos/INSTRUCCIONES_DATASET.md")

def analizar_dataset_generado():
    """
    Analiza el dataset generado para mostrar métricas de calidad
    """
    desarrolladores_data, actividades_data = crear_dataset_prueba_completo()
    
    print(f"\n🔍 ANÁLISIS DETALLADO DEL DATASET:")
    
    # ANÁLISIS DE DEMANDA VS OFERTA
    total_horas_disponibles = sum(dev['horas_disponibles'] - dev['carga_actual'] 
                                 for dev in desarrolladores_data)
    total_horas_semanales_requeridas = sum(act['horas_estimadas_totales'] / act['duracion_semanas'] 
                                          for act in actividades_data)
    
    print(f"\n📊 BALANCE OFERTA-DEMANDA:")
    print(f"   Oferta total: {total_horas_disponibles} horas/semana")
    print(f"   Demanda total: {total_horas_semanales_requeridas:.1f} horas/semana")
    print(f"   Ratio: {total_horas_disponibles/total_horas_semanales_requeridas:.2f}")
    print(f"   Estado: {'✅ FACTIBLE' if total_horas_disponibles >= total_horas_semanales_requeridas else '❌ SOBRECARGADO'}")
    
    # ANÁLISIS POR TECNOLOGÍA
    print(f"\n🛠️ ANÁLISIS POR TECNOLOGÍA:")
    tech_oferta = {}
    tech_demanda = {}
    
    for dev in desarrolladores_data:
        horas_dev = dev['horas_disponibles'] - dev['carga_actual']
        for hab in dev['habilidades']:
            tech = hab['tecnologia']
            nivel = hab['nivel']
            if tech not in tech_oferta:
                tech_oferta[tech] = []
            tech_oferta[tech].append({'horas': horas_dev, 'nivel': nivel})
    
    for act in actividades_data:
        horas_sem = act['horas_estimadas_totales'] / act['duracion_semanas']
        for tech_req in act['tecnologias_requeridas']:
            tech = tech_req['tecnologia']
            importancia = tech_req['importancia']
            if tech not in tech_demanda:
                tech_demanda[tech] = []
            tech_demanda[tech].append({'horas': horas_sem, 'importancia': importancia})
    
    for tech in sorted(set(tech_oferta.keys()) | set(tech_demanda.keys())):
        oferta_horas = sum(dev['horas'] for dev in tech_oferta.get(tech, []))
        demanda_horas = sum(act['horas'] for act in tech_demanda.get(tech, []))
        
        if tech in tech_oferta and tech in tech_demanda:
            nivel_promedio = sum(dev['nivel'] for dev in tech_oferta[tech]) / len(tech_oferta[tech])
            ratio = oferta_horas / demanda_horas if demanda_horas > 0 else float('inf')
            estado = "✅" if ratio >= 1.0 else "⚠️" if ratio >= 0.7 else "❌"
            print(f"   {estado} {tech:15} | Oferta: {oferta_horas:3.0f}h | Demanda: {demanda_horas:5.1f}h | Ratio: {ratio:.2f} | Nivel: {nivel_promedio:.1f}")
        elif tech in tech_oferta:
            print(f"   ➡️ {tech:15} | Oferta: {oferta_horas:3.0f}h | Demanda: 0.0h | Sin uso")
        else:
            print(f"   ❌ {tech:15} | Oferta: 0h | Demanda: {demanda_horas:5.1f}h | SIN COBERTURA")
    
    # ANÁLISIS DE COMPLEJIDAD ANTI-FRAGMENTACIÓN
    print(f"\n🧩 DESAFÍOS ANTI-FRAGMENTACIÓN:")
    
    actividades_grandes = [act for act in actividades_data if act['horas_estimadas_totales'] / act['duracion_semanas'] > 15]
    actividades_pequeñas = [act for act in actividades_data if act['horas_estimadas_totales'] / act['duracion_semanas'] < 10]
    
    print(f"   Actividades grandes (>15h/sem): {len(actividades_grandes)}")
    for act in actividades_grandes:
        horas_sem = act['horas_estimadas_totales'] / act['duracion_semanas']
        print(f"      • {act['nombre']}: {horas_sem:.1f}h/sem - Prioridad {act['prioridad']}")
    
    print(f"   Actividades pequeñas (<10h/sem): {len(actividades_pequeñas)}")
    for act in actividades_pequeñas:
        horas_sem = act['horas_estimadas_totales'] / act['duracion_semanas']
        print(f"      • {act['nombre']}: {horas_sem:.1f}h/sem - Prioridad {act['prioridad']}")
    
    devs_alta_carga = [dev for dev in desarrolladores_data if dev['carga_actual'] > 10]
    devs_baja_disponibilidad = [dev for dev in desarrolladores_data if dev['horas_disponibles'] < 35]
    
    print(f"   Developers con alta carga actual: {len(devs_alta_carga)}")
    for dev in devs_alta_carga:
        disponible = dev['horas_disponibles'] - dev['carga_actual']
        print(f"      • {dev['nombre']}: {disponible}h disponibles (carga: {dev['carga_actual']}h)")
    
    print(f"   Developers con baja disponibilidad: {len(devs_baja_disponibilidad)}")
    for dev in devs_baja_disponibilidad:
        print(f"      • {dev['nombre']}: {dev['horas_disponibles']}h totales")
    
    return True

if __name__ == "__main__":
    print("🚀 GENERADOR DE DATASET DE PRUEBA COMPLETO")
    print("=" * 60)
    
    # Generar dataset
    archivo, devs, acts = generar_excel_completo()
    
    # Crear instrucciones
    crear_instrucciones_uso()
    
    # Análisis detallado
    analizar_dataset_generado()
    
    print(f"\n🎯 DATASET LISTO PARA PROBAR TU ALGORITMO GENÉTICO")
    print(f"📁 Archivo: {archivo}")
    print(f"📋 Instrucciones: datos/INSTRUCCIONES_DATASET.md")
    print(f"\n💡 SIGUIENTE PASO:")
    print(f"   python backend_server.py")
    print(f"   Luego usar endpoint: POST /cargar-datos-ejemplo")