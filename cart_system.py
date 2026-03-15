from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Dict, List


# -----------------------
# PRICING STRATEGIES
# -----------------------
class PricingStrategy(ABC):
    @abstractmethod
    def calculate(self, subtotal: float) -> float:
        pass


class NoDiscount(PricingStrategy):
    def calculate(self, subtotal: float) -> float:
        return subtotal


class PercentageDiscount(PricingStrategy):
    def __init__(self, percent: float):
        if not (0 <= percent <= 100):
            raise ValueError("Percent must be between 0 and 100")
        self.percent = percent

    def calculate(self, subtotal: float) -> float:
        return subtotal * (1 - self.percent / 100)


# -----------------------
# MODELS
# -----------------------
@dataclass(frozen=True)
class Product:
    sku: str
    name: str
    price: float


@dataclass
class CartItem:
    product: Product
    qty: int = 1

    def subtotal(self) -> float:
        if self.qty < 1:
            raise ValueError("Quantity must be >= 1")
        return self.product.price * self.qty


# -----------------------
# SHOPPING CART
# -----------------------
class ShoppingCart:
    def __init__(self, strategy: PricingStrategy):
        self._items: Dict[str, CartItem] = {}
        self.strategy = strategy

    def add(self, product: Product, qty: int = 1) -> None:
        if qty < 1:
            raise ValueError("Quantity must be >= 1")
        if product.sku in self._items:
            self._items[product.sku].qty += qty
        else:
            self._items[product.sku] = CartItem(product, qty)

    def remove(self, sku: str) -> None:
        if sku not in self._items:
            raise KeyError(f"Product {sku} not in cart")
        del self._items[sku]

    def subtotal(self) -> float:
        return sum(item.subtotal() for item in self._items.values())

    def total(self) -> float:
        return self.strategy.calculate(self.subtotal())

    def list_items(self) -> List[str]:
        lines = []
        for item in self._items.values():
            lines.append(f"{item.product.name} x{item.qty} = {item.subtotal():.2f}")
        return lines


# -----------------------
# CLI EXAMPLE
# -----------------------
def main():
    # Product catalog
    p1 = Product("SKU001", "Laptop", 50000)
    p2 = Product("SKU002", "Mouse", 1500)
    p3 = Product("SKU003", "Keyboard", 2000)

    # Cart with 10% discount
    cart = ShoppingCart(PercentageDiscount(10))

    # Add products
    cart.add(p1)
    cart.add(p2, 2)
    cart.add(p3, 1)

    print("Cart Items:")
    for line in cart.list_items():
        print(line)

    print("Subtotal:", cart.subtotal())
    print("Total (after discount):", cart.total())

    # Remove an item
    cart.remove("SKU002")
    print("\nCart after removing Mouse:")
    for line in cart.list_items():
        print(line)
    print("Subtotal:", cart.subtotal())
    print("Total (after discount):", cart.total())


if __name__ == "__main__":
    main()