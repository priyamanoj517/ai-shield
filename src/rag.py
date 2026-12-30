
"""RAG retrieval over simulated college policy documents.

Retrieval method (honest label): TF-IDF vector retrieval with cosine
similarity over policy chunks. The retriever interface is pluggable so an
embedding model (e.g. sentence-transformers + FAISS/ChromaDB) can replace
TF-IDF without changing callers.
"""
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

POLICIES_DIR = Path(__file__).resolve().parents[1] / "data" / "policies"

def _chunks():
    chunks = []
    for path in sorted(POLICIES_DIR.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        for para in text.split("\n\n"):
            para = para.strip()
            if len(para) > 40:
                chunks.append({"doc": path.name, "text": para.replace("\n", " ")})
    return chunks

class PolicyRetriever:
    def __init__(self):
        self.chunks = _chunks()
        self.vectorizer = TfidfVectorizer(ngram_range=(1, 2))
        self.matrix = self.vectorizer.fit_transform([c["text"] for c in self.chunks])

    def retrieve(self, query, top_k=3):
        q = self.vectorizer.transform([query])
        scores = cosine_similarity(q, self.matrix)[0]
        ranked = sorted(range(len(self.chunks)), key=lambda i: scores[i], reverse=True)[:top_k]
        return [{"doc": self.chunks[i]["doc"], "text": self.chunks[i]["text"],
                 "score": round(float(scores[i]), 4)} for i in ranked if scores[i] > 0]

_retriever = None
def retrieve_policy(query, top_k=3):
    global _retriever
    if _retriever is None:
        _retriever = PolicyRetriever()
    return _retriever.retrieve(query, top_k=top_k)
