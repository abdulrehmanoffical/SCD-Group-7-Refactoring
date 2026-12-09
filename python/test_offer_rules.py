from abc import ABC, abstractmethod
import math

from model_objects import Discount, SpecialOfferType

THREE_FOR_TWO_GROUP_SIZE = 3
THREE_FOR_TWO_PAID_ITEMS = 2
TWO_FOR_AMOUNT_GROUP_SIZE = 2
FIVE_FOR_AMOUNT_GROUP_SIZE = 5
PERCENT = 100.0


class OfferRule(ABC):
    """One pricing rule. There is one subclass for each SpecialOfferType."""

    @abstractmethod
    def discount(self, product, quantity, unit_price, argument):
        """Return a Discount, or None when the offer does not apply."""


class ThreeForTwoRule(OfferRule):

    def discount(self, product, quantity, unit_price, argument):
        quantity_as_int = int(quantity)
        if quantity_as_int < THREE_FOR_TWO_GROUP_SIZE:
            return None
        number_of_bundles = math.floor(quantity_as_int / THREE_FOR_TWO_GROUP_SIZE)
        discount_amount = quantity * unit_price - (
                    (number_of_bundles * THREE_FOR_TWO_PAID_ITEMS * unit_price) + quantity_as_int % THREE_FOR_TWO_GROUP_SIZE * unit_price)
        return Discount(product, "3 for 2", -discount_amount)


class TenPercentRule(OfferRule):

    def discount(self, product, quantity, unit_price, argument):
        return Discount(product, str(argument) + "% off",
                        -quantity * unit_price * argument / PERCENT)


class TwoForAmountRule(OfferRule):

    def discount(self, product, quantity, unit_price, argument):
        quantity_as_int = int(quantity)
        if quantity_as_int < TWO_FOR_AMOUNT_GROUP_SIZE:
            return None
        total = argument * (quantity_as_int / TWO_FOR_AMOUNT_GROUP_SIZE) + quantity_as_int % TWO_FOR_AMOUNT_GROUP_SIZE * unit_price
        discount_amount = unit_price * quantity - total
        return Discount(product, "2 for " + str(argument), -discount_amount)


class FiveForAmountRule(OfferRule):

    def discount(self, product, quantity, unit_price, argument):
        quantity_as_int = int(quantity)
        if quantity_as_int < FIVE_FOR_AMOUNT_GROUP_SIZE:
            return None
        number_of_bundles = math.floor(quantity_as_int / FIVE_FOR_AMOUNT_GROUP_SIZE)
        discount_amount = unit_price * quantity - (
                    argument * number_of_bundles + quantity_as_int % FIVE_FOR_AMOUNT_GROUP_SIZE * unit_price)
        return Discount(product, "5 for " + str(argument), -discount_amount)


_RULES = {
    SpecialOfferType.THREE_FOR_TWO: ThreeForTwoRule(),
    SpecialOfferType.TEN_PERCENT_DISCOUNT: TenPercentRule(),
    SpecialOfferType.TWO_FOR_AMOUNT: TwoForAmountRule(),
    SpecialOfferType.FIVE_FOR_AMOUNT: FiveForAmountRule(),
}


def rule_for(offer_type):
    return _RULES[offer_type]
