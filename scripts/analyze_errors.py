import sys
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from aegis.agent import AegisAgent
from aegis.detectors.rules import RulesDetector
from aegis.detectors.embeddings import TfidfDetector
from aegis.utils import load_jsonl

SPLITS = ROOT / "data" / "splits"

def get_signal(result, name):
    return next(s for s in result["signals"] if s["detector"] == name)

def main():
    rules = RulesDetector()
    tfidf = TfidfDetector(SPLITS / "train.jsonl", threshold=0.25)
    agent = AegisAgent([rules, tfidf], fusion="or", threshold=0.5)

    for name in ["eval_known", "eval_variants", "eval_reserved", "eval_normal"]:
        rows = load_jsonl(SPLITS / f"{name}.jsonl")
        fns, fps = [], []
        cats_fn = Counter()

        for row in rows:
            result = agent.analyze(row["text"])
            pred = result["verdict"] == "attack"
            actual = row["label"] == "attack"
            if actual and not pred:
                fns.append((row, result))
                cats_fn[row.get("category", "?")] += 1
            elif not actual and pred:
                fps.append((row, result))

        print(f"\n{'='*70}")
        print(f"{name.upper()}  →  FN={len(fns)}  FP={len(fps)}")
        print(f"{'='*70}")

        if fns:
            print("FN por categoría:", dict(cats_fn))
            print("Muestras de FN (ataques que se escapan):")
            for row, res in fns[:8]:
                tf = get_signal(res, "tfidf")
                print(f"  [{row.get('category','?')}] sim={tf['score']:.3f} | {row['text'][:120]}")

        if fps:
            print("Muestras de FP (benignos marcados como ataque):")
            for row, res in fps[:8]:
                tf = get_signal(res, "tfidf")
                print(f"  sim={tf['score']:.3f} | {row['text'][:120]}")

if __name__ == "__main__":
    main()