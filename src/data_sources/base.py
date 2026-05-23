from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional


class SearchResult:
    def __init__(self, source: str, content: str, metadata: Optional[Dict[str, Any]] = None, score: float = 0.0):
        self.source = source
        self.content = content
        self.metadata = metadata or {}
        self.score = score

    def to_dict(self) -> Dict[str, Any]:
        return {
            "source": self.source,
            "content": self.content,
            "metadata": self.metadata,
            "score": self.score
        }

    def __repr__(self):
        return f"SearchResult(source={self.source}, score={self.score:.2f}, content={self.content[:50]}...)"


class BaseDataSource(ABC):
    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description

    @abstractmethod
    def search(self, query: str, params: Optional[Dict[str, Any]] = None) -> List[SearchResult]:
        pass

    @abstractmethod
    def format_results(self, results: List[SearchResult]) -> str:
        pass

    def get_capabilities(self) -> Dict[str, Any]:
        return {
            "name": self.name,
            "description": self.description
        }