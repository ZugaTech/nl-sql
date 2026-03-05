import sqlite3
import random
import json
from datetime import datetime, timedelta

def seed_db(db_path: str):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Read schema
    with open("nlsql/db/migrations/001_initial.sql", "r") as f:
        cursor.executescript(f.read())

    countries = ["USA", "Canada", "UK", "Germany", "France", "Japan", "Australia"]
    categories = ["Electronics", "Clothing", "Home", "Books", "Toys"]
    event_types = ["login", "view_product", "add_to_cart", "checkout", "logout"]
    plans = ["free", "pro", "enterprise"]

    # Seed Users
    users = []
    for i in range(100):
        name = f"User {i}"
        email = f"user{i}@example.com"
        plan = random.choice(plans)
        country = random.choice(countries)
        created_at = datetime.now() - timedelta(days=random.randint(0, 365))
        cursor.execute(
            "INSERT INTO users (name, email, plan, country, created_at) VALUES (?, ?, ?, ?, ?)",
            (name, email, plan, country, created_at)
        )
        users.append(cursor.lastrowid)

    # Seed Products
    products = []
    for i in range(50):
        name = f"Product {i}"
        category = random.choice(categories)
        price = round(random.uniform(10.0, 500.0), 2)
        stock = random.randint(0, 100)
        cursor.execute(
            "INSERT INTO products (name, category, price, stock_quantity) VALUES (?, ?, ?, ?)",
            (name, category, price, stock)
        )
        products.append((cursor.lastrowid, price))

    # Seed Orders & Items
    for i in range(200):
        user_id = random.choice(users)
        status = random.choice(["pending", "completed", "cancelled"])
        created_at = datetime.now() - timedelta(days=random.randint(0, 30))
        
        cursor.execute(
            "INSERT INTO orders (user_id, status, created_at) VALUES (?, ?, ?)",
            (user_id, status, created_at)
        )
        order_id = cursor.lastrowid
        
        total_amount = 0
        num_items = random.randint(1, 5)
        for _ in range(num_items):
            product_id, price = random.choice(products)
            quantity = random.randint(1, 3)
            cursor.execute(
                "INSERT INTO order_items (order_id, product_id, quantity, unit_price) VALUES (?, ?, ?, ?)",
                (order_id, product_id, quantity, price)
            )
            total_amount += price * quantity
        
        cursor.execute("UPDATE orders SET total_amount = ? WHERE id = ?", (total_amount, order_id))

    # Seed Events
    for i in range(1000):
        user_id = random.choice(users)
        event_type = random.choice(event_types)
        properties = json.dumps({"source": "web", "browser": "chrome"})
        occurred_at = datetime.now() - timedelta(minutes=random.randint(0, 43200))
        cursor.execute(
            "INSERT INTO events (user_id, event_type, properties, occurred_at) VALUES (?, ?, ?, ?)",
            (user_id, event_type, properties, occurred_at)
        )

    # Seed Subscriptions
    for u_id in random.sample(users, 80):
        plan = random.choice(["pro", "enterprise"])
        started_at = datetime.now() - timedelta(days=random.randint(30, 180))
        amount = 19.99 if plan == "pro" else 99.99
        cursor.execute(
            "INSERT INTO subscriptions (user_id, plan, started_at, amount_monthly) VALUES (?, ?, ?, ?)",
            (u_id, plan, started_at, amount)
        )

    conn.commit()
    conn.close()
    print(f"Database seeded successfully at {db_path}")

if __name__ == "__main__":
    seed_db("sample.db")
