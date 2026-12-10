# SCD-Group-7-Refactoring: Supermarket Receipt Refactoring

## Project description
This project is the **Supermarket Receipt** legacy code kata (Python version), refactored for
the Software Construction and Development course. The program models a supermarket checkout:
a shopping cart, a product catalog, special offers and a printed receipt.

The goal is to improve the internal design (remove duplicated pricing logic, extract pricing
rules, split large responsibilities) while keeping the external behaviour exactly the same.
All work is managed with Git and GitHub using feature branches, pull requests and a tagged release.

Original kata: https://github.com/swkWien/SupermarketReceipt-Refactoring-Kata

## How to run
1. Install Python 3.10 or newer.
2. Open a terminal in the `python` folder of this repository.
3. Install the dependencies:
   `pip install -r requirements.txt`
4. Run the tests:
   `python -m pytest`

## Group members
| Sr # | Name | Registration No. | GitHub |
|------|------|------------------|--------|
| 1 | Abdul Rehman | SWEN241102003 | abdulrehmanoffical |
| 2 | Wajeeha Eman | SWEN241102038 | wajeehaeman |
| 3 | Ayesha Hayat | SWEN241102037 | hayatayesha748-beep |
| 4 | Javeria Mazhar | SWEN241102049 | javeriamazhar26 |
| 5 | Nouman Naseem | SWEN241102005 | childish381 |
| 6 | Imran Faraz | SWEN241102059 | imranfaraz2244-star |

## Branches
- `main`: protected, release code only (changes via pull request)
- `develop`: integration branch
- `docs/*`, `refactor/*`: one branch per task

## Changelog
### v1.0.0 (2026-12-10)

**Refactorings (behaviour unchanged)**
- Extract Method: split the long `ShoppingCart.handle_offers()` into one method per offer type.
- Rename Variable and Replace Magic Number with Symbolic Constant: clearer names and named constants.
- Replace Conditional with Polymorphism: new `OfferRule` classes in `offer_rules.py`, one per offer type.
- Move Method: offer calculation moved from `ShoppingCart` to `Teller`.

**Tests**
- Added 28 characterization tests and 11 unit tests for the offer rules (57 tests in total pass).

**Documentation**
- Added baseline analysis with 8 code smells, and before and after UML class diagrams in `docs/`.

**Known behaviour preserved**
- `TWO_FOR_AMOUNT` with an odd quantity of 3 or more gives a positive "discount". This is recorded in a test and deliberately not changed.
