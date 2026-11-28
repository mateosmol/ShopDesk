import math
from models.product import Product


class ProductService:
    """Бізнес-логіка каталогу товарів."""

    LOW_STOCK_LIMIT = 5

    def __init__(self, database):
        self.database = database

    @staticmethod
    def validate(product):
        product.name = product.name.strip()
        product.category = product.category.strip() or "Без категорії"
        product.barcode = product.barcode.strip()
        if not product.name:
            raise ValueError("Введіть назву товару.")
        if not math.isfinite(product.price) or product.price < 0:
            raise ValueError("Ціна має бути коректним невід'ємним числом.")
        if not isinstance(product.quantity, int) or product.quantity < 0:
            raise ValueError("Кількість має бути невід'ємним цілим числом.")
        if product.price > 1_000_000_000 or product.quantity > 1_000_000_000:
            raise ValueError("Одне зі значень занадто велике.")
        return product

    def get_all(self, search=""):
        with self.database.connect() as db:
            rows = db.execute("SELECT * FROM products ORDER BY name COLLATE NOCASE").fetchall()
        products = [dict(row) for row in rows]
        query = search.strip().casefold()
        if query:
            products = [item for item in products if any(
                query in str(item[field] or "").casefold()
                for field in ("name", "category", "barcode")
            )]
        return products

    def get_by_id(self, product_id):
        with self.database.connect() as db:
            row = db.execute("SELECT * FROM products WHERE id = ?", (product_id,)).fetchone()
        return dict(row) if row else None

    def add(self, product):
        p = self.validate(product)
        try:
            with self.database.connect() as db:
                cursor = db.execute(
                    "INSERT INTO products (name, category, price, quantity, barcode) VALUES (?, ?, ?, ?, ?)",
                    (p.name, p.category, p.price, p.quantity, p.barcode or None)
                )
                return cursor.lastrowid
        except Exception as error:
            if "UNIQUE constraint failed" in str(error):
                raise ValueError("Товар із таким штрихкодом уже існує.") from error
            raise

    def update(self, product):
        if product.id is None:
            raise ValueError("Не визначено товар для редагування.")
        p = self.validate(product)
        try:
            with self.database.connect() as db:
                cursor = db.execute("""
                    UPDATE products SET name=?, category=?, price=?, quantity=?, barcode=?
                    WHERE id=?
                """, (p.name, p.category, p.price, p.quantity, p.barcode or None, p.id))
                if cursor.rowcount == 0:
                    raise ValueError("Товар не знайдено.")
        except Exception as error:
            if "UNIQUE constraint failed" in str(error):
                raise ValueError("Товар із таким штрихкодом уже існує.") from error
            raise

    def delete(self, product_id):
        with self.database.connect() as db:
            cursor = db.execute("DELETE FROM products WHERE id=?", (product_id,))
            if cursor.rowcount == 0:
                raise ValueError("Товар не знайдено.")

    def get_count(self):
        with self.database.connect() as db:
            return db.execute("SELECT COUNT(*) FROM products").fetchone()[0]

    def get_inventory_value(self):
        with self.database.connect() as db:
            return db.execute("SELECT COALESCE(SUM(price * quantity), 0) FROM products").fetchone()[0]

    def get_low_stock_products(self, threshold=LOW_STOCK_LIMIT):
        if not isinstance(threshold, int) or threshold < 0:
            raise ValueError("Поріг залишку має бути невід'ємним цілим числом.")
        with self.database.connect() as db:
            rows = db.execute("""
                SELECT * FROM products WHERE quantity < ?
                ORDER BY quantity ASC, name COLLATE NOCASE
            """, (threshold,)).fetchall()
        return [dict(row) for row in rows]

    def get_low_stock_count(self, threshold=LOW_STOCK_LIMIT):
        return len(self.get_low_stock_products(threshold))
