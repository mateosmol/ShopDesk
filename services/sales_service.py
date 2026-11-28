from datetime import date, timedelta


class SalesService:
    """Оформлення продажів, історія чеків та статистика."""

    def __init__(self, database, low_stock_threshold=5):
        self.database = database
        self.low_stock_threshold = low_stock_threshold

    def checkout(self, cart, discount_percent=0):
        """cart: словник {product_id: quantity}. Операція виконується атомарно."""
        if not cart:
            raise ValueError("Кошик порожній.")

        try:
            discount_percent = float(discount_percent)
        except (TypeError, ValueError) as error:
            raise ValueError("Знижка має бути числом від 0 до 100%.") from error
        if not 0 <= discount_percent <= 100:
            raise ValueError("Знижка має бути від 0 до 100%.")

        normalized = {}
        for product_id, quantity in cart.items():
            if not isinstance(quantity, int) or quantity <= 0:
                raise ValueError("Кількість товару має бути додатним цілим числом.")
            normalized[int(product_id)] = quantity

        with self.database.connect() as db:
            items = []
            total = 0.0
            for product_id, quantity in normalized.items():
                product = db.execute(
                    "SELECT * FROM products WHERE id = ?", (product_id,)
                ).fetchone()
                if product is None:
                    raise ValueError(f"Товар з ID {product_id} більше не існує.")
                if product["quantity"] < quantity:
                    raise ValueError(
                        f"Недостатньо товару «{product['name']}». "
                        f"На складі: {product['quantity']}, у кошику: {quantity}."
                    )
                subtotal = round(product["price"] * quantity, 2)
                total += subtotal
                items.append((product, quantity, subtotal))

            gross_total = round(total, 2)
            discount_amount = round(gross_total * discount_percent / 100, 2)
            total = round(gross_total - discount_amount, 2)
            cursor = db.execute(
                "INSERT INTO sales (total, gross_total, discount_percent) VALUES (?, ?, ?)",
                (total, gross_total, discount_percent)
            )
            sale_id = cursor.lastrowid

            for product, quantity, subtotal in items:
                db.execute("""
                    INSERT INTO sale_items
                    (sale_id, product_id, product_name, price, quantity, subtotal)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (sale_id, product["id"], product["name"],
                      product["price"], quantity, subtotal))
                update = db.execute("""
                    UPDATE products SET quantity = quantity - ?
                    WHERE id = ? AND quantity >= ?
                """, (quantity, product["id"], quantity))
                if update.rowcount != 1:
                    raise ValueError(f"Не вдалося оновити залишок товару «{product['name']}».")

        return sale_id

    def get_sales(self, search=""):
        query = search.strip()
        with self.database.connect() as db:
            if query.isdigit():
                rows = db.execute("""
                    SELECT s.*, COUNT(si.id) AS items_count
                    FROM sales s LEFT JOIN sale_items si ON si.sale_id=s.id
                    WHERE s.id = ?
                    GROUP BY s.id ORDER BY s.id DESC
                """, (int(query),)).fetchall()
            else:
                rows = db.execute("""
                    SELECT s.*, COUNT(si.id) AS items_count
                    FROM sales s LEFT JOIN sale_items si ON si.sale_id=s.id
                    WHERE date(s.created_at, 'localtime') LIKE ?
                    GROUP BY s.id ORDER BY s.id DESC
                """, (f"%{query}%",)).fetchall() if query else db.execute("""
                    SELECT s.*, COUNT(si.id) AS items_count
                    FROM sales s LEFT JOIN sale_items si ON si.sale_id=s.id
                    GROUP BY s.id ORDER BY s.id DESC
                """).fetchall()
        return [dict(row) for row in rows]

    def get_sale_details(self, sale_id):
        with self.database.connect() as db:
            sale = db.execute("SELECT * FROM sales WHERE id=?", (sale_id,)).fetchone()
            if sale is None:
                return None, []
            items = db.execute(
                "SELECT * FROM sale_items WHERE sale_id=? ORDER BY id", (sale_id,)
            ).fetchall()
        return dict(sale), [dict(item) for item in items]

    def dashboard_stats(self):
        with self.database.connect() as db:
            today = db.execute("""
                SELECT COUNT(*) AS count, COALESCE(SUM(total), 0) AS revenue
                FROM sales WHERE date(created_at, 'localtime') = date('now', 'localtime')
            """).fetchone()
            count_products = db.execute("SELECT COUNT(*) FROM products").fetchone()[0]
            low_stock = db.execute(
                "SELECT COUNT(*) FROM products WHERE quantity < ?", (self.low_stock_threshold,)
            ).fetchone()[0]
            recent = db.execute("""
                SELECT id, total, created_at FROM sales ORDER BY id DESC LIMIT 5
            """).fetchall()
        return {
            "today_count": today["count"],
            "today_revenue": today["revenue"],
            "products_count": count_products,
            "low_stock_count": low_stock,
            "recent_sales": [dict(row) for row in recent]
        }

    def analytics(self):
        start = date.today() - timedelta(days=6)
        with self.database.connect() as db:
            rows = db.execute("""
                SELECT date(created_at, 'localtime') AS day,
                       COUNT(*) AS sales_count, COALESCE(SUM(total), 0) AS revenue
                FROM sales
                WHERE date(created_at, 'localtime') >= ?
                GROUP BY date(created_at, 'localtime')
                ORDER BY day
            """, (start.isoformat(),)).fetchall()
            top = db.execute("""
                SELECT product_name, SUM(quantity) AS quantity,
                       SUM(subtotal) AS revenue
                FROM sale_items GROUP BY product_name
                ORDER BY quantity DESC, revenue DESC LIMIT 5
            """).fetchall()
            total = db.execute("SELECT COALESCE(SUM(total), 0) FROM sales").fetchone()[0]
            sales_count = db.execute("SELECT COUNT(*) FROM sales").fetchone()[0]
        by_day = {row["day"]: dict(row) for row in rows}
        days = []
        for offset in range(7):
            day = start + timedelta(days=offset)
            days.append(by_day.get(day.isoformat(), {
                "day": day.isoformat(), "sales_count": 0, "revenue": 0
            }))
        return {
            "total_revenue": total,
            "sales_count": sales_count,
            "average_check": total / sales_count if sales_count else 0,
            "days": days,
            "top_products": [dict(row) for row in top]
        }
