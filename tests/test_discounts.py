from decimal import Decimal

from pobyku.domain.discounts import NoDiscount, PromoCodeDiscount, StudentDiscount, TeacherDiscount
from pobyku.domain.interfaces import PromoCodeTerms
from pobyku.domain.money import Money


PROMO_TERMS = (
    PromoCodeTerms("POBYKU10", Decimal("0.10"), "Kod POBYKU10 -10%"),
    PromoCodeTerms("BURGER20", Decimal("0.20"), "Kod BURGER20 -20%"),
)


def test_no_discount_returns_zero():
    strategy = NoDiscount()
    assert strategy.calculate_discount(Money.from_str("100.00")) == Money.from_str("0.00")


def test_student_discount_calculates_15_percent():
    strategy = StudentDiscount()
    assert strategy.calculate_discount(Money.from_str("100.00")) == Money.from_str("15.00")


def test_teacher_discount_calculates_10_percent():
    strategy = TeacherDiscount()
    assert strategy.calculate_discount(Money.from_str("70.00")) == Money.from_str("7.00")


def test_promo_code_discount_accepts_valid_code():
    strategy = PromoCodeDiscount("POBYKU10", PROMO_TERMS)
    assert strategy.calculate_discount(Money.from_str("50.00")) == Money.from_str("5.00")


def test_promo_code_discount_rejects_invalid_code():
    strategy = PromoCodeDiscount("ZLYKOD", PROMO_TERMS)
    assert strategy.calculate_discount(Money.from_str("50.00")) == Money.from_str("0.00")
    assert "nieprawidłowy" in strategy.description().lower()


def test_promo_code_discount_uses_injected_terms():
    terms = (PromoCodeTerms("TEST15", Decimal("0.15"), "Kod TEST15 -15%"),)
    strategy = PromoCodeDiscount("TEST15", terms)

    assert strategy.calculate_discount(Money.from_str("100.00")) == Money.from_str("15.00")
    assert strategy.description() == "Kod TEST15 -15%"
