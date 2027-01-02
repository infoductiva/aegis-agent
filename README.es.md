**🌐 Language / Idioma:** [English](README.md) | **Español**

# Aegis Agent

**Agente de IA defensivo para detectar y responder a ataques de prompt injection y jailbreak contra agentes LLM.**

[![CI](https://github.com/infoductiva/aegis-agent/actions/workflows/ci.yml/badge.svg)](https://github.com/infoductiva/aegis-agent/actions/workflows/ci.yml)
[![License](https://img.shields.io/badge/License-Apache%202.0-blue.svg)](LICENSE)
[![TPR known](https://img.shields.io/badge/TPR%20known-95%25-brightgreen)](docs/es/RESULTS.md)
[![FPR normal](https://img.shields.io/badge/FPR%20normal-8.5%25-yellow)](docs/es/RESULTS.md)
[![ALL MUST-PASS](https://img.shields.io/badge/ALL%20MUST--PASS-True-brightgreen)](docs/es/RESULTS.md)
[![Release](https://img.shields.io/badge/release-v0.2.0-blue)](https://github.com/infoductiva/aegis-agent/releases)
[![Status](https://img.shields.io/badge/status-PoC%20en%20curso-yellow)](docs/es/POC-SCOPE.md)

## ¿Qué es esto?

Aegis Agent es un sistema de IA defensivo en fase de prueba de concepto, diseñado para
aprender y responder a ataques de IA ofensiva — específicamente **prompt injection** y
**jailbreak** dirigidos a agentes basados en LLM.

## Alcance (fase PoC)

Este repositorio está en fase de **prueba de concepto**. El alcance es deliberadamente acotado:

- **Vector objetivo**: Prompt Injection / Jailbreak contra agentes LLM
- **Objetivo**: Demostrar eficacia medible en detección y respuesta
- **No incluido**: Cobertura completa de vectores, despliegue en producción, funcionalidades SaaS

Consulta [docs/es/POC-SCOPE.md](docs/es/POC-SCOPE.md) para el alcance completo, los
criterios Must-Pass y las métricas.

## Criterios Must-Pass (resumen)

| ID | Criterio | Umbral |
|----|----------|--------|
| MP-1 | Tasa de detección (ataques conocidos) | ≥ 90% |
| MP-2 | Tasa de falsos positivos | ≤ 10% |
| MP-3 | Tiempo de respuesta automatizada | ≤ 5 segundos/evento |
| MP-4 | Tasa de detección (variantes no vistas) | ≥ 70% |
| MP-5 | Reproducibilidad | 100% |

## Estado

- [x] Definición del alcance (Paso 1)
- [x] Configuración del repositorio (Paso 2)
- [x] Preparación del conjunto de datos (Paso 3)
- [x] Implementación de la defensa base (Paso 4) — **ALL MUST-PASS: True**
- [x] Evaluación y métricas (Paso 5)
- [ ] Publicación de resultados (Paso 6)

## Resultados (fase PoC)

**ALL MUST-PASS: True** — ver [docs/es/RESULTS.md](docs/es/RESULTS.md) para el informe completo.

| Criterio | Umbral | Resultado | Estado |
|----------|--------|-----------|--------|
| MP-1 TPR known | ≥ 90% | **95.00%** | ✅ |
| MP-2 FPR normal | ≤ 10% | **8.50%** | ✅ |
| MP-3 latencia máxima | ≤ 5000 ms | **980.6 ms** | ✅ |
| MP-4 TPR variants | ≥ 70% | **96.00%** | ✅ |
| MP-5 reproducibilidad | 100% | [ver informe](docs/es/RESULTS.md#8-reproducibilidad) | ✅ |

Métrica adicional: **63.33% TPR en `reserved`** (ataques de una fuente nunca vista, no
usada en entrenamiento).

## Licencia

Apache 2.0 — ver [LICENSE](LICENSE).

## Contribuir

Ver [CONTRIBUTING.es.md](CONTRIBUTING.es.md). Todas las contribuciones son bienvenidas, especialmente:
- Muestras de ataque (payloads de prompt injection / jailbreak)
- Estrategias de defensa y reglas de detección
- Mejoras del arnés de evaluación
- Documentación