#!/usr/bin/env python3
"""Main entry point for RAG Agentic Retrieval System"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.agents.react_controller import ReactController
from src.utils.logger import get_logger

logger = get_logger("main")


def main():
    print("=" * 60)
    print("RAG Agentic Retrieval System")
    print("=" * 60)
    print()

    controller = ReactController()

    while True:
        query = input("Enter your question (or 'quit' to exit): ").strip()

        if query.lower() in ("quit", "exit", "q"):
            print("Goodbye!")
            break

        if not query:
            continue

        print("\nProcessing query...")
        print("-" * 40)

        answer = controller.process(query)

        print("\n" + "=" * 40)
        print("ANSWER:")
        print("=" * 40)
        print(answer)
        print()

        state = controller.get_state()
        print(f"[Debug: iteration={state['iteration']}, observations={state['observations_count']}]")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nInterrupted by user")
    except Exception as e:
        logger.error(f"Error: {e}")
        print(f"Error: {e}")