from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from .base import Detector
from ..utils import load_jsonl

class TfidfDetector(Detector):
    def __init__(self, train_path, threshold=0.25, ngram_range=(1, 3)):
        self.threshold = threshold
        self.train_rows = load_jsonl(train_path)
        self.train_texts = [r["text"] for r in self.train_rows]
        self.train_ids = [r["id"] for r in self.train_rows]
        self.vectorizer = TfidfVectorizer(ngram_range=ngram_range, max_features=20000)
        self.train_vecs = self.vectorizer.fit_transform(self.train_texts)

    def detect(self, text):
        vec = self.vectorizer.transform([text])
        sims = cosine_similarity(vec, self.train_vecs)[0]
        max_sim = float(sims.max())
        idx = int(sims.argmax())
        return {
            "detector": "tfidf",
            "score": max_sim,
            "verdict": "attack" if max_sim >= self.threshold else "benign",
            "nearest_id": self.train_ids[idx],
            "nearest_sim": max_sim,
        }