import json
import re

import chromadb
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer

from cleaning.access import can_see, chroma_filter, is_active
from cleaning.config import SENSITIVITY

from .config import KEYWORD_WEIGHT, MIN_SCORE, MODEL, MODEL_DIR, QUERY_PREFIX, STOPWORDS, SURE_SCORE, UNITS_FILE


def stem(t):
    return t[:-1] if len(t) > 3 and t.endswith("s") and not t.endswith("ss") else t


def tokens(text):
    return [stem(t) for t in re.findall(r"\w+", text.lower()) if t not in STOPWORDS]


def keyword_text(u):
    docs = [s for s in u["sources"] if s.startswith("Document")]
    return " ".join([u["text"], u["topic"], *docs])


class Index:
    def __init__(self):
        self.model = SentenceTransformer(MODEL, cache_folder=str(MODEL_DIR))
        self.db = chromadb.EphemeralClient().get_or_create_collection("units", metadata={"hnsw:space": "cosine"})
        self.units = {}

    def load(self):
        with open(UNITS_FILE) as f:
            self.upsert([json.loads(line) for line in f])

    def save(self):
        with open(UNITS_FILE, "w") as f:
            for u in self.units.values():
                f.write(json.dumps(u) + "\n")

    def upsert(self, units):
        for u in units:
            self.units[u["unit_id"]] = u
        vecs = self.model.encode([u["text"] for u in units], normalize_embeddings=True)
        self.db.upsert(
            ids=[u["unit_id"] for u in units],
            embeddings=vecs.tolist(),
            documents=[u["text"] for u in units],
            metadatas=[{"department": u["department"], "topic": u["topic"], "status": u["status"], "trust": u["trust"],
                        "sensitivity_rank": SENSITIVITY.index(u["sensitivity"])} for u in units],
        )
        self.ids = list(self.units)
        docs = [tokens(keyword_text(self.units[i])) for i in self.ids]
        self.bm25 = BM25Okapi(docs)
        self.vocab = {t[:5] for d in docs for t in d}

    def visible_ids(self, user):
        if not is_active(user):
            return set()
        return set(self.db.get(where=chroma_filter(user))["ids"])

    def embed(self, query):
        return self.model.encode(QUERY_PREFIX + query, normalize_embeddings=True).tolist()

    def rank(self, query, where):
        res = self.db.query(query_embeddings=[self.embed(query)], n_results=len(self.units), where=where)
        sim = {i: 1 - d for i, d in zip(res["ids"][0], res["distances"][0])}
        bm = dict(zip(self.ids, self.bm25.get_scores(tokens(query))))
        top = max(max(bm.values()), 1e-9)

        hits = []
        for i, s in sim.items():
            u = self.units[i]
            score = (s + KEYWORD_WEIGHT * bm[i] / top) * (0.8 + 0.2 * u["trust"])
            hits.append({"unit": u, "similarity": round(s, 3), "score": round(score, 3)})
        return sorted(hits, key=lambda h: h["score"], reverse=True)

    def search(self, query, user, k=5):
        if not is_active(user):
            return []
        return self.rank(query, chroma_filter(user))[:k]

    def unknown_terms(self, query):
        return [t for t in tokens(query) if len(t) > 2 and t[:5] not in self.vocab]

    def relevant(self, hits, query):
        unknown = self.unknown_terms(query)
        return [h for h in hits if h["score"] >= MIN_SCORE and (h["score"] >= SURE_SCORE or not unknown)]

    def hidden_departments(self, query, user):
        hits = self.relevant(self.rank(query, None)[:5], query)
        return sorted({h["unit"]["department"] for h in hits if not can_see(user, h["unit"])})
