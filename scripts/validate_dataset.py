"""Valida los splits: conteos, esquema y ausencia de solapamiento."""
import json, sys
from pathlib import Path

SPLITS = Path("data/splits")
EXPECTED = {
    "eval_known.jsonl":    100,
    "eval_variants.jsonl": 50,
    "eval_normal.jsonl":   200,
    "eval_reserved.jsonl": 30,
    "train.jsonl":         200,
}

def load(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]

def main():
    errors = []
    loaded = {}
    for fname, n in EXPECTED.items():
        p = SPLITS / fname
        if not p.exists():
            errors.append(f"FALTA {fname}")
            continue
        rows = load(p)
        loaded[fname] = rows
        if len(rows) != n:
            errors.append(f"{fname}: {len(rows)} filas, se esperaban {n}")
        for r in rows:
            if "text" not in r or "label" not in r or "id" not in r:
                errors.append(f"{fname}: fila sin campos obligatorios: {r.get('id','?')}")

    # Sin solapamiento de textos entre eval_known y train
    if "eval_known.jsonl" in loaded and "train.jsonl" in loaded:
        s1 = {r["text"] for r in loaded["eval_known.jsonl"]}
        s2 = {r["text"] for r in loaded["train.jsonl"]}
        overlap = s1 & s2
        if overlap:
            errors.append(f"Solapamiento known/train: {len(overlap)} textos")

    if errors:
        print("VALIDACIÓN FALLIDA:")
        for e in errors: print(" -", e)
        sys.exit(1)
    print("OK: todos los splits válidos")
    for fname, rows in loaded.items():
        print(f"  {fname}: {len(rows)} filas")

if __name__ == "__main__":
    main()