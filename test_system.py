#!/usr/bin/env python3
"""System test for RAG Agentic Retrieval"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from src.agents.react_controller import ReactController
from src.storage.database import Database


def test_data_sources():
    print("\n" + "=" * 50)
    print("Testing Individual Data Sources")
    print("=" * 50)

    from src.data_sources.sqlite_source import SQLiteDataSource
    from src.data_sources.sdk_source import SDKDataSource
    from src.data_sources.log_source import LogDataSource

    sources = [
        ("SQLite", SQLiteDataSource()),
        ("SDK", SDKDataSource()),
        ("Logs", LogDataSource()),
    ]

    for name, source in sources:
        print(f"\n--- Testing {name} ---")
        try:
            results = source.search("test")
            formatted = source.format_results(results)
            print(f"  Result preview: {formatted[:200]}...")
            print(f"  [OK] {name} working")
        except Exception as e:
            print(f"  [FAIL] {name} error: {e}")


def test_react_loop():
    print("\n" + "=" * 50)
    print("Testing ReAct Loop")
    print("=" * 50)

    controller = ReactController()

    queries = [
        "What products do we have in the Electronics category?",
        "Show me the revenue for the North region in 2024",
    ]

    for query in queries:
        print(f"\n--- Query: {query} ---")
        answer = controller.process(query)
        print(f"Answer: {answer[:300]}...")

        state = controller.get_state()
        print(f"State: iteration={state['iteration']}, observations={state['observations_count']}")


def test_database():
    print("\n" + "=" * 50)
    print("Testing Database Connection")
    print("=" * 50)

    db = Database.get_instance()

    tables = ["products", "customers", "orders", "app_logs", "code_snippets", "revenue", "vectors"]
    for table in tables:
        try:
            result = db.fetch_one(f"SELECT COUNT(*) as count FROM {table}")
            count = result["count"] if result else 0
            print(f"  [OK] {table}: {count} rows")
        except Exception as e:
            print(f"  [FAIL] {table}: {e}")


def main():
    print("=" * 60)
    print("RAG Agentic Retrieval System Test")
    print("=" * 60)

    try:
        test_database()
        test_data_sources()
        test_react_loop()

        print("\n" + "=" * 50)
        print("All tests completed!")
        print("=" * 50)

    except Exception as e:
        print(f"\nTest error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()