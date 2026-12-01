"""
Command-line inventory tracker -- you choose the scenario.

See ../PROJECT_OVERVIEW.md to pick your stakeholder and data file. Design your own
class for one inventory item, based on what *your* stakeholder needs.
There's no single right set of attributes, and that's on purpose.

Run it from your repo's top folder (not from inside this folder):
    python3 starter/inventory.py
Before your final push you'll rename this folder to analysis/.
"""

import json


# Stores the accepted gender-size options for products.
# WHY: Only terminal (M) and (W) should be separated as gender sizes.
# Descriptors such as (Soccer) or (Boxing) should remain in product names.
VALID_GENDER_SIZES = ["M", "W"]


class SportsInventoryItem:
    """Represents one sporting goods inventory item."""

    def __init__(self, name, quantity, category, gender_size=None, low_stock_limit=10):
        """Initializes an inventory item with its details."""

        # Stores the product's name.
        self.name = name

        # Stores how many units are currently available.
        self.quantity = quantity

        # Stores the product category for organization and consistency checks.
        self.category = category

        # Stores M or W separately, or None if the item has no gender size.
        self.gender_size = gender_size

        # Stores the quantity below which this item is considered low in stock.
        self.low_stock_limit = low_stock_limit

    def is_low_stock(self):
        """Checks whether the item's quantity is below its low-stock limit."""

        # WHY: Centralizes the low-stock rule so the summary can use
        # one consistent check.
        return self.quantity < self.low_stock_limit


def read_batch_file(filepath):
    """Reads transaction lines from a batch file."""

    # Opens the file in read mode so the program can read its contents.
    with open(filepath, "r") as file:

        # Reads every line and stores the lines in a list.
        lines = file.readlines()

    # Returns the list so other functions can validate and process transactions.
    return lines


def separate_gender_size(name):
    """Separates M or W from the end of an item name when present."""

    # Starts with no gender size; most items do not have one.
    gender_size = None

    # Checks for a parenthesis and a closing parenthesis at the end of the name.
    if "(" in name and name.endswith(")"):

        # Gets the text inside the final parentheses, removes surrounding spaces,
        # and converts it to uppercase to make the check case-insensitive.
        possible_gender_size = name.rsplit("(", 1)[1][:-1].strip().upper()

        # Only treats the ending as a gender size if it is M or W.
        # WHY: Other parenthetical descriptions, such as Soccer or Boxing,
        # should stay in the product name.
        if possible_gender_size in VALID_GENDER_SIZES:

            # Saves the valid gender size separately.
            gender_size = possible_gender_size

            # Removes the final gender-size parentheses from the product name.
            name = name.rsplit("(", 1)[0].strip()

    # Returns both pieces so callers can store and search them separately.
    return name, gender_size


def validate_line(lines):
    """Checks transaction formatting and verifies inventory availability."""

    # Simulates quantities during validation without changing the real inventory.
    # WHY: Later REMOVE and SEARCH lines are checked against earlier valid ADDs.
    inventory = {}

    # Tracks each product's category to catch category mismatches in the batch.
    inventory_categories = {}

    # Goes through each transaction and numbers rows starting at 1.
    # This makes validation results easier to compare with the transaction file.
    for row_number, line in enumerate(lines, start=1):

        # Removes extra whitespace from the line before checking it.
        line = line.strip()

        # Identifies blank rows as invalid instead of trying to parse them.
        if not line:
            print(f"Row {row_number} | False | Blank line |")

        else:

            # Splits the transaction into comma-separated fields.
            parts = line.split(",")

            # Reads the command and normalizes capitalization.
            command = parts[0].strip().upper()

            # Assumes the line is valid until a check finds a problem.
            valid = True

            # Holds a reason if the transaction fails a check.
            reason = ""

            # Checks ADD transactions.
            if command == "ADD":

                # ADD requires command, name, quantity, and category (4 fields).
                if len(parts) != 4:
                    valid = False
                    reason = "Incorrect number of fields"

                else:

                    # Reads and normalizes the product name for consistent matching.
                    name = parts[1].strip().lower()

                    # Separates M/W if it is a valid ending.
                    name, gender_size = separate_gender_size(name)

                    # Keeps quantity as text until it is checked and converted.
                    quantity_text = parts[2].strip()

                    # Reads the category.
                    category = parts[3].strip()

                    # Rejects an ADD that has no product name.
                    if not name:
                        valid = False
                        reason = "Missing item name"

                    # Rejects an ADD that has no category.
                    elif not category:
                        valid = False
                        reason = "Missing category"

                    # Converts quantity text to an integer and checks it.
                    else:
                        try:
                            quantity = int(quantity_text)

                            # Stock additions must be a positive whole number.
                            if quantity <= 0:
                                valid = False
                                reason = "Quantity must be greater than zero"

                        # Handles text that cannot be converted to an integer.
                        except ValueError:
                            valid = False
                            reason = "Invalid quantity"

                    # Only checks category consistency if earlier ADD checks passed.
                    if valid:

                        # If this product name has a recorded category, compare them.
                        if name in inventory_categories:

                            # Rejects a category that differs from the product's
                            # existing category.
                            if inventory_categories[name] != category.lower():
                                valid = False
                                reason = "Category does not match existing item"

                        # Records the category only when the transaction is valid.
                        if valid:
                            inventory_categories[name] = category.lower()

                            # Uses name and gender size together as the inventory key.
                            # WHY: M and W versions of the same product are separate.
                            item_key = (name, gender_size)

                            # Adds quantity to the simulated record if it exists.
                            if item_key in inventory:
                                inventory[item_key] += quantity

                            else:
                                # Creates a simulated record for a new product/size.
                                inventory[item_key] = quantity

            # Checks REMOVE transactions.
            elif command == "REMOVE":

                # REMOVE requires command, name, and quantity (3 fields).
                if len(parts) != 3:
                    valid = False
                    reason = "Incorrect number of fields"

                else:

                    # Reads and normalizes the product name.
                    name = parts[1].strip().lower()

                    # Separates M/W when the ending is valid.
                    name, gender_size = separate_gender_size(name)

                    # Reads the removal quantity as text before conversion.
                    quantity_text = parts[2].strip()

                    # Rejects a removal with no product name.
                    if not name:
                        valid = False
                        reason = "Missing item name"

                    else:

                        # Attempts to convert the requested quantity to an integer.
                        try:
                            quantity = int(quantity_text)

                            # A removal quantity must be a positive whole number.
                            if quantity <= 0:
                                valid = False
                                reason = "Quantity must be greater than zero"

                        # Handles non-numeric quantity text.
                        except ValueError:
                            valid = False
                            reason = "Invalid quantity"

                        # Checks stock only if the name and quantity passed checks.
                        if valid:

                            # Identifies the exact product and gender-size record.
                            item_key = (name, gender_size)

                            # Rejects removal if the item was not previously added.
                            if item_key not in inventory:
                                valid = False
                                reason = "Item does not exist"

                            # Rejects removal if the simulated stock is too low.
                            elif inventory[item_key] < quantity:
                                valid = False
                                reason = "Not enough stock"

                            # Reduces simulated quantity only when removal is valid.
                            else:
                                inventory[item_key] -= quantity

            # Checks SEARCH transactions.
            elif command == "SEARCH":

                # SEARCH requires command and name (2 fields).
                if len(parts) != 2:
                    valid = False
                    reason = "Incorrect number of fields"

                else:

                    # Reads and normalizes the name.
                    name = parts[1].strip().lower()

                    # Separates valid M/W endings.
                    name, gender_size = separate_gender_size(name)

                    # Rejects SEARCH if no item name was provided.
                    if not name:
                        valid = False
                        reason = "Missing item name"

                    # Checks that the requested product/size exists in simulation.
                    else:
                        item_key = (name, gender_size)

                        # Rejects searches for items that have not been added.
                        if item_key not in inventory:
                            valid = False
                            reason = "Item does not exist"

            # Rejects any command other than ADD, REMOVE, or SEARCH.
            else:
                valid = False
                reason = "Invalid command"

            # Prints whether the transaction passed and why, with the original row.
            print(f"Row {row_number} | {valid} | {reason} | {line}")


def find_item(items, name, gender_size=None):
    """Finds an inventory item by name and optional gender size."""

    # Checks each inventory object one at a time.
    for item in items:

        # Compares names without case sensitivity and also matches gender size.
        # WHY: Prevents a search or update for M from matching the W record.
        if item.name.lower() == name.lower() and item.gender_size == gender_size:

            # Returns the matching object so the caller can use or update it.
            return item

    # Returns None when no matching record exists.
    return None


def process_transactions(lines):
    """Processes transactions and updates the inventory."""

    # Starts with an empty list of inventory objects.
    inventory = []

    # Processes transactions in the order they appear in the file.
    for line in lines:

        # Removes extra whitespace and prepares to skip empty rows.
        line = line.strip()

        # Prints a message and does not process blank rows.
        if not line:
            print("Skipping blank line")

        else:

            # Splits the transaction into fields.
            parts = line.split(",")

            # Reads the command and makes its capitalization consistent.
            command = parts[0].strip().upper()

            # Rejects unsupported commands before trying to process them.
            if command not in ["ADD", "REMOVE", "SEARCH"]:
                print(f"Skipping invalid command | {line}")

            # Checks that ADD has exactly four fields before accessing them.
            elif command == "ADD" and len(parts) != 4:
                print(f"Skipping ADD: incorrect number of fields | {line}")

            # Checks that REMOVE has exactly three fields before accessing them.
            elif command == "REMOVE" and len(parts) != 3:
                print(f"Skipping REMOVE: incorrect number of fields | {line}")

            # Checks that SEARCH has exactly two fields before accessing them.
            elif command == "SEARCH" and len(parts) != 2:
                print(f"Skipping SEARCH: incorrect number of fields | {line}")

            else:

                # Handles errors such as non-numeric quantities or missing fields
                # that may still occur while processing a transaction.
                try:

                    # Processes ADD transactions.
                    if command == "ADD":

                        # Reads the item name from the transaction.
                        name = parts[1].strip()

                        # Separates M/W when the name ends with a valid gender size.
                        name, gender_size = separate_gender_size(name)

                        # Converts the quantity field to a whole number.
                        quantity = int(parts[2].strip())

                        # Reads the product category.
                        category = parts[3].strip()

                        # Rejects an ADD with no item name.
                        if not name:
                            print(f"Skipping ADD: missing item name | {line}")

                        # Rejects an ADD with no category.
                        elif not category:
                            print(f"Skipping ADD: missing category | {line}")

                        # Rejects zero or negative quantities.
                        elif quantity <= 0:
                            print(f"Skipping ADD: quantity must be greater than zero | {line}")

                        else:

                            # Looks for an existing record for this name and gender size.
                            existing_item = find_item(inventory, name, gender_size)

                            # Assumes the category is consistent until a mismatch is found.
                            category_matches = True

                            # Checks existing records for the same product name.
                            for item in inventory:

                                # Compares names without case sensitivity.
                                if item.name.lower() == name.lower():

                                    # Rejects a category that differs from the existing one.
                                    if item.category.lower() != category.lower():
                                        category_matches = False

                                        # Stops checking once a mismatch is found.
                                        break

                            # Adds or updates stock only when category is consistent.
                            if category_matches:

                                # If the exact product-size record exists, update it.
                                if existing_item:
                                    existing_item.quantity += quantity

                                    # Prints the new total quantity after the ADD.
                                    print(
                                        f"Updated: {name} | "
                                        f"Gender Size: {gender_size or '-'} | "
                                        f"Quantity: {existing_item.quantity}"
                                    )

                                # If the exact record does not exist, create it.
                                else:
                                    new_item = SportsInventoryItem(
                                        name,
                                        quantity,
                                        category,
                                        gender_size
                                    )

                                    # Adds the new object to the inventory list.
                                    inventory.append(new_item)

                                    # Confirms the new product record and starting stock.
                                    print(
                                        f"Added: {name} | "
                                        f"Gender Size: {gender_size or '-'} | "
                                        f"Quantity: {quantity}"
                                    )

                            # Reports why an ADD was rejected due to category mismatch.
                            else:
                                print(
                                    f"Skipping ADD: category does not match existing item | {line}"
                                )

                    # Processes REMOVE transactions.
                    elif command == "REMOVE":

                        # Reads the item name.
                        name = parts[1].strip()

                        # Separates the gender size if present and valid.
                        name, gender_size = separate_gender_size(name)

                        # Converts the requested removal quantity to an integer.
                        quantity = int(parts[2].strip())

                        # Rejects a REMOVE without a name.
                        if not name:
                            print(f"Skipping REMOVE: missing item name | {line}")

                        # Rejects a zero or negative removal amount.
                        elif quantity <= 0:
                            print(f"Skipping REMOVE: quantity must be greater than zero | {line}")

                        else:

                            # Searches for the exact item and gender-size record.
                            existing_item = find_item(inventory, name, gender_size)

                            # Only removes stock if the item exists.
                            if existing_item:

                                # Checks that the available stock covers the removal.
                                if existing_item.quantity >= quantity:

                                    # Subtracts the requested quantity from current stock.
                                    existing_item.quantity -= quantity

                                    # Prints the remaining stock after removal.
                                    print(
                                        f"Removed: {name} | "
                                        f"Gender Size: {gender_size or '-'} | "
                                        f"Quantity: {existing_item.quantity}"
                                    )

                                # Rejects removal if the requested amount exceeds stock.
                                else:
                                    print(
                                        f"Skipping REMOVE: not enough stock | {line}"
                                    )

                            # Reports that the requested item/size was not in inventory.
                            else:
                                print(
                                    f"Skipping REMOVE: item does not exist | {line}"
                                )

                    # Processes SEARCH transactions.
                    elif command == "SEARCH":

                        # Reads the item name from the search line.
                        name = parts[1].strip()

                        # Separates a valid gender-size ending if supplied.
                        name, gender_size = separate_gender_size(name)

                        # Rejects searches where no item name was entered.
                        if not name:
                            print(f"Skipping SEARCH: missing item name | {line}")

                        else:

                            # Looks up the exact product and gender-size combination.
                            existing_item = find_item(inventory, name, gender_size)

                            # Displays details when the item is found.
                            if existing_item:
                                print(
                                    f"Found: {existing_item.name} | "
                                    f"Gender Size: {existing_item.gender_size or '-'} | "
                                    f"Quantity: {existing_item.quantity} | "
                                    f"Category: {existing_item.category}"
                                )

                            # Reports when the requested item is not found.
                            else:
                                print(f"Item not found: {name}")

                # Catches conversion/index errors so one bad transaction does not stop
                # the program from continuing through the rest of the transaction file.
                except (ValueError, IndexError):
                    print(f"Skipping invalid transaction | {line}")

    # Returns the inventory list after all transactions have been processed.
    return inventory


def export_to_json(items, filepath="inventory.json"):
    """Exports inventory items to a JSON file."""

    # Converts each inventory object into a dictionary containing the fields to save.
    # WHY: JSON stores simple data, so the objects are converted into dictionaries.
    data = [
        {
            "name": item.name,
            "quantity": item.quantity,
            "category": item.category,
            "gender_size": item.gender_size,
            "low_stock_limit": item.low_stock_limit
        }
        for item in items
    ]

    # Opens the output file in write mode to save the latest inventory.
    with open(filepath, "w") as file:

        # Writes the list as readable JSON with indentation.
        json.dump(data, file, indent=4)

    # Lets the user know that the export finished.
    print(f"Inventory exported to {filepath}")


def print_summary(items):
    """Prints the inventory summary and a separate low-stock list."""

    # Prints the title and column headings for the inventory table.
    print("\n========== INVENTORY SUMMARY ==========")
    print(
        f"{'ITEM':<30} "
        f"{'GENDER SIZE':<15} "
        f"{'QUANTITY':<10} "
        f"{'CATEGORY':<15} "
        f"{'STOCK STATUS'}"
    )

    # Displays each record in the inventory list.
    for item in items:

        # Uses a dash when the item has no gender-size value.
        gender_size = item.gender_size or "-"

        # Uses the item's method to determine if its quantity is below the threshold.
        if item.is_low_stock():
            stock_status = "LOW STOCK"

        else:
            # Labels items at or above the threshold as OK.
            stock_status = "OK"

        # Prints the item information in aligned columns.
        print(
            f"{item.name:<30} "
            f"{gender_size:<15} "
            f"{item.quantity:<10} "
            f"{item.category:<15} "
            f"{stock_status}"
        )

    # Builds a separate list containing only items below their low-stock limit.
    # WHY: The manager can quickly see which items need attention without scanning
    # the entire inventory table.
    low_stock_items = [item for item in items if item.is_low_stock()]

    # Prints the heading for the low-stock section.
    print("\n========== LOW STOCK ITEMS ==========")

    # Checks whether the low-stock list has any records.
    if low_stock_items:

        # Displays each item that is below its low-stock threshold.
        for item in low_stock_items:

            # Shows a dash for products without a gender-size value.
            gender_size = item.gender_size or "-"

            # Prints the low-stock product details.
            print(
                f"{item.name} | "
                f"Gender Size: {gender_size} | "
                f"Quantity: {item.quantity} | "
                f"Category: {item.category}"
            )

    else:
        # Gives a clear message if every item is at or above its threshold.
        print("No low-stock items.")

    # Displays how many inventory records are in the list.
    print(f"\nTotal unique items: {len(items)}")


# Runs the main workflow only when this file is run directly.
# WHY: This prevents the workflow from automatically running if the file
# is imported into another Python file.
if __name__ == "__main__":

    # Reads the transactions from the project's transaction file.
    transactions = read_batch_file("data/athletic_transactions.txt")

    # Prints validation heading and checks transaction lines before processing.
    print("\n========== VALIDATION RESULTS ==========")
    validate_line(transactions)

    # Prints the processing heading and applies the transactions to inventory.
    print("\n========== PROCESSING TRANSACTIONS ==========")
    inventory = process_transactions(transactions)

    # Displays the final inventory and low-stock information.
    print_summary(inventory)

    # Saves the final inventory to a JSON file.
    export_to_json(inventory)

