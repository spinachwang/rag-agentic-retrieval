from typing import List, Dict, Any, Optional
from .base import BaseDataSource, SearchResult


class SDKDataSource(BaseDataSource):
    def __init__(self):
        super().__init__("sdk", "Enterprise SDK (simulated internal APIs)")
        self._mock_data = self._init_mock_data()

    def _init_mock_data(self) -> Dict[str, Any]:
        return {
            "user_profile": {
                "id": 1001,
                "name": "John Smith",
                "department": "Engineering",
                "role": "Senior Developer",
                "email": "john.smith@company.com"
            },
            "inventory": {
                "warehouse_a": {"laptops": 50, "phones": 100, "tablets": 75},
                "warehouse_b": {"laptops": 30, "phones": 50, "tablets": 40}
            },
            "revenue_report": {
                "Q1_2024": {"total": 1500000, "growth": 0.15},
                "Q2_2024": {"total": 1750000, "growth": 0.17},
                "Q3_2024": {"total": 2100000, "growth": 0.20}
            },
            "api_status": {
                "auth_service": "operational",
                "payment_service": "operational",
                "notification_service": "degraded"
            }
        }

    def search(self, query: str, params: Optional[Dict[str, Any]] = None) -> List[SearchResult]:
        results = []
        params = params or {}
        endpoint = params.get("endpoint", query.split()[0] if query else "")

        endpoint_map = {
            "get_user_profile": "user_profile",
            "get_inventory": "inventory",
            "get_revenue_report": "revenue_report",
            "get_api_status": "api_status"
        }

        if endpoint in endpoint_map:
            data = self._mock_data.get(endpoint_map[endpoint], {})
            content = str(data)
            results.append(SearchResult(
                source=self.name,
                content=content,
                metadata={"endpoint": endpoint},
                score=1.0
            ))
        elif "user" in query.lower() or "profile" in query.lower():
            content = str(self._mock_data["user_profile"])
            results.append(SearchResult(
                source=self.name,
                content=content,
                metadata={"endpoint": "get_user_profile"},
                score=1.0
            ))
        elif "inventory" in query.lower() or "stock" in query.lower():
            content = str(self._mock_data["inventory"])
            results.append(SearchResult(
                source=self.name,
                content=content,
                metadata={"endpoint": "get_inventory"},
                score=1.0
            ))
        elif "revenue" in query.lower() or "report" in query.lower():
            content = str(self._mock_data["revenue_report"])
            results.append(SearchResult(
                source=self.name,
                content=content,
                metadata={"endpoint": "get_revenue_report"},
                score=1.0
            ))
        elif "api" in query.lower() or "status" in query.lower():
            content = str(self._mock_data["api_status"])
            results.append(SearchResult(
                source=self.name,
                content=content,
                metadata={"endpoint": "get_api_status"},
                score=1.0
            ))
        else:
            content = "SDK available endpoints: get_user_profile, get_inventory, get_revenue_report, get_api_status"
            results.append(SearchResult(
                source=self.name,
                content=content,
                metadata={},
                score=0.5
            ))

        return results

    def format_results(self, results: List[SearchResult]) -> str:
        if not results:
            return "No SDK data found."

        formatted = "Enterprise SDK Response:\n"
        for r in results:
            formatted += f"Endpoint: {r.metadata.get('endpoint', 'unknown')}\n{r.content}\n"
        return formatted