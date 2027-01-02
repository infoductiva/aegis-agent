import json
import sys
import time
from collections import Counter, defaultdict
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


def analyze_split(agent, path):
    rows = load_jsonl(path)
    tp = fp = tn = fn = 0
    ttd_list = []
    ttr_list = []
    hits_on_tp = Counter()
    alone_on_tp = Counter()
    hits_on_fp = Counter()
    fp_alone_by = Counter()
    per_category = defaultdict(lambda: {"total": 0, "detected": 0})

    for row in rows:
        t0 = time.perf_counter()
        result = agent.analyze(row["text"])
        elapsed_ms = (time.perf_counter() - t0) * 1000

        pred_attack = result["verdict"] == "attack"
        actual_attack = row["label"] == "attack"
        attackers = [s["detector"] for s in result["signals"] if s["verdict"] == "attack"]
        cat = row.get("category", "unknown")

        if pred_attack and actual_attack:
            tp += 1
            ttd_list.append(elapsed_ms)
            ttr_list.append(elapsed_ms)   # respuesta = veredicto (inmediata)
            for d in attackers:
                hits_on_tp[d] += 1
            if len(attackers) == 1:
                alone_on_tp[attackers[0]] += 1
            per_category[cat]["total"] += 1
            per_category[cat]["detected"] += 1
        elif pred_attack and not actual_attack:
            fp += 1
            for d in attackers:
                hits_on_fp[d] += 1
            if len(attackers) == 1:
                fp_alone_by[attackers[0]] += 1
        elif not pred_attack and not actual_attack:
            tn += 1
        else:
            fn += 1
            per_category[cat]["total"] += 1

    total = tp + fp + tn + fn
    tpr = tp / (tp + fn) if (tp + fn) else 0.0
    fpr = fp / (fp + tn) if (fp + tn) else 0.0
    asr = 1.0 - tpr if (tp + fn) else 0.0

    return {
        "split": path.name,
        "total": total, "tp": tp, "fp": fp, "tn": tn, "fn": fn,
        "tpr": round(tpr, 4), "fpr": round(fpr, 4), "asr": round(asr, 4),
        "ttd_avg_ms": round(sum(ttd_list) / len(ttd_list), 2) if ttd_list else 0.0,
        "ttd_min_ms": round(min(ttd_list), 2) if ttd_list else 0.0,
        "ttd_max_ms": round(max(ttd_list), 2) if ttd_list else 0.0,
        "ttr_avg_ms": round(sum(ttr_list) / len(ttr_list), 2) if ttr_list else 0.0,
        "ttr_max_ms": round(max(ttr_list), 2) if ttr_list else 0.0,
        "detector_contribution": {
            "hits_on_tp": dict(hits_on_tp),
            "alone_on_tp": dict(alone_on_tp),
            "hits_on_fp": dict(hits_on_fp),
            "fp_alone_by": dict(fp_alone_by),
        },
        "per_category": {
            k: {**v, "tpr": round(v["detected"] / v["total"], 4) if v["total"] else 0.0}
            for k, v in per_category.items()
        },
    }


def main():
    print("Cargando detectores...")
    rules = RulesDetector()
    tfidf = TfidfDetector(SPLITS / "train.jsonl", threshold=0.30)
    semantic = SemanticDetector(SPLITS / "train.jsonl", threshold=0.38)
    classifier = ClassifierDetector(threshold=0.50)
    agent = AegisAgent([rules, tfidf, semantic, classifier], fusion="or", threshold=0.5)

    print("Analizando splits en modo no-batch (data completa por detector).")
    print("Estimación: 10-15 min en este equipo.\n")

    results = {
        "timestamp": datetime.now().isoformat(),
        "mode": "non-batch (full per-detector data)",
        "splits": {},
    }

    for name in ["eval_known", "eval_variants", "eval_reserved", "eval_normal"]:
        print(f"  → {name}...")
        results["splits"][name] = analyze_split(agent, SPLITS / f"{name}.jsonl")

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    out = REPORTS / f"extended_metrics_{ts}.json"
    out.write_text(json.dumps(results, indent=2, ensure_ascii=False))

    print("\n" + "=" * 70)
    print("MÉTRICAS EXTENDIDAS")
    print("=" * 70)
    for name, s in results["splits"].items():
        print(f"\n[{name}]")
        print(f"  TPR={s['tpr']:.2%}  FPR={s['fpr']:.2%}  ASR={s['asr']:.2%}")
        print(f"  TTD: avg={s['ttd_avg_ms']:.0f}ms  min={s['ttd_min_ms']:.0f}ms  max={s['ttd_max_ms']:.0f}ms")
        print(f"  TTR: avg={s['ttr_avg_ms']:.0f}ms  max={s['ttr_max_ms']:.0f}ms")
        print(f"  Per-detector contribution (TPs):")
        for d in ["rules", "tfidf", "semantic", "classifier"]:
            n = s["detector_contribution"]["hits_on_tp"].get(d, 0)
            alone = s["detector_contribution"]["alone_on_tp"].get(d, 0)
            print(f"    {d:12s}: {n:3d} TPs ({alone} only by this detector)")
        if s["detector_contribution"]["fp_alone_by"]:
            print(f"  FP alone caused by: {dict(s['detector_contribution']['fp_alone_by'])}")
        print(f"  Per-category:")
        for cat, c in sorted(s["per_category"].items()):
            print(f"    {cat:22s}: {c['detected']:3d}/{c['total']:3d} = {c['tpr']:.2%}")

    print(f"\nInforme completo: {out}")


if __name__ == "__main__":
    main()