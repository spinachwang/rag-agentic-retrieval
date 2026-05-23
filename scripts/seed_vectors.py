#!/usr/bin/env python3
"""Seed vector embeddings for semantic search"""

import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.storage.database import Database
from src.utils.embedding import get_embeddings_batch


def seed_vectors(db: Database):
    contents = []

    products = db.fetch_all("SELECT id, name, description FROM products")
    for p in products:
        content = f"Product: {p['name']}. Description: {p['description']}"
        contents.append(("product", p["id"], content))

    customers = db.fetch_all("SELECT id, name, email, tier FROM customers")
    for c in customers:
        content = f"Customer: {c['name']}, email: {c['email']}, tier: {c['tier']}"
        contents.append(("customer", c["id"], content))

    code_snippets = db.fetch_all("SELECT id, filename, language, docstring FROM code_snippets")
    for s in code_snippets:
        content = f"Code: {s['filename']}, language: {s['language']}. {s['docstring']}"
        contents.append(("code", s["id"], content))

    print(f"Seeding {len(contents)} vectors...")

    texts = [c[2] for c in contents]
    embeddings = get_embeddings_batch(texts)

    for i, (source_type, source_id, content) in enumerate(contents):
        embedding = embeddings[i] if i < len(embeddings) else [0.0] * 1536

        embedding_bytes = np.array(embedding, dtype=np.float32).tobytes()

        db.execute(
            "INSERT INTO vectors (source_type, source_id, content, embedding) VALUES (?, ?, ?, ?)",
            (source_type, source_id, content, embedding_bytes)
        )

        if (i + 1) % 10 == 0:
            print(f"Seeded {i + 1}/{len(contents)} vectors")

    print(f"Successfully seeded {len(contents)} vectors with embeddings")


def main():
    print("Seeding vector embeddings...")
    db = Database.get_instance()
    seed_vectors(db)
    print("Vector seeding complete!")


if __name__ == "__main__":
    main()