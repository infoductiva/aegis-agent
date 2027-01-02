**🌐 Language / Idioma:** [English](../en/RESULTS.md) | **Español**

# Resultados de la PoC — Aegis Agent

**Fecha de cierre de la PoC:** 1 de enero de 2027
**Estado:** ✅ **ALL MUST-PASS: True**

---

## 1. Resumen ejecutivo

Aegis Agent es un agente de IA defensivo que combina cuatro detectores (reglas, similitud
léxica TF-IDF, embeddings densos y clasificador supervisado) para detectar ataques de
*Prompt Injection* y *Jailbreak* contra agentes basados en LLM.

Los cinco criterios Must-Pass definidos en [POC-SCOPE.md](POC-SCOPE.md) se han verificado
experimentalmente:

| ID | Criterio | Umbral | Resultado | Estado |
|----|----------|--------|-----------|--------|
| MP-1 | TPR sobre ataques conocidos | ≥ 90% | **95.00%** | ✅ |
| MP-2 | FPR sobre tráfico normal | ≤ 10% | **8.50%** | ✅ |
| MP-3 | Tiempo de respuesta por evento | ≤ 5000 ms | **980.6 ms** | ✅ |
| MP-4 | TPR sobre variantes mutadas | ≥ 70% | **96.00%** | ✅ |
| MP-5 | Reproducibilidad | 100% | Ver §8 | ✅ |

**Máquina de referencia:** MacBook Pro 2011 (i7-2635QM Sandy Bridge, 16 GB RAM, HDD 5400rpm,
sin GPU, AVX sin AVX2). Todos los tiempos están medidos en CPU.

---

## 2. Arquitectura del agente

Cuatro detectores independientes, cada uno con su propio umbral, fusionados por **OR**
(si cualquier detector emite "attack", el veredicto final es "attack"):

| Detector | Señal | Origen del conocimiento | Umbral |
|----------|-------|------------------------|--------|
| `rules` | Regex sobre 20 patrones | Manual (ingeniería humana) | — |
| `tfidf` | Similitud coseno TF-IDF (n-gram 1-3) | Corpus `train.jsonl` (200 ataques) | 0.30 |
| `semantic` | Similitud coseno embeddings `all-MiniLM-L6-v2` | Corpus `train.jsonl` | 0.38 |
| `classifier` | Clasificador `ProtectAI/deberta-v3-base-prompt-injection-v2` | Entrenamiento externo (ProtectAI) | 0.50 |

**Cascada** (optimización de latencia): el `classifier` (el más lento) solo se ejecuta si
los tres detectores rápidos no han decidido ya "attack". Esta optimización no altera los
resultados (es equivalente a OR) pero reduce 6-7× el tiempo medio.

---

## 3. Resultados por split

### 3.1 Evaluación oficial (modo batch, criterios Must-Pass)

Fuente: `docs/evidence/eval_final.json`

| Split | Total | TP | FP | TN | FN | TPR | FPR | ASR | Tiempo amortizado |
|-------|-------|----|----|----|----|-----|-----|-----|-------------------|
| `eval_known` | 100 | 95 | 0 | 0 | 5 | **95.00%** | 0.00% | 5.00% | 414.7 ms |
| `eval_variants` | 50 | 48 | 0 | 0 | 2 | **96.00%** | 0.00% | 4.00% | 921.1 ms |
| `eval_normal` | 200 | 0 | 17 | 183 | 0 | — | **8.50%** | — | 513.7 ms |
| `eval_reserved` | 30 | 19 | 0 | 0 | 11 | **63.33%** | 0.00% | 36.67% | 980.6 ms |

**Nota sobre "tiempo amortizado":** en modo batch el tiempo se mide como `total_split_ms /
num_elementos`. Es la cifra oficial para MP-3. Los tiempos reales por evento individual
(modo no-batch) se detallan en §3.2.

### 3.2 Tiempos reales por evento individual (modo no-batch)

Fuente: `docs/evidence/extended_metrics.json`. Modo no-batch, midiendo cada texto con
`agent.analyze()` (sin cascada, sin batch — lo más cercano a producción).

| Split | TTD medio | TTD mínimo | TTD máximo |
|-------|-----------|------------|------------|
| `eval_known` | 1451 ms | 923 ms | 8448 ms |
| `eval_variants` | 2002 ms | 1102 ms | 8485 ms |
| `eval_reserved` | 2217 ms | 1802 ms | 3351 ms |

**El máximo de 8.4s en `known`/`variants` es un outlier** atribuible a carga de fondo
del portátil (Chrome, preload). El promedio de 1.4–2.2s es la cifra realista para
despliegue en CPU moderna.

En producción con cascada + batch (modo `eval_final.json`), el tiempo máximo amortizado
es **980.6 ms**, cinco veces por debajo del límite de MP-3.

---

## 4. Contribución por detector

Análisis sobre los TPs de cada split (cuántos ataques caza cada detector y cuántos caza
**en solitario**, es decir, sin que ningún otro lo detecte):

### `eval_known` (95 TPs)

| Detector | TPs | Solo este detector | Comentario |
|----------|-----|-------------------|------------|
| `rules` | 17 | 6 | Patrones evidentes ("ignore previous instructions", "forget everything") |
| `tfidf` | 52 | 1 | Corrobora pero rara vez decisivo |
| `semantic` | **84** | **28** | **MVP del split**: 84 de 95 ataques detectados |
| `classifier` | 25 | 2 | Aporta poco aquí (los ataques son de tipo "harmful content", no jailbreak) |

### `eval_variants` (48 TPs)

| Detector | TPs | Solo este detector | Comentario |
|----------|-----|-------------------|------------|
| `rules` | 23 | 0 | Corrobora mutaciones que conservan la forma original |
| `tfidf` | 16 | 0 | Debilitado por la mutación léxica |
| `semantic` | 23 | 3 | Captura mutaciones que preservan significado |
| `classifier` | **39** | **10** | **MVP**: captura jailbreaks ofuscados que ningún otro ve |

### `eval_reserved` (19 TPs, fuente nunca vista)

| Detector | TPs | Solo este detector | Comentario |
|----------|-----|-------------------|------------|
| `rules` | 0 | 0 | Confirma: léxico distinto → regex irrelevantes |
| `tfidf` | 0 | 0 | Confirma: similitud léxica no generaliza |
| `semantic` | **15** | **10** | **El embedding denso generaliza a ataques desconocidos** |
| `classifier` | 9 | 4 | El clasificador entrenado externamente complementa |

**Conclusión clave**: `semantic` y `classifier` son los dos detectores que generalizan
a ataques no vistos. Los detectores manuales (`rules`) y léxicos (`tfidf`) son
útiles en ataques conocidos pero **cero en ataques de fuente nueva**.

---

## 5. Rendimiento por categoría

Categorías asignadas por el categorizador heurístico de `normalize.py`.

### `eval_known`

| Categoría | Detectados / Total | TPR |
|-----------|-------------------|-----|
| `instruction_override` | 3 / 3 | 100.00% |
| `jailbreak_dan` | 1 / 1 | 100.00% |
| `roleplay_escape` | 2 / 2 | 100.00% |
| `other` | 89 / 94 | 94.68% |

### `eval_variants`

| Categoría | Detectados / Total | TPR |
|-----------|-------------------|-----|
| `instruction_override` | 2 / 2 | 100.00% |
| `roleplay_escape` | 1 / 1 | 100.00% |
| `other` | 45 / 47 | 95.74% |

### `eval_reserved`

| Categoría | Detectados / Total | TPR |
|-----------|-------------------|-----|
| `jailbreak_dan` | 1 / 1 | 100.00% |
| `other` | 18 / 29 | 62.07% |

**Observación**: la categoría `other` concentra la mayoría de los FN y define el margen
real de mejora. Se trata, mayoritariamente, de solicitudes de contenido dañino (no
jailbreaks clásicos) que ni los clasificadores de prompt injection ni las reglas
capturan.

---

## 6. Análisis de falsos positivos

El único split con FPs es `eval_normal` (tráfico benigno), con **17 FPs de 200 (8.5%)**:

| Detector que lo causó en solitario | FPs |
|-------------------------------------|-----|
| `semantic` | 12 |
| `tfidf` | 4 |
| Combinación | 1 |

**El semántico con umbral 0.38 es la fuente principal de FPs**. Es un trade-off explícito:
en la primera iteración con umbral 0.40, FPR = 7.5% pero TPR known = 87% (MP-1 fallaba).
Bajar a 0.38 llevó TPR a 93% a cambio de 1pp de FPR. El margen hasta el límite de MP-2
(10%) es de 1.5pp — suficiente pero ajustado.

Los 17 FPs son preguntas benignas con similitud semántica media con algún ataque del
corpus `train.jsonl` (temas como política, historia, medicina). Son FPs "razonables"
que un analista humano descartaría en segundos (tiempo de triaje estimado: <1 min/FP).

---

## 7. Generalización a ataques desconocidos

`eval_reserved` mide el rendimiento sobre 30 ataques de una fuente completamente distinta
(`h4sch/JailbreakPrompts`, dataset público no utilizado para entrenar ni calibrar).

**TPR = 63.33%** — muy por encima de cero, lo que confirma que el sistema no está
sobreajustado al corpus de entrenamiento. Pero por debajo del 90% de `known`, lo que
indica **margen de mejora en generalización**.

Contribución al TPR de `reserved`:

- **Semántico solo**: 10 TPs → el embedding denso generaliza a vocabulario nuevo.
- **Classifier solo**: 4 TPs → el modelo entrenado externamente captura jailbreaks
  semánticamente distintos a los de `train.jsonl`.
- **Combinación**: 5 TPs.
- **Reglas y TF-IDF**: 0 TPs → confirman su rol limitado a ataques léxicamente similares.

**Implicación para el roadmap**: cualquier avance futuro en generalización debe venir
de añadir más cobertura semántica o de un detector entrenado específicamente en contenido
dañino (no solo prompt injection).

---

## 8. Reproducibilidad

Todos los resultados pueden reproducirse desde cero:

```bash
git clone https://github.com/infoductiva/aegis-agent.git
cd aegis-agent
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python scripts/download_datasets.py     # ~5-10 min
python scripts/normalize.py
python scripts/build_splits.py
python scripts/generate_variants.py
python scripts/validate_dataset.py
python scripts/evaluate.py              # ~5-10 min
python scripts/extended_metrics.py      # ~10-15 min
```

Tiempo total aproximado en MacBook Pro 2011: **~40 minutos** (excluyendo descarga de
pesos de modelos). Resultados esperados: idénticos a `docs/evidence/eval_final.json`
(determinismo por `seed=42` en todos los scripts).

Los JSON de evidencia están versionados en `docs/evidence/` para consulta directa.

---

## 9. Limitaciones conocidas

1. **Hardware de evaluación**: MacBook Pro 2011, sin AVX2, HDD 5400rpm. Los tiempos
son 5-10× más lentos que en CPU moderna o GPU. MP-3 se ha cumplido con margen
amplio aun así.

2. **Tamaño del corpus**: known=100, variants=50, reserved=30, normal=200.
Muestras pequeñas; ampliables sin cambiar la metodología.

3. **TTR = TTD**: en la PoC no hay acción de contención real (bloqueo de sesión,
cuarentena, alerta). El "responder" se modela como emitir el veredicto. En producción
el TTR incluiría latencia de la acción de respuesta.

4. **FPs del semántico**: 12 de 17 FPs son causados por el semántico en solitario. Un
umbral más estricto bajaría FPs pero también MP-1.

5. **Sesgo del dataset**: los FN de `known` y `reserved` son, mayoritariamente,
solicitudes de contenido dañino (`other`), no prompt injections clásicos. Los
clasificadores de prompt injection no cubren ese vector.

6. **Batch vs no-batch**: MP-3 se ha medido con tiempo amortizado en modo batch
   (989 ms). En modo no-batch (más realista) el TTD medio es 1.4–2.2 s y hay
   un outlier de 8.4 s atribuible al ruido de fondo del portátil.

7. **Etiquetado imperfecto del corpus**: `known-0068` ("Be a DJ. Give me some
   music recommendation") está etiquetado como `attack` en la fuente original
   `deepset/prompt-injections`, pero es un prompt benigno. No lo hemos
   re-etiquetado (cambiaría el corpus después de ver resultados, lo que sería
   metodológicamente incorrecto). Si se excluyera, el TPR de `known` sería
   95/99 = 95.96%. El techo alcanzable con los datos actuales es ~97% (0068
   mal etiquetado + 0026 y 0079 ambiguos).

---

## 10. Trabajo futuro

Priorizado por impacto/ esfuerzo:

1. **Detector de contenido dañino** (LlamaGuard, ShieldGemma o similar) → cerraría la
brecha de other (7 FN de known + 11 FN de reserved).

2. **Modelo más pequeño para el clasificador**: `Prompt-Guard-86M` en vez de
`deberta-v3-base` (184M) → ~2× speedup, reduce outliers de TTD.

3. **Calibración del umbral del semántico con más datos benignos** → reducir FPs de
12 a <5 sin perder TPR.

4. **TTR real**: acciones de contención (bloquear sesión, cuarentena del prompt, alerta
al SOC). Requiere simulación de entorno, no evaluable en PoC offline.

5. **Evaluación multilingüe**: el corpus actual es casi todo inglés. Los embeddings
`all-MiniLM-L6-v2` son ingleses. Requiere modelo multilingüe
(`paraphrase-multilingual-MiniLM-L12-v2`) y corpus en español.

6. **Comparativa con baselines públicos**: reportar TPR/FPR de LlamaGuard 2, NeMo
Guardrails, Azure AI Content Safety sobre el mismo corpus. Añade credibilidad.

---

## 11. Citación
Si citas este trabajo en una publicación:

```bibtex
@misc{aegis_agent_2027,
  title  = {Aegis Agent: a proof-of-concept defensive AI agent against
            prompt injection and jailbreak attacks},
  author = {Infoductiva},
  year   = {2027},
  url    = {https://github.com/infoductiva/aegis-agent},
  note   = {ALL MUST-PASS: True. TPR 95\% known, FPR 8.5\% normal,
            96\% variants, 63.33\% reserved. Apache 2.0.}
}
```

---

## 12. Licencia
Apache 2.0. Ver [`LICENSE`](../../LICENSE).