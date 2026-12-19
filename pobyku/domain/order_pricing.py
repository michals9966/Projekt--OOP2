from __future__ import annotations

from .interfaces import DiscountStrategy, OrderPricing
from .money import Money


class DefaultOrderPricing(OrderPricing):
    def __init__(self, discount: DiscountStrategy) -> None:
        self._discount = discount

    def set_discount(self, discount: DiscountStrategy) -> None:
        self._discount = discount

    def get_discount(self) -> DiscountStrategy:
        return self._discount

    def get_discount_amount(self, total: Money) -> Money:
        discount = self._discount.calculate_discount(total)
        if total < discount:
            return total
        if discount < Money.zero():
            return Money.zero()
        return discount

    def get_payable_total(self, total: Money) -> Money:
        return total - self.get_discount_amount(total)
