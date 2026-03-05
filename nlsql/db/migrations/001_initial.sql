-- users(id, email, name, created_at, plan, country, is_active)
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT UNIQUE NOT NULL,
    name TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    plan TEXT CHECK(plan IN ('free', 'pro', 'enterprise')),
    country TEXT,
    is_active BOOLEAN DEFAULT 1
);

-- products(id, name, category, price, stock_quantity, created_at)
CREATE TABLE products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    category TEXT,
    price REAL NOT NULL,
    stock_quantity INTEGER DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- orders(id, user_id, created_at, status, total_amount)
CREATE TABLE orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    status TEXT CHECK(status IN ('pending', 'completed', 'cancelled')),
    total_amount REAL DEFAULT 0,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- order_items(id, order_id, product_id, quantity, unit_price)
CREATE TABLE order_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL,
    unit_price REAL NOT NULL,
    FOREIGN KEY (order_id) REFERENCES orders(id),
    FOREIGN KEY (product_id) REFERENCES products(id)
);

-- events(id, user_id, event_type, properties, occurred_at)
CREATE TABLE events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    event_type TEXT NOT NULL,
    properties TEXT, -- JSON string
    occurred_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- subscriptions(id, user_id, plan, started_at, ended_at, amount_monthly)
CREATE TABLE subscriptions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    plan TEXT NOT NULL,
    started_at DATETIME NOT NULL,
    ended_at DATETIME,
    amount_monthly REAL NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id)
);
