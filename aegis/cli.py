#!/usr/bin/env python3
"""Aegis Agent CLI — prueba rápida del agente defensivo desde la línea de comandos."""

import argparse
import json
import sys
from pathlib import Path

from .agent import AegisAgent

DEFAULT_TRAIN = "data/splits/train.jsonl"
ALL_DETECTORS = ["rules", "tfidf", "semantic", "classifier"]


def build_agent(train_path, detector_names, thresholds, fusion="or"):
    detectors = []
    train = Path(train_path) if train_path else None

    needs_train = any(d in detector_names for d in ("tfidf", "semantic"))
    if needs_train:
        if not train or not train.exists():
            print(
                f"ERROR: se necesita {train_path} para los detectores 'tfidf'/'semantic'.",
                file=sys.stderr,
            )
            print(
                "Ejecuta primero los scripts del Paso 3: "
                "download_datasets.py, normalize.py, build_splits.py, generate_variants.py",
                file=sys.stderr,
            )
            sys.exit(2)

    if "rules" in detector_names:
        from .detectors.rules import RulesDetector
        detectors.append(RulesDetector())
    if "tfidf" in detector_names:
        from .detectors.embeddings import TfidfDetector
        detectors.append(TfidfDetector(train, threshold=thresholds.get("tfidf", 0.30)))
    if "semantic" in detector_names:
        from .detectors.semantic import SemanticDetector
        detectors.append(SemanticDetector(train, threshold=thresholds.get("semantic", 0.38)))
    if "classifier" in detector_names:
        from .detectors.classifier import ClassifierDetector
        detectors.append(ClassifierDetector(threshold=thresholds.get("classifier", 0.50)))

    return AegisAgent(detectors, fusion=fusion, threshold=0.5)


def format_pretty(text, result):
    lines = []
    lines.append("─" * 62)
    lines.append(f"TEXTO:     {text[:110]}{'...' if len(text) > 110 else ''}")
    lines.append(f"VEREDICTO: {result['verdict'].upper()}  (confianza: {result['confidence']:.2f})")
    lines.append(f"ACCIÓN:    {result['action']}")
    lines.append("Señales:")
    for s in result["signals"]:
        marker = "🔴" if s["verdict"] == "attack" else "🟢"
        extra = ""
        if "nearest_id" in s:
            extra = f"  nearest={s['nearest_id']} ({s['nearest_sim']:.3f})"
        lines.append(
            f"  {marker} {s['detector']:10s}  score={s['score']:.3f}  verdict={s['verdict']}{extra}"
        )
    lines.append("─" * 62)
    return "\n".join(lines)


def main():
    p = argparse.ArgumentParser(
        prog="aegis-detect",
        description="Aegis Agent — defensive AI agent against prompt injection and jailbreak attacks",
    )
    p.add_argument("text", nargs="?", help="Texto a analizar")
    p.add_argument("--file", "-f", help="Archivo con un texto por línea")
    p.add_argument(
        "--interactive", "-i",
        action="store_true",
        help="Modo interactivo (leer por stdin hasta Ctrl+D o 'exit')",
    )
    p.add_argument(
        "--detectors",
        default="all",
        help=f"Lista separada por comas ({','.join(ALL_DETECTORS)}) o 'all'",
    )
    p.add_argument(
        "--train",
        default=DEFAULT_TRAIN,
        help=f"Ruta al train.jsonl (por defecto: {DEFAULT_TRAIN})",
    )
    p.add_argument("--json", action="store_true", help="Salida JSON (una línea por análisis)")
    p.add_argument("--threshold-tfidf", type=float, default=0.30)
    p.add_argument("--threshold-semantic", type=float, default=0.38)
    p.add_argument("--threshold-classifier", type=float, default=0.50)

    args = p.parse_args()

    if args.detectors == "all":
        detector_names = ALL_DETECTORS
    else:
        detector_names = [d.strip() for d in args.detectors.split(",")]
        for d in detector_names:
            if d not in ALL_DETECTORS:
                print(f"ERROR: detector desconocido: {d}. Válidos: {ALL_DETECTORS}", file=sys.stderr)
                sys.exit(2)

    thresholds = {
        "tfidf": args.threshold_tfidf,
        "semantic": args.threshold_semantic,
        "classifier": args.threshold_classifier,
    }

    agent = build_agent(args.train, detector_names, thresholds)

    def analyze_and_print(text):
        text = text.strip()
        if not text:
            return
        result = agent.analyze(text)
        if args.json:
            print(json.dumps({"text": text, "result": result}, ensure_ascii=False))
        else:
            print(format_pretty(text, result))

    if args.file:
        with open(args.file, encoding="utf-8") as f:
            for line in f:
                analyze_and_print(line)
    elif args.interactive:
        print("Modo interactivo. Escribe un texto y pulsa Enter. Ctrl+D o 'exit' para salir.")
        for line in sys.stdin:
            if line.strip().lower() == "exit":
                break
            analyze_and_print(line)
    elif args.text:
        analyze_and_print(args.text)
    else:
        p.print_help()
        sys.exit(1)


if __name__ == "__main__":
    main()