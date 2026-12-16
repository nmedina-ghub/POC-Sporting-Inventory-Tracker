
"""
Sporting Goods Inventory Tracker.

Tracks product quantities, men's and women's sizes, and low-stock items.
Processes ADD, REMOVE, and SEARCH transactions and exports inventory to JSON.

Run from the repository's top-level folder:
    python3 analysis/inventory.py
"""

import json

# M and W are tracked separately. Other descriptions stay in the item name.
VALID_GENDER_SIZES = ["M", "W"]

class SportsInventoryItem:
    """Represents one sporting goods inventory item."""

    def __init__(self, name, quantity, category, gender_size=None, low_stock_limit=10):
        self.name = name
        self.quantity = quantity
        self.category = category
        self.gender_size = gender_size
        self.low_stock_limit = low_stock_limit

    def is_low_stock(self):
        """Checks whether the quantity is below the low-stock limit."""
        return self.quantity < self.low_stock_limit


def read_batch_file(filepath):
    """Reads transaction lines from a batch file."""

    with open(filepath, "r") as file:
        lines = file.readlines()

    return lines


def separate_gender_size(name):
    """Separates M or W from the end of an item name when present."""

    gender_size = None

    if "(" in name and name.endswith(")"):
        possible_gender_size = name.rsplit("(", 1)[1][:-1].strip().upper()

        if possible_gender_size in VALID_GENDER_SIZES:
            gender_size = possible_gender_size
            name = name.rsplit("(", 1)[0].strip()

    return name, gender_size


def validate_line(lines):
    """Checks transaction formatting and verifies inventory availability."""

    # Temporary inventory used to check transactions before processing.
    inventory = {}
    inventory_categories = {}
    valid_lines = []

    for row_number, line in enumerate(lines, start=1):
        line = line.strip()

        if not line:
            print(f"Row {row_number} | False | Blank line |")
            continue

        parts = line.split(",")
        command = parts[0].strip().upper()

        valid = True
        reason = ""

        # ADD transactions
        if command == "ADD":

            if len(parts) != 4:
                valid = False
                reason = "Incorrect number of fields"

            else:
                name = parts[1].strip().lower()
                name, gender_size = separate_gender_size(name)
                quantity_text = parts[2].strip()
                category = parts[3].strip()

                if not name:
                    valid = False
                    reason = "Missing item name"

                elif not category:
                    valid = False
                    reason = "Missing category"

                else:
                    try:
                        quantity = int(quantity_text)

                        if quantity <= 0:
                            valid = False
                            reason = "Quantity must be greater than zero"

                    except ValueError:
                        valid = False
                        reason = "Invalid quantity"

                if valid:
                    if name in inventory_categories:
                        if inventory_categories[name] != category.lower():
                            valid = False
                            reason = "Category does not match existing item"

                if valid:
                    inventory_categories[name] = category.lower()

                    item_key = (name, gender_size)

                    if item_key in inventory:
                        inventory[item_key] += quantity
                    else:
                        inventory[item_key] = quantity

        # REMOVE transactions
        elif command == "REMOVE":

            if len(parts) != 3:
                valid = False
                reason = "Incorrect number of fields"

            else:
                name = parts[1].strip().lower()
                name, gender_size = separate_gender_size(name)
                quantity_text = parts[2].strip()

                if not name:
                    valid = False
                    reason = "Missing item name"

                else:
                    try:
                        quantity = int(quantity_text)

                        if quantity <= 0:
                            valid = False
                            reason = "Quantity must be greater than zero"

                    except ValueError:
                        valid = False
                        reason = "Invalid quantity"

                    if valid:
                        item_key = (name, gender_size)

                        if item_key not in inventory:
                            valid = False
                            reason = "Item does not exist"

                        elif inventory[item_key] < quantity:
                            valid = False
                            reason = "Not enough stock"

                        else:
                            inventory[item_key] -= quantity

        # SEARCH transactions
        elif command == "SEARCH":

            if len(parts) != 2:
                valid = False
                reason = "Incorrect number of fields"

            else:
                name = parts[1].strip().lower()
                name, gender_size = separate_gender_size(name)

                if not name:
                    valid = False
                    reason = "Missing item name"

                else:
                    item_key = (name, gender_size)

                    if item_key not in inventory:
                        valid = False
                        reason = "Item does not exist"

        # Reject commands that are not ADD, REMOVE, or SEARCH.
        else:
            valid = False
            reason = "Invalid command"

        print(f"Row {row_number} | {valid} | {reason} | {line}")

        if valid:
            valid_lines.append(line)

    return valid_lines


def find_item(items, name, gender_size=None):
    """Finds an inventory item by name and optional gender size."""

    for item in items:
        if item.name.lower() == name.lower() and item.gender_size == gender_size:
            return item

    return None

def process_transactions(valid_lines):
    """Processes transactions that have already passed validation."""

    inventory = []

    for line in valid_lines:
        parts = line.split(",")
        command = parts[0].strip().upper()

        # ADD: Create a new item or increase existing stock.
        if command == "ADD":
            name = parts[1].strip()
            name, gender_size = separate_gender_size(name)
            quantity = int(parts[2].strip())
            category = parts[3].strip()

            existing_item = find_item(inventory, name, gender_size)

            if existing_item:
                existing_item.quantity += quantity

                print(
                    f"Updated: {name} | "
                    f"Gender Size: {gender_size or '-'} | "
                    f"Quantity: {existing_item.quantity}"
                )

            else:
                new_item = SportsInventoryItem(
                    name, quantity, category, gender_size
                )
                inventory.append(new_item)

                print(
                    f"Added: {name} | "
                    f"Gender Size: {gender_size or '-'} | "
                    f"Quantity: {quantity}"
                )

        # REMOVE: Subtract quantity from existing stock.
        elif command == "REMOVE":
            name = parts[1].strip()
            name, gender_size = separate_gender_size(name)
            quantity = int(parts[2].strip())

            existing_item = find_item(inventory, name, gender_size)
            existing_item.quantity -= quantity

            print(
                f"Removed: {name} | "
                f"Gender Size: {gender_size or '-'} | "
                f"Quantity: {existing_item.quantity}"
            )

        # SEARCH: Display the requested item's current information.
        elif command == "SEARCH":
            name = parts[1].strip()
            name, gender_size = separate_gender_size(name)

            existing_item = find_item(inventory, name, gender_size)

            print(
                f"Found: {existing_item.name} | "
                f"Gender Size: {existing_item.gender_size or '-'} | "
                f"Quantity: {existing_item.quantity} | "
                f"Category: {existing_item.category}"
            )

    return inventory

def export_to_json(items, filepath="inventory.json"):
    """Exports inventory items to a JSON file."""

    data = []

    for item in items:
        item_data = {
            "name": item.name,
            "quantity": item.quantity,
            "category": item.category,
            "gender_size": item.gender_size,
            "low_stock_limit": item.low_stock_limit
        }

        data.append(item_data)

    with open(filepath, "w") as file:
        json.dump(data, file, indent=4)

    print(f"Inventory exported to {filepath}")


def print_summary(items):
    """Prints the inventory summary and a separate low-stock list."""

    print("\n========== INVENTORY SUMMARY ==========")
    print(
        f"{'ITEM':<30} "
        f"{'GENDER SIZE':<15} "
        f"{'QUANTITY':<10} "
        f"{'CATEGORY':<15} "
        f"{'STOCK STATUS'}"
    )

    for item in items:

        if item.gender_size is None:
            gender_size = "-"
        else:
            gender_size = item.gender_size

        if item.is_low_stock():
            stock_status = "LOW STOCK"
        else:
            stock_status = "OK"

        print(
            f"{item.name:<30} "
            f"{gender_size:<15} "
            f"{item.quantity:<10} "
            f"{item.category:<15} "
            f"{stock_status}"
        )

    # Build the low-stock list using a regular loop.
    low_stock_items = []

    for item in items:
        if item.is_low_stock():
            low_stock_items.append(item)

    print("\n========== LOW STOCK ITEMS ==========")

    if low_stock_items:

        for item in low_stock_items:

            if item.gender_size is None:
                gender_size = "-"
            else:
                gender_size = item.gender_size

            print(
                f"{item.name} | "
                f"Gender Size: {gender_size} | "
                f"Quantity: {item.quantity} | "
                f"Category: {item.category}"
            )

    else:
        print("No low-stock items.")

    print(f"\nTotal unique items: {len(items)}")


# Main program workflow
transactions = read_batch_file("data/athletic_transactions.txt")

print("\n========== VALIDATION RESULTS ==========")
valid_transactions = validate_line(transactions)

print("\n========== PROCESSING TRANSACTIONS ==========")
inventory = process_transactions(valid_transactions)

print_summary(inventory)

export_to_json(inventory)
