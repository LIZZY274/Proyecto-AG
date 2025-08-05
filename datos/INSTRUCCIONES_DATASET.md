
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
