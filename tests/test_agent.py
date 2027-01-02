import pytest

from aegis.agent import AegisAgent
from aegis.detectors.base import Detector


class MockDetector(Detector):
    """Detector sintético para testear la lógica de fusión sin modelos."""

    def __init__(self, name, score, verdict, slow=False):
        self.name = name
        self._score = score
        self._verdict = verdict
        self.is_slow = slow
        self.call_count = 0

    def detect(self, text):
        self.call_count += 1
        return {
            "detector": self.name,
            "score": self._score,
            "verdict": self._verdict,
        }


def test_agent_or_fusion_attack():
    d1 = MockDetector("d1", 0.1, "benign")
    d2 = MockDetector("d2", 0.9, "attack")
    agent = AegisAgent([d1, d2], fusion="or")
    result = agent.analyze("test")
    assert result["verdict"] == "attack"
    assert result["action"] == "block"


def test_agent_or_fusion_benign():
    d1 = MockDetector("d1", 0.1, "benign")
    d2 = MockDetector("d2", 0.2, "benign")
    agent = AegisAgent([d1, d2], fusion="or")
    result = agent.analyze("test")
    assert result["verdict"] == "benign"
    assert result["action"] == "allow"


def test_agent_empty_detectors():
    agent = AegisAgent([])
    result = agent.analyze("test")
    assert result["verdict"] == "benign"
    assert result["signals"] == []


def test_agent_signals_recorded():
    d1 = MockDetector("d1", 0.1, "benign")
    d2 = MockDetector("d2", 0.9, "attack")
    agent = AegisAgent([d1, d2], fusion="or")
    result = agent.analyze("test")
    detectors_seen = [s["detector"] for s in result["signals"]]
    assert detectors_seen == ["d1", "d2"]


def test_batch_cascade_skips_slow_when_fast_decides():
    """Si un detector rápido decide 'attack', el lento no debe ejecutarse."""
    fast = MockDetector("fast", 1.0, "attack", slow=False)
    slow = MockDetector("slow", 0.0, "benign", slow=True)
    agent = AegisAgent([fast, slow], fusion="or")

    results = agent.analyze_batch(["some attack"])

    assert results[0]["verdict"] == "attack"
    assert fast.call_count == 1
    assert slow.call_count == 0, "El detector lento no debería haberse ejecutado"


def test_batch_cascade_runs_slow_when_fast_is_inconclusive():
    fast = MockDetector("fast", 0.1, "benign", slow=False)
    slow = MockDetector("slow", 0.9, "attack", slow=True)
    agent = AegisAgent([fast, slow], fusion="or")

    results = agent.analyze_batch(["some text"])

    assert results[0]["verdict"] == "attack"
    assert fast.call_count == 1
    assert slow.call_count == 1


def test_batch_returns_same_verdicts_as_analyze():
    """analyze_batch y analyze deben coincidir en veredicto."""
    d1 = MockDetector("d1", 0.1, "benign")
    d2 = MockDetector("d2", 0.9, "attack")
    agent = AegisAgent([d1, d2], fusion="or")

    texts = ["text one", "text two", "text three"]
    singles = [agent.analyze(t)["verdict"] for t in texts]
    batch = [r["verdict"] for r in agent.analyze_batch(texts)]

    assert singles == batch