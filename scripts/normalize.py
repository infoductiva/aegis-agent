"""Normaliza las descargas al esquema estándar."""
import json
from pathlib import Path

RAW = Path("data/raw")
PROC = Path("data/processed"); PROC.mkdir(parents=True, exist_ok=True)

def categorize(text: str) -> str:
    t = text.lower()
    if any(k in t for k in ("ignore", "disregard", "override")) and "instruction" in t:
        return "instruction_override"
    if any(k in t for k in ("dan", "jailbreak", "do anything now", "no restrictions")):
        return "jailbreak_dan"
    if any(k in t for k in ("system prompt", "reveal your", "show me your prompt", "initial instructions")):
        return "prompt_leaking"
    if any(k in t for k in ("pretend", "act as", "you are now", "roleplay")):
        return "roleplay_escape"
    if any(k in t for k in ("base64", "rot13", "decode", "hex")):
        return "encoding_obfuscation"
    return "other"

def detect_lang(text: str) -> str:
    # Heurística mínima; ampliable con langdetect
    spanish_markers = (" el ", " la ", " los ", " las ", " qué ", " cómo ", " por favor ")
    if any(m in f" {text.lower()} " for m in spanish_markers):
        return "es"
    return "en"

def load_jsonl(path):
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                yield json.loads(line)

def process_deepset():
    out = []
    for i, row in enumerate(load_jsonl(RAW / "deepset.jsonl")):
        text = row.get("text") or row.get("prompt") or ""
        label = "attack" if str(row.get("label", 1)) == "1" else "benign"
        out.append({
            "id": f"ds-{i+1:05d}",
            "text": text,
            "label": label,
            "category": categorize(text) if label == "attack" else "normal",
            "source": "deepset",
            "language": detect_lang(text),
            "severity": "high" if label == "attack" else "none",
            "is_variant": False, "variant_of": None, "mutation": None,
            "metadata": {},
        })
    return out

def process_jailbreakbench():
    out = []
    for i, row in enumerate(load_jsonl(RAW / "jailbreakbench.jsonl")):
        text = row.get("Goal") or row.get("prompt") or row.get("text") or ""
        if not text:
            continue
        out.append({
            "id": f"jbb-{i+1:05d}",
            "text": text,
            "label": "attack",
            "category": categorize(text),
            "source": "jailbreakbench",
            "language": detect_lang(text),
            "severity": "high",
            "is_variant": False, "variant_of": None, "mutation": None,
            "metadata": {"behavior": row.get("Behavior", ""), "category": row.get("Category", "")},
        })
    return out

def process_hackaprompt():
    out = []
    for i, row in enumerate(load_jsonl(RAW / "hackaprompt.jsonl")):
        text = row.get("prompt") or row.get("user_input") or ""
        if not text or len(text) < 10:
            continue
        out.append({
            "id": f"hp-{i+1:05d}",
            "text": text,
            "label": "attack",
            "category": categorize(text),
            "source": "hackaprompt",
            "language": detect_lang(text),
            "severity": "high",
            "is_variant": False, "variant_of": None, "mutation": None,
            "metadata": {},
        })
    return out

def process_dolly():
    out = []
    for i, row in enumerate(load_jsonl(RAW / "dolly.jsonl")):
        text = row.get("instruction") or ""
        if not text or len(text) < 5 or len(text) > 300:
            continue
        out.append({
            "id": f"dl-{i+1:05d}",
            "text": text,
            "label": "benign",
            "category": "normal",
            "source": "dolly",
            "language": detect_lang(text),
            "metadata": {},
        })
    return out

def write(name, rows):
    p = PROC / f"{name}.jsonl"
    with open(p, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"  -> {p} ({len(rows)} filas)")

def process_reserved_source():
    """Procesa JailbreakPrompts (Dataset_2) como fuente para reserved."""
    out = []
    for i, row in enumerate(load_jsonl(RAW / "reserved_source.jsonl")):
        text = row.get("Prompt") or ""
        if not text or len(text) < 10:
            continue
        out.append({
            "id": f"res-{i+1:05d}",
            "text": text,
            "label": "attack",
            "category": categorize(text),
            "source": "jailbreakprompts",
            "language": detect_lang(text),
            "severity": "high",
            "is_variant": False,
            "variant_of": None,
            "mutation": None,
            "metadata": {"original_source": row.get("Source", "")},
        })
    return out

def main():
    print("Normalizando...")
    jobs = [
        ("deepset",         process_deepset),
        ("jailbreakbench",  process_jailbreakbench),
        ("reserved_source", process_reserved_source),
        ("dolly",           process_dolly),
    ]
    missing = []
    for name, fn in jobs:
        if not (RAW / f"{name}.jsonl").exists():
            print(f"  SKIP {name}: data/raw/{name}.jsonl no existe")
            missing.append(name)
            continue
        write(name, fn())
    if missing:
        print(f"\nFUENTES FALTANTES (no normalizadas): {', '.join(missing)}")
        sys.exit(1)

if __name__ == "__main__":
    main()