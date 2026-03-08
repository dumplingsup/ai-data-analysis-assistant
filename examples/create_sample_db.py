"""Sample database creation for testing."""

import sqlite3
import os


def create_sample_database(db_path: str = "./test.db"):
    """Create sample database for testing."""

    # Remove existing database
    if os.path.exists(db_path):
        os.remove(db_path)

    # Create connection
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Create products table
    cursor.execute("""
        CREATE TABLE products (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            category TEXT,
            price REAL
        )
    """)

    # Create orders table
    cursor.execute("""
        CREATE TABLE orders (
            id INTEGER PRIMARY KEY,
            product_id INTEGER,
            quantity INTEGER,
            total REAL,
            date TEXT,
            FOREIGN KEY (product_id) REFERENCES products(id)
        )
    """)

    # Create customers table
    cursor.execute("""
        CREATE TABLE customers (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT,
            city TEXT
        )
    """)

    # Insert sample data
    products = [
        (1, 'Product A', 'Electronics', 99.99),
        (2, 'Product B', 'Electronics', 149.99),
        (3, 'Product C', 'Clothing', 49.99),
        (4, 'Product D', 'Clothing', 79.99),
        (5, 'Product E', 'Home', 29.99),
    ]
    cursor.executemany("INSERT INTO products VALUES (?, ?, ?, ?)", products)

    orders = [
        (1, 1, 2, 199.98, '2026-01-15'),
        (2, 2, 1, 149.99, '2026-01-16'),
        (3, 3, 3, 149.97, '2026-01-17'),
        (4, 1, 1, 99.99, '2026-01-18'),
        (5, 4, 2, 159.98, '2026-01-19'),
        (6, 5, 4, 119.96, '2026-01-20'),
        (7, 2, 2, 299.98, '2026-02-01'),
        (8, 3, 1, 49.99, '2026-02-02'),
        (9, 1, 3, 299.97, '2026-02-03'),
        (10, 4, 1, 79.99, '2026-02-04'),
    ]
    cursor.executemany("INSERT INTO orders VALUES (?, ?, ?, ?, ?)", orders)

    customers = [
        (1, 'John Doe', 'john@example.com', 'New York'),
        (2, 'Jane Smith', 'jane@example.com', 'Los Angeles'),
        (3, 'Bob Johnson', 'bob@example.com', 'Chicago'),
        (4, 'Alice Brown', 'alice@example.com', 'Houston'),
    ]
    cursor.executemany("INSERT INTO customers VALUES (?, ?, ?, ?)", customers)

    # Commit and close
    conn.commit()
    conn.close()

    print(f"Sample database created: {db_path}")
    print("Tables: products, orders, customers")
    print(f"Products: {len(products)}, Orders: {len(orders)}, Customers: {len(customers)}")


if __name__ == "__main__":
    create_sample_database()
