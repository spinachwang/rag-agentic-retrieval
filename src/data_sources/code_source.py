from typing import List, Dict, Any, Optional
from .base import BaseDataSource, SearchResult
from ..storage.database import Database


class CodeDataSource(BaseDataSource):
    def __init__(self):
        super().__init__("code", "Code repository and snippets")
        self.db = Database.get_instance()

    def search(self, query: str, params: Optional[Dict[str, Any]] = None) -> List[SearchResult]:
        results = []
        params = params or {}

        language = params.get("language")
        search_in = params.get("search_in", "content")  # content, docstring, filename
        limit = params.get("limit", 20)

        if search_in == "docstring":
            sql = "SELECT * FROM code_snippets WHERE docstring LIKE ?"
            args = (f"%{query}%",)
        elif search_in == "filename":
            sql = "SELECT * FROM code_snippets WHERE filename LIKE ?"
            args = (f"%{query}%",)
        else:
            sql = "SELECT * FROM code_snippets WHERE content LIKE ? OR docstring LIKE ?"
            args = (f"%{query}%", f"%{query}%")

        if language:
            sql += " AND language = ?"
            args = args + (language,)

        sql += f" LIMIT {limit}"

        try:
            rows = self.db.fetch_all(sql, args)
            for row in rows:
                results.append(SearchResult(
                    source=self.name,
                    content=f"File: {row['filename']} ({row['language']})\n{row['content'][:200]}",
                    metadata={"language": row["language"], "filename": row["filename"]},
                    score=1.0
                ))
        except Exception as e:
            results.append(SearchResult(
                source=self.name,
                content=f"Code search error: {str(e)}",
                metadata={},
                score=0.0
            ))

        return results

    def format_results(self, results: List[SearchResult]) -> str:
        if not results:
            return "No code snippets found."

        formatted = "Code Snippets:\n"
        for i, r in enumerate(results, 1):
            lang = r.metadata.get("language", "unknown")
            fname = r.metadata.get("filename", "unknown")
            formatted += f"{i}. [{lang}] {fname}\n{r.content[:150]}...\n\n"
        return formatted