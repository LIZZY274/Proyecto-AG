import numpy as np
import random
import math
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass, asdict
import json
from datetime import datetime

@dataclass
class Habilidad:
    tecnologia: str
    nivel: float  # 0-5
    importancia: float = 1.0  # Para actividades

@dataclass
class Desarrollador:
    id: str
    nombre: str
    habilidades: List[Habilidad]
    nivel_experiencia: int  # 1-5 (1=Junior, 5=Senior)
    horas_disponibles: int
    carga_actual: int = 0

@dataclass
class Actividad:
    id: str
    nombre: str
    tecnologias_requeridas: List[Habilidad]
    horas_estimadas_totales: int
    prioridad: int  # 1=Alta, 2=Media, 3=Baja
    duracion_semanas: int
    fecha_inicio: str = ""
    fecha_fin: str = ""
    
    @property
    def horas_semanales_requeridas(self):
        return self.horas_estimadas_totales / self.duracion_semanas

@dataclass
class ResultadoOptimizacion:
    matriz_asignacion: np.ndarray
    fitness_score: float
    metricas: Dict
    es_solucion_valida: bool
    tiempo_ejecucion: float
    generaciones_ejecutadas: int
    historial_fitness: List[float]

class SistemaAsignacionGeneticoBackend:

    def __init__(self, desarrolladores: List[Desarrollador], actividades: List[Actividad]):
        self.desarrolladores = desarrolladores
        self.actividades = actividades
        self.num_devs = len(desarrolladores)
        self.num_acts = len(actividades)
        
        # Parámetros del algoritmo genético
        self.tamano_poblacion = 100
        self.max_generaciones = 200
        self.tasa_cruzamiento = 0.7  # 70%
        self.tasa_mutacion = 0.15    # 15%
        self.generaciones_sin_mejora_max = 30
        
        # PARÁMETROS A
        self.umbral_minimo_horas = 2.0  # asignación
        self.max_actividades_por_dev = 3  
        self.max_desarrolladores_por_act = 3 
        self.horas_promedio_minimo = 4.0  # por actividad
        
        # V internas
        self.historiales_fitness = []
        self.mejor_solucion = None
        self.mejor_fitness = 0
        self.tiempo_inicio = None
        self.generaciones_ejecutadas = 0
        self.mejores_soluciones_evolucion = []
        
    def crear_individuo_aleatorio(self) -> np.ndarray:
        """Genera individuo aleatorio aplicando umbral mínimo de horas y límites"""
        matriz = np.zeros((self.num_devs, self.num_acts))
        #asig  considerando lim
        for i, dev in enumerate(self.desarrolladores):
            actividades_asignadas = 0
            for j, act in enumerate(self.actividades):
                
                if actividades_asignadas >= self.max_actividades_por_dev:
                    break  
                
                horas_disponibles = dev.horas_disponibles - dev.carga_actual
                horas_requeridas = act.horas_semanales_requeridas
                max_horas = min(horas_disponibles, horas_requeridas)
                
                # Verificar cuántos desarrolladores ya están en esta actividad
                devs_en_actividad = np.count_nonzero(matriz[:, j])
                if devs_en_actividad >= self.max_desarrolladores_por_act:
                    continue  # Esta actividad ya tiene suficientes desarrolladores
                
                if max_horas > 0:
                    
                    if max_horas >= self.umbral_minimo_horas:
                        
                        if random.random() < 0.4:  # 40% probabilidad de asignación
                            # Asignar entre el umbral mínimo y el máximo posible
                            matriz[i][j] = random.uniform(self.umbral_minimo_horas, max_horas)
                            actividades_asignadas += 1
                    elif random.random() < 0.2:  # 20% probabilidad para asignaciones pequeñas necesarias
                        matriz[i][j] = random.uniform(0.5, max_horas)
                        actividades_asignadas += 1
        
        return self.reparar_restricciones(matriz)
    
    def reparar_restricciones(self, matriz: np.ndarray) -> np.ndarray:
        matriz = np.clip(matriz, 0, None)
        
        # RESTRICCIÓN 1 : Limitar desarrolladores por actividad
        for j in range(self.num_acts):
            devs_en_actividad = []
            for i in range(self.num_devs):
                if matriz[i][j] > 0:
                    devs_en_actividad.append((i, matriz[i][j]))
            
            # Si hay demasiados desarrolladores en esta actividad, eliminar los de menos horas
            if len(devs_en_actividad) > self.max_desarrolladores_por_act:
                devs_en_actividad.sort(key=lambda x: x[1], reverse=True)  
                for i, _ in devs_en_actividad[self.max_desarrolladores_por_act:]:
                    matriz[i][j] = 0  # Eliminar desarrolladores con menos horas
        
        # RESTRICCIÓN 2: Aplicar umbral mínimo de horas
        for i in range(self.num_devs):
            for j in range(self.num_acts):
                if 0 < matriz[i][j] < self.umbral_minimo_horas:
                    if random.random() < 0.7: 
                        matriz[i][j] = 0
                    else: 
                        matriz[i][j] = self.umbral_minimo_horas
        
        # RESTRICCIÓN 3: Límite de actividades por desarrollador
        for i in range(self.num_devs):
            actividades_dev = [(j, matriz[i][j]) for j in range(self.num_acts) if matriz[i][j] > 0]
            if len(actividades_dev) > self.max_actividades_por_dev:
                # Ordenar por horas descendente y mantener solo las top actividades
                actividades_dev.sort(key=lambda x: x[1], reverse=True)
                for j, _ in actividades_dev[self.max_actividades_por_dev:]:
                    matriz[i][j] = 0
        
        # RESTRICCIÓN 4: Cada dev no puede trabajar más horas de las disponibles
        for i, dev in enumerate(self.desarrolladores):
            suma_fila = np.sum(matriz[i])
            horas_max = dev.horas_disponibles - dev.carga_actual
            
            if suma_fila > horas_max and horas_max > 0:
                factor = horas_max / suma_fila
                matriz[i] *= factor
            elif horas_max <= 0:
                matriz[i] = 0
        
        # RESTRICCIÓN 5: Intentar cubrir déficit respetando límites
        for j, act in enumerate(self.actividades):
            suma_columna = np.sum(matriz[:, j])
            horas_requeridas = act.horas_semanales_requeridas
            
            if suma_columna < horas_requeridas:
                deficit = horas_requeridas - suma_columna
                devs_actuales = sum(1 for i in range(self.num_devs) if matriz[i][j] > 0)
                
                # Solo agregar más desarrolladores si no se excede el límite
                if devs_actuales < self.max_desarrolladores_por_act:
                    desarrolladores_disponibles = []
                    
                    for i, dev in enumerate(self.desarrolladores):
                        horas_usadas = np.sum(matriz[i])
                        horas_libres = (dev.horas_disponibles - dev.carga_actual) - horas_usadas
                        actividades_dev = sum(1 for k in range(self.num_acts) if matriz[i][k] > 0)
                        
                        if (horas_libres >= self.umbral_minimo_horas and 
                            actividades_dev < self.max_actividades_por_dev and 
                            matriz[i][j] == 0):  # No está ya asignado
                            desarrolladores_disponibles.append((i, horas_libres))
                    
                    # Agregar desarrolladores hasta el límite
                    desarrolladores_disponibles.sort(key=lambda x: x[1], reverse=True)
                    for i, horas_libres in desarrolladores_disponibles:
                        if deficit <= 0 or devs_actuales >= self.max_desarrolladores_por_act:
                            break
                        asignar = max(self.umbral_minimo_horas, min(deficit, horas_libres * 0.6))
                        matriz[i][j] = asignar
                        deficit -= asignar
                        devs_actuales += 1
                
                # Si aún hay déficit, aumentar horas de desarrolladores existentes
                if deficit > 0:
                    for i in range(self.num_devs):
                        if matriz[i][j] > 0 and deficit > 0:
                            horas_usadas = np.sum(matriz[i])
                            horas_libres = (self.desarrolladores[i].horas_disponibles - 
                                          self.desarrolladores[i].carga_actual) - horas_usadas
                            if horas_libres > 0:
                                incremento = min(deficit, horas_libres * 0.5)
                                matriz[i][j] += incremento
                                deficit -= incremento
        
        return matriz
    
    def calcular_match_ponderado(self, habilidades_dev: List[Habilidad], 
                                tecnologias_req: List[Habilidad]) -> float:
        """FUNCIÓN CORREGIDA: Cálculo de compatibilidad técnica mejorado"""
        if not tecnologias_req:
            return 1.0
            
        habilidades_dict = {h.tecnologia: h.nivel for h in habilidades_dev}
        
        # Variables para el cálculo
        puntuacion_total = 0.0
        peso_total = 0.0
        
        for tech_req in tecnologias_req:
            peso = tech_req.importancia  # Usar importancia como peso
            
            if tech_req.tecnologia in habilidades_dict:
                nivel_dev = habilidades_dict[tech_req.tecnologia]
                nivel_req = tech_req.nivel
                
                # Si nivel_req es 0, tratamos como tecnología general
                if nivel_req == 0:
                    if nivel_dev > 0:
                        puntuacion_total += 1.0 * peso  # Puntuación completa si tiene la tecnología
                    else:
                        puntuacion_total += 0.0  # Sin puntuación si no la tiene
                else:
                    # Calcular compatibilidad basada en niveles específicos
                    if nivel_dev >= nivel_req:
                        # Si cumple o supera el requerimiento, puntuación completa
                        puntuacion_total += 1.0 * peso
                    elif nivel_dev > 0:
                        # Si tiene algo de conocimiento pero no cumple completamente
                        ratio = nivel_dev / nivel_req
                        puntuacion_total += min(ratio, 1.0) * peso
                    else:
                        # No tiene conocimiento de la tecnología
                        puntuacion_total += 0.0
            else:
                # No tiene la tecnología requerida
                puntuacion_total += 0.0
            
            peso_total += peso
        
        # Calcular compatibilidad final
        if peso_total > 0:
            compatibilidad = puntuacion_total / peso_total
        else:
            compatibilidad = 1.0
        
        # Asegurar que esté en el rango [0, 1]
        return max(0.0, min(1.0, compatibilidad))
    
    def calcular_penalizacion_fragmentacion_mejorada(self, matriz: np.ndarray) -> float:
        penalizacion_total = 0
        total_asignaciones = 0
        
        # PARTE 1: ANÁLISIS POR DESARROLLADOR
        desarrolladores_con_asignaciones = 0
        
        for i in range(self.num_devs):
            asignaciones_dev = []
            
            for j in range(self.num_acts):
                if matriz[i][j] > 0:
                    asignaciones_dev.append(matriz[i][j])
                    total_asignaciones += 1
            
            if len(asignaciones_dev) > 0:
                desarrolladores_con_asignaciones += 1
                
                # PENALIZACIÓN 1: Asig peq
                for horas in asignaciones_dev:
                    def __init__(self, desarrolladores: List[Desarrollador], actividades: List[Actividad]):
                        penalizacion_total += (self.umbral_minimo_horas - horas) * 2.0 
                
                # PENALIZACIÓN 2: Demasiadas act x dev
                num_actividades = len(asignaciones_dev)
                if num_actividades > self.max_actividades_por_dev:
                    penalizacion_total += (num_actividades - self.max_actividades_por_dev) * 2.0
                
                # PENALIZACIÓN 3: Promedio bajo de hrs por act
                promedio_horas = np.mean(asignaciones_dev)
                if promedio_horas < self.horas_promedio_minimo:
                    penalizacion_total += (self.horas_promedio_minimo - promedio_horas) * 0.8
                
                # BONIFICACIÓN 1: Desarrollador bien concentrado
                if num_actividades <= 2 and np.min(asignaciones_dev) >= self.umbral_minimo_horas:
                    penalizacion_total -= 2.0  
        
        # PARTE2 ANÁLISIS POR ACTIVIDAD
        actividades_con_asignaciones = 0
        
        for j in range(self.num_acts):
            desarrolladores_en_actividad = []
            horas_totales_actividad = 0
            
            for i in range(self.num_devs):
                if matriz[i][j] > 0:
                    desarrolladores_en_actividad.append(matriz[i][j])
                    horas_totales_actividad += matriz[i][j]
            
            if len(desarrolladores_en_actividad) > 0:
                actividades_con_asignaciones += 1
                num_desarrolladores = len(desarrolladores_en_actividad)
                
                # PENALIZACIÓN 4: Demasiados desarrolladores en una actividad
                if num_desarrolladores > self.max_desarrolladores_por_act:
                    overhead_colaboracion = (num_desarrolladores - self.max_desarrolladores_por_act) * 3.0
                    penalizacion_total += overhead_colaboracion
                
                # PENALIZACIÓN 5: Participación marginal (desarrollador con muy pocas horas)
                for horas_dev in desarrolladores_en_actividad:
                    if horas_dev < self.umbral_minimo_horas:
                        penalizacion_total += 1.5  # Penalización por participación marginal
                
                # PENALIZACIÓN 6: Distribución muy desigual entre desarrolladores
                if num_desarrolladores > 1:
                    promedio_horas_act = np.mean(desarrolladores_en_actividad)
                    desviacion_horas = np.std(desarrolladores_en_actividad)
                    if desviacion_horas > promedio_horas_act * 0.6:  # Desviación > 60% del promedio
                        penalizacion_total += desviacion_horas * 0.4
                
                # BONIFICACIÓN 2: Actividad con pocos desarrolladores bien asignados
                if num_desarrolladores <= 2 and np.min(desarrolladores_en_actividad) >= self.umbral_minimo_horas:
                    penalizacion_total -= 1.5
                
                # BONIFICACIÓN 3: Un solo desarrollador con muchas horas (concentración total)
                if num_desarrolladores == 1 and desarrolladores_en_actividad[0] >= 8.0:
                    penalizacion_total -= 3.0  # Super bonificación por concentración máxima
        
        #METRICA GLOBALES
        
        # Calcular promedio de desarrolladores por actividad
        if actividades_con_asignaciones > 0:
            promedio_devs_por_actividad = sum([
                len([matriz[i][j] for i in range(self.num_devs) if matriz[i][j] > 0])
                for j in range(self.num_acts) 
                if any(matriz[i][j] > 0 for i in range(self.num_devs))
            ]) / actividades_con_asignaciones
            
            # PENALIZACIÓN 7: Promedio alto de desarrolladores por actividad
            if promedio_devs_por_actividad > 2.5:
                penalizacion_total += (promedio_devs_por_actividad - 2.5) * 2.5
        
        # Calcular promedio de actividades por desarrollador
        if desarrolladores_con_asignaciones > 0:
            promedio_acts_por_dev = sum([
                len([matriz[i][j] for j in range(self.num_acts) if matriz[i][j] > 0])
                for i in range(self.num_devs)
                if any(matriz[i][j] > 0 for j in range(self.num_acts))
            ]) / desarrolladores_con_asignaciones
            
            # PENALIZACIÓN 8: Promedio alto de actividades por desarrollador
            if promedio_acts_por_dev > 3.0:
                penalizacion_total += (promedio_acts_por_dev - 3.0) * 2.0
        
       
        # Normalizar la penalización total
        normalizador = max(total_asignaciones, 1)
        score_anti_fragmentacion = max(0, 1 - (penalizacion_total / normalizador))
        
        return score_anti_fragmentacion
    
    def calcular_fitness(self, matriz: np.ndarray) -> Tuple[float, Dict]:
        """
        FUNCIÓN OBJETIVO MEJORADA = 35% × Compatibilidad + 15% × Prioridad + 
        20% × Balance + 10% × Cobertura + 20% × Anti-Fragmentación
        """
        
        # OBJ1: MAXIMIZAR Compatibilidad Técnica (35%)
        score_compatibilidad = 0
        total_horas_asignadas = 0
        
        for i in range(self.num_devs):
            for j in range(self.num_acts):
                if matriz[i][j] > 0:
                    compatibilidad = self.calcular_match_ponderado(
                        self.desarrolladores[i].habilidades,
                        self.actividades[j].tecnologias_requeridas
                    )
                    score_compatibilidad += compatibilidad * matriz[i][j]
                    total_horas_asignadas += matriz[i][j]
        
        score_compatibilidad = score_compatibilidad / total_horas_asignadas if total_horas_asignadas > 0 else 0
        
        # OBJ2: MAXIMIZAR Eficiencia en Alta Prioridad (15%)
        score_prioridad = 0
        horas_alta_prioridad = 0
        
        for j in range(self.num_acts):
            if self.actividades[j].prioridad == 1:
                for i in range(self.num_devs):
                    if matriz[i][j] > 0:
                        competencia_dev = self.desarrolladores[i].nivel_experiencia / 5.0
                        score_prioridad += competencia_dev * matriz[i][j]
                        horas_alta_prioridad += matriz[i][j]
        
        score_prioridad = score_prioridad / horas_alta_prioridad if horas_alta_prioridad > 0 else 0
        
        # OBJ3: MINIMIZAR Desbalance de Carga (20%)
        utilizaciones = []
        for i in range(self.num_devs):
            horas_asignadas = np.sum(matriz[i])
            horas_disponibles = self.desarrolladores[i].horas_disponibles - self.desarrolladores[i].carga_actual
            if horas_disponibles > 0:
                utilizacion = horas_asignadas / horas_disponibles
                utilizaciones.append(utilizacion)
        
        if len(utilizaciones) > 1:
            promedio_util = sum(utilizaciones) / len(utilizaciones)
            varianza = sum((u - promedio_util)**2 for u in utilizaciones) / len(utilizaciones)
            desviacion = math.sqrt(varianza)
            score_balance = max(0, 1 - desviacion)
        else:
            score_balance = 1.0
            desviacion = 0
        
        # OBJ4: MINIMIZAR Falta de Cobertura (10% - reducido)
        deficit_total = 0
        horas_requeridas_total = 0
        
        for j in range(self.num_acts):
            horas_asignadas = sum(matriz[i][j] for i in range(self.num_devs))
            horas_requeridas = self.actividades[j].horas_estimadas_totales / self.actividades[j].duracion_semanas
            
            if horas_asignadas < horas_requeridas:
                deficit_total += (horas_requeridas - horas_asignadas)
            horas_requeridas_total += horas_requeridas
        
        score_cobertura = max(0, 1 - (deficit_total / horas_requeridas_total)) if horas_requeridas_total > 0 else 1
        
        # OBJ5: NUEVO - MINIMIZAR Fragmentación MEJORADA (20% - aumentado)
        score_anti_fragmentacion = self.calcular_penalizacion_fragmentacion_mejorada(matriz)
        
        # pesos
        fitness = (0.35 * score_compatibilidad + 
                  0.15 * score_prioridad + 
                  0.20 * score_balance + 
                  0.10 * score_cobertura +           # Reducido de 15% a 10%
                  0.20 * score_anti_fragmentacion)   # Aumentado de 15% a 20%
        
        metricas = {
            'compatibilidad': score_compatibilidad,
            'prioridad': score_prioridad,
            'balance': score_balance,
            'cobertura': score_cobertura,
            'anti_fragmentacion': score_anti_fragmentacion,  # MEJORADA
            'desviacion_std': desviacion if 'desviacion' in locals() else 0,
            'deficit_horas': deficit_total,
            'utilizaciones': utilizaciones
        }
        
        return fitness, metricas
    
    def seleccion_torneo(self, poblacion: List[np.ndarray], fitness_scores: List[float]) -> np.ndarray:
        """Selección por torneo binario"""
        idx1, idx2 = random.sample(range(len(poblacion)), 2)
        return poblacion[idx1].copy() if fitness_scores[idx1] > fitness_scores[idx2] else poblacion[idx2].copy()
    
    def crossover_matricial(self, padre1: np.ndarray, padre2: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        """Cruzamiento matricial"""
        hijo1 = np.zeros_like(padre1)
        hijo2 = np.zeros_like(padre2)
        
        for i in range(self.num_devs):
            for j in range(self.num_acts):
                if random.random() < 0.5:
                    hijo1[i][j] = padre1[i][j]
                    hijo2[i][j] = padre2[i][j]
                else:
                    hijo1[i][j] = padre2[i][j]
                    hijo2[i][j] = padre1[i][j]
        
        return self.reparar_restricciones(hijo1), self.reparar_restricciones(hijo2)
    
    def mutar_individuo(self, individuo: np.ndarray, tasa_mutacion: float = 0.1) -> np.ndarray:
        """Mutación respetando umbral mínimo y límites mejorados"""
        mutado = np.copy(individuo)
        
        for i in range(self.num_devs):
            for j in range(self.num_acts):
                if random.random() < tasa_mutacion:
                    if mutado[i][j] > 0:
                        # Mutar pero mantener sobre umbral mínimo
                        cambio = random.uniform(-2, 2)
                        nuevo_valor = mutado[i][j] + cambio
                        
                        if nuevo_valor < self.umbral_minimo_horas:
                            if random.random() < 0.5:
                                mutado[i][j] = 0  # Eliminar asignación
                            else:
                                mutado[i][j] = self.umbral_minimo_horas  # Mantener mínimo
                        else:
                            mutado[i][j] = nuevo_valor
                    else:
                        # Posibilidad de crear nueva asignación respetando límites
                        if random.random() < 0.1:
                            # Verificar límites antes de crear nueva asignación
                            actividades_dev = sum(1 for k in range(self.num_acts) if mutado[i][k] > 0)
                            devs_en_act = sum(1 for k in range(self.num_devs) if mutado[k][j] > 0)
                            
                            if (actividades_dev < self.max_actividades_por_dev and 
                                devs_en_act < self.max_desarrolladores_por_act):
                                mutado[i][j] = self.umbral_minimo_horas
        
        return self.reparar_restricciones(mutado)
    
    def optimizar(self) -> ResultadoOptimizacion:
        """Ejecuta optimización completa"""
        self.tiempo_inicio = datetime.now()
        self.historiales_fitness = []
        self.mejores_soluciones_evolucion = []

        # 1. Inicialización
        poblacion = [self.crear_individuo_aleatorio() for _ in range(self.tamano_poblacion)]
        
        generaciones_sin_mejora = 0
        
        for generacion in range(self.max_generaciones):
            self.generaciones_ejecutadas = generacion + 1
            
            # 2. Evaluación
            fitness_y_metricas = [self.calcular_fitness(individuo) for individuo in poblacion]
            fitness_scores = [f for f, m in fitness_y_metricas]
            
            # Tracking del mejor
            max_fitness = max(fitness_scores)
            mejor_idx = fitness_scores.index(max_fitness)
            
            if max_fitness > self.mejor_fitness:
                self.mejor_fitness = max_fitness
                self.mejor_solucion = poblacion[mejor_idx].copy()
                generaciones_sin_mejora = 0
                
                self._guardar_mejor_solucion(poblacion[mejor_idx].copy(), max_fitness, generacion)
            else:
                generaciones_sin_mejora += 1
            
            self.historiales_fitness.append(max_fitness)
            
            # Criterio de parada
            if generaciones_sin_mejora >= self.generaciones_sin_mejora_max:
                break
            
            # 3. Selección y Reproducción
            nueva_poblacion = []
            nueva_poblacion.append(poblacion[mejor_idx].copy())  # Elitismo
            
            # 4. Cruzamiento
            num_cruces = int(self.tamano_poblacion * self.tasa_cruzamiento // 2)
            for _ in range(num_cruces):
                if len(nueva_poblacion) < self.tamano_poblacion - 1:
                    padre1 = self.seleccion_torneo(poblacion, fitness_scores)
                    padre2 = self.seleccion_torneo(poblacion, fitness_scores)
                    hijo1, hijo2 = self.crossover_matricial(padre1, padre2)
                    nueva_poblacion.extend([hijo1, hijo2])
            
            # Completar población
            while len(nueva_poblacion) < self.tamano_poblacion:
                individuo = self.seleccion_torneo(poblacion, fitness_scores)
                nueva_poblacion.append(individuo)
            
            # 5. Mutación
            poblacion = nueva_poblacion[:self.tamano_poblacion]
            num_mutaciones = int(self.tamano_poblacion * self.tasa_mutacion)
            indices_mutacion = random.sample(range(1, len(poblacion)), min(num_mutaciones, len(poblacion)-1))
            
            for idx in indices_mutacion:
                poblacion[idx] = self.mutar_individuo(poblacion[idx])
        
        # Calcular métricas finales
        fitness_final, metricas_finales = self.calcular_fitness(self.mejor_solucion)
        tiempo_total = (datetime.now() - self.tiempo_inicio).total_seconds()
        
        # Validar solución
        es_valida = self.validar_solucion(self.mejor_solucion)
        
        return ResultadoOptimizacion(
            matriz_asignacion=self.mejor_solucion,
            fitness_score=fitness_final,
            metricas=metricas_finales,
            es_solucion_valida=es_valida,
            tiempo_ejecucion=tiempo_total,
            generaciones_ejecutadas=self.generaciones_ejecutadas,
            historial_fitness=self.historiales_fitness
        )
    
    def validar_solucion(self, matriz: np.ndarray) -> bool:
        """Valida que la solución cumpla todas las restricciones mejoradas"""
        # Verificar disponibilidad de desarrolladores
        for i, dev in enumerate(self.desarrolladores):
            horas_asignadas = np.sum(matriz[i])
            horas_disponibles = dev.horas_disponibles - dev.carga_actual
            if horas_asignadas > horas_disponibles + 0.1:
                return False
        
        # Verificar valores no negativos
        if np.any(matriz < 0):
            return False
        
        # NUEVA VALIDACIÓN: Verificar umbral mínimo
        for i in range(self.num_devs):
            for j in range(self.num_acts):
                if 0 < matriz[i][j] < self.umbral_minimo_horas * 0.8:  # Tolerancia del 20%
                    return False
        
        # NUEVA VALIDACIÓN: Verificar límite de actividades por desarrollador
        for i in range(self.num_devs):
            actividades_asignadas = sum(1 for j in range(self.num_acts) if matriz[i][j] > 0)
            if actividades_asignadas > self.max_actividades_por_dev:
                return False
        
        # NUEVA VALIDACIÓN: Verificar límite de desarrolladores por actividad
        for j in range(self.num_acts):
            desarrolladores_asignados = sum(1 for i in range(self.num_devs) if matriz[i][j] > 0)
            if desarrolladores_asignados > self.max_desarrolladores_por_act:
                return False
        
        return True
    
    def _guardar_mejor_solucion(self, matriz: np.ndarray, fitness: float, generacion: int):
        """Guarda las mejores soluciones durante la evolución"""
        solucion_info = {
            'matriz': matriz.copy(),
            'fitness': fitness,
            'generacion': generacion
        }
        
        self.mejores_soluciones_evolucion.append(solucion_info)
        
        # Mantener solo las top 5 mejores
        self.mejores_soluciones_evolucion.sort(key=lambda x: x['fitness'], reverse=True)
        self.mejores_soluciones_evolucion = self.mejores_soluciones_evolucion[:5]
    
    def _analizar_tecnologias_match(self, habilidades_dev: List[Habilidad], tecnologias_req: List[Habilidad]) -> Dict:
        """Analiza el match detallado de tecnologías"""
        habilidades_dict = {h.tecnologia: h.nivel for h in habilidades_dev}
        
        match_detallado = {
            'tecnologias_cubiertas': [],
            'tecnologias_faltantes': [],
            'score_promedio': 0
        }
        
        scores = []
        for tech_req in tecnologias_req:
            if tech_req.tecnologia in habilidades_dict:
                nivel_dev = habilidades_dict[tech_req.tecnologia]
                if nivel_dev > 0:
                    # Calcular score basado en si cumple el requerimiento
                    if tech_req.nivel == 0:
                        score = 1.0  # Tecnología general, solo necesita conocimiento
                    else:
                        score = min(nivel_dev / max(tech_req.nivel, 1.0), 1.0)
                    
                    match_detallado['tecnologias_cubiertas'].append({
                        'tecnologia': tech_req.tecnologia,
                        'nivel_requerido': tech_req.nivel,
                        'nivel_desarrollador': nivel_dev,
                        'importancia': tech_req.importancia,
                        'score': score
                    })
                    scores.append(score)
                else:
                    match_detallado['tecnologias_faltantes'].append({
                        'tecnologia': tech_req.tecnologia,
                        'nivel_requerido': tech_req.nivel,
                        'importancia': tech_req.importancia
                    })
            else:
                match_detallado['tecnologias_faltantes'].append({
                    'tecnologia': tech_req.tecnologia,
                    'nivel_requerido': tech_req.nivel,
                    'importancia': tech_req.importancia
                })
        
        match_detallado['score_promedio'] = np.mean(scores) if scores else 0
        return match_detallado
    
    def _generar_top3_soluciones(self, resultado_actual: ResultadoOptimizacion) -> List[Dict]:
        """Genera las 3 mejores soluciones encontradas"""
        
        soluciones = []
        
        # Usar las mejores soluciones guardadas
        mejores_guardadas = self.mejores_soluciones_evolucion[:3]
        
        for i, solucion_info in enumerate(mejores_guardadas):
            matriz = solucion_info['matriz']
            fitness = solucion_info['fitness']
            
            soluciones.append({
                'posicion': i + 1,
                'fitness_score': float(fitness),
                'matriz_asignacion': matriz.tolist(),
                'es_solucion_actual': i == 0,
                'generacion_encontrada': solucion_info['generacion'],
                'metricas_resumen': {
                    'total_asignaciones': int(np.count_nonzero(matriz)),
                    'promedio_utilizacion': float(np.mean([
                        np.sum(matriz[i]) / (dev.horas_disponibles - dev.carga_actual) * 100 
                        for i, dev in enumerate(self.desarrolladores) 
                        if (dev.horas_disponibles - dev.carga_actual) > 0
                    ])),
                    'actividades_completamente_cubiertas': sum([
                        1 for j in range(len(self.actividades)) 
                        if np.sum(matriz[:, j]) >= self.actividades[j].horas_semanales_requeridas
                    ])
                },
                'asignaciones_desarrolladores': self._extraer_asignaciones_por_desarrollador(matriz)
            })
        
        # Si no tenemos 3 soluciones, generar variaciones
        while len(soluciones) < 3:
            matriz_variacion = self._generar_variacion_solucion(resultado_actual.matriz_asignacion)
            fitness_variacion, _ = self.calcular_fitness(matriz_variacion)
            
            soluciones.append({
                'posicion': len(soluciones) + 1,
                'fitness_score': float(fitness_variacion),
                'matriz_asignacion': matriz_variacion.tolist(),
                'es_solucion_actual': False,
                'generacion_encontrada': self.generaciones_ejecutadas,
                'metricas_resumen': {
                    'total_asignaciones': int(np.count_nonzero(matriz_variacion)),
                    'promedio_utilizacion': float(np.mean([
                        np.sum(matriz_variacion[i]) / (dev.horas_disponibles - dev.carga_actual) * 100 
                        for i, dev in enumerate(self.desarrolladores) 
                        if (dev.horas_disponibles - dev.carga_actual) > 0
                    ])),
                    'actividades_completamente_cubiertas': sum([
                        1 for j in range(len(self.actividades)) 
                        if np.sum(matriz_variacion[:, j]) >= self.actividades[j].horas_semanales_requeridas
                    ])
                },
                'asignaciones_desarrolladores': self._extraer_asignaciones_por_desarrollador(matriz_variacion)
            })
        
        # Ordenar por fitness y reasignar posiciones
        soluciones.sort(key=lambda x: x['fitness_score'], reverse=True)
        for i, sol in enumerate(soluciones[:3]):
            sol['posicion'] = i + 1
        
        return soluciones[:3]
    
    def _generar_variacion_solucion(self, matriz_base: np.ndarray) -> np.ndarray:
        """MEJORADO: Genera variaciones realmente diferentes"""
        # Crear 3 tipos diferentes de variaciones
        variaciones = []
        
        # VARIACIÓN 1: Enfoque en Balance Perfecto
        matriz_balance = np.zeros_like(matriz_base)
        capacidad_total = sum([dev.horas_disponibles - dev.carga_actual for dev in self.desarrolladores if dev.horas_disponibles > dev.carga_actual])
        demanda_total = sum([act.horas_semanales_requeridas for act in self.actividades])
        utilizacion_objetivo = min(0.90, demanda_total / capacidad_total) if capacidad_total > 0 else 0.8
        
        for i, dev in enumerate(self.desarrolladores):
            horas_objetivo = (dev.horas_disponibles - dev.carga_actual) * utilizacion_objetivo
            horas_asignadas = 0
            
            # Asignar por compatibilidad
            actividades_orden = [(j, self.calcular_match_ponderado(dev.habilidades, act.tecnologias_requeridas)) 
                               for j, act in enumerate(self.actividades)]
            actividades_orden.sort(key=lambda x: x[1], reverse=True)
            
            for j, compat in actividades_orden:
                if horas_asignadas >= horas_objetivo or compat < 0.3:
                    break
                act = self.actividades[j]
                horas_restantes = max(0, act.horas_semanales_requeridas - np.sum(matriz_balance[:, j]))
                if horas_restantes > 0:
                    asignar = min(horas_objetivo - horas_asignadas, horas_restantes, 15.0)
                    if asignar >= self.umbral_minimo_horas:
                        matriz_balance[i][j] = asignar
                        horas_asignadas += asignar
        
        variaciones.append(self.reparar_restricciones(matriz_balance))
        
        # VARIACIÓN 2: Concentración Máxima (1 dev por actividad)
        matriz_concentrada = np.zeros_like(matriz_base)
        actividades_info = [(j, act.prioridad, act.horas_semanales_requeridas) for j, act in enumerate(self.actividades)]
        actividades_info.sort(key=lambda x: (x[1], -x[2]))  # Por prioridad y horas
        
        desarrolladores_libres = list(range(self.num_devs))
        for j, prioridad, horas_req in actividades_info:
            if not desarrolladores_libres:
                break
            
            # Encontrar mejor desarrollador disponible
            mejor_dev = None
            mejor_score = -1
            
            for i in desarrolladores_libres:
                dev = self.desarrolladores[i]
                horas_usadas = np.sum(matriz_concentrada[i])
                horas_libres = (dev.horas_disponibles - dev.carga_actual) - horas_usadas
                
                if horas_libres >= min(horas_req, self.umbral_minimo_horas):
                    compat = self.calcular_match_ponderado(dev.habilidades, self.actividades[j].tecnologias_requeridas)
                    score = compat * dev.nivel_experiencia * (horas_libres / 40.0)  # Favorece disponibilidad
                    if score > mejor_score:
                        mejor_score = score
                        mejor_dev = i
            
            if mejor_dev is not None:
                dev = self.desarrolladores[mejor_dev]
                horas_usadas = np.sum(matriz_concentrada[mejor_dev])
                horas_libres = (dev.horas_disponibles - dev.carga_actual) - horas_usadas
                asignar = min(horas_req, horas_libres)
                
                if asignar >= self.umbral_minimo_horas:
                    matriz_concentrada[mejor_dev][j] = asignar
                    # Si quedan pocas horas, remover desarrollador
                    if horas_libres - asignar < self.umbral_minimo_horas:
                        desarrolladores_libres.remove(mejor_dev)
        
        variaciones.append(self.reparar_restricciones(matriz_concentrada))
        
        # VARIACIÓN 3: Modificación de la matriz original 
        matriz_modificada = matriz_base.copy()
        # Hacer 5 cambios aleatorios pero más grandes
        for _ in range(5):
            # Intercambiar horas entre actividades del mismo desarrollador
            dev_idx = np.random.randint(0, self.num_devs)
            actividades_dev = [j for j in range(self.num_acts) if matriz_modificada[dev_idx][j] > 0]
            
            if len(actividades_dev) >= 2:
                act1, act2 = np.random.choice(actividades_dev, 2, replace=False)
                # Transferir 30% de horas de act1 a act2
                transferir = matriz_modificada[dev_idx][act1] * 0.3
                matriz_modificada[dev_idx][act1] -= transferir
                matriz_modificada[dev_idx][act2] += transferir
        
        variaciones.append(self.reparar_restricciones(matriz_modificada))
        
        # Evaluar y retornar la mejor variación que sea diferente de la original
        mejor_variacion = matriz_base.copy()
        mejor_fitness = -1
        
        for variacion in variaciones:
            # Verificar que sea suficientemente diferente
            diferencia = np.sum(np.abs(variacion - matriz_base)) / np.sum(matriz_base + 1e-8)
            if diferencia > 0.15:  # Al menos 15% diferente
                fitness, _ = self.calcular_fitness(variacion)
                if fitness > mejor_fitness:
                    mejor_fitness = fitness
                    mejor_variacion = variacion
        
        return mejor_variacion if mejor_fitness > -1 else self.reparar_restricciones(matriz_base * (0.8 + np.random.random() * 0.4))
    
    def _extraer_asignaciones_por_desarrollador(self, matriz: np.ndarray) -> List[Dict]:
        """Extrae las asignaciones por desarrollador incluyendo conteo de actividades"""
        asignaciones = []
        
        for i, dev in enumerate(self.desarrolladores):
            actividades_asignadas = []
            total_horas = float(np.sum(matriz[i]))
            
            for j, act in enumerate(self.actividades):
                if matriz[i][j] > 0:
                    actividades_asignadas.append({
                        'actividad': act.nombre,
                        'horas': float(matriz[i][j])
                    })
            
            asignacion_dev = {
                'desarrollador': dev.nombre,
                'actividades': actividades_asignadas,
                'total_horas': total_horas,
                'numero_actividades': len(actividades_asignadas),  # NUEVO: Conteo de actividades
                'utilizacion': float(np.sum(matriz[i]) / (dev.horas_disponibles - dev.carga_actual) * 100) if (dev.horas_disponibles - dev.carga_actual) > 0 else 0
            }
            
            asignaciones.append(asignacion_dev)
        
        return asignaciones
    
    def _verificar_prioridades_atendidas(self, cobertura_actividades: List[Dict]) -> bool:
        """Verifica si las prioridades están siendo atendidas correctamente"""
        actividades_criticas = [act for act in cobertura_actividades if act['actividad']['prioridad'] == 1]
        
        if not actividades_criticas:
            return True
        
        criticas_bien_cubiertas = sum([
            1 for act in actividades_criticas 
            if act['cobertura_porcentaje'] >= 90
        ])
        
        porcentaje_criticas_ok = criticas_bien_cubiertas / len(actividades_criticas)
        return porcentaje_criticas_ok >= 0.8
    
    def _analizar_prioridades_detallado(self, cobertura_actividades: List[Dict]) -> Dict:
        """Análisis detallado del manejo de prioridades"""
        prioridades = {1: [], 2: [], 3: []}
        
        for act in cobertura_actividades:
            prioridad = act['actividad']['prioridad']
            if prioridad in prioridades:
                prioridades[prioridad].append(act)
        
        analisis = {}
        for prio, actividades in prioridades.items():
            if actividades:
                coberturas = [act['cobertura_porcentaje'] for act in actividades]
                analisis[f'prioridad_{prio}'] = {
                    'total_actividades': len(actividades),
                    'cobertura_promedio': float(np.mean(coberturas)),
                    'actividades_bien_cubiertas': sum([1 for c in coberturas if c >= 90]),
                    'actividades_con_deficit': sum([1 for c in coberturas if c < 100]),
                    'deficit_total_horas': sum([
                        max(0, -act['deficit_superavit']) for act in actividades
                    ])
                }
            else:
                analisis[f'prioridad_{prio}'] = {
                    'total_actividades': 0,
                    'cobertura_promedio': 0,
                    'actividades_bien_cubiertas': 0,
                    'actividades_con_deficit': 0,
                    'deficit_total_horas': 0
                }
        
        return analisis
    
    def _analizar_fragmentacion_mejorado(self, matriz: np.ndarray) -> Dict:
       
        fragmentacion_info = {
            # Métricas por desarrollador (originales)
            'desarrolladores_optimizados': 0,
            'desarrolladores_con_fragmentacion': 0,
            'asignaciones_pequenas': 0,
            'promedio_actividades_por_dev': 0,
            'promedio_horas_por_asignacion': 0,
            
            # NUEVAS: Métricas por actividad
            'actividades_con_muchos_desarrolladores': 0,
            'actividades_optimizadas': 0,  # 1-2 desarrolladores con buenas horas
            'promedio_desarrolladores_por_actividad': 0,
            'actividades_con_participacion_marginal': 0,  # Actividades con alguien < umbral
            
            # Métricas globales
            'total_colaboraciones': 0,  # Total de pares (desarrollador, actividad)
            'distribucion_ideal': 0,  # Porcentaje de asignaciones que cumplen criterios ideales
            
            # Nuevos parámetros de configuración
            'max_actividades_por_dev': self.max_actividades_por_dev,
            'max_desarrolladores_por_act': self.max_desarrolladores_por_act,
            'horas_promedio_minimo': self.horas_promedio_minimo,
        }
        
        total_asignaciones = 0
        total_horas = 0
        total_actividades_asignadas = 0
        desarrolladores_con_trabajo = 0
        actividades_con_trabajo = 0
        
    
        # ANÁLISIS POR DESARROLLADOR
        
        for i in range(self.num_devs):
            asignaciones_dev = []
            
            for j in range(self.num_acts):
                if matriz[i][j] > 0:
                    asignaciones_dev.append(matriz[i][j])
                    total_asignaciones += 1
                    total_horas += matriz[i][j]
                    
                    if matriz[i][j] < self.umbral_minimo_horas:
                        fragmentacion_info['asignaciones_pequenas'] += 1
            
            if len(asignaciones_dev) > 0:
                desarrolladores_con_trabajo += 1
                total_actividades_asignadas += len(asignaciones_dev)
                
                # Clasificar desarrollador
                num_acts = len(asignaciones_dev)
                min_horas = np.min(asignaciones_dev)
                promedio_horas = np.mean(asignaciones_dev)
                
                if (num_acts > self.max_actividades_por_dev or 
                    (num_acts > 2 and promedio_horas < self.horas_promedio_minimo)):
                    fragmentacion_info['desarrolladores_con_fragmentacion'] += 1
                elif num_acts <= 2 and min_horas >= self.umbral_minimo_horas:
                    fragmentacion_info['desarrolladores_optimizados'] += 1
    
        # ANÁLISIS POR ACTIVIDAD 
        for j in range(self.num_acts):
            desarrolladores_en_act = []
            
            for i in range(self.num_devs):
                if matriz[i][j] > 0:
                    desarrolladores_en_act.append(matriz[i][j])
            
            if len(desarrolladores_en_act) > 0:
                actividades_con_trabajo += 1
                num_devs = len(desarrolladores_en_act)
                min_horas_act = np.min(desarrolladores_en_act)
                
                # Clasificar actividad
                if num_devs > self.max_desarrolladores_por_act:
                    fragmentacion_info['actividades_con_muchos_desarrolladores'] += 1
                elif num_devs <= 2 and min_horas_act >= self.umbral_minimo_horas:
                    fragmentacion_info['actividades_optimizadas'] += 1
                
                # Detectar participación marginal
                if any(horas < self.umbral_minimo_horas for horas in desarrolladores_en_act):
                    fragmentacion_info['actividades_con_participacion_marginal'] += 1
       
        # CALCULAR PROMEDIOS
       
        if desarrolladores_con_trabajo > 0:
            fragmentacion_info['promedio_actividades_por_dev'] = total_actividades_asignadas / desarrolladores_con_trabajo
        
        if total_asignaciones > 0:
            fragmentacion_info['promedio_horas_por_asignacion'] = total_horas / total_asignaciones
        
        if actividades_con_trabajo > 0:
            # Calcular promedio de desarrolladores por actividad
            total_desarrolladores_en_actividades = sum([
                len([matriz[i][j] for i in range(self.num_devs) if matriz[i][j] > 0])
                for j in range(self.num_acts) 
                if any(matriz[i][j] > 0 for i in range(self.num_devs))
            ])
            fragmentacion_info['promedio_desarrolladores_por_actividad'] = total_desarrolladores_en_actividades / actividades_con_trabajo
        
        fragmentacion_info['total_colaboraciones'] = total_asignaciones
        
        # Calcular distribución ideal (asignaciones que cumplen todos los criterios)
        asignaciones_ideales = 0
        for i in range(self.num_devs):
            acts_dev = sum(1 for j in range(self.num_acts) if matriz[i][j] > 0)
            if acts_dev <= self.max_actividades_por_dev:  # Desarrollador no fragmentado
                for j in range(self.num_acts):
                    if matriz[i][j] >= self.umbral_minimo_horas:
                        devs_en_act = sum(1 for k in range(self.num_devs) if matriz[k][j] > 0)
                        if devs_en_act <= self.max_desarrolladores_por_act:  # Actividad no fragmentada
                            asignaciones_ideales += 1
        
        if total_asignaciones > 0:
            fragmentacion_info['distribucion_ideal'] = (asignaciones_ideales / total_asignaciones) * 100
        
        return fragmentacion_info
    
    def generar_reporte_detallado(self, resultado: ResultadoOptimizacion) -> Dict:
        """Genera reporte completo incluyendo análisis anti-fragmentación mejorado"""
        matriz = resultado.matriz_asignacion
        
        # Matriz de asignación estructurada
        asignaciones = []
        for i, dev in enumerate(self.desarrolladores):
            actividades_asignadas = []
            total_horas_dev = float(np.sum(matriz[i]))
            
            for j, act in enumerate(self.actividades):
                if matriz[i][j] > 0:
                    compatibilidad = self.calcular_match_ponderado(dev.habilidades, act.tecnologias_requeridas)
                    actividades_asignadas.append({
                        'actividad_id': act.id,
                        'actividad_nombre': act.nombre,
                        'horas_semanales': float(matriz[i][j]),
                        'compatibilidad': float(compatibilidad),
                        'prioridad': act.prioridad,
                        'tecnologias_match': self._analizar_tecnologias_match(dev.habilidades, act.tecnologias_requeridas)
                    })
            
            asignacion_dev = {
                'desarrollador': {
                    'id': dev.id,
                    'nombre': dev.nombre,
                    'nivel_experiencia': dev.nivel_experiencia,
                    'horas_disponibles': dev.horas_disponibles,
                    'carga_actual': dev.carga_actual
                },
                'actividades': actividades_asignadas,
                'numero_actividades': len(actividades_asignadas),  
                'total_asignado': total_horas_dev,
                'utilizacion': float(np.sum(matriz[i]) / (dev.horas_disponibles - dev.carga_actual) * 100) if (dev.horas_disponibles - dev.carga_actual) > 0 else 0
            }
            
            asignaciones.append(asignacion_dev)
        
        # Análisis de cobertura por actividad
        cobertura_actividades = []
        for j, act in enumerate(self.actividades):
            horas_asignadas = float(np.sum(matriz[:, j]))
            horas_requeridas = act.horas_semanales_requeridas
            
            desarrolladores_asignados = []
            for i, dev in enumerate(self.desarrolladores):
                if matriz[i][j] > 0:
                    compatibilidad = self.calcular_match_ponderado(dev.habilidades, act.tecnologias_requeridas)
                    desarrolladores_asignados.append({
                        'desarrollador_id': dev.id,
                        'desarrollador_nombre': dev.nombre,
                        'horas_asignadas': float(matriz[i][j]),
                        'compatibilidad': float(compatibilidad),
                        'nivel_experiencia': dev.nivel_experiencia
                    })
            
            cobertura_actividades.append({
                'actividad': {
                    'id': act.id,
                    'nombre': act.nombre,
                    'prioridad': act.prioridad,
                    'duracion_semanas': act.duracion_semanas,
                    'horas_totales_estimadas': act.horas_estimadas_totales
                },
                'horas_semanales_requeridas': float(horas_requeridas),
                'horas_semanales_asignadas': horas_asignadas,
                'cobertura_porcentaje': float((horas_asignadas / horas_requeridas * 100) if horas_requeridas > 0 else 100),
                'deficit_superavit': float(horas_asignadas - horas_requeridas),
                'estado': 'cubierta' if horas_asignadas >= horas_requeridas else 'deficit',
                'desarrolladores_asignados': desarrolladores_asignados,
                'promedio_compatibilidad': float(np.mean([d['compatibilidad'] for d in desarrolladores_asignados]) if desarrolladores_asignados else 0)
            })
        
        # Top 3 mejores soluciones
        mejores_soluciones = self._generar_top3_soluciones(resultado)
        
        # NUEVO: Análisis de fragmentación mejorado
        analisis_fragmentacion = self._analizar_fragmentacion_mejorado(matriz)
        
        # Métricas de validación actualizadas
        validacion = {
            'fitness_score_aprobado': resultado.fitness_score >= 85,
            'balance_carga_aprobado': resultado.metricas['desviacion_std'] < 0.15,
            'cobertura_completa': resultado.metricas['deficit_horas'] == 0,
            'convergencia_eficiente': resultado.generaciones_ejecutadas < 100,
            'prioridades_atendidas': self._verificar_prioridades_atendidas(cobertura_actividades),
            'compatibilidad_promedio_alta': np.mean([np.mean([a['compatibilidad'] for a in asig['actividades']]) for asig in asignaciones if asig['actividades']]) > 0.7 if any(asig['actividades'] for asig in asignaciones) else False,
            'anti_fragmentacion_aprobado': resultado.metricas['anti_fragmentacion'] >= 0.7,  # NUEVA VALIDACIÓN
            'limite_actividades_por_dev_respetado': all(len(asig['actividades']) <= self.max_actividades_por_dev for asig in asignaciones),
            'limite_desarrolladores_por_act_respetado': all(len(cob['desarrolladores_asignados']) <= self.max_desarrolladores_por_act for cob in cobertura_actividades if cob['desarrolladores_asignados'])
        }
        
        return {
            'resultado_optimizacion': {
                'fitness_score': resultado.fitness_score,
                'es_solucion_valida': resultado.es_solucion_valida,
                'tiempo_ejecucion_segundos': resultado.tiempo_ejecucion,
                'generaciones_ejecutadas': resultado.generaciones_ejecutadas
            },
            'metricas_detalladas': {
                'compatibilidad_tecnica': resultado.metricas['compatibilidad'],
                'eficiencia_alta_prioridad': resultado.metricas['prioridad'],
                'balance_carga': resultado.metricas['balance'],
                'cobertura_actividades': resultado.metricas['cobertura'],
                'anti_fragmentacion': resultado.metricas['anti_fragmentacion'],  
                'desviacion_estandar': resultado.metricas['desviacion_std'],
                'deficit_horas_total': resultado.metricas['deficit_horas'],
                'umbral_minimo_horas': self.umbral_minimo_horas,  
                'max_actividades_por_dev': self.max_actividades_por_dev,  
                'max_desarrolladores_por_act': self.max_desarrolladores_por_act,  
                'horas_promedio_minimo': self.horas_promedio_minimo 
            },
            'asignaciones_por_desarrollador': asignaciones,
            'cobertura_por_actividad': cobertura_actividades,
            'mejores_soluciones': mejores_soluciones,
            'validacion_metricas_exito': validacion,
            'historial_evolucion': resultado.historial_fitness,
            'analisis_prioridades': self._analizar_prioridades_detallado(cobertura_actividades),
            'analisis_fragmentacion': analisis_fragmentacion,  
            'parametros_algoritmo': {
                'tamano_poblacion': self.tamano_poblacion,
                'max_generaciones': self.max_generaciones,
                'tasa_cruzamiento': self.tasa_cruzamiento,
                'tasa_mutacion': self.tasa_mutacion,
                'criterio_convergencia': self.generaciones_sin_mejora_max,
                'umbral_minimo_horas': self.umbral_minimo_horas, 
                'max_actividades_por_dev': self.max_actividades_por_dev,  
                'max_desarrolladores_por_act': self.max_desarrolladores_por_act,
                'horas_promedio_minimo': self.horas_promedio_minimo  
            }
        }

class APIBackend:
    """API Backend para integración con frontend"""
    
    def __init__(self):
        self.sistema = None
        self.ultimo_resultado = None
    
    def configurar_sistema(self, desarrolladores_data: List[Dict], actividades_data: List[Dict]) -> Dict:
        """Configura el sistema con datos de desarrolladores y actividades"""
        try:
            # Convertir datos a objetos
            desarrolladores = []
            for dev_data in desarrolladores_data:
                habilidades = [Habilidad(**hab) for hab in dev_data['habilidades']]
                dev = Desarrollador(
                    id=dev_data['id'],
                    nombre=dev_data['nombre'],
                    habilidades=habilidades,
                    nivel_experiencia=dev_data['nivel_experiencia'],
                    horas_disponibles=dev_data['horas_disponibles'],
                    carga_actual=dev_data.get('carga_actual', 0)
                )
                desarrolladores.append(dev)
            
            actividades = []
            for act_data in actividades_data:
                tecnologias = [Habilidad(**tech) for tech in act_data['tecnologias_requeridas']]
                act = Actividad(
                    id=act_data['id'],
                    nombre=act_data['nombre'],
                    tecnologias_requeridas=tecnologias,
                    horas_estimadas_totales=act_data['horas_estimadas_totales'],
                    prioridad=act_data['prioridad'],
                    duracion_semanas=act_data['duracion_semanas'],
                    fecha_inicio=act_data.get('fecha_inicio', ''),
                    fecha_fin=act_data.get('fecha_fin', '')
                )
                actividades.append(act)
            
            self.sistema = SistemaAsignacionGeneticoBackend(desarrolladores, actividades)
            
            return {
                'status': 'success',
                'message': 'Sistema configurado correctamente con objetivo anti-fragmentación MEJORADO',
                'desarrolladores_count': len(desarrolladores),
                'actividades_count': len(actividades),
                'parametros_anti_fragmentacion': {
                    'umbral_minimo_horas': self.sistema.umbral_minimo_horas,
                    'max_actividades_por_dev': self.sistema.max_actividades_por_dev,
                    'max_desarrolladores_por_act': self.sistema.max_desarrolladores_por_act,
                    'horas_promedio_minimo': self.sistema.horas_promedio_minimo
                }
            }
            
        except Exception as e:
            return {
                'status': 'error',
                'message': f'Error al configurar sistema: {str(e)}'
            }
    
    def ejecutar_optimizacion(self) -> Dict:
        """Ejecuta la optimización y retorna resultado completo"""
        if not self.sistema:
            return {
                'status': 'error',
                'message': 'Sistema no configurado. Llamar primero a configurar_sistema()'
            }
        
        try:
            resultado = self.sistema.optimizar()
            self.ultimo_resultado = resultado
            
            reporte = self.sistema.generar_reporte_detallado(resultado)
            reporte['status'] = 'success'
            reporte['message'] = 'Optimización ejecutada correctamente con objetivo anti-fragmentación MEJORADO'
            
            return reporte
            
        except Exception as e:
            return {
                'status': 'error',
                'message': f'Error durante optimización: {str(e)}'
            }
    
    def obtener_matriz_asignacion(self) -> Dict:
        """Retorna solo la matriz de asignación en formato JSON"""
        if not self.ultimo_resultado:
            return {
                'status': 'error',
                'message': 'No hay resultado disponible. Ejecutar optimización primero.'
            }
        
        return {
            'status': 'success',
            'matriz_asignacion': self.ultimo_resultado.matriz_asignacion.tolist(),
            'fitness_score': self.ultimo_resultado.fitness_score,
            'anti_fragmentacion_score': self.ultimo_resultado.metricas.get('anti_fragmentacion', 0)
        }
    
    def configurar_parametros_anti_fragmentacion(self, 
                                                umbral_minimo_horas: float = 2.0,
                                                max_actividades_por_dev: int = 3,
                                                max_desarrolladores_por_act: int = 3,
                                                horas_promedio_minimo: float = 4.0) -> Dict:
        """
        NUEVA FUNCIÓN: Permite configurar los parámetros del objetivo anti-fragmentación
        """
        if not self.sistema:
            return {
                'status': 'error',
                'message': 'Sistema no configurado. Llamar primero a configurar_sistema()'
            }
        
        try:
            # Actualizar parámetros
            self.sistema.umbral_minimo_horas = umbral_minimo_horas
            self.sistema.max_actividades_por_dev = max_actividades_por_dev
            self.sistema.max_desarrolladores_por_act = max_desarrolladores_por_act
            self.sistema.horas_promedio_minimo = horas_promedio_minimo
            
            return {
                'status': 'success',
                'message': 'Parámetros anti-fragmentación actualizados correctamente',
                'parametros_actualizados': {
                    'umbral_minimo_horas': umbral_minimo_horas,
                    'max_actividades_por_dev': max_actividades_por_dev,
                    'max_desarrolladores_por_act': max_desarrolladores_por_act,
                    'horas_promedio_minimo': horas_promedio_minimo
                }
            }
            
        except Exception as e:
            return {
                'status': 'error',
                'message': f'Error al configurar parámetros: {str(e)}'
            }

def obtener_datos_ejemplo_corregidos():
    """
    DATOS DE EJEMPLO CORREGIDOS AL 100% - Con niveles requeridos reales
    """
    desarrolladores_ejemplo = [
        {
            "id": "DEV001",
            "nombre": "Ana García López",
            "habilidades": [
                {"tecnologia": "Python", "nivel": 4.0, "importancia": 1.0},
                {"tecnologia": "Django", "nivel": 3.5, "importancia": 1.0},
                {"tecnologia": "PostgreSQL", "nivel": 4.0, "importancia": 1.0},
                {"tecnologia": "React", "nivel": 2.5, "importancia": 1.0},
                {"tecnologia": "Git", "nivel": 4.5, "importancia": 1.0}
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
                {"tecnologia": "MongoDB", "nivel": 3.0, "importancia": 1.0},
                {"tecnologia": "TypeScript", "nivel": 4.0, "importancia": 1.0},
                {"tecnologia": "CSS", "nivel": 4.0, "importancia": 1.0}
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
                {"tecnologia": "Docker", "nivel": 3.0, "importancia": 1.0},
                {"tecnologia": "Kubernetes", "nivel": 2.5, "importancia": 1.0}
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
                {"tecnologia": "Git", "nivel": 4.0, "importancia": 1.0},
                {"tecnologia": "Linux", "nivel": 3.5, "importancia": 1.0}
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
                {"tecnologia": "JavaScript", "nivel": 4.5, "importancia": 1.0},
                {"tecnologia": "HTML", "nivel": 5.0, "importancia": 1.0},
                {"tecnologia": "Figma", "nivel": 3.0, "importancia": 1.0}
            ],
            "nivel_experiencia": 3,
            "horas_disponibles": 35,
            "carga_actual": 0
        }
    ]
    
    # ACTIVIDADES CORREGIDAS - Con niveles requeridos reales (no 0)
    actividades_ejemplo = [
        {
            "id": "ACT001",
            "nombre": "API Backend Principal",
            "tecnologias_requeridas": [
                {"tecnologia": "Python", "nivel": 3.5, "importancia": 5.0},  # NIVEL CORREGIDO
                {"tecnologia": "Django", "nivel": 3.0, "importancia": 4.0},   # NIVEL CORREGIDO
                {"tecnologia": "PostgreSQL", "nivel": 2.5, "importancia": 3.0} # NIVEL CORREGIDO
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
                {"tecnologia": "React", "nivel": 4.0, "importancia": 5.0},      # NIVEL CORREGIDO
                {"tecnologia": "JavaScript", "nivel": 3.5, "importancia": 4.0}, # NIVEL CORREGIDO
                {"tecnologia": "TypeScript", "nivel": 3.0, "importancia": 3.0}, # NIVEL CORREGIDO
                {"tecnologia": "CSS", "nivel": 3.5, "importancia": 3.0}         # NIVEL CORREGIDO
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
                {"tecnologia": "Java", "nivel": 3.5, "importancia": 5.0},   # NIVEL CORREGIDO
                {"tecnologia": "Spring", "nivel": 3.0, "importancia": 4.0}, # NIVEL CORREGIDO
                {"tecnologia": "MySQL", "nivel": 2.5, "importancia": 3.0}   # NIVEL CORREGIDO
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
                {"tecnologia": "Python", "nivel": 2.5, "importancia": 4.0}, # NIVEL CORREGIDO
                {"tecnologia": "Flask", "nivel": 3.0, "importancia": 3.0},  # NIVEL CORREGIDO
                {"tecnologia": "Docker", "nivel": 2.0, "importancia": 2.0}  # NIVEL CORREGIDO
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
                {"tecnologia": "React", "nivel": 3.5, "importancia": 4.0},     # NIVEL CORREGIDO
                {"tecnologia": "CSS", "nivel": 4.0, "importancia": 5.0},       # NIVEL CORREGIDO
                {"tecnologia": "JavaScript", "nivel": 3.0, "importancia": 3.0}, # NIVEL CORREGIDO
                {"tecnologia": "HTML", "nivel": 3.0, "importancia": 3.0}       # NIVEL CORREGIDO
            ],
            "horas_estimadas_totales": 100,
            "prioridad": 3,
            "duracion_semanas": 5,
            "fecha_inicio": "2025-09-01",
            "fecha_fin": "2025-10-15"
        }
    ]
    
    return desarrolladores_ejemplo, actividades_ejemplo