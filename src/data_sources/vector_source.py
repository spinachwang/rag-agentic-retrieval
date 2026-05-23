from typing import List, Dict, Any, Optional
import numpy as np
from .base import BaseDataSource, SearchResult
from ..storage.database import Database
from ..utils.embedding import get_embedding


class VectorDataSource(BaseDataSource):
    def __init__(self):
        super().__init__("vector", "Vector database for semantic embedding search")
        self.db = Database.get_instance()
        self.dimensions = 1536

    def _bytes_to_array(self, blob: bytes) -> np.ndarray:
        return np.frombuffer(blob, dtype=np.float32)

    def _cosine_similarity(self, a: np.ndarray, b: np.ndarray) -> float:
        dot = np.dot(a, b)
        norm_a = np.linalg.norm(a)
        norm_b = np.linalg.norm(b)
        if norm_a == 0 or norm_b == 0:
            return 0.0
        return float(dot / (norm_a * norm_b))

    def search(self, query: str, params: Optional[Dict[str, Any]] = None) -> List[SearchResult]:
        results = []
        params = params or {}
        top_k = params.get("top_k", 5)

        query_embedding = get_embedding(query)
        if not query_embedding:
            return [SearchResult(source=self.name, content="Embedding failed", metadata={}, score=0.0)]

        rows = self.db.fetch_all("SELECT * FROM vectors ORDER BY created_at DESC LIMIT 100")
        similarities = []

        for row in rows:
            if row.get("embedding"):
                stored_embedding = self._bytes_to_array(row["embedding"])
                sim = self._cosine_similarity(np.array(query_embedding), stored_embedding)
                similarities.append((row, sim))

        similarities.sort(key=lambda x: x[1], reverse=True)
        top_results = similarities[:top_k]

        for row, score in top_results:
            results.append(SearchResult(
                source=self.name,
                content=row.get("content", ""),
                metadata={"source_type": row.get("source_type"), "source_id": row.get("source_id")},
                score=score
            ))

        return results

    def format_results(self, results: List[SearchResult]) -> str:
        if not results:
            return "No similar vectors found."

        formatted = "Vector Search Results (by similarity):\n"
        for i, r in enumerate(results, 1):
            formatted += f"{i}. [Score: {r.score:.3f}] {r.content[:100]}...\n"
        return formatted