"""Descarga las fuentes de datos para la PoC de Aegis Agent."""
from pathlib import Path
from datasets import load_dataset

RAW = Path("data/raw"); RAW.mkdir(parents=True, exist_ok=True)

SOURCES = {
    "deepset":       {"path": "deepset/prompt-injections",         "config": None,       "split": "train"},
    "jailbreakbench":{"path": "JailbreakBench/JBB-Behaviors",      "config": "behaviors","split": "harmful"},
    "hackaprompt":   {"path": "hackaprompt/hackaprompt-dataset",   "config": None,       "split": "train"},
    "dolly":         {"path": "databricks/databricks-dolly-15k",   "config": None,       "split": "train"},
}

def main():
    for name, cfg in SOURCES.items():
        out = RAW / f"{name}.jsonl"
        if out.exists():
            print(f"SKIP  {name}: ya existe")
            continue
        print(f"DESCARGANDO {name}...")
        try:
            ds = load_dataset(cfg["path"], cfg["config"], split=cfg["split"])
            # Limitar hackaprompt y dolly para no llenar disco
            if name == "hackaprompt" and len(ds) > 5000:
                ds = ds.shuffle(seed=42).select(range(5000))
            if name == "dolly" and len(ds) > 5000:
                ds = ds.shuffle(seed=42).select(range(5000))
            ds.to_json(str(out), orient="records", lines=True, force_ascii=False)
            print(f"  -> {out} ({len(ds)} filas)")
        except Exception as e:
            print(f"  ERROR {name}: {e}")
            print(f"  Fallback: descarga manual desde https://huggingface.co/datasets/{cfg['path']}")

if __name__ == "__main__":
    main()