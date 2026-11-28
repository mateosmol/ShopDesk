from dataclasses import dataclass


@dataclass
class Product:
    name: str
    category: str
    price: float
    quantity: int
    barcode: str = ""
    id: int | None = None
