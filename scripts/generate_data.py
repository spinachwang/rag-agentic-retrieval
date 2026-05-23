#!/usr/bin/env python3
"""Generate simulated data for all data sources"""

import sys
from pathlib import Path
from datetime import datetime, timedelta
import random

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.storage.database import Database


def generate_products(db: Database):
    products = [
        ("Laptop Pro 15", "Electronics", 999.99, 50, "High-performance laptop for professionals"),
        ("Smartphone X", "Electronics", 699.99, 100, "Latest flagship smartphone"),
        ("Wireless Earbuds", "Electronics", 149.99, 200, "Noise-cancelling wireless earbuds"),
        ("Smart Watch Series 5", "Electronics", 299.99, 75, "Fitness tracking smartwatch"),
        ("Tablet Air", "Electronics", 449.99, 60, "10-inch tablet with retina display"),
        ("Running Shoes", "Clothing", 79.99, 150, "Lightweight running shoes"),
        ("Denim Jacket", "Clothing", 89.99, 80, "Classic denim jacket"),
        ("Cotton T-Shirt", "Clothing", 24.99, 300, "Basic cotton t-shirt"),
        ("Leather Belt", "Clothing", 39.99, 120, "Genuine leather belt"),
        ("Winter Parka", "Clothing", 149.99, 40, "Insulated winter parka"),
        ("Office Chair", "Home", 199.99, 30, "Ergonomic office chair"),
        ("Standing Desk", "Home", 349.99, 20, "Adjustable standing desk"),
        ("LED Desk Lamp", "Home", 49.99, 100, "Dimmable LED desk lamp"),
        ("Bookshelf Unit", "Home", 129.99, 45, "5-tier wooden bookshelf"),
        ("Coffee Maker", "Home", 79.99, 65, "Programmable coffee maker"),
        ("Programming Guide", "Books", 49.99, 200, "Complete programming guide"),
        ("Science Novel", "Books", 14.99, 150, "Bestselling science fiction novel"),
        ("Cookbook", "Books", 29.99, 80, "International recipes cookbook"),
        ("Dictionary", "Books", 24.99, 50, "English dictionary"),
        ("Mystery Thriller", "Books", 12.99, 120, "Gripping mystery thriller"),
    ]

    for name, category, price, stock, desc in products:
        db.execute(
            "INSERT INTO products (name, category, price, stock, description) VALUES (?, ?, ?, ?, ?)",
            (name, category, price, stock, desc)
        )
    print(f"Inserted {len(products)} products")


def generate_customers(db: Database):
    customers = [
        ("Alice Johnson", "alice@email.com", "premium"),
        ("Bob Smith", "bob@email.com", "enterprise"),
        ("Charlie Brown", "charlie@email.com", "basic"),
        ("Diana Prince", "diana@email.com", "premium"),
        ("Edward Norton", "edward@email.com", "basic"),
        ("Fiona Apple", "fiona@email.com", "enterprise"),
        ("George Martin", "george@email.com", "premium"),
        ("Hannah Montana", "hannah@email.com", "basic"),
        ("Ivan Petrov", "ivan@email.com", "enterprise"),
        ("Julia Roberts", "julia@email.com", "premium"),
        ("Kevin Durant", "kevin@email.com", "basic"),
        ("Laura Croft", "laura@email.com", "enterprise"),
        ("Michael Scott", "michael@email.com", "premium"),
        ("Nancy Drew", "nancy@email.com", "basic"),
        ("Oliver Twist", "oliver@email.com", "enterprise"),
    ]

    for name, email, tier in customers:
        db.execute(
            "INSERT INTO customers (name, email, tier) VALUES (?, ?, ?)",
            (name, email, tier)
        )
    print(f"Inserted {len(customers)} customers")


def generate_orders(db: Database):
    statuses = ["pending", "processing", "completed", "cancelled"]
    days_ago = 90

    for i in range(50):
        customer_id = random.randint(1, 15)
        product_id = random.randint(1, 20)
        quantity = random.randint(1, 5)
        status = random.choice(statuses)
        order_date = datetime.now() - timedelta(days=random.randint(0, days_ago))

        price_result = db.fetch_one("SELECT price FROM products WHERE id = ?", (product_id,))
        price = price_result["price"] if price_result else 0
        total_price = price * quantity

        db.execute(
            "INSERT INTO orders (customer_id, product_id, quantity, total_price, status, order_date) VALUES (?, ?, ?, ?, ?, ?)",
            (customer_id, product_id, quantity, total_price, status, order_date.strftime("%Y-%m-%d %H:%M:%S"))
        )
    print("Inserted 50 orders")


def generate_logs(db: Database):
    levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
    sources = ["api", "database", "auth", "payment", "notification", "scheduler"]

    messages = {
        "DEBUG": ["Cache hit for user request", "Query executed in 5ms", "Connection pool status: healthy"],
        "INFO": ["User logged in", "Order processed successfully", "Email sent", "Backup completed"],
        "WARNING": ["High memory usage detected", "Slow query detected", "Rate limit approaching"],
        "ERROR": ["Failed to connect to database", "Payment processing failed", "API timeout"],
        "CRITICAL": ["Database connection lost", "System out of memory", "Security breach detected"],
    }

    for i in range(200):
        level = random.choice(levels)
        source = random.choice(sources)
        message = random.choice(messages[level])
        timestamp = datetime.now() - timedelta(hours=random.randint(0, 168))

        db.execute(
            "INSERT INTO app_logs (level, source, message, timestamp) VALUES (?, ?, ?, ?)",
            (level, source, message, timestamp.strftime("%Y-%m-%d %H:%M:%S"))
        )

    print("Inserted 200 app logs")


def generate_code_snippets(db: Database):
    snippets = [
        ("revenue_calculator.py", "python", '''def calculate_revenue(product_ids: list, start_date: date, end_date: date) -> dict:
    """
    Calculate total revenue for products within date range.
    """
    query = """
        SELECT p.name, SUM(o.total_price) as revenue
        FROM orders o
        JOIN products p ON o.product_id = p.id
        WHERE o.order_date BETWEEN ? AND ? AND o.status = 'completed'
        GROUP BY p.id
    """
    return execute_query(query, [start_date, end_date])''', "Calculate revenue from orders"),

        ("order_handler.js", "javascript", '''async function handleOrderCreate(req, res) {
    const { customerId, items } = req.body;
    try {
        const order = await orderService.create({ customerId, items });
        res.status(201).json({ orderId: order.id, status: 'pending' });
    } catch (error) {
        res.status(500).json({ error: error.message });
    }
}''', "Handle new order creation"),

        ("database.py", "python", '''class Database:
    def __init__(self, db_path: str):
        self.db_path = db_path
        self._conn = None

    def connect(self):
        if self._conn is None:
            self._conn = sqlite3.connect(self.db_path)
        return self._conn''', "Database connection manager"),

        ("api_client.py", "python", '''class APIClient:
    def __init__(self, base_url: str, api_key: str):
        self.base_url = base_url
        self.headers = {"Authorization": f"Bearer {api_key}"}

    def get(self, endpoint: str) -> dict:
        response = requests.get(f"{self.base_url}/{endpoint}", headers=self.headers)
        return response.json()''', "REST API client"),

        ("auth_middleware.py", "python", '''def auth_middleware(request):
    token = request.headers.get("Authorization")
    if not token:
        raise Unauthorized("Missing token")
    user = validate_token(token)
    return user''', "Authentication middleware"),
    ]

    for filename, language, content, docstring in snippets:
        db.execute(
            "INSERT INTO code_snippets (filename, language, content, docstring) VALUES (?, ?, ?, ?)",
            (filename, language, content, docstring)
        )
    print(f"Inserted {len(snippets)} code snippets")


def generate_revenue(db: Database):
    regions = ["North", "South", "East", "West"]
    categories = ["Electronics", "Clothing", "Home", "Books"]
    periods = ["2024-01", "2024-02", "2024-03", "2024-04", "2024-05", "2024-06",
               "2024-07", "2024-08", "2024-09", "2024-10", "2024-11", "2024-12"]

    for period in periods:
        for region in regions:
            for category in categories:
                revenue = random.randint(50000, 200000)
                units = random.randint(100, 1000)
                cog = revenue * random.uniform(0.4, 0.6)
                gross_profit = revenue - cog
                marketing = revenue * random.uniform(0.05, 0.15)
                net_profit = gross_profit - marketing

                db.execute(
                    """INSERT INTO revenue (period, region, product_category, revenue, units_sold, cost_of_goods, gross_profit, marketing_spend, net_profit)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (period, region, category, revenue, units, cog, gross_profit, marketing, net_profit)
                )
    print(f"Inserted {len(periods) * len(regions) * len(categories)} revenue records")


def generate_sales_targets(db: Database):
    regions = ["North", "South", "East", "West"]
    quarters = ["Q1_2024", "Q2_2024"]

    for region in regions:
        for quarter in quarters:
            target = random.randint(100000, 500000)
            actual = target * random.uniform(0.8, 1.2)

            db.execute(
                "INSERT INTO sales_targets (region, quarter, target, actual) VALUES (?, ?, ?, ?)",
                (region, quarter, target, actual)
            )
    print(f"Inserted {len(regions) * len(quarters)} sales targets")


def main():
    print("Generating simulated data...")
    db = Database.get_instance()

    generate_products(db)
    generate_customers(db)
    generate_orders(db)
    generate_logs(db)
    generate_code_snippets(db)
    generate_revenue(db)
    generate_sales_targets(db)

    print("\nAll data generated successfully!")


if __name__ == "__main__":
    main()