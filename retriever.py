import pickle
import re
from typing import Dict, List

import faiss
import numpy as np
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer

import config


class HybridRetriever:
    """Combines Metadata Pre-Filtering, FAISS Semantic Search, BM25 Lexical Search, and RRF."""

    def __init__(self) -> None:
        if not config.FAISS_INDEX_PATH.exists() or not config.CHUNKS_STORE_PATH.exists():
            raise FileNotFoundError(
                "Pre-built index artifacts not found in /data. "
                "Please place 'faiss_index.bin' and 'chunks_store.pkl' inside the 'data' folder."
            )

        self.faiss_index = faiss.read_index(str(config.FAISS_INDEX_PATH))
        with open(config.CHUNKS_STORE_PATH, "rb") as f:
            store = pickle.load(f)

        self.chunks: List[Dict] = store["chunks"]
        self.tokenized_corpus: List[List[str]] = store["tokenized_corpus"]
        self.bm25 = BM25Okapi(self.tokenized_corpus)
        self.embedder = SentenceTransformer(config.EMBEDDING_MODEL_NAME)

    @staticmethod
    def _tokenize(text: str) -> List[str]:
        return re.findall(r"\b[a-z0-9]+(?:\.[a-z0-9]+)?\b", text.lower())

    def search(
        self, query: str, legal_keywords: str = "", doc_filter: str = "ALL"
    ) -> List[Dict]:
        """Executes metadata-filtered hybrid retrieval with Reciprocal Rank Fusion."""
        valid_indices = {
            idx
            for idx, chunk in enumerate(self.chunks)
            if doc_filter == "ALL" or chunk["doc_id"] == doc_filter
        }
        if not valid_indices:
            return []

        # 1. Dense Semantic Search (FAISS)
        query_vec = self.embedder.encode([query], normalize_embeddings=True)
        query_vec = np.asarray(query_vec, dtype="float32")
        search_depth = min(len(self.chunks), config.TOP_K_PER_METHOD * 4)
        _, raw_faiss_indices = self.faiss_index.search(query_vec, search_depth)

        semantic_ranked = [
            int(idx) for idx in raw_faiss_indices[0] if int(idx) in valid_indices
        ][: config.TOP_K_PER_METHOD]

        # 2. Sparse Lexical Search (BM25)
        combined_lexical_query = f"{query} {legal_keywords}".strip()
        tokenized_query = self._tokenize(combined_lexical_query)
        bm25_scores = self.bm25.get_scores(tokenized_query)

        lexical_ranked = sorted(
            [idx for idx in valid_indices if bm25_scores[idx] > 0],
            key=lambda idx: bm25_scores[idx],
            reverse=True,
        )[: config.TOP_K_PER_METHOD]

        # 3. Reciprocal Rank Fusion (RRF)
        rrf_scores: Dict[int, float] = {}
        for rank, idx in enumerate(semantic_ranked, start=1):
            rrf_scores[idx] = rrf_scores.get(idx, 0.0) + 1.0 / (config.RRF_K + rank)

        for rank, idx in enumerate(lexical_ranked, start=1):
            rrf_scores[idx] = rrf_scores.get(idx, 0.0) + 1.0 / (config.RRF_K + rank)

        fused_indices = sorted(
            rrf_scores.keys(), key=lambda idx: rrf_scores[idx], reverse=True
        )[: config.TOP_K_FUSED]

        results = []
        for idx in fused_indices:
            item = dict(self.chunks[idx])
            item["rrf_score"] = round(rrf_scores[idx], 4)
            results.append(item)

        return results