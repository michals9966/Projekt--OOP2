from __future__ import annotations

from decimal import Decimal, ROUND_HALF_UP
from typing import Sequence

from .interfaces import DiscountStrategy, PromoCodeTerms
from .money import Money


class NoDiscount(DiscountStrategy):

    def calculate_discount(self, total: Money) -> Money:
        return Money.zero()

    def description(self) -> str:
        return "Brak rabatu"


class StudentDiscount(DiscountStrategy):

    def calculate_discount(self, total: Money) -> Money:
        discount = (total.amount * Decimal("0.15")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        return Money(discount)

    def description(self) -> str:
        return "Rabat studencki -15%"


class TeacherDiscount(DiscountStrategy):

    def calculate_discount(self, total: Money) -> Money:
        discount = (total.amount * Decimal("0.10")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        return Money(discount)

    def description(self) -> str:
        return "Rabat dla wykładowców -10%"


class PromoCodeDiscount(DiscountStrategy):
    def __init__(self, code: str, terms: Sequence[PromoCodeTerms]) -> None:
        self._code = code.strip().upper()
        self._terms = {term.code.strip().upper(): term for term in terms}

    def _selected_term(self) -> PromoCodeTerms | None:
        return self._terms.get(self._code)

    def calculate_discount(self, total: Money) -> Money:
        term = self._selected_term()
        if term is None:
            return Money.zero()
        discount = (total.amount * term.rate).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        return Money(discount)

    def description(self) -> str:
        term = self._selected_term()
        if term is None:
            if not self._code:
                return "Kod promocyjny (brak kodu)"
            return f"Kod promocyjny nieprawidłowy: {self._code}"
        return term.description

    def is_valid(self) -> bool:
        return self._selected_term() is not None

    def validation_message(self) -> str:
        if self.is_valid():
            return ""
        if not self._code:
            return "Podaj kod promocyjny."
        return f"Błędny kod promocyjny: {self._code}"
