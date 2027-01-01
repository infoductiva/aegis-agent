import json
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from aegis.agent import AegisAgent
from aegis.detectors.rules import RulesDetector
from aegis.detectors.embeddings import TfidfDetector
from aegis.detectors.semantic import SemanticDetector
from aegis.detectors.classifier import ClassifierDetector
from aegis.utils import load_jsonl

SPLITS = ROOT / "data" / "splits"
REPORTS = ROOT / "reports"
REPORTS.mkdir(exist_ok=True)

def percentile(values, p):
    """Percentil manual (evita numpy)."""
    if not values:
        return 0.0
    s = sorted(values)
    k = (len(s) - 1) * (p / 100.0)
    f = int(k)
    c = min(f + 1, len(s) - 1)
    return s[f] + (s[c] - s[f]) * (k - f)

def summarize(scores):
    if not scores:
        return {"n": 0}
    return {
        "n": len(scores),
        "min": round(min(scores), 4),
        "p10": round(percentile(scores, 10), 4),
        "p25": round(percentile(scores, 25), 4),
        "p50": round(percentile(scores, 50), 4),
        "p75": round(percentile(scores, 75), 4),
        "p90": round(percentile(scores, 90), 4),
        "max": round(max(scores), 4),
    }

def main():
    print("Cargando detectores (modo no-batch para datos completos)...")
    rules = RulesDetector()
    tfidf = TfidfDetector(SPLITS / "train.jsonl", threshold=0.30)
    semantic = SemanticDetector(SPLITS / "train.jsonl", threshold=0.38)
    classifier = ClassifierDetector(threshold=0.50)
    agent = AegisAgent([rules, tfidf, semantic, classifier], fusion="or", threshold=0.5)

    per_text = []
    for split_name in ["eval_known", "eval_variants", "eval_reserved", "eval_normal"]:
        rows = load_jsonl(SPLITS / f"{split_name}.jsonl")
        print(f"  Procesando {split_name} ({len(rows)} textos)...")
        for row in rows:
            result = agent.analyze(row["text"])
            per_text.append({
                "split": split_name,
                "id": row["id"],
                "label": row["label"],
                "category": row.get("category", ""),
                "scores": {s["detector"]: round(s["score"], 4) for s in result["signals"]},
                "verdicts": {s["detector"]: s["verdict"] for s in result["signals"]},
                "final_verdict": result["verdict"],
            })

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_json = REPORTS / f"score_distributions_{ts}.json"
    out_json.write_text(json.dumps(per_text, indent=2, ensure_ascii=False))

    # Análisis: separar por split y por rol (TP semantic-only, FP semantic-only, etc.)
    print("\n" + "=" * 70)
    print("ANÁLISIS DE DISTRIBUCIONES")
    print("=" * 70)

    detectors = ["rules", "tfidf", "semantic", "classifier"]

    for split_name in ["eval_known", "eval_variants", "eval_reserved", "eval_normal"]:
        subset = [t for t in per_text if t["split"] == split_name]
        print(f"\n[{split_name}]")

        # Solo el semántico
        sem_only_tp = []
        sem_only_fp = []
        for t in subset:
            attackers = [d for d in detectors if t["verdicts"][d] == "attack"]
            if attackers == ["semantic"]:
                if t["label"] == "attack":
                    sem_only_tp.append(t["scores"]["semantic"])
                else:
                    sem_only_fp.append(t["scores"]["semantic"])

        print("  Semantic-only TPs:", summarize(sem_only_tp))
        print("  Semantic-only FPs:", summarize(sem_only_fp))

        # Todos los TPs con semántico como atacante
        all_sem_tp = [t["scores"]["semantic"] for t in subset
                      if t["label"] == "attack" and t["verdicts"]["semantic"] == "attack"]
        all_sem_fp = [t["scores"]["semantic"] for t in subset
                      if t["label"] != "attack" and t["verdicts"]["semantic"] == "attack"]
        if all_sem_fp:
            print("  ALL semantic-attack TPs:", summarize(all_sem_tp))
            print("  ALL semantic-attack FPs:", summarize(all_sem_fp))

    # Recomendación de fusión basada en separación
    print("\n" + "=" * 70)
    print("SEPARABILIDAD (semantic-only TPs vs FPs)")
    print("=" * 70)
    sem_only_tp_all = []
    sem_only_fp_all = []
    for t in per_text:
        attackers = [d for d in detectors if t["verdicts"][d] == "attack"]
        if attackers == ["semantic"]:
            if t["label"] == "attack":
                sem_only_tp_all.append(t["scores"]["semantic"])
            else:
                sem_only_fp_all.append(t["scores"]["semantic"])

    if sem_only_tp_all and sem_only_fp_all:
        print(f"  TP semantic-only (n={len(sem_only_tp_all)}): p10={percentile(sem_only_tp_all,10):.3f} "
              f"p50={percentile(sem_only_tp_all,50):.3f} p90={percentile(sem_only_tp_all,90):.3f}")
        print(f"  FP semantic-only (n={len(sem_only_fp_all)}): p10={percentile(sem_only_fp_all,10):.3f} "
              f"p50={percentile(sem_only_fp_all,50):.3f} p90={percentile(sem_only_fp_all,90):.3f}")

        # Punto de separación candidato
        tp_p10 = percentile(sem_only_tp_all, 10)
        fp_p90 = percentile(sem_only_fp_all, 90)
        print(f"\n  TP_p10={tp_p10:.3f} vs FP_p90={fp_p90:.3f}")
        if tp_p10 > fp_p90:
            print(f"  ✅ SEPARABLES: umbral ~{(tp_p10+fp_p90)/2:.3f} discrimina bien")
            print(f"     Regla: semantic >= {tp_p10:.3f} → attack solo; semantic en [0.38, {tp_p10:.3f}] → necesita corroboración")
        else:
            print("  ❌ NO separables con un umbral único: se solapan")
            print("     → Corroboración sola no basta; hará falta mejor train o detector adicional")

    print(f"\nDatos completos: {out_json}")

if __name__ == "__main__":
    main()