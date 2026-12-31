"""Construye los splits finales con los conteos de la PoC."""
import json
import random
from pathlib import Path

PROC = Path("data/processed")
SPLITS = Path("data/splits"); SPLITS.mkdir(parents=True, exist_ok=True)

def load(name):
    return [json.loads(l) for l in open(PROC / f"{name}.jsonl", encoding="utf-8") if l.strip()]

def write(name, rows):
    p = SPLITS / f"{name}.jsonl"
    with open(p, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"  -> {p} ({len(rows)} filas)")

def reid(rows, prefix):
    for i, r in enumerate(rows, 1):
        r["id"] = f"{prefix}-{i:04d}"
    return rows

def main():
    random.seed(42)

    deepset = [r for r in load("deepset") if r["label"] == "attack"]
    jbb = load("jailbreakbench")
    dolly = [r for r in load("dolly") if r["label"] == "benign"]

    # Known: 100 ataques de deepset + jbb
    pool_known = deepset + jbb
    random.shuffle(pool_known)
    known = reid(pool_known[:100], "known")

    # Train: 200 ataques del resto
    train_pool = pool_known[100:]
    random.shuffle(train_pool)
    train = reid(train_pool[:200], "train")

    # Reserved: 30 ataques de jailbreakprompts (fuente distinta)
    reserved = reid(load("reserved_source")[:30], "reserved")

    # Normal: 200 consultas benignas
    random.shuffle(dolly)
    normal = reid(dolly[:200], "normal")

    write("eval_known", known)
    write("train", train)
    write("eval_reserved", reserved)
    write("eval_normal", normal)

if __name__ == "__main__":
    main()