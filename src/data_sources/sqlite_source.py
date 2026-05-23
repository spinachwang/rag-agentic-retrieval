from typing import List, Dict, Any, Optional
from .base import BaseDataSource, SearchResult
from ..storage.database import Database


class SQLiteDataSource(BaseDataSource):
    def __init__(self):
        super().__init__("sqlite", "SQLite database for structured business data")
        self.db = Database.get_instance()

    def search(self, query: str, params: Optional[Dict[str, Any]] = None) -> List[SearchResult]:
        results = []
        params = params or {}

        sql_query = query.strip().upper()

        if sql_query.startswith("SELECT"):
            try:
                rows = self.db.fetch_all(query, params.get("args", ()))
                for row in rows:
                    content = ", ".join([f"{k}={v}" for k, v in row.items()])
                    results.append(SearchResult(
                        source=self.name,
                        content=content,
                        metadata=dict(row),
                        score=1.0
                    ))
            except Exception as e:
                results.append(SearchResult(
                    source=self.name,
                    content=f"Query error: {str(e)}",
                    metadata={},
                    score=0.0
                ))
        else:
            table = params.get("table", "products")
            columns = params.get("columns", "*")
            where = params.get("where", "")

            if where:
                sql = f"SELECT {columns} FROM {table} WHERE {where}"
            else:
                sql = f"SELECT {columns} FROM {table} LIMIT 10"

            try:
                rows = self.db.fetch_all(sql, params.get("args", ()))
                for row in rows:
                    content = ", ".join([f"{k}={v}" for k, v in row.items()])
                    results.append(SearchResult(
                        source=self.name,
                        content=content,
                        metadata=dict(row),
                        score=1.0
                    ))
            except Exception as e:
                results.append(SearchResult(
                    source=self.name,
                    content=f"Error: {str(e)}",
                    metadata={},
                    score=0.0
                ))

        return results

    def format_results(self, results: List[SearchResult]) -> str:
        if not results:
            return "No results found."

        formatted = "SQLite Results:\n"
        for i, r in enumerate(results, 1):
            formatted += f"{i}. {r.content}\n"
        return formatted