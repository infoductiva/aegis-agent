# Declaración de Alcance de la PoC

## 1. Objetivo del proyecto (una frase)

Construir un agente de IA defensivo que pueda aprender y responder automáticamente ante ataques de IA ofensiva, y demostrar mediante pruebas controladas que su tasa de detección y velocidad de respuesta superan a las reglas estáticas.

## 2. Límites del alcance

| Incluido en el alcance |	Excluido del alcance |
| --- | --- |
| Un vector de ataque único (ej.: Prompt Injection / Jailbreak)	| Cobertura de todos los vectores de ataque de IA |
| Un entorno objetivo aislado (entorno de pruebas interno) | Red de producción o sistemas de clientes reales |
| Métricas de detección y respuesta automatizada | Respuesta y reparación completamente autónomas |
| Demo ejecutable en local o en un solo servidor | Implementación multiinquilino SaaS |
| Documentación e instrucciones de reproducción | Certificación de cumplimiento (ISO, SOC2, etc.) |

## 3. Criterios Must Pass (si no se cumplen, la PoC se considera fallida)

| N.º | Criterio | Umbral | Método de verificación |
| --- | --- | --- | --- |
| MP-1 | Tasa de detección de ataques conocidos | ≥ 90% | Replay de 100 ataques históricos etiquetados |
| MP-2 | Tasa de falsos positivos | ≤ 10% | Mismo conjunto de datos, contar alertas erróneas |
| MP-3 | Tiempo de respuesta automatizada | ≤ 5 segundos/evento | Medición de timestamps en logs |
| MP-4 | Capacidad de respuesta ante ataques desconocidos (variantes) | ≥ 70% | 50 muestras de ataque variadas (mutaciones) |
| MP-5 | Reproducibilidad | 100% | Terceros pueden ejecutar la PoC siguiendo el README y obtener los mismos resultados |

> **Interpretación**: MP-1 y MP-2 garantizan que "detecta con precisión"; MP-3 garantiza "responde con rapidez"; MP-4 garantiza que "no solo memoriza ataques conocidos"; MP-5 garantiza que "los resultados son creíbles".

## 4. Métricas a recoger (se registran durante toda la PoC)

| Nombre de métrica | Definición | Unidad | Frecuencia de registro |
| --- | --- | --- | --- |
| TPR (Tasa de Verdaderos Positivos) | Ataques detectados / total de ataques | % | Por conjunto de pruebas |
| FPR (Tasa de Falsos Positivos) | Alertas erróneas / total de tráfico normal | % | Por conjunto de pruebas |
| TTD (Tiempo hasta la Detección) | Desde la inyección del ataque hasta la primera alerta | segundos | Cada ataque |
| TTR (Tiempo hasta la Respuesta) | Desde la alerta hasta la finalización de la acción de respuesta | segundos | Cada ataque |
| ASR (Tasa de Éxito del Ataque) | Ataques que evaden la defensa / total de ataques | % | Por conjunto de pruebas |
| Tiempo de triaje humano | Minutos necesarios para revisar una alerta | minutos/alerta | Muestreo semanal |

## 5. Conjunto de datos de prueba (debe prepararse antes de iniciar la PoC)

| Tipo de datos | Cantidad | Fuente | Propósito |
| --- | --- | --- | --- |
| Ataques conocidos (etiquetados) | 100 | Historial público de incidentes / generación propia | Medir MP-1, MP-2 |
| Ataques variantes (mutaciones) | 50 | Transformaciones de los anteriores (codificación, reescritura, roles) | Medir MP-4 |
| Tráfico normal (negativos) | 200 | Interacciones normales de usuarios simulados | Medir MP-2 |
| Ataques desconocidos (reservados) | 30 | No participan en el entrenamiento, solo para validación final | Verificación de generalización |

## 6. Criterios de aceptación (Definition of Done)

La PoC se considera completada cuando se cumplen simultáneamente:

- □ Los 5 criterios Must Pass tienen resultados medidos y documentados
- □ El repositorio contiene: README, LICENSE, SECURITY.md, carpeta docs/ con este documento
- □ Terceros pueden ejecutar el script de prueba con un solo comando y reproducir los resultados
- □ Se ha publicado un informe de resultados de la PoC (incluye tabla de métricas y análisis de fallos)

## 7. Restricciones y supuestos

| Tipo | Contenido |

| Restricción | Desarrollo en solitario o equipo pequeño, sin financiación externa |
| Restricción | No se puede utilizar infraestructura de producción real para pruebas de ataque |
| Supuesto | El conjunto de datos de prueba puede obtenerse de fuentes públicas o generarse sintéticamente |
| Supuesto | La PoC se completa en un plazo de 4-6 semanas |
