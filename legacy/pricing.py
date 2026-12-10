"""Розрахунок вартості замовлення за рядками, знижками й доставкою."""

BULK_MIN_QUANTITY = 10
BULK_DISCOUNT_RATE = 0.05

CUSTOMER_DISCOUNT_THRESHOLD = 500
CUSTOMER_HIGH_DISCOUNT_THRESHOLD = 1000
# У кожному рядку: тип клієнта, звичайна ставка, підвищена ставка.
CUSTOMER_DISCOUNT_RATES = (
    ("regular", 0.05, 0.10),
    ("vip", 0.10, 0.15),
    ("staff", 0.15, 0.20),
)

WELCOME_DISCOUNT_RATE = 0.05
SPRING_DISCOUNT_THRESHOLD = 300
SPRING_DISCOUNT_AMOUNT = 50

DELIVERY_DISCOUNT_THRESHOLD = 800
NATIONAL_DELIVERY_FEE = 60
OTHER_DELIVERY_FEE = 150
DISCOUNTED_OTHER_DELIVERY_FEE = 100


def calculate_order_total(items, customer_type, promo_code, region):
    total = _lines_subtotal(items)
    total = _apply_customer_discount(total, customer_type)
    total = _apply_promo_discount(total, promo_code)
    total = total + _delivery_fee(total, region)
    if total < 0:
        total = 0
    return round(total, 2)


def _lines_subtotal(items):
    subtotal = 0
    for item in items:
        quantity = item["quantity"]
        if not quantity > 0:
            continue
        price = item["price"]
        if not price > 0:
            continue

        line = price * quantity
        if quantity >= BULK_MIN_QUANTITY:
            line = line - line * BULK_DISCOUNT_RATE
        subtotal = subtotal + line
    return subtotal


def _apply_customer_discount(total, customer_type):
    if not total > CUSTOMER_DISCOUNT_THRESHOLD:
        return total

    for customer, rate, high_rate in CUSTOMER_DISCOUNT_RATES:
        if customer_type == customer:
            discount_rate = high_rate if total > CUSTOMER_HIGH_DISCOUNT_THRESHOLD else rate
            return total - total * discount_rate
    return total


def _apply_promo_discount(total, promo_code):
    if promo_code == "WELCOME":
        total = total - total * WELCOME_DISCOUNT_RATE
    if promo_code == "SPRING" and total > SPRING_DISCOUNT_THRESHOLD:
        total = total - SPRING_DISCOUNT_AMOUNT
    return total


def _delivery_fee(total, region):
    if region == "local":
        return 0

    discounted = total > DELIVERY_DISCOUNT_THRESHOLD
    if region == "national":
        return 0 if discounted else NATIONAL_DELIVERY_FEE
    return DISCOUNTED_OTHER_DELIVERY_FEE if discounted else OTHER_DELIVERY_FEE
