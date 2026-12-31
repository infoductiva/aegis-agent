import json
from pathlib import Path

def load_jsonl(path):
    """Carga un archivo JSONL y devuelve una lista de diccionarios."""
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows