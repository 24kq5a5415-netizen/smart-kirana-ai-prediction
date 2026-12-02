
import sqlite3


def create_database():

    conn = sqlite3.connect("kirana.db")
    cursor = conn.cursor()

    # --------------------------------
    # 1. STORES TABLE
    # --------------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS stores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            store_name TEXT NOT NULL,
            owner_name TEXT,
            mobile TEXT,
            state TEXT,
            district TEXT,
            area TEXT,
            address TEXT
        )
    """)

    # --------------------------------
    # 2. PRODUCTS TABLE
    # --------------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT,
            price REAL,
            quantity INTEGER,
            store_id INTEGER
        )
    """)

    # --------------------------------
    # 3. CUSTOMERS TABLE
    # --------------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            mobile TEXT NOT NULL,
            store_id INTEGER
        )
    """)

    # --------------------------------
    # 4. USERS TABLE
    # --------------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            username TEXT UNIQUE NOT NULL,
            mobile TEXT NOT NULL,
            password_hash TEXT NOT NULL,
            password_salt TEXT NOT NULL,
            role TEXT NOT NULL CHECK (
                role IN ('owner', 'customer')
            ),
            store_id INTEGER,
            FOREIGN KEY (store_id) REFERENCES stores(id)
        )
    """)

    # --------------------------------
    # 5. CREATE DEFAULT STORE
    # --------------------------------

    cursor.execute("SELECT id FROM stores LIMIT 1")
    store = cursor.fetchone()

    if store is None:

        cursor.execute("""
            INSERT INTO stores (store_name)
            VALUES ('Default Kirana Store')
        """)

        default_store_id = cursor.lastrowid

    else:
        default_store_id = store[0]

    # --------------------------------
    # 6. DATABASE COLUMN MIGRATION
    # --------------------------------

    cursor.execute("PRAGMA table_info(products)")
    product_columns = [
        column[1] for column in cursor.fetchall()
    ]

    if "store_id" not in product_columns:
        cursor.execute("""
            ALTER TABLE products
            ADD COLUMN store_id INTEGER
        """)

    cursor.execute("PRAGMA table_info(customers)")
    customer_columns = [
        column[1] for column in cursor.fetchall()
    ]

    if "store_id" not in customer_columns:
        cursor.execute("""
            ALTER TABLE customers
            ADD COLUMN store_id INTEGER
        """)

    # Assign existing products to the default store
    cursor.execute("""
        UPDATE products
        SET store_id = ?
        WHERE store_id IS NULL
    """, (default_store_id,))

    # Assign existing customers to the default store
    cursor.execute("""
        UPDATE customers
        SET store_id = ?
        WHERE store_id IS NULL
    """, (default_store_id,))

    # --------------------------------
    # 7. SALES TABLE
    # --------------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            invoice_number TEXT UNIQUE NOT NULL,
            store_id INTEGER NOT NULL,
            customer_name TEXT NOT NULL,
            customer_mobile TEXT NOT NULL,
            order_type TEXT NOT NULL,
            payment_method TEXT,
            subtotal REAL NOT NULL,
            total_amount REAL NOT NULL,
            order_status TEXT DEFAULT 'Completed',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (store_id) REFERENCES stores(id)
        )
    """)

    # --------------------------------
    # 8. SALE ITEMS TABLE
    # --------------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sale_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sale_id INTEGER NOT NULL,
            product_id INTEGER,
            product_name TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            unit_price REAL NOT NULL,
            line_total REAL NOT NULL,
            FOREIGN KEY (sale_id) REFERENCES sales(id)
        )
    """)

    # --------------------------------
    # 9. DATABASE INDEXES
    # --------------------------------

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_products_store
        ON products(store_id)
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_customers_store
        ON customers(store_id)
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_sales_store
        ON sales(store_id)
    """)

    conn.commit()
    conn.close()

    print("Smart Kirana Database Created Successfully!")


# Run database creation
if __name__ == "__main__":
    create_database()
