import json
from pathlib import Path
from typing import List, Dict, Any
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from app.config import KB_PATH

class KnowledgeRetriever:
    """Simple, explainable TF-IDF baseline retriever."""
    def __init__(self, path: Path = KB_PATH):
        self.path = path
        self.documents: List[Dict[str, Any]] = []
        self.vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
        self.matrix = None
        self.load()

    def load(self):
        with open(self.path, "r", encoding="utf-8") as f:
            self.documents = json.load(f)
        corpus = [f"{d['title']} {d['category']} {d['content']}" for d in self.documents]
        self.matrix = self.vectorizer.fit_transform(corpus)

    def search(self, query: str, top_k: int = 3) -> List[Dict[str, Any]]:
        if not query.strip():
            return []
        q = self.vectorizer.transform([query])
        scores = cosine_similarity(q, self.matrix).ravel()
        indices = scores.argsort()[::-1][:max(1, top_k)]
        results = []
        for i in indices:
            score = float(scores[i])
            if score <= 0:
                continue
            doc = dict(self.documents[int(i)])
            doc["score"] = round(score, 4)
            results.append(doc)
        return results
