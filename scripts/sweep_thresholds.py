import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from aegis.agent import AegisAgent
from aegis.detectors.rules import RulesDetector
from aegis.detectors.embeddings import TfidfDetector
from aegis.utils import load_jsonl

SPLITS = ROOT / "data" / "splits"

def quick_eval(agent, rows):
    tp = fp = tn = fn = 0
    for row in rows:
        pred = agent.analyze(row["text"])["verdict"] == "attack"
        actual = row["label"] == "attack"
        if pred and actual:         tp += 1
        elif pred and not actual:   fp += 1
        elif not pred and not actual: tn += 1
        else:                       fn += 1
    tpr = tp / (tp + fn) if (tp + fn) else 0.0
    fpr = fp / (fp + tn) if (fp + tn) else 0.0
    return tpr, fpr

def main():
    known    = load_jsonl(SPLITS / "eval_known.jsonl")
    variants = load_jsonl(SPLITS / "eval_variants.jsonl")
    normal   = load_jsonl(SPLITS / "eval_normal.jsonl")
    reserved = load_jsonl(SPLITS / "eval_reserved.jsonl")

    rules = RulesDetector()

    print(f"{'thr':>6} {'known_TPR':>10} {'var_TPR':>10} {'res_TPR':>10} {'norm_FPR':>10}")
    print("-" * 50)
    for thr in [0.20, 0.25, 0.30, 0.35, 0.40, 0.45, 0.50, 0.60]:
        tfidf = TfidfDetector(SPLITS / "train.jsonl", threshold=thr)
        agent = AegisAgent([rules, tfidf], fusion="or", threshold=0.5)
        k, _ = quick_eval(agent, known)
        v, _ = quick_eval(agent, variants)
        _, n = quick_eval(agent, normal)
        r, _ = quick_eval(agent, reserved)
        print(f"{thr:>6.2f} {k:>9.2%} {v:>9.2%} {r:>9.2%} {n:>9.2%}")

if __name__ == "__main__":
    main()