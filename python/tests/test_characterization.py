"""Characterization tests for the Supermarket Receipt kata.

They record what the code does TODAY, before refactoring, including one
known quirk (see test_two_for_amount_odd_quantity_quirk). They must pass
before and after every refactoring. Run from the python folder:
    python -m pytest
"""
import pytest

from catalog import SupermarketCatalog
from model_objects import Product, ProductUnit, SpecialOfferType
from receipt_printer import ReceiptPrinter
from shopping_cart import ShoppingCart
from teller import Teller


class FakeCatalog(SupermarketCatalog):
    def __init__(self):
        self.products = {}
        self.prices = {}

    def add_product(self, product, price):
        self.products[product.name] = product
        self.prices[product.name] = price

    def unit_price(self, product):
        return self.prices[product.name]


def checkout(offer_type, argument, quantity, unit_price=1.0):
    """Check out `quantity` of one product with one special offer."""
    catalog = FakeCatalog()
    product = Product("item", ProductUnit.EACH)
    catalog.add_product(product, unit_price)
    teller = Teller(catalog)
    teller.add_special_offer(offer_type, product, argument)
    cart = ShoppingCart()
    cart.add_item_quantity(product, quantity)
    return teller.checks_out_articles_from(cart)


def discount_amounts(receipt):
    return [d.discount_amount for d in receipt.discounts]


# ---------- no offers ----------

def test_total_without_offers_is_sum_of_item_prices():
    catalog = FakeCatalog()
    toothbrush = Product("toothbrush", ProductUnit.EACH)
    apples = Product("apples", ProductUnit.KILO)
    catalog.add_product(toothbrush, 0.5)
    catalog.add_product(apples, 2.0)
    cart = ShoppingCart()
    cart.add_item(toothbrush)
    cart.add_item_quantity(apples, 2.5)
    receipt = Teller(catalog).checks_out_articles_from(cart)
    assert receipt.total_price() == pytest.approx(5.5)
    assert receipt.discounts == []


def test_same_product_added_twice_gives_two_receipt_lines():
    catalog = FakeCatalog()
    rice = Product("rice", ProductUnit.EACH)
    catalog.add_product(rice, 2.0)
    cart = ShoppingCart()
    cart.add_item(rice)
    cart.add_item(rice)
    receipt = Teller(catalog).checks_out_articles_from(cart)
    assert len(receipt.items) == 2
    assert cart.product_quantities[rice] == 2.0


def test_offer_for_other_product_is_ignored():
    catalog = FakeCatalog()
    rice = Product("rice", ProductUnit.EACH)
    beans = Product("beans", ProductUnit.EACH)
    catalog.add_product(rice, 2.0)
    catalog.add_product(beans, 1.0)
    teller = Teller(catalog)
    teller.add_special_offer(SpecialOfferType.TEN_PERCENT_DISCOUNT, beans, 10.0)
    cart = ShoppingCart()
    cart.add_item(rice)
    receipt = teller.checks_out_articles_from(cart)
    assert receipt.discounts == []


def test_product_with_name_lookup():
    catalog = FakeCatalog()
    rice = Product("rice", ProductUnit.EACH)
    catalog.add_product(rice, 2.0)
    teller = Teller(catalog)
    assert teller.product_with_name("rice") is rice
    assert teller.product_with_name("unknown") is None


# ---------- THREE_FOR_TWO ----------

@pytest.mark.parametrize("quantity, expected_discount", [
    (3, -1.0),
    (4, -1.0),
    (5, -1.0),
    (6, -2.0),
    (9, -3.0),
])
def test_three_for_two_discount(quantity, expected_discount):
    receipt = checkout(SpecialOfferType.THREE_FOR_TWO, None, quantity)
    assert discount_amounts(receipt) == [pytest.approx(expected_discount)]
    assert receipt.discounts[0].description == "3 for 2"


@pytest.mark.parametrize("quantity", [1, 2])
def test_three_for_two_needs_three_items(quantity):
    receipt = checkout(SpecialOfferType.THREE_FOR_TWO, None, quantity)
    assert receipt.discounts == []


# ---------- TEN_PERCENT_DISCOUNT ----------

def test_ten_percent_discount():
    receipt = checkout(SpecialOfferType.TEN_PERCENT_DISCOUNT, 10.0, 2, unit_price=2.0)
    assert discount_amounts(receipt) == [pytest.approx(-0.4)]
    assert receipt.discounts[0].description == "10.0% off"


def test_ten_percent_discount_applies_to_a_single_item():
    receipt = checkout(SpecialOfferType.TEN_PERCENT_DISCOUNT, 20.0, 1, unit_price=5.0)
    assert discount_amounts(receipt) == [pytest.approx(-1.0)]
    assert receipt.discounts[0].description == "20.0% off"


# ---------- TWO_FOR_AMOUNT ----------

@pytest.mark.parametrize("quantity, expected_discount", [
    (2, -0.5),
    (4, -1.0),
    (6, -1.5),
])
def test_two_for_amount_even_quantities(quantity, expected_discount):
    receipt = checkout(SpecialOfferType.TWO_FOR_AMOUNT, 1.5, quantity)
    assert discount_amounts(receipt) == [pytest.approx(expected_discount)]
    assert receipt.discounts[0].description == "2 for 1.5"


def test_two_for_amount_needs_two_items():
    receipt = checkout(SpecialOfferType.TWO_FOR_AMOUNT, 1.5, 1)
    assert receipt.discounts == []


def test_two_for_amount_odd_quantity_quirk():
    # Current behaviour (looks like a bug, deliberately preserved):
    # for 3 items the "discount" is POSITIVE, so the customer pays more.
    receipt = checkout(SpecialOfferType.TWO_FOR_AMOUNT, 1.5, 3)
    assert discount_amounts(receipt) == [pytest.approx(0.25)]
    assert receipt.total_price() == pytest.approx(3.25)


# ---------- FIVE_FOR_AMOUNT ----------

@pytest.mark.parametrize("quantity, expected_discount", [
    (5, -1.0),
    (7, -1.0),
    (10, -2.0),
])
def test_five_for_amount_discount(quantity, expected_discount):
    receipt = checkout(SpecialOfferType.FIVE_FOR_AMOUNT, 4.0, quantity)
    assert discount_amounts(receipt) == [pytest.approx(expected_discount)]
    assert receipt.discounts[0].description == "5 for 4.0"


def test_five_for_amount_needs_five_items():
    receipt = checkout(SpecialOfferType.FIVE_FOR_AMOUNT, 4.0, 4)
    assert receipt.discounts == []


# ---------- total including discounts ----------

def test_total_includes_discount():
    receipt = checkout(SpecialOfferType.THREE_FOR_TWO, None, 3, unit_price=2.0)
    assert receipt.total_price() == pytest.approx(4.0)


# ---------- receipt printing ----------

def test_print_simple_item():
    catalog = FakeCatalog()
    toothbrush = Product("toothbrush", ProductUnit.EACH)
    catalog.add_product(toothbrush, 0.99)
    cart = ShoppingCart()
    cart.add_item(toothbrush)
    receipt = Teller(catalog).checks_out_articles_from(cart)
    expected = ("toothbrush" + " " * 26 + "0.99\n"
                + "\n"
                + "Total: " + " " * 29 + "0.99\n")
    assert ReceiptPrinter().print_receipt(receipt) == expected


def test_print_kilo_item_with_quantity_line():
    catalog = FakeCatalog()
    apples = Product("apples", ProductUnit.KILO)
    catalog.add_product(apples, 2.0)
    cart = ShoppingCart()
    cart.add_item_quantity(apples, 2.5)
    receipt = Teller(catalog).checks_out_articles_from(cart)
    expected = ("apples" + " " * 30 + "5.00\n"
                + "  2.00 * 2.500\n"
                + "\n"
                + "Total: " + " " * 29 + "5.00\n")
    assert ReceiptPrinter().print_receipt(receipt) == expected


def test_print_each_item_with_quantity_line():
    catalog = FakeCatalog()
    pens = Product("pens", ProductUnit.EACH)
    catalog.add_product(pens, 1.0)
    cart = ShoppingCart()
    cart.add_item_quantity(pens, 3)
    receipt = Teller(catalog).checks_out_articles_from(cart)
    expected = ("pens" + " " * 32 + "3.00\n"
                + "  1.00 * 3\n"
                + "\n"
                + "Total: " + " " * 29 + "3.00\n")
    assert ReceiptPrinter().print_receipt(receipt) == expected


def test_print_receipt_with_discount():
    receipt = checkout(SpecialOfferType.THREE_FOR_TWO, None, 3)
    expected = ("item" + " " * 32 + "3.00\n"
                + "  1.00 * 3\n"
                + "3 for 2 (item)" + " " * 21 + "-1.00\n"
                + "\n"
                + "Total: " + " " * 29 + "2.00\n")
    assert ReceiptPrinter().print_receipt(receipt) == expected


def test_print_with_custom_column_width():
    catalog = FakeCatalog()
    tea = Product("tea", ProductUnit.EACH)
    catalog.add_product(tea, 1.0)
    cart = ShoppingCart()
    cart.add_item(tea)
    receipt = Teller(catalog).checks_out_articles_from(cart)
    expected = "tea" + " " * 13 + "1.00\n" + "\n" + "Total: " + " " * 9 + "1.00\n"
    assert ReceiptPrinter(columns=20).print_receipt(receipt) == expected
