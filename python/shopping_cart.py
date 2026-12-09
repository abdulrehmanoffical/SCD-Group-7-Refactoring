import math

from model_objects import ProductQuantity, SpecialOfferType, Discount
from offer_rules import rule_for

THREE_FOR_TWO_GROUP_SIZE = 3
THREE_FOR_TWO_PAID_ITEMS = 2
TWO_FOR_AMOUNT_GROUP_SIZE = 2
FIVE_FOR_AMOUNT_GROUP_SIZE = 5
PERCENT = 100.0


class ShoppingCart:

    def __init__(self):
        self._items = []
        self._product_quantities = {}

    @property
    def items(self):
        return self._items

    def add_item(self, product):
        self.add_item_quantity(product, 1.0)

    @property
    def product_quantities(self):
        return self._product_quantities

    def add_item_quantity(self, product, quantity):
        self._items.append(ProductQuantity(product, quantity))
        if product in self._product_quantities.keys():
            self._product_quantities[product] = self._product_quantities[product] + quantity
        else:
            self._product_quantities[product] = quantity

    def handle_offers(self, receipt, offers, catalog):
        for product in self._product_quantities.keys():
            quantity = self._product_quantities[product]
            if product in offers.keys():
                offer = offers[product]
                unit_price = catalog.unit_price(product)
                discount = rule_for(offer.offer_type).discount(product, quantity, unit_price, offer.argument)
                if discount:
                    receipt.add_discount(discount)

    def _discount_for_offer(self, offer, product, quantity, unit_price):
        quantity_as_int = int(quantity)
        if offer.offer_type == SpecialOfferType.THREE_FOR_TWO and quantity_as_int >= THREE_FOR_TWO_GROUP_SIZE:
            return self._three_for_two_discount(product, quantity, unit_price)
        if offer.offer_type == SpecialOfferType.TEN_PERCENT_DISCOUNT:
            return self._ten_percent_discount(product, quantity, unit_price, offer.argument)
        if offer.offer_type == SpecialOfferType.TWO_FOR_AMOUNT and quantity_as_int >= TWO_FOR_AMOUNT_GROUP_SIZE:
            return self._two_for_amount_discount(product, quantity, unit_price, offer.argument)
        if offer.offer_type == SpecialOfferType.FIVE_FOR_AMOUNT and quantity_as_int >= FIVE_FOR_AMOUNT_GROUP_SIZE:
            return self._five_for_amount_discount(product, quantity, unit_price, offer.argument)
        return None

    def _three_for_two_discount(self, product, quantity, unit_price):
        quantity_as_int = int(quantity)
        number_of_bundles = math.floor(quantity_as_int / THREE_FOR_TWO_GROUP_SIZE)
        discount_amount = quantity * unit_price - (
                    (number_of_bundles * THREE_FOR_TWO_PAID_ITEMS * unit_price) + quantity_as_int % THREE_FOR_TWO_GROUP_SIZE * unit_price)
        return Discount(product, "3 for 2", -discount_amount)

    def _ten_percent_discount(self, product, quantity, unit_price, percentage):
        return Discount(product, str(percentage) + "% off",
                        -quantity * unit_price * percentage / PERCENT)

    def _two_for_amount_discount(self, product, quantity, unit_price, amount):
        quantity_as_int = int(quantity)
        total = amount * (quantity_as_int / TWO_FOR_AMOUNT_GROUP_SIZE) + quantity_as_int % TWO_FOR_AMOUNT_GROUP_SIZE * unit_price
        discount_amount = unit_price * quantity - total
        return Discount(product, "2 for " + str(amount), -discount_amount)

    def _five_for_amount_discount(self, product, quantity, unit_price, amount):
        quantity_as_int = int(quantity)
        number_of_bundles = math.floor(quantity_as_int / FIVE_FOR_AMOUNT_GROUP_SIZE)
        discount_amount = unit_price * quantity - (
                    amount * number_of_bundles + quantity_as_int % FIVE_FOR_AMOUNT_GROUP_SIZE * unit_price)
        return Discount(product, "5 for " + str(amount), -discount_amount)
