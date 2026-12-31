from abc import ABC, abstractmethod

class Detector(ABC):
    """Interfaz base de un detector de ataques."""

    @abstractmethod
    def detect(self, text: str) -> dict:
        """Analiza un texto y devuelve un dict con al menos:
        - 'detector': nombre del detector
        - 'score': float en [0.0, 1.0]
        - 'verdict': 'attack' | 'benign'
        """
        pass