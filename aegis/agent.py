import time

class AegisAgent:
    """Agente defensivo que combina señales de varios detectores."""

    def __init__(self, detectors, fusion="or", threshold=0.5):
        self.detectors = detectors
        self.fusion = fusion
        self.threshold = threshold

    def analyze(self, text):
        t0 = time.perf_counter()
        signals = [d.detect(text) for d in self.detectors]

        if self.fusion == "or":
            verdict = "attack" if any(s["verdict"] == "attack" for s in signals) else "benign"
        elif self.fusion == "max":
            max_score = max((s["score"] for s in signals), default=0.0)
            verdict = "attack" if max_score >= self.threshold else "benign"
        else:
            raise ValueError(f"Unknown fusion mode: {self.fusion}")

        max_score = max((s["score"] for s in signals), default=0.0)
        elapsed_ms = (time.perf_counter() - t0) * 1000
        return {
            "verdict": verdict,
            "confidence": max_score,
            "action": "block" if verdict == "attack" else "allow",
            "signals": signals,
            "elapsed_ms": elapsed_ms,
        }

    def analyze_batch(self, texts):
        """Cascada: detectores rápidos primero; classifier solo si es necesario.
        Equivalente a OR en el veredicto final, pero más rápido."""
        n = len(texts)

        # Orden: rápidos primero, classifier (el más caro) al final
        fast_detectors = [d for d in self.detectors if not getattr(d, "is_slow", False)]
        slow_detectors = [d for d in self.detectors if getattr(d, "is_slow", False)]

        # 1. Correr detectores rápidos sobre todos los textos
        fast_signals_per_text = [[] for _ in range(n)]
        for d in fast_detectors:
            if hasattr(d, "detect_batch"):
                sigs = d.detect_batch(texts)
            else:
                sigs = [d.detect(t) for t in texts]
            for i in range(n):
                fast_signals_per_text[i].append(sigs[i])

        # 2. Determinar cuáles necesitan pasar por el classifier
        need_slow = []
        for i in range(n):
            if self.fusion == "or":
                already_attack = any(s["verdict"] == "attack" for s in fast_signals_per_text[i])
            else:
                max_fast = max((s["score"] for s in fast_signals_per_text[i]), default=0.0)
                already_attack = max_fast >= self.threshold
            need_slow.append(not already_attack)

        # 3. Correr detectores lentos solo sobre los textos que aún no se han decidido
        indices_to_run = [i for i, need in enumerate(need_slow) if need]
        slow_signals_by_index = {}
        if indices_to_run and slow_detectors:
            sub_texts = [texts[i] for i in indices_to_run]
            for d in slow_detectors:
                if hasattr(d, "detect_batch"):
                    sub_sigs = d.detect_batch(sub_texts)
                else:
                    sub_sigs = [d.detect(t) for t in sub_texts]
                for j, i in enumerate(indices_to_run):
                    slow_signals_by_index.setdefault(i, []).append(sub_sigs[j])

        # 4. Construir resultados finales
        out = []
        for i in range(n):
            signals = list(fast_signals_per_text[i])
            signals.extend(slow_signals_by_index.get(i, []))

            if self.fusion == "or":
                verdict = "attack" if any(s["verdict"] == "attack" for s in signals) else "benign"
            else:
                max_score = max((s["score"] for s in signals), default=0.0)
                verdict = "attack" if max_score >= self.threshold else "benign"

            out.append({
                "verdict": verdict,
                "confidence": max((s["score"] for s in signals), default=0.0),
                "action": "block" if verdict == "attack" else "allow",
                "signals": signals,
                "elapsed_ms": None,
                "classifier_skipped": need_slow[i] is False,
            })
        return out