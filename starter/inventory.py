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


# Stores the accepted gender size options for products
VALID_GENDER_SIZES = ["M", "W"]


class SportsInventoryItem:
    """Represents one sporting goods inventory item."""

    def __init__(self, name, quantity, category, gender_size=None, low_stock_limit=10):
        """Initializes an inventory item with its details."""

        self.name = name
        self.quantity = quantity
        self.category = category
        self.gender_size = gender_size
        self.low_stock_limit = low_stock_limit

    def is_low_stock(self):
        """Checks whether the item's quantity is below its low-stock limit."""

        return self.quantity < self.low_stock_limit


def read_batch_file(filepath):
    """Reads transaction lines from a batch file."""

    # Opens the file in read mode
    with open(filepath, "r") as file:
        lines = file.readlines()

    # Returns all transaction lines
    return lines


def separate_gender_size(name):
    """Separates M or W from the end of an item name when present."""

    gender_size = None

    # Checks whether the item name ends with parentheses
    if "(" in name and name.endswith(")"):
        possible_gender_size = name.rsplit("(", 1)[1][:-1].strip().upper()

        # Only separates M or W when it is a valid gender size
        if possible_gender_size in VALID_GENDER_SIZES:
            gender_size = possible_gender_size
            name = name.rsplit("(", 1)[0].strip()

    # Returns the cleaned name and gender size
    return name, gender_size


def validate_line(lines):
    """Checks transaction formatting and verifies inventory availability."""

    # Simulates inventory so transactions can be checked in order
    inventory = {}

    # Tracks categories by product name to prevent mismatched categories
    inventory_categories = {}

    # Loops through each transaction and keeps track of its row number
    for row_number, line in enumerate(lines, start=1):

        # Removes extra spaces and checks for blank lines
        line = line.strip()

        if not line:
            print(f"Row {row_number} | False | Blank line |")
        else:

            # Separates the transaction fields
            parts = line.split(",")
            command = parts[0].strip().upper()

            valid = True
            reason = ""

            # Checks ADD transactions
            if command == "ADD":

                # ADD must have four fields
                if len(parts) != 4:
                    valid = False
                    reason = "Incorrect number of fields"

                else:
                    name = parts[1].strip().lower()
                    name, gender_size = separate_gender_size(name)
                    quantity_text = parts[2].strip()
                    category = parts[3].strip()

                    # Checks whether the item name is missing
                    if not name:
                        valid = False
                        reason = "Missing item name"

                    # Checks whether the category is missing
                    elif not category:
                        valid = False
                        reason = "Missing category"

                    # Checks whether the quantity is a whole number
                    else:
                        try:
                            quantity = int(quantity_text)

                            # Quantity must be greater than zero
                            if quantity <= 0:
                                valid = False
                                reason = "Quantity must be greater than zero"

                        except ValueError:
                            valid = False
                            reason = "Invalid quantity"

                    # Checks whether the product category matches previous records
                    if valid:
                        if name in inventory_categories:
                            if inventory_categories[name] != category.lower():
                                valid = False
                                reason = "Category does not match existing item"

                        # Records the category if the transaction is valid
                        if valid:
                            inventory_categories[name] = category.lower()

                            # Tracks this product and gender size separately
                            item_key = (name, gender_size)

                            if item_key in inventory:
                                inventory[item_key] += quantity
                            else:
                                inventory[item_key] = quantity

            # Checks REMOVE transactions
            elif command == "REMOVE":

                # REMOVE must have three fields
                if len(parts) != 3:
                    valid = False
                    reason = "Incorrect number of fields"

                else:
                    name = parts[1].strip().lower()
                    name, gender_size = separate_gender_size(name)
                    quantity_text = parts[2].strip()

                    # Checks whether the item name is missing
                    if not name:
                        valid = False
                        reason = "Missing item name"

                    else:
                        # Checks whether the quantity is a whole number
                        try:
                            quantity = int(quantity_text)

                            # Quantity must be greater than zero
                            if quantity <= 0:
                                valid = False
                                reason = "Quantity must be greater than zero"

                        except ValueError:
                            valid = False
                            reason = "Invalid quantity"

                        # Checks whether the item exists and has enough stock
                        if valid:
                            item_key = (name, gender_size)

                            if item_key not in inventory:
                                valid = False
                                reason = "Item does not exist"

                            elif inventory[item_key] < quantity:
                                valid = False
                                reason = "Not enough stock"

                            # Updates the simulated quantity after a valid removal
                            else:
                                inventory[item_key] -= quantity

            # Checks SEARCH transactions
            elif command == "SEARCH":

                # SEARCH must have two fields
                if len(parts) != 2:
                    valid = False
                    reason = "Incorrect number of fields"

                else:
                    name = parts[1].strip().lower()
                    name, gender_size = separate_gender_size(name)

                    # Checks whether the item name is missing
                    if not name:
                        valid = False
                        reason = "Missing item name"

                    # Checks whether the item exists
                    else:
                        item_key = (name, gender_size)

                        if item_key not in inventory:
                            valid = False
                            reason = "Item does not exist"

            # Checks for an unsupported transaction command
            else:
                valid = False
                reason = "Invalid command"

            # Prints the validation result for this row
            print(f"Row {row_number} | {valid} | {reason} | {line}")


def find_item(items, name, gender_size=None):
    """Finds an inventory item by name and optional gender size."""

    # Loops through the inventory to look for a matching item
    for item in items:

        # Checks both the product name and gender size
        if item.name.lower() == name.lower() and item.gender_size == gender_size:
            return item

    # Returns None if no matching item is found
    return None


def process_transactions(lines):
    """Processes transactions and updates the inventory."""

    inventory = []

    # Loops through each transaction line
    for line in lines:

        # Removes extra spaces and skips blank lines
        line = line.strip()

        if not line:
            print("Skipping blank line")

        else:

            # Separates the transaction fields
            parts = line.split(",")
            command = parts[0].strip().upper()

            # Checks whether the command is supported
            if command not in ["ADD", "REMOVE", "SEARCH"]:
                print(f"Skipping invalid command | {line}")

            # Checks that ADD has exactly four fields
            elif command == "ADD" and len(parts) != 4:
                print(f"Skipping ADD: incorrect number of fields | {line}")

            # Checks that REMOVE has exactly three fields
            elif command == "REMOVE" and len(parts) != 3:
                print(f"Skipping REMOVE: incorrect number of fields | {line}")

            # Checks that SEARCH has exactly two fields
            elif command == "SEARCH" and len(parts) != 2:
                print(f"Skipping SEARCH: incorrect number of fields | {line}")

            else:

                # Attempts to process the transaction
                try:

                    # Processes ADD transactions
                    if command == "ADD":

                        name = parts[1].strip()
                        name, gender_size = separate_gender_size(name)
                        quantity = int(parts[2].strip())
                        category = parts[3].strip()

                        # Checks whether the item name is provided
                        if not name:
                            print(f"Skipping ADD: missing item name | {line}")

                        # Checks whether the category is provided
                        elif not category:
                            print(f"Skipping ADD: missing category | {line}")

                        # Checks whether the quantity is positive
                        elif quantity <= 0:
                            print(f"Skipping ADD: quantity must be greater than zero | {line}")

                        else:

                            # Checks whether the product already exists
                            existing_item = find_item(inventory, name, gender_size)

                            # Checks whether the category matches existing versions of the product
                            category_matches = True

                            for item in inventory:
                                if item.name.lower() == name.lower():
                                    if item.category.lower() != category.lower():
                                        category_matches = False
                                        break

                            # Only adds the item if its category matches
                            if category_matches:

                                # Updates the quantity if the item already exists
                                if existing_item:
                                    existing_item.quantity += quantity

                                    # Displays the updated quantity
                                    print(
                                        f"Updated: {name} | "
                                        f"Gender Size: {gender_size or '-'} | "
                                        f"Quantity: {existing_item.quantity}"
                                    )

                                # Creates a new inventory item if it does not exist
                                else:
                                    new_item = SportsInventoryItem(
                                        name,
                                        quantity,
                                        category,
                                        gender_size
                                    )
                                    inventory.append(new_item)

                                    # Confirms that the new item was added
                                    print(
                                        f"Added: {name} | "
                                        f"Gender Size: {gender_size or '-'} | "
                                        f"Quantity: {quantity}"
                                    )

                            else:
                                print(
                                    f"Skipping ADD: category does not match existing item | {line}"
                                )

                    # Processes REMOVE transactions
                    elif command == "REMOVE":

                        name = parts[1].strip()
                        name, gender_size = separate_gender_size(name)
                        quantity = int(parts[2].strip())

                        # Checks whether the item name is provided
                        if not name:
                            print(f"Skipping REMOVE: missing item name | {line}")

                        # Checks whether the quantity is positive
                        elif quantity <= 0:
                            print(f"Skipping REMOVE: quantity must be greater than zero | {line}")

                        else:

                            # Looks for the item in the inventory
                            existing_item = find_item(inventory, name, gender_size)

                            # Checks whether the item exists
                            if existing_item:

                                # Checks whether enough stock is available
                                if existing_item.quantity >= quantity:
                                    existing_item.quantity -= quantity

                                    # Displays the updated quantity after removal
                                    print(
                                        f"Removed: {name} | "
                                        f"Gender Size: {gender_size or '-'} | "
                                        f"Quantity: {existing_item.quantity}"
                                    )

                                else:
                                    print(
                                        f"Skipping REMOVE: not enough stock | {line}"
                                    )

                            else:
                                print(
                                    f"Skipping REMOVE: item does not exist | {line}"
                                )

                    # Processes SEARCH transactions
                    elif command == "SEARCH":

                        name = parts[1].strip()
                        name, gender_size = separate_gender_size(name)

                        # Checks whether the item name is provided
                        if not name:
                            print(f"Skipping SEARCH: missing item name | {line}")

                        else:

                            # Looks for the item in the inventory
                            existing_item = find_item(inventory, name, gender_size)

                            # Prints item details if found
                            if existing_item:
                                print(
                                    f"Found: {existing_item.name} | "
                                    f"Gender Size: {existing_item.gender_size or '-'} | "
                                    f"Quantity: {existing_item.quantity} | "
                                    f"Category: {existing_item.category}"
                                )

                            else:
                                print(f"Item not found: {name}")

                # Handles invalid numbers or missing transaction fields
                except (ValueError, IndexError):
                    print(f"Skipping invalid transaction | {line}")

    # Returns the updated inventory
    return inventory


def export_to_json(items, filepath="inventory.json"):
    """Exports inventory items to a JSON file."""

    # Creates a list of dictionaries containing the inventory details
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

    # Writes the inventory data to the JSON file
    with open(filepath, "w") as file:
        json.dump(data, file, indent=4)

    # Confirms the export
    print(f"Inventory exported to {filepath}")


def print_summary(items):
    """Prints the inventory summary and a separate low-stock list."""

    # Prints the inventory table header
    print("\n========== INVENTORY SUMMARY ==========")
    print(
        f"{'ITEM':<30} "
        f"{'GENDER SIZE':<15} "
        f"{'QUANTITY':<10} "
        f"{'CATEGORY':<15} "
        f"{'STOCK STATUS'}"
    )

    # Loops through the inventory to display each item
    for item in items:

        # Displays '-' when an item does not have a gender size
        gender_size = item.gender_size or "-"

        # Checks the stock status
        if item.is_low_stock():
            stock_status = "LOW STOCK"
        else:
            stock_status = "OK"

        # Prints the item's details
        print(
            f"{item.name:<30} "
            f"{gender_size:<15} "
            f"{item.quantity:<10} "
            f"{item.category:<15} "
            f"{stock_status}"
        )

    # Creates a list containing only items below the low-stock limit
    low_stock_items = [item for item in items if item.is_low_stock()]

    # Prints the separate low-stock list
    print("\n========== LOW STOCK ITEMS ==========")

    if low_stock_items:

        # Loops through only the items that are low in stock
        for item in low_stock_items:
            gender_size = item.gender_size or "-"

            # Prints each low-stock item
            print(
                f"{item.name} | "
                f"Gender Size: {gender_size} | "
                f"Quantity: {item.quantity} | "
                f"Category: {item.category}"
            )

    else:
        # Displays a message when no items are low in stock
        print("No low-stock items.")

    # Prints the total number of unique inventory records
    print(f"\nTotal unique items: {len(items)}")


# Runs the inventory program
if __name__ == "__main__":

    # Reads the transaction file
    transactions = read_batch_file("data/athletic_transactions.txt")

    # Validates the transactions before processing
    print("\n========== VALIDATION RESULTS ==========")
    validate_line(transactions)

    # Processes the transactions and updates inventory
    print("\n========== PROCESSING TRANSACTIONS ==========")
    inventory = process_transactions(transactions)

    # Displays the final inventory summary
    print_summary(inventory)

    # Exports the inventory to JSON
    export_to_json(inventory)

