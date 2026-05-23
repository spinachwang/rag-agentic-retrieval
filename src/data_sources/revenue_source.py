from typing import List, Dict, Any, Optional
from .base import BaseDataSource, SearchResult
from ..storage.database import Database


class RevenueDataSource(BaseDataSource):
    def __init__(self):
        super().__init__("revenue", "Revenue and financial data")
        self.db = Database.get_instance()

    def search(self, query: str, params: Optional[Dict[str, Any]] = None) -> List[SearchResult]:
        results = []
        params = params or {}

        period = params.get("period")  # e.g., "2024-01", "Q1_2024"
        region = params.get("region")
        category = params.get("category")

        conditions = []
        args = []

        if period:
            conditions.append("period = ?")
            args.append(period)
        if region:
            conditions.append("region = ?")
            args.append(region)
        if category:
            conditions.append("product_category = ?")
            args.append(category)

        if conditions:
            where_clause = " AND ".join(conditions)
            sql = f"SELECT * FROM revenue WHERE {where_clause}"
        else:
            sql = "SELECT * FROM revenue ORDER BY period DESC"

        limit = params.get("limit", 50)
        sql += f" LIMIT {limit}"

        try:
            rows = self.db.fetch_all(sql, tuple(args))
            for row in rows:
                metrics = (
                    f"Period: {row['period']}, Region: {row['region']}, "
                    f"Category: {row['product_category']}, "
                    f"Revenue: ${row['revenue']:,.2f}, "
                    f"Units: {row['units_sold']}, "
                    f"Gross Profit: ${row['gross_profit']:,.2f}, "
                    f"Net Profit: ${row['net_profit']:,.2f}"
                )
                results.append(SearchResult(
                    source=self.name,
                    content=metrics,
                    metadata={
                        "period": row["period"],
                        "region": row["region"],
                        "revenue": row["revenue"],
                        "gross_profit": row["gross_profit"],
                        "net_profit": row["net_profit"]
                    },
                    score=1.0
                ))
        except Exception as e:
            results.append(SearchResult(
                source=self.name,
                content=f"Revenue query error: {str(e)}",
                metadata={},
                score=0.0
            ))

        return results

    def format_results(self, results: List[SearchResult]) -> str:
        if not results:
            return "No revenue data found."

        formatted = "Revenue Data:\n"
        for i, r in enumerate(results, 1):
            m = r.metadata
            formatted += (
                f"{i}. {m.get('period')} | {m.get('region')} | "
                f"Revenue: ${m.get('revenue', 0):,.0f} | "
                f"Net Profit: ${m.get('net_profit', 0):,.0f}\n"
            )
        return formatted

    def get_sales_targets(self, region: str = None, quarter: str = None) -> List[SearchResult]:
        conditions = []
        args = []
        if region:
            conditions.append("region = ?")
            args.append(region)
        if quarter:
            conditions.append("quarter = ?")
            args.append(quarter)

        if conditions:
            where_clause = " AND ".join(conditions)
            sql = f"SELECT * FROM sales_targets WHERE {where_clause}"
        else:
            sql = "SELECT * FROM sales_targets"

        rows = self.db.fetch_all(sql, tuple(args))
        results = []
        for row in rows:
            content = f"Region: {row['region']}, Quarter: {row['quarter']}, Target: ${row['target']:,.0f}, Actual: ${row['actual']:,.0f}"
            results.append(SearchResult(
                source=self.name,
                content=content,
                metadata={"target": row["target"], "actual": row["actual"]},
                score=1.0
            ))
        return results