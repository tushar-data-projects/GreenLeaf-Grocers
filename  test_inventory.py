def test_basic_calculation():
    price = 50
    quantity = 2

    total = price * quantity

    assert total == 100


def test_product_total_calculation():
    price = 65
    quantity = 3

    total = price * quantity

    assert total == 195


def test_discount_calculation():
    total = 500
    discount_percent = 10

    discount = total * discount_percent / 100
    final_total = total - discount

    assert final_total == 450

    