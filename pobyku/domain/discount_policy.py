from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Callable, Sequence

from .discounts import NoDiscount, PromoCodeDiscount, StudentDiscount, TeacherDiscount
from .interfaces import (
    DiscountOptionView,
    DiscountPolicy,
    DiscountSelection,
    DiscountStrategy,
    PromoCodeTerms,
)


@dataclass(frozen=True)
class DiscountOption:
    name: str
    requires_promo_code: bool
    create_discount: Callable[[str], DiscountStrategy]


class ConfigurableDiscountPolicy(DiscountPolicy):
    def __init__(
        self,
        options: Sequence[DiscountOption],
        fallback: DiscountStrategy,
    ) -> None:
        self._options = tuple(options)
        self._fallback = fallback

    def get_options(self) -> Sequence[DiscountOptionView]:
        return tuple(
            DiscountOptionView(option.name, option.requires_promo_code)
            for option in self._options
        )

    def create(self, option_name: str, promo_code: str = "") -> DiscountSelection:
        for option in self._options:
            if option.name == option_name:
                discount = option.create_discount(promo_code)
                is_valid = discount.is_valid()
                message = discount.validation_message() if not is_valid else ""
                return DiscountSelection(
                    discount=discount,
                    requires_promo_code=option.requires_promo_code,
                    is_valid=is_valid,
                    message=message,
                )
        return DiscountSelection(
            discount=self._fallback,
            requires_promo_code=False,
            is_valid=False,
            message="Nieznana opcja rabatu",
        )


def create_default_discount_options() -> tuple[DiscountOption, ...]:
    promo_terms = (
        PromoCodeTerms("POBYKU10", Decimal("0.10"), "Kod POBYKU10 -10%"),
        PromoCodeTerms("BURGER20", Decimal("0.20"), "Kod BURGER20 -20%"),
    )
    return (
        DiscountOption("Brak rabatu", False, lambda _code: NoDiscount()),
        DiscountOption("Rabat studencki (-15%)", False, lambda _code: StudentDiscount()),
        DiscountOption("Rabat dla wykładowców (-10%)", False, lambda _code: TeacherDiscount()),
        DiscountOption("Kod promocyjny", True, lambda code: PromoCodeDiscount(code, promo_terms)),
    )
