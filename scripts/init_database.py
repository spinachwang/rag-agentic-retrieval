#!/usr/bin/env python3
"""Initialize database schema"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.storage.database import Database


def main():
    print("Initializing database schema...")
    db = Database.get_instance()
    db.init_schema()
    print("Database schema initialized successfully!")
    print(f"Database location: {db.db_path}")


if __name__ == "__main__":
    main()