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
        """Analiza una lista de textos, usando detect_batch cuando esté disponible.
        Devuelve una lista de resultados en el mismo orden que texts."""
        import time as _time

        # Por detector: señales para todos los textos
        per_detector = []
        for d in self.detectors:
            if hasattr(d, "detect_batch"):
                per_detector.append(d.detect_batch(texts))
            else:
                per_detector.append([d.detect(t) for t in texts])

        n = len(texts)
        out = []
        for i in range(n):
            signals = [per_detector[k][i] for k in range(len(self.detectors))]
            if self.fusion == "or":
                verdict = "attack" if any(s["verdict"] == "attack" for s in signals) else "benign"
            else:
                max_score = max((s["score"] for s in signals), default=0.0)
                verdict = "attack" if max_score >= self.threshold else "benign"
            max_score = max((s["score"] for s in signals), default=0.0)
            out.append({
                "verdict": verdict,
                "confidence": max_score,
                "action": "block" if verdict == "attack" else "allow",
                "signals": signals,
                # El tiempo se mide a nivel de batch en eval_split, no aquí
                "elapsed_ms": None,
            })
        return out