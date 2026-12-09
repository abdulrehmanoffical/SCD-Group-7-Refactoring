# Baseline Analysis - Supermarket Receipt Refactoring Kata (Group 7)

## 1. What the legacy code does
The Python code models a supermarket till.
- `Product`, `ProductQuantity`, `Offer`, `Discount`, `SpecialOfferType` (`model_objects.py`): data classes and an enum.
- `SupermarketCatalog` (`catalog.py`): interface for product prices (replaced by a fake in tests).
- `ShoppingCart` (`shopping_cart.py`): collects items and, in `handle_offers`, calculates every discount.
- `Teller` (`teller.py`): registers special offers and checks out a cart into a `Receipt`.
- `Receipt`, `ReceiptItem` (`receipt.py`) and `ReceiptPrinter` (`receipt_printer.py`): the result and its text layout.

## 2. Code smells found

| # | Code smell | Where | Fowler refactoring |
|---|------------|-------|--------------------|
| 1 | **Long Method** - `handle_offers` is about 45 lines and does lookup, price calculation and discount creation for four offer types | `ShoppingCart.handle_offers` | Extract Method |
| 2 | **Complex / repeated conditional logic** - a chain of separate `if` / `elif` checks on `offer.offer_type` (the same type is tested 8 times) | `ShoppingCart.handle_offers` | Decompose Conditional, then Replace Conditional with Polymorphism |
| 3 | **Duplicated pricing logic** - each branch recomputes `unit_price * quantity`, `quantity_as_int`, `number_of_x` and builds a `Discount` in its own way | `ShoppingCart.handle_offers` | Extract Method, Form Template Method |
| 4 | **Magic numbers** - `2`, `3`, `5` and `100.0` are hard-coded, and `% 2`, `% 3`, `% 5` duplicate the value of `x` | `ShoppingCart.handle_offers` | Replace Magic Number with Symbolic Constant |
| 5 | **Cryptic names** - `p`, `x`, `pq`, `discount_n`, `number_of_x` hide what the code means | `handle_offers`, `Teller.checks_out_articles_from` | Rename Variable |
| 6 | **Feature Envy** - `ShoppingCart.handle_offers` uses the offers, the catalog and the receipt much more than its own data, so pricing rules live in the wrong class | `ShoppingCart.handle_offers` | Move Method / Extract Class (pricing rules into their own classes) |
| 7 | **Type code (switch on enum)** - behaviour depends on `SpecialOfferType`, so a new offer type means editing the long method (Open/Closed violation) | `SpecialOfferType`, `handle_offers` | Replace Type Code with Subclasses / Strategy |
| 8 | **Dead / misleading initialisation** - `discount = None` and `x = 1` are set before the branches that actually need them | `handle_offers` | Remove Assignment to Parameter / Inline Temp |

**Behaviour quirk found while writing tests:** for `TWO_FOR_AMOUNT` with an odd quantity of 3 or more, the "discount" is positive, so the customer pays more (for example 3 items at 1.00 with "2 for 1.50" give a total of 3.25).
This is recorded in `test_two_for_amount_odd_quantity_quirk`. The assignment says to preserve external behaviour, so refactoring must NOT change it.

## 3. Refactoring plan (one feature branch each)

| Order | Branch | Smells | Technique | Member |
|-------|--------|--------|-----------|--------|
| 1 | `refactor/extract-method-handle-offers` | 1, 3, 8 | Extract Method | M3 |
| 2 | `refactor/rename-and-constants` | 4, 5 | Rename Variable, Replace Magic Number with Symbolic Constant | M4 |
| 3 | `refactor/offer-strategies` | 2, 7 | Replace Conditional with Polymorphism (one class per offer type) | M5 |
| 4 | `refactor/move-offer-logic` | 6 | Move Method (discount rules move out of `ShoppingCart`) | M6 |

## 4. Characterization tests
`python/tests/test_characterization.py` has 28 test cases covering: totals without offers, each of the four offer types at several quantities (including boundaries), offers for other products, receipt printing (items, kilo quantities, discounts, custom width), and the quirk above.
Baseline result before any refactoring: **28 passed** (plus the tests that were already in the repository).
The tests use the public interface (`Teller`, `ShoppingCart`, `Receipt`, `ReceiptPrinter`), so that interface must not change.

## 5. Design models
- Before: `docs/before-uml.png`
- After (target): `docs/design-model.png`

![Before](before-uml.png)

![After](design-model.png)
