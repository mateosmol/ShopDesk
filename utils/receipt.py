from datetime import datetime


def build_receipt(sale, items, store_name="ShopDesk", footer="Дякуємо за покупку!"):
    gross = sale.get("gross_total", sale["total"])
    discount = sale.get("discount_percent", 0)
    lines = [
        store_name,
        "=" * 36,
        f"Чек №{sale['id']}",
        f"Дата: {sale['created_at']}",
        "-" * 36,
    ]
    for item in items:
        lines.append(item["product_name"])
        lines.append(
            f"  {item['quantity']} x {item['price']:.2f} = {item['subtotal']:.2f} грн"
        )
    lines.extend([
        "-" * 36,
        f"Сума без знижки: {gross:.2f} грн",
        f"Знижка: {discount:.2f}%",
        f"РАЗОМ: {sale['total']:.2f} грн",
        "=" * 36,
        footer,
        "",
    ])
    return "\n".join(lines)
