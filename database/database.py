import sqlite3
from pathlib import Path


class ClosingConnection(sqlite3.Connection):
    """Контекстне з'єднання, яке закривається після завершення операції."""

    def __exit__(self, exc_type, exc_value, traceback):
        try:
            return super().__exit__(exc_type, exc_value, traceback)
        finally:
            self.close()


class Database:
    """Керує підключенням та структурою локальної SQLite-бази."""

    def __init__(self, db_path=None):
        self.db_path = str(db_path or Path(__file__).resolve().parent / "shopdesk.db")
        self.initialize()

    def connect(self):
        connection = sqlite3.connect(self.db_path, factory=ClosingConnection)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def initialize(self):
        with self.connect() as db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS products (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    category TEXT NOT NULL DEFAULT 'Без категорії',
                    price REAL NOT NULL CHECK(price >= 0),
                    quantity INTEGER NOT NULL DEFAULT 0 CHECK(quantity >= 0),
                    barcode TEXT UNIQUE,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
            """)
            db.execute("""
                CREATE TABLE IF NOT EXISTS sales (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    total REAL NOT NULL CHECK(total >= 0),
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    gross_total REAL NOT NULL DEFAULT 0,
                    discount_percent REAL NOT NULL DEFAULT 0
                )
            """)
            sale_columns = {
                row["name"] for row in db.execute("PRAGMA table_info(sales)").fetchall()
            }
            if "gross_total" not in sale_columns:
                db.execute("ALTER TABLE sales ADD COLUMN gross_total REAL NOT NULL DEFAULT 0")
                db.execute("UPDATE sales SET gross_total = total WHERE gross_total = 0")
            if "discount_percent" not in sale_columns:
                db.execute("ALTER TABLE sales ADD COLUMN discount_percent REAL NOT NULL DEFAULT 0")

            db.execute("""
                CREATE TABLE IF NOT EXISTS sale_items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    sale_id INTEGER NOT NULL REFERENCES sales(id) ON DELETE CASCADE,
                    product_id INTEGER REFERENCES products(id) ON DELETE SET NULL,
                    product_name TEXT NOT NULL,
                    price REAL NOT NULL,
                    quantity INTEGER NOT NULL CHECK(quantity > 0),
                    subtotal REAL NOT NULL
                )
            """)
            db.execute("CREATE INDEX IF NOT EXISTS idx_sales_created_at ON sales(created_at)")
            db.execute("CREATE INDEX IF NOT EXISTS idx_sale_items_sale_id ON sale_items(sale_id)")
