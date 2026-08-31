import os
import json
import hashlib
from typing import List, Dict, Optional
from datetime import datetime

from app.config import VECTOR_STORE_PATH, UPLOAD_DIR


class VectorStore:
    def __init__(self):
        self.index = None
        self.documents: List[Dict] = []
        self.embeddings_model = None
        self._load_or_init()

    def _get_embeddings(self):
        if self.embeddings_model is None:
            try:
                from langchain_community.embeddings import HuggingFaceEmbeddings
                self.embeddings_model = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
            except Exception:
                try:
                    from langchain_huggingface import HuggingFaceEmbeddings
                    self.embeddings_model = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
                except Exception:
                    self.embeddings_model = False
        return self.embeddings_model if self.embeddings_model is not False else None

    def _load_or_init(self):
        os.makedirs(VECTOR_STORE_PATH, exist_ok=True)
        meta_path = os.path.join(VECTOR_STORE_PATH, "metadata.json")
        if os.path.exists(meta_path):
            with open(meta_path, "r") as f:
                self.documents = json.load(f)
        self._rebuild_index()

    def _rebuild_index(self):
        if not self.documents:
            self.index = None
            return
        embeddings = self._get_embeddings()
        if embeddings is None:
            self.index = None
            return
        try:
            import faiss
            import numpy as np
            texts = [d["content"] for d in self.documents]
            vectors = embeddings.embed_documents(texts)
            dim = len(vectors[0])
            self.index = faiss.IndexFlatL2(dim)
            self.index.add(np.array(vectors).astype("float32"))
        except Exception:
            self.index = None

    def _save_metadata(self):
        meta_path = os.path.join(VECTOR_STORE_PATH, "metadata.json")
        with open(meta_path, "w") as f:
            json.dump(self.documents, f)

    def add_document(self, content: str, doc_type: str, metadata: Optional[Dict] = None, user_id: str = ""):
        doc_id = hashlib.md5(content[:500].encode()).hexdigest()
        existing_ids = {d["id"] for d in self.documents}
        if doc_id in existing_ids:
            return doc_id
        doc = {
            "id": doc_id,
            "content": content[:8000],
            "type": doc_type,
            "metadata": metadata or {},
            "user_id": user_id,
            "indexed_at": datetime.utcnow().isoformat(),
        }
        self.documents.append(doc)
        self._save_metadata()
        self._rebuild_index()
        return doc_id

    def search(self, query: str, k: int = 4, user_id: str = "") -> List[Dict]:
        if not self.documents:
            return []
        if self.index is None:
            return self._keyword_search(query, k, user_id)
        try:
            import numpy as np
            embeddings = self._get_embeddings()
            if embeddings is None:
                return self._keyword_search(query, k, user_id)
            q_vec = embeddings.embed_query(query)
            distances, indices = self.index.search(np.array([q_vec]).astype("float32"), min(k * 2, len(self.documents)))
            results = []
            for idx in indices[0]:
                if idx < 0 or idx >= len(self.documents):
                    continue
                doc = self.documents[idx]
                if user_id and doc.get("user_id") and doc["user_id"] != user_id:
                    continue
                results.append({**doc, "relevance": float(1 / (1 + distances[0][list(indices[0]).index(idx)]))})
                if len(results) >= k:
                    break
            return results or self._keyword_search(query, k, user_id)
        except Exception:
            return self._keyword_search(query, k, user_id)

    def _keyword_search(self, query: str, k: int, user_id: str) -> List[Dict]:
        words = set(query.lower().split())
        scored = []
        for doc in self.documents:
            if user_id and doc.get("user_id") and doc["user_id"] != user_id:
                continue
            content_words = set(doc["content"].lower().split())
            overlap = len(words & content_words)
            if overlap > 0:
                scored.append((overlap, doc))
        scored.sort(key=lambda x: x[0], reverse=True)
        return [{**d, "relevance": s / max(len(words), 1)} for s, d in scored[:k]]


_store: Optional[VectorStore] = None


def get_vector_store() -> VectorStore:
    global _store
    if _store is None:
        _store = VectorStore()
    return _store


def index_student_documents(user_id: str, resume_text: str, structured_profile: Dict, job_analyses: List = None):
    store = get_vector_store()
    store.add_document(resume_text, "resume", {"source": "resume"}, user_id)
    if structured_profile:
        profile_text = json.dumps(structured_profile, indent=2)
        store.add_document(profile_text, "profile", {"source": "structured_profile"}, user_id)
    for analysis in (job_analyses or []):
        store.add_document(json.dumps(analysis), "job_analysis", {"source": "job_match"}, user_id)


def index_platform_resources():
    store = get_vector_store()
    base = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
    for fname, dtype in [("models/canonical_skills.json", "skills"), ("models/workshops.json", "workshops")]:
        path = os.path.join(base, fname)
        if not os.path.exists(path):
            path = os.path.join(os.path.dirname(base), fname.replace("models/", "models/"))
        if os.path.exists(path):
            with open(path, "r") as f:
                store.add_document(f.read(), dtype, {"source": fname})
