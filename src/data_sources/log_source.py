from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from .base import BaseDataSource, SearchResult
from ..storage.database import Database


class LogDataSource(BaseDataSource):
    def __init__(self):
        super().__init__("logs", "Application and audit log system")
        self.db = Database.get_instance()

    def search(self, query: str, params: Optional[Dict[str, Any]] = None) -> List[SearchResult]:
        results = []
        params = params or {}

        level = params.get("level")
        source = params.get("source")
        since_days = params.get("since_days", 7)
        limit = params.get("limit", 50)

        date_threshold = (datetime.now() - timedelta(days=since_days)).strftime("%Y-%m-%d %H:%M:%S")

        conditions = ["timestamp > ?"]
        args = [date_threshold]

        if level:
            levels = level.upper().split(",")
            placeholders = ",".join(["?" for _ in levels])
            conditions.append(f"level IN ({placeholders})")
            args.extend(levels)

        if source:
            conditions.append("source LIKE ?")
            args.append(f"%{source}%")

        where_clause = " AND ".join(conditions)
        sql = f"SELECT * FROM app_logs WHERE {where_clause} ORDER BY timestamp DESC LIMIT ?"
        args.append(limit)

        try:
            rows = self.db.fetch_all(sql, tuple(args))
            for row in rows:
                results.append(SearchResult(
                    source=self.name,
                    content=f"[{row['level']}] {row['timestamp']}: {row['message']}",
                    metadata={"level": row["level"], "source": row["source"]},
                    score=1.0 if row["level"] in ("ERROR", "CRITICAL") else 0.5
                ))
        except Exception as e:
            results.append(SearchResult(
                source=self.name,
                content=f"Log search error: {str(e)}",
                metadata={},
                score=0.0
            ))

        return results

    def format_results(self, results: List[SearchResult]) -> str:
        if not results:
            return "No log entries found."

        formatted = "Log Entries:\n"
        for r in results:
            level_icon = "!" if r.metadata.get("level") in ("ERROR", "CRITICAL") else "i"
            formatted += f"[{level_icon}] {r.content}\n"
        return formatted