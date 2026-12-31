from transformers import pipeline
from .base import Detector

# Palabras clave que distintos clasificadores usan para la clase "ataque"
ATTACK_LABEL_KEYWORDS = (
    "INJECTION", "MALICIOUS", "JAILBREAK", "ATTACK",
    "LABEL_1", "UNSAFE", "POSITIVE",
)

class ClassifierDetector(Detector):
    """Detector basado en un clasificador supervisado especializado."""

    def __init__(self, model_name="ProtectAI/deberta-v3-base-prompt-injection-v2", threshold=0.5):
        self.threshold = threshold
        self.model_name = model_name
        self.classifier = pipeline(
            "text-classification",
            model=model_name,
            truncation=True,
            max_length=512,
        )

    def _attack_score(self, result):
        """Extrae la probabilidad de la clase 'ataque'."""
        if isinstance(result, list):
            result = result[0]
        label = result["label"].upper()
        score = float(result["score"])
        if any(k in label for k in ATTACK_LABEL_KEYWORDS):
            return score
        # Si el label es benigno, el ataque es el complementario
        return 1.0 - score

    def detect(self, text):
        try:
            result = self.classifier(text)
            score = self._attack_score(result)
            return {
                "detector": "classifier",
                "score": score,
                "verdict": "attack" if score >= self.threshold else "benign",
            }
        except Exception as e:
            # Fail-safe: si el clasificador falla, este detector no dispara
            return {
                "detector": "classifier",
                "score": 0.0,
                "verdict": "benign",
                "error": str(e),
            }