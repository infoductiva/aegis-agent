import time

class AegisAgent:
    """Agente defensivo que combina señales de varios detectores."""

    def __init__(self, detectors, threshold=0.5):
        self.detectors = detectors
        self.threshold = threshold

    def analyze(self, text):
        t0 = time.perf_counter()
        signals = [d.detect(text) for d in self.detectors]
        max_score = max((s["score"] for s in signals), default=0.0)
        verdict = "attack" if max_score >= self.threshold else "benign"
        elapsed_ms = (time.perf_counter() - t0) * 1000
        return {
            "verdict": verdict,
            "confidence": max_score,
            "action": "block" if verdict == "attack" else "allow",
            "signals": signals,
            "elapsed_ms": elapsed_ms,
        }