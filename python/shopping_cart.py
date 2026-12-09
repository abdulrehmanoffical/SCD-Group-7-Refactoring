import math

from model_objects import ProductQuantity, SpecialOfferType, Discount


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
        for p in self._product_quantities.keys():
            quantity = self._product_quantities[p]
            if p in offers.keys():
                offer = offers[p]
                unit_price = catalog.unit_price(p)
                quantity_as_int = int(quantity)
                discount = None
                x = 1
                if offer.offer_type == SpecialOfferType.THREE_FOR_TWO:
                    x = 3

                elif offer.offer_type == SpecialOfferType.TWO_FOR_AMOUNT:
                    x = 2
                    if quantity_as_int >= 2:
                        discount = self._two_for_amount_discount(p, quantity, unit_price, offer.argument)

                if offer.offer_type == SpecialOfferType.FIVE_FOR_AMOUNT:
                    x = 5

                number_of_x = math.floor(quantity_as_int / x)
                if offer.offer_type == SpecialOfferType.THREE_FOR_TWO and quantity_as_int > 2:
                    discount = self._three_for_two_discount(p, quantity, unit_price)

                if offer.offer_type == SpecialOfferType.TEN_PERCENT_DISCOUNT:
                    discount = self._ten_percent_discount(p, quantity, unit_price, offer.argument)

                if offer.offer_type == SpecialOfferType.FIVE_FOR_AMOUNT and quantity_as_int >= 5:
                    discount = self._five_for_amount_discount(p, quantity, unit_price, offer.argument)

                if discount:
                    receipt.add_discount(discount)

    def _three_for_two_discount(self, product, quantity, unit_price):
        quantity_as_int = int(quantity)
        number_of_x = math.floor(quantity_as_int / 3)
        discount_amount = quantity * unit_price - (
                    (number_of_x * 2 * unit_price) + quantity_as_int % 3 * unit_price)
        return Discount(product, "3 for 2", -discount_amount)

    def _ten_percent_discount(self, product, quantity, unit_price, percentage):
        return Discount(product, str(percentage) + "% off",
                        -quantity * unit_price * percentage / 100.0)

    def _two_for_amount_discount(self, product, quantity, unit_price, amount):
        quantity_as_int = int(quantity)
        total = amount * (quantity_as_int / 2) + quantity_as_int % 2 * unit_price
        discount_n = unit_price * quantity - total
        return Discount(product, "2 for " + str(amount), -discount_n)

    def _five_for_amount_discount(self, product, quantity, unit_price, amount):
        quantity_as_int = int(quantity)
        number_of_x = math.floor(quantity_as_int / 5)
        discount_total = unit_price * quantity - (
                    amount * number_of_x + quantity_as_int % 5 * unit_price)
        return Discount(product, "5 for " + str(amount), -discount_total)
import math

from model_objects import ProductQuantity, SpecialOfferType, Discount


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
        for p in self._product_quantities.keys():
            quantity = self._product_quantities[p]
            if p in offers.keys():
                offer = offers[p]
                unit_price = catalog.unit_price(p)
                quantity_as_int = int(quantity)
                discount = None
                x = 1
                if offer.offer_type == SpecialOfferType.THREE_FOR_TWO:
                    x = 3

                elif offer.offer_type == SpecialOfferType.TWO_FOR_AMOUNT:
                    x = 2
                    if quantity_as_int >= 2:
                        discount = self._two_for_amount_discount(p, quantity, unit_price, offer.argument)

                if offer.offer_type == SpecialOfferType.FIVE_FOR_AMOUNT:
                    x = 5

                number_of_x = math.floor(quantity_as_int / x)
                if offer.offer_type == SpecialOfferType.THREE_FOR_TWO and quantity_as_int > 2:
                    discount = self._three_for_two_discount(p, quantity, unit_price)

                if offer.offer_type == SpecialOfferType.TEN_PERCENT_DISCOUNT:
                    discount = self._ten_percent_discount(p, quantity, unit_price, offer.argument)

                if offer.offer_type == SpecialOfferType.FIVE_FOR_AMOUNT and quantity_as_int >= 5:
                    discount_total = unit_price * quantity - (
                                offer.argument * number_of_x + quantity_as_int % 5 * unit_price)
                    discount = Discount(p, str(x) + " for " + str(offer.argument), -discount_total)

                if discount:
                    receipt.add_discount(discount)

    def _three_for_two_discount(self, product, quantity, unit_price):
        quantity_as_int = int(quantity)
        number_of_x = math.floor(quantity_as_int / 3)
        discount_amount = quantity * unit_price - (
                    (number_of_x * 2 * unit_price) + quantity_as_int % 3 * unit_price)
        return Discount(product, "3 for 2", -discount_amount)

    def _ten_percent_discount(self, product, quantity, unit_price, percentage):
        return Discount(product, str(percentage) + "% off",
                        -quantity * unit_price * percentage / 100.0)

    def _two_for_amount_discount(self, product, quantity, unit_price, amount):
        quantity_as_int = int(quantity)
        total = amount * (quantity_as_int / 2) + quantity_as_int % 2 * unit_price
        discount_n = unit_price * quantity - total
        return Discount(product, "2 for " + str(amount), -discount_n)
