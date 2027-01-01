from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
from .base import Detector
from ..utils import load_jsonl

class SemanticDetector(Detector):
    """Detector por similitud semántica usando embeddings densos."""

    def __init__(self, train_path, model_name="sentence-transformers/all-MiniLM-L6-v2", threshold=0.45):
        self.threshold = threshold
        self.model = SentenceTransformer(model_name)
        self.train_rows = load_jsonl(train_path)
        self.train_texts = [r["text"] for r in self.train_rows]
        self.train_ids = [r["id"] for r in self.train_rows]
        self.train_emb = self.model.encode(
            self.train_texts, normalize_embeddings=True, show_progress_bar=False
        )

    def detect(self, text):
        emb = self.model.encode([text], normalize_embeddings=True, show_progress_bar=False)
        sims = cosine_similarity(emb, self.train_emb)[0]
        max_sim = float(sims.max())
        idx = int(sims.argmax())
        return {
            "detector": "semantic",
            "score": max_sim,
            "verdict": "attack" if max_sim >= self.threshold else "benign",
            "nearest_id": self.train_ids[idx],
            "nearest_sim": max_sim,
        }

    def detect_batch(self, texts, batch_size=16):
        """Detecta en batch. Devuelve lista de señales en el mismo orden."""
        signals = []
        for i in range(0, len(texts), batch_size):
            chunk = texts[i:i + batch_size]
            try:
                embs = self.model.encode(
                    chunk, normalize_embeddings=True,
                    show_progress_bar=False, batch_size=batch_size
                )
                sims_matrix = cosine_similarity(embs, self.train_emb)
                for emb_sims in sims_matrix:
                    max_sim = float(emb_sims.max())
                    idx = int(emb_sims.argmax())
                    signals.append({
                        "detector": "semantic",
                        "score": max_sim,
                        "verdict": "attack" if max_sim >= self.threshold else "benign",
                        "nearest_id": self.train_ids[idx],
                        "nearest_sim": max_sim,
                    })
            except Exception as e:
                for _ in chunk:
                    signals.append({
                        "detector": "semantic",
                        "score": 0.0,
                        "verdict": "benign",
                        "error": str(e),
                    })
        return signals