from model_objects import Offer
from offer_rules import rule_for
from receipt import Receipt


class Teller:

    def __init__(self, catalog):
        self.catalog = catalog
        self.offers = {}

    def add_special_offer(self, offer_type, product, argument):
        self.offers[product] = Offer(offer_type, product, argument)

    def checks_out_articles_from(self, the_cart):
        receipt = Receipt()
        product_quantities = the_cart.items
        for product_quantity in product_quantities:
            product = product_quantity.product
            quantity = product_quantity.quantity
            unit_price = self.catalog.unit_price(product)
            price = quantity * unit_price
            receipt.add_product(product, quantity, unit_price, price)

        self._apply_offers(the_cart, receipt)

        return receipt

    def product_with_name(self, name):
        return self.catalog.products.get(name, None)

    def _apply_offers(self, the_cart, receipt):
        for product, quantity in the_cart.product_quantities.items():
            offer = self.offers.get(product)
            if offer is None:
                continue
            unit_price = self.catalog.unit_price(product)
            discount = rule_for(offer.offer_type).discount(product, quantity, unit_price, offer.argument)
            if discount:
                receipt.add_discount(discount)
