from models.product import Product
import math

class ProductService:
    """Бізнес-логіка каталогу товарів, відокремлена від інтерфейсу."""
    def __init__(self, database):
        self.database = database

    @staticmethod
    def validate(product):
        product.name = product.name.strip()
        product.category = product.category.strip() or "Без категорії"
        product.barcode = product.barcode.strip()
        if not product.name:
            raise ValueError("Введіть назву товару.")
        if not math.isfinite(product.price):
            raise ValueError("Введіть коректну ціну.")
        if product.price < 0 or product.quantity < 0:
            raise ValueError("Ціна та кількість не можуть бути від'ємними.")
        if product.price > 1_000_000_000 or product.quantity > 1_000_000_000:
            raise ValueError("Одне зі значень занадто велике.")
        return product

    def get_all(self, search=""):
        # casefold() забезпечує пошук без урахування регістру також для кирилиці.
        with self.database.connect() as db:
            rows = db.execute(
                "SELECT * FROM products ORDER BY name COLLATE NOCASE"
            ).fetchall()
        products = [dict(row) for row in rows]
        query = search.strip().casefold()
        if query:
            products = [item for item in products if any(
                query in str(item[field] or "").casefold()
                for field in ("name", "category", "barcode")
            )]
        return products

    def add(self, product):
        p = self.validate(product)
        try:
            with self.database.connect() as db:
                cursor = db.execute("INSERT INTO products (name, category, price, quantity, barcode) VALUES (?, ?, ?, ?, ?)",
                    (p.name, p.category, p.price, p.quantity, p.barcode or None))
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
                cursor = db.execute("""UPDATE products SET name=?, category=?, price=?, quantity=?, barcode=? WHERE id=?""",
                    (p.name, p.category, p.price, p.quantity, p.barcode or None, p.id))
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


    def get_low_stock_products(self, threshold=5):
        """Повертає товари, залишок яких менший за заданий поріг."""
        if not isinstance(threshold, int) or threshold < 0:
            raise ValueError("Поріг залишку має бути невід'ємним цілим числом.")
        with self.database.connect() as db:
            rows = db.execute(
                """SELECT * FROM products
                   WHERE quantity < ?
                   ORDER BY quantity ASC, name COLLATE NOCASE""",
                (threshold,)
            ).fetchall()
        return [dict(row) for row in rows]

    def get_low_stock_count(self, threshold=5):
        """Повертає кількість товарів із низьким залишком."""
        if not isinstance(threshold, int) or threshold < 0:
            raise ValueError("Поріг залишку має бути невід'ємним цілим числом.")
        with self.database.connect() as db:
            return db.execute(
                "SELECT COUNT(*) FROM products WHERE quantity < ?",
                (threshold,)
            ).fetchone()[0]
