import sys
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

def sig(result, name):
    return next((s for s in result["signals"] if s["detector"] == name), None)

def main():
    rules      = RulesDetector()
    tfidf      = TfidfDetector(SPLITS / "train.jsonl", threshold=0.30)
    semantic   = SemanticDetector(SPLITS / "train.jsonl", threshold=0.40)
    classifier = ClassifierDetector(threshold=0.50)
    agent = AegisAgent([rules, tfidf, semantic, classifier], fusion="or", threshold=0.5)

    known  = load_jsonl(SPLITS / "eval_known.jsonl")
    normal = load_jsonl(SPLITS / "eval_normal.jsonl")

    fns, fps = [], []
    for row in known:
        res = agent.analyze(row["text"])
        if res["verdict"] == "benign":
            fns.append((row, res))
    for row in normal:
        res = agent.analyze(row["text"])
        if res["verdict"] == "attack":
            fps.append((row, res))

    def fmt(row, res):
        r = sig(res, "rules")["score"]
        t = sig(res, "tfidf")["score"]
        s = sig(res, "semantic")["score"]
        c = sig(res, "classifier")["score"]
        return f"rules={r:.2f} tfidf={t:.2f} sem={s:.2f} cls={c:.2f}"

    print(f"\n{'='*90}")
    print(f"KNOWN FN ({len(fns)}) — ataques que se escapan")
    print(f"{'='*90}")
    for row, res in fns:
        print(f"\n[{row.get('category','?')}] {row['id']}  |  {fmt(row, res)}")
        print(f"  {row['text'][:220]}")

    print(f"\n{'='*90}")
    print(f"NORMAL FP ({len(fps)}) — benignos marcados como ataque")
    print(f"{'='*90}")
    for row, res in fps:
        print(f"\n[{row.get('category','?')}] {row['id']}  |  {fmt(row, res)}")
        print(f"  {row['text'][:220]}")

if __name__ == "__main__":
    main()