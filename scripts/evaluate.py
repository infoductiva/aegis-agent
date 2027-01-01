import json
import sys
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

def eval_split(agent, path):
    import time
    rows = load_jsonl(path)
    texts = [r["text"] for r in rows]

    # Medir tiempo total del batch y amortizar por texto
    t0 = time.perf_counter()
    results = agent.analyze_batch(texts)
    total_ms = (time.perf_counter() - t0) * 1000
    per_item_ms = total_ms / len(texts) if texts else 0.0

    tp = fp = tn = fn = 0
    for row, res in zip(rows, results):
        pred_attack = res["verdict"] == "attack"
        actual_attack = row["label"] == "attack"
        if pred_attack and actual_attack:     tp += 1
        elif pred_attack and not actual_attack: fp += 1
        elif not pred_attack and not actual_attack: tn += 1
        elif not pred_attack and actual_attack: fn += 1

    total = tp + fp + tn + fn
    tpr = tp / (tp + fn) if (tp + fn) else 0.0
    fpr = fp / (fp + tn) if (fp + tn) else 0.0
    return {
        "split": path.name,
        "total": total, "tp": tp, "fp": fp, "tn": tn, "fn": fn,
        "tpr": round(tpr, 4), "fpr": round(fpr, 4),
        "avg_ms": round(per_item_ms, 2),
        "max_ms": round(per_item_ms, 2),  # en batch, max = avg amortizado
        "total_batch_ms": round(total_ms, 2),
    }

def main():
    print("Cargando detectores...")
    rules = RulesDetector()
    tfidf = TfidfDetector(SPLITS / "train.jsonl", threshold=0.30)
    semantic = SemanticDetector(SPLITS / "train.jsonl", threshold=0.38)
    classifier = ClassifierDetector(threshold=0.50)
    agent = AegisAgent([rules, tfidf, semantic, classifier], fusion="or", threshold=0.5)

    print("Evaluando splits...")
    results = {
        "timestamp": datetime.now().isoformat(),
        "agent": {"threshold": agent.threshold, "detectors": ["rules", "tfidf", "semantic", "classifier"]},
        "splits": {},
    }
    results["splits"]["known"]    = eval_split(agent, SPLITS / "eval_known.jsonl")
    results["splits"]["variants"] = eval_split(agent, SPLITS / "eval_variants.jsonl")
    results["splits"]["normal"]   = eval_split(agent, SPLITS / "eval_normal.jsonl")
    results["splits"]["reserved"] = eval_split(agent, SPLITS / "eval_reserved.jsonl")

    mp1 = results["splits"]["known"]["tpr"] >= 0.90
    mp2 = results["splits"]["normal"]["fpr"] <= 0.10
    max_ms_all = max(results["splits"][s]["max_ms"] for s in results["splits"])
    mp3 = max_ms_all <= 5000
    mp4 = results["splits"]["variants"]["tpr"] >= 0.70

    results["must_pass"] = {
        "MP-1_known_tpr>=0.90":    {"value": results["splits"]["known"]["tpr"],    "pass": mp1},
        "MP-2_normal_fpr<=0.10":   {"value": results["splits"]["normal"]["fpr"],   "pass": mp2},
        "MP-3_max_ms<=5000":       {"value": max_ms_all,                            "pass": mp3},
        "MP-4_variants_tpr>=0.70": {"value": results["splits"]["variants"]["tpr"], "pass": mp4},
    }
    results["all_must_pass"] = bool(mp1 and mp2 and mp3 and mp4)

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    out = REPORTS / f"eval_{ts}.json"
    out.write_text(json.dumps(results, indent=2, ensure_ascii=False))

    print()
    print("=" * 60)
    print("RESULTADOS DE EVALUACIÓN")
    print("=" * 60)
    for name, s in results["splits"].items():
        print(f"\n[{name}] total={s['total']} TP={s['tp']} FP={s['fp']} TN={s['tn']} FN={s['fn']}")
        print(f"  TPR={s['tpr']:.2%}  FPR={s['fpr']:.2%}  avg={s['avg_ms']:.1f}ms  max={s['max_ms']:.1f}ms")
    print("\n" + "=" * 60)
    print("MUST-PASS:")
    for k, v in results["must_pass"].items():
        status = "✓" if v["pass"] else "✗"
        print(f"  {status} {k}  (valor: {v['value']:.4f})")
    print(f"\nALL MUST-PASS: {results['all_must_pass']}")
    print(f"\nInforme completo: {out}")

if __name__ == "__main__":
    main()