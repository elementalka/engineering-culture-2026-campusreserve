import pytest

from legacy.pricing import calculate_order_total


def test_empty_local_order_costs_zero():
    assert calculate_order_total([], "guest", None, "local") == 0


def test_empty_order_still_uses_the_national_delivery_tariff():
    assert calculate_order_total([], "guest", None, "national") == 60


def test_one_item_uses_its_price():
    assert calculate_order_total([{"price": 125, "quantity": 1}], "guest", None, "local") == 125


@pytest.mark.parametrize(
    "invalid_line",
    [
        {"price": 99, "quantity": 0},
        {"price": 99, "quantity": -1},
        {"price": 0, "quantity": 10},
        {"price": -99, "quantity": 10},
    ],
    ids=["zero-quantity", "negative-quantity", "zero-price", "negative-price"],
)
def test_invalid_line_does_not_change_other_lines(invalid_line):
    items = [{"price": 125, "quantity": 1}, invalid_line]
    assert calculate_order_total(items, "guest", None, "local") == 125


@pytest.mark.parametrize(("quantity", "expected"), [(9, 225), (10, 237.5), (11, 261.25)])
def test_bulk_discount_starts_at_ten_units_per_line(quantity, expected):
    items = [{"price": 25, "quantity": quantity}]
    assert calculate_order_total(items, "guest", None, "local") == expected


def test_bulk_quantity_is_evaluated_separately_for_each_line():
    items = [{"price": 20, "quantity": 5}, {"price": 25, "quantity": 5}]
    assert calculate_order_total(items, "guest", None, "local") == 225


def test_customer_tier_uses_the_already_discounted_line_subtotal():
    items = [{"price": 52, "quantity": 10}]
    assert calculate_order_total(items, "regular", None, "local") == 494


@pytest.mark.parametrize(
    ("customer", "subtotal", "expected"),
    [
        ("regular", 500, 500),
        ("regular", 501, 475.95),
        ("regular", 1000, 950),
        ("regular", 1001, 900.90),
        ("vip", 500, 500),
        ("vip", 501, 450.90),
        ("vip", 1000, 900),
        ("vip", 1001, 850.85),
        ("staff", 500, 500),
        ("staff", 501, 425.85),
        ("staff", 1000, 850),
        ("staff", 1001, 800.80),
        ("guest", 1001, 1001),
    ],
)
def test_customer_discount_uses_strict_thresholds(customer, subtotal, expected):
    items = [{"price": subtotal, "quantity": 1}]
    assert calculate_order_total(items, customer, None, "local") == expected


def test_welcome_takes_five_percent_after_staff_discount():
    items = [{"price": 1000, "quantity": 1}]
    assert calculate_order_total(items, "staff", "WELCOME", "local") == 807.50


@pytest.mark.parametrize(("subtotal", "expected"), [(299, 299), (300, 300), (301, 251)])
def test_spring_coupon_starts_strictly_above_three_hundred(subtotal, expected):
    items = [{"price": subtotal, "quantity": 1}]
    assert calculate_order_total(items, "guest", "SPRING", "local") == expected


def test_spring_threshold_uses_subtotal_after_bulk_discount():
    # 315 мінус 5% за кількість дає 299,25 і не досягає порога промокоду.
    items = [{"price": 31.5, "quantity": 10}]
    assert calculate_order_total(items, "guest", "SPRING", "local") == 299.25


def test_unknown_promo_keeps_the_subtotal():
    items = [{"price": 400, "quantity": 1}]
    assert calculate_order_total(items, "guest", "UNKNOWN", "local") == 400


@pytest.mark.parametrize(
    ("region", "subtotal", "expected"),
    [
        ("local", 800, 800),
        ("national", 799, 859),
        ("national", 800, 860),
        ("national", 801, 801),
        ("international", 799, 949),
        ("international", 800, 950),
        ("international", 801, 901),
        ("other", 801, 901),
    ],
)
def test_delivery_uses_the_region_and_its_strict_threshold(region, subtotal, expected):
    items = [{"price": subtotal, "quantity": 1}]
    assert calculate_order_total(items, "guest", None, region) == expected


def test_coupon_can_move_order_below_free_delivery_threshold():
    items = [{"price": 830, "quantity": 1}]
    assert calculate_order_total(items, "guest", "WELCOME", "national") == 848.50


def test_spring_coupon_is_applied_before_the_delivery_tariff():
    items = [{"price": 830, "quantity": 1}]
    assert calculate_order_total(items, "guest", "SPRING", "national") == 840


def test_rounding_is_applied_once_after_summing_lines():
    items = [{"price": 1.234, "quantity": 1}, {"price": 1.234, "quantity": 1}]
    assert calculate_order_total(items, "guest", None, "local") == 2.47
