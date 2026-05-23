import requests
from typing import List, Optional
from ..config import DASHSCOPE_API_KEY, DASHSCOPE_EMBED_URL, EMBEDDING_MODEL, EMBEDDING_DIMENSIONS


def get_embedding(text: str) -> Optional[List[float]]:
    if not DASHSCOPE_API_KEY:
        return [0.0] * EMBEDDING_DIMENSIONS

    try:
        headers = {
            "Authorization": f"Bearer {DASHSCOPE_API_KEY}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": EMBEDDING_MODEL,
            "input": text
        }

        response = requests.post(DASHSCOPE_EMBED_URL, headers=headers, json=payload, timeout=30)

        if response.status_code == 200:
            data = response.json()
            return data.get("data", [{}])[0].get("embedding", [0.0] * EMBEDDING_DIMENSIONS)
        else:
            print(f"Embedding API error: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print(f"Embedding error: {e}")
        return None


def get_embeddings_batch(texts: List[str]) -> List[List[float]]:
    if not DASHSCOPE_API_KEY:
        return [[0.0] * EMBEDDING_DIMENSIONS for _ in texts]

    try:
        headers = {
            "Authorization": f"Bearer {DASHSCOPE_API_KEY}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": EMBEDDING_MODEL,
            "input": texts
        }

        response = requests.post(DASHSCOPE_EMBED_URL, headers=headers, json=payload, timeout=60)

        if response.status_code == 200:
            data = response.json()
            return [item.get("embedding", [0.0] * EMBEDDING_DIMENSIONS) for item in data.get("data", [])]
        else:
            print(f"Embedding API error: {response.status_code}")
            return [[0.0] * EMBEDDING_DIMENSIONS for _ in texts]
    except Exception as e:
        print(f"Embedding error: {e}")
        return [[0.0] * EMBEDDING_DIMENSIONS for _ in texts]