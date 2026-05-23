from typing import List, Dict, Any, Optional
from .base import BaseDataSource, SearchResult
from ..storage.database import Database


class KeywordDataSource(BaseDataSource):
    def __init__(self):
        super().__init__("keyword", "Full-text search using SQLite FTS5")
        self.db = Database.get_instance()

    def search(self, query: str, params: Optional[Dict[str, Any]] = None) -> List[SearchResult]:
        results = []
        params = params or {}
        limit = params.get("limit", 10)

        try:
            sql = "SELECT * FROM documents_fts WHERE content MATCH ? ORDER BY rank LIMIT ?"
            rows = self.db.fetch_all(sql, (query, limit))

            for row in rows:
                results.append(SearchResult(
                    source=self.name,
                    content=row.get("content", ""),
                    metadata={"source_type": row.get("source_type"), "source_id": row.get("source_id")},
                    score=1.0
                ))
        except Exception as e:
            if "no such table" in str(e).lower():
                results.append(SearchResult(
                    source=self.name,
                    content="FTS table not initialized",
                    metadata={},
                    score=0.0
                ))
            else:
                results.append(SearchResult(
                    source=self.name,
                    content=f"Search error: {str(e)}",
                    metadata={},
                    score=0.0
                ))

        return results

    def format_results(self, results: List[SearchResult]) -> str:
        if not results:
            return "No keyword matches found."

        formatted = "Keyword Search Results:\n"
        for i, r in enumerate(results, 1):
            formatted += f"{i}. {r.content[:100]}...\n"
        return formatted

    def index_document(self, content: str, source_type: str, source_id: int):
        self.db.execute(
            "INSERT INTO documents_fts (content, source_type, source_id) VALUES (?, ?, ?)",
            (content, source_type, source_id)
        )