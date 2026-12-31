"""Descarga las fuentes de datos para la PoC de Aegis Agent."""
import json
import sys
from pathlib import Path
from datasets import load_dataset

RAW = Path("data/raw"); RAW.mkdir(parents=True, exist_ok=True)

SOURCES = {
    "deepset":         {"path": "deepset/prompt-injections",       "config": None,        "split": "train",    "limit": None},
    "jailbreakbench":  {"path": "JailbreakBench/JBB-Behaviors",    "config": "behaviors", "split": "harmful",  "limit": None},
    "reserved_source": {"path": "h4sch/JailbreakPrompts",          "config": None,        "split": "Dataset_2","limit": None},
    "dolly":           {"path": "databricks/databricks-dolly-15k", "config": None,        "split": "train",    "limit": 5000},
}

def download(name, cfg):
    out = RAW / f"{name}.jsonl"
    if out.exists() and out.stat().st_size > 0:
        print(f"SKIP  {name}: ya existe ({out.stat().st_size} bytes)")
        return True
    print(f"DESCARGANDO {name}...")
    try:
        ds = load_dataset(cfg["path"], cfg["config"], split=cfg["split"])
        if cfg["limit"] and len(ds) > cfg["limit"]:
            ds = ds.shuffle(seed=42).select(range(cfg["limit"]))
        ds.to_json(str(out), orient="records", lines=True, force_ascii=False)
        print(f"  -> {out} ({len(ds)} filas)")
        return True
    except Exception as e:
        print(f"  ERROR {name}: {type(e).__name__}: {e}")
        if out.exists():
            out.unlink()
        return False

def main():
    failed = []
    for name, cfg in SOURCES.items():
        if not download(name, cfg):
            failed.append(name)
    if failed:
        print(f"\nFUENTES FALLIDAS: {', '.join(failed)}")
        sys.exit(1)
    print("\nTodas las fuentes descargadas correctamente.")

if __name__ == "__main__":
    main()