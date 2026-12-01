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


class SportsInventoryItem:
    """Represents one sporting goods inventory item. Tracks the name, quantity, category, gender size, and low-stock limit."""

    def __init__(self, name, quantity, category, gender_size=None, low_stock_limit=10):
        """Initializes an inventory item with its details and optional gender size."""

        self.name = name
        self.quantity = quantity
        self.category = category
        self.gender_size = gender_size
        self.low_stock_limit = low_stock_limit

    def is_low_stock(self):
        """Checks whether the item quantity is below the low-stock limit."""

        return self.quantity < self.low_stock_limit


# Reads the transaction file and returns its lines as a list
def read_batch_file(filepath):
    """Reads the batch file and returns its lines unchanged as a list."""

    # Opens the file in read mode and reads all lines
    with open(filepath, "r") as file:
        lines = file.readlines()

    return lines  # Returns the list of lines


# Checks each transaction for formatting errors and verifies that
# ADD, REMOVE, and SEARCH operations make sense with the current inventory.
# Prints whether each line is valid or invalid, along with the reason.


def validate_line(lines):
    """Checks transaction formatting and verifies inventory availability for ADD, REMOVE, and SEARCH lines."""

    inventory = {}  # Tracks quantities to check whether transactions are possible
    inventory_categories = {}  # Tracks each item's category for consistency

    # Stores the accepted gender size options for products
    valid_gender_sizes = ["M", "W"]

    # Loops through each line and keeps its row number, starting at 1
    for row_number, line in enumerate(lines, start=1):

        # Checks for blank lines and marks them invalid
        if not line.strip():
            print(f"Row {row_number} | False | Blank line |")

        else:
            # Splits the transaction into fields and identifies its command
            parts = line.strip().split(",")
            command = parts[0].strip().upper()

            # Sets up variables used to validate the transaction
            valid = True
            reason = ""
            quantity = None

            # Validates ADD formatting
            if command == "ADD":

                # Checks that ADD has exactly four fields
                if len(parts) != 4:
                    valid = False
                    reason = "Incorrect number of fields"

                # Checks for a missing name or category
                elif not parts[1].strip() or not parts[3].strip():
                    valid = False
                    reason = "Missing item name or category"

                else:
                    # Converts the quantity to an integer
                    try:
                        quantity = int(parts[2].strip())

                        # Rejects zero or negative quantities
                        if quantity <= 0:
                            valid = False
                            reason = "Quantity must be positive"

                    # Rejects quantities that cannot be converted to integers
                    except ValueError:
                        valid = False
                        reason = "Quantity must be a number"

            # Validates REMOVE formatting
            elif command == "REMOVE":

                # Checks that REMOVE has exactly three fields
                if len(parts) != 3:
                    valid = False
                    reason = "Incorrect number of fields"

                # Checks for a missing item name
                elif not parts[1].strip():
                    valid = False
                    reason = "Missing item name"

                else:
                    # Converts the quantity to an integer
                    try:
                        quantity = int(parts[2].strip())

                        # Rejects zero or negative quantities
                        if quantity <= 0:
                            valid = False
                            reason = "Quantity must be positive"

                    # Rejects quantities that cannot be converted to integers
                    except ValueError:
                        valid = False
                        reason = "Quantity must be a number"

            # Validates SEARCH formatting
            elif command == "SEARCH":

                # Checks that SEARCH has exactly two fields
                if len(parts) != 2:
                    valid = False
                    reason = "Incorrect number of fields"

                # Checks for a missing item name
                elif not parts[1].strip():
                    valid = False
                    reason = "Missing item name"

            # Rejects commands other than ADD, REMOVE, or SEARCH
            else:
                valid = False
                reason = "Invalid entry"

            # Checks inventory availability only if formatting is valid
            if valid:
                name = parts[1].strip().lower()  # Standardizes the item name
                gender_size = None  # Stores the gender size if one is present

                # Checks whether the item name contains parentheses
                if "(" in name and name.endswith(")"):
                    possible_gender_size = name.rsplit("(", 1)[1][:-1].strip().upper()

                    # Separates the gender size only when it is M or W
                    if possible_gender_size in valid_gender_sizes:
                        gender_size = possible_gender_size
                        name = name.rsplit("(", 1)[0].strip()

                        # Checks that an item name exists before the gender size
                        if not name:
                            valid = False
                            reason = "Missing item name"

                # Creates a key using both the item name and gender size
                item_key = (name, gender_size)

                # Continues checking inventory only if validation passed
                if valid:

                    # Simulates ADD by increasing the tracked quantity
                    if command == "ADD":
                        category = parts[3].strip()

                        # Checks whether the same product already has a different category
                        for existing_item_key in inventory_categories:
                            if existing_item_key[0] == name:
                                if inventory_categories[existing_item_key].lower() != category.lower():
                                    valid = False
                                    reason = "Category does not match existing item"

                        # Continues adding only if the category matches
                        if valid:

                            # Checks whether the exact item already exists
                            if item_key in inventory_categories:

                                # Increases quantity if the category matches
                                inventory[item_key] += quantity

                            # Starts tracking a new item and its category
                            else:
                                inventory[item_key] = quantity
                                inventory_categories[item_key] = category

                    # Checks whether REMOVE can be completed
                    elif command == "REMOVE":
                        if item_key not in inventory:
                            valid = False
                            reason = "Item does not exist"

                        elif inventory[item_key] < quantity:
                            valid = False
                            reason = "Not enough stock"

                        else:
                            inventory[item_key] -= quantity  # Updates the simulated quantity

                    # Checks whether SEARCH item exists
                    elif command == "SEARCH":
                        if item_key not in inventory:
                            valid = False
                            reason = "Item does not exist"

            # Prints the validation result and reason for each row
            print(
                "Row", row_number,
                "|", valid,
                "|", reason,
                "|", line.strip()
            )



def process_transactions(lines):
    """Processes valid transactions and updates the inventory."""

    inventory = []  # Stores the inventory objects

    # Stores the accepted gender size options for products
    valid_gender_sizes = ["M", "W"]

    # Loops through each transaction line
    for line in lines:

        # Skips blank lines by only processing lines that are not blank
        if not line.strip():
            print("Skipping blank line")

        else:
            # Splits the line into fields
            parts = line.strip().split(",")

            # Identifies and standardizes the transaction command
            command = parts[0].strip().upper()

            try:
                # Processes ADD transactions
                if command == "ADD":

                    # Checks that ADD has exactly four fields
                    if len(parts) != 4:
                        print(f"Skipping ADD: incorrect number of fields | {line.strip()}")

                    else:
                        # Gets the item name, quantity, and category
                        name = parts[1].strip()
                        quantity = int(parts[2].strip())
                        category = parts[3].strip()

                        # Checks for a missing name or category
                        if not name or not category:
                            print(f"Skipping ADD: missing name or category | {line.strip()}")

                        # Checks that the quantity is positive
                        elif quantity <= 0:
                            print(f"Skipping ADD: quantity must be positive | {line.strip()}")

                        else:
                            # Sets gender_size to None for items without a gender distinction
                            gender_size = None

                            # Checks whether the item name contains parentheses
                            if "(" in name and name.endswith(")"):
                                possible_gender_size = name.rsplit("(", 1)[1][:-1].strip().upper()

                                # Separates the gender size only when it is M or W
                                if possible_gender_size in valid_gender_sizes:
                                    gender_size = possible_gender_size
                                    name = name.rsplit("(", 1)[0].strip()

                            # Checks that the item name is not empty after removing the gender size
                            if not name:
                                print(f"Skipping ADD: missing item name | {line.strip()}")

                            # Processes ADD only if the name and gender size are valid
                            if name and (gender_size is None or gender_size in valid_gender_sizes):

                                # Checks whether the same product already has a different category
                                category_matches = True

                                # Loops through the existing inventory items
                                for existing_item in inventory:

                                    # Checks whether the existing product has the same name
                                    if existing_item.name.lower() == name.lower():

                                        # Checks whether the existing category matches the new category
                                        if existing_item.category.lower() != category.lower():
                                            category_matches = False

                                # Rejects ADD if the product category does not match
                                if not category_matches:
                                    print(f"Skipping ADD: category does not match existing item | {line.strip()}")

                                else:
                                    # Searches for the item using its name and gender size
                                    item = find_item(inventory, name, gender_size)

                                    # Checks whether the exact item already exists
                                    if item:

                                        # Increases quantity if the category matches
                                        item.quantity += quantity

                                    # Creates a new item if it is not in the inventory
                                    else:
                                        inventory.append(
                                            SportsInventoryItem(name, quantity, category, gender_size)
                                        )

                # Processes REMOVE transactions
                elif command == "REMOVE":

                    # Checks that REMOVE has exactly three fields
                    if len(parts) != 3:
                        print(f"Skipping REMOVE: incorrect number of fields | {line.strip()}")

                    else:
                        # Gets the item name and quantity
                        name = parts[1].strip()
                        quantity = int(parts[2].strip())

                        # Checks for a missing item name
                        if not name:
                            print(f"Skipping REMOVE: missing item name | {line.strip()}")

                        # Checks that the quantity is positive
                        elif quantity <= 0:
                            print(f"Skipping REMOVE: quantity must be positive | {line.strip()}")

                        else:
                            # Sets gender_size to None for items without a gender distinction
                            gender_size = None

                            # Checks whether the item name contains parentheses
                            if "(" in name and name.endswith(")"):
                                possible_gender_size = name.rsplit("(", 1)[1][:-1].strip().upper()

                                # Separates the gender size only when it is M or W
                                if possible_gender_size in valid_gender_sizes:
                                    gender_size = possible_gender_size
                                    name = name.rsplit("(", 1)[0].strip()

                            # Checks that the item name is not empty after removing the gender size
                            if not name:
                                print(f"Skipping REMOVE: missing item name | {line.strip()}")

                            # Processes REMOVE only if the name and gender size are valid
                            if name and (gender_size is None or gender_size in valid_gender_sizes):

                                # Searches for the item using its name and gender size
                                item = find_item(inventory, name, gender_size)

                                # Removes stock only if the item exists and enough stock is available
                                if item:
                                    if item.quantity >= quantity:
                                        item.quantity -= quantity
                                    else:
                                        print(f"Skipping REMOVE: not enough stock for {name}")

                                # Reports when the item does not exist
                                else:
                                    print(f"Skipping REMOVE: {name} does not exist")

                # Processes SEARCH transactions
                elif command == "SEARCH":

                    # Checks that SEARCH has exactly two fields
                    if len(parts) != 2:
                        print(f"Skipping SEARCH: incorrect number of fields | {line.strip()}")

                    else:
                        # Gets the item name being searched
                        name = parts[1].strip()

                        # Checks for a missing item name
                        if not name:
                            print(f"Skipping SEARCH: missing item name | {line.strip()}")

                        else:
                            # Sets gender_size to None for items without a gender distinction
                            gender_size = None

                            # Checks whether the item name contains parentheses
                            if "(" in name and name.endswith(")"):
                                possible_gender_size = name.rsplit("(", 1)[1][:-1].strip().upper()

                                # Separates the gender size only when it is M or W
                                if possible_gender_size in valid_gender_sizes:
                                    gender_size = possible_gender_size
                                    name = name.rsplit("(", 1)[0].strip()

                            # Checks that the item name is not empty after removing the gender size
                            if not name:
                                print(f"Skipping SEARCH: missing item name | {line.strip()}")

                            # Processes SEARCH only if the name and gender size are valid
                            if name and (gender_size is None or gender_size in valid_gender_sizes):

                                # Searches for the item using its name and gender size
                                item = find_item(inventory, name, gender_size)

                                # Prints the item details if it is found
                                if item:
                                    print(
                                        f"Found: {item.name} | Gender Size: {item.gender_size or '-'} "
                                        f"| Quantity: {item.quantity} | Category: {item.category}"
                                    )

                                # Reports when the item cannot be found
                                else:
                                    print(f"Skipping SEARCH: {name} does not exist")

                # Rejects commands other than ADD, REMOVE, or SEARCH
                else:
                    print(f"Skipping invalid command: {command}")

            # Handles quantities that cannot be converted to integers
            except ValueError:
                print(f"Skipping transaction: quantity is not a valid number | {line.strip()}")

            # Handles missing fields that cause an indexing error
            except IndexError:
                print(f"Skipping transaction: missing fields | {line.strip()}")

    # Returns the updated inventory after all lines are processed
    return inventory


def find_item(items, name, gender_size=None):
    """Finds an inventory item by name and gender size and returns it, or None if not found."""

    # Loops through each item in the inventory
    for item in items:

        # Compares the name and gender size to find a matching item
        if (
            item.name.lower() == name.lower()
            and item.gender_size == gender_size
        ):

            # Returns the matching item as soon as it is found
            return item

    # Returns None if no matching item was found
    return None


def export_to_json(items, filepath="inventory.json"):
    """Exports inventory items, including gender size, to a JSON file."""

    # Creates a list to hold the data being exported
    data = []

    # Loops through each inventory object
    for item in items:

        # Converts the object into a dictionary for JSON storage
        item_dict = {
            "name": item.name,
            "quantity": item.quantity,
            "category": item.category,
            "gender_size": item.gender_size,
            "low_stock_limit": item.low_stock_limit
        }

        # Adds the dictionary to the export list
        data.append(item_dict)

    # Opens the JSON file in write mode
    with open(filepath, "w") as file:

        # Writes the data in JSON format with readable indentation
        json.dump(data, file, indent=4)

    # Prints a message confirming the export
    print(f"Inventory exported to {filepath}")


def print_summary(items):
    """Prints a summary of all inventory items and their stock levels."""

    # Prints the column headings, including gender size
    print(f"{'ITEM':<30} {'GENDER SIZE':<15} {'QUANTITY':<10} {'CATEGORY':<15} {'STOCK STATUS'}")

    # Prints a divider to separate the headings from the inventory
    print("-" * 95)

    # Loops through each inventory item
    for item in items:

        # Displays a dash when the item does not have a gender size
        if item.gender_size is None:
            gender_size = "-"
        else:
            gender_size = item.gender_size

        # Checks whether the item is below its low-stock limit
        if item.is_low_stock():
            status = "LOW STOCK"
        else:
            status = "OK"

        # Prints the item details, including gender size and stock status
        print(
            f"{item.name:<30} {gender_size:<15} "
            f"{item.quantity:<10} {item.category:<15} {status}"
        )

    # Prints a divider at the bottom of the inventory
    print("-" * 95)

    # Prints the total number of unique inventory items
    print(f"Total unique items: {len(items)}")

    # Prints a heading for the separate low-stock list
    print("\n========== LOW-STOCK ITEMS ==========")

    # Creates an empty list to store low-stock items
    low_stock_items = []

    # Loops through each inventory item
    for item in items:

        # Checks whether the item is below its low-stock limit
        if item.is_low_stock():

            # Adds the item to the low-stock list
            low_stock_items.append(item)

    # Checks whether the low-stock list contains any items
    if low_stock_items:

        # Loops through the items that need restocking
        for item in low_stock_items:

            # Displays a dash when the item does not have a gender size
            if item.gender_size is None:
                gender_size = "-"
            else:
                gender_size = item.gender_size

            # Prints the name, gender size, quantity, and category of each low-stock item
            print(
                f"{item.name} | Gender Size: {gender_size} "
                f"| Quantity: {item.quantity} | Category: {item.category}"
            )

    # Prints a message if no items are low on stock
    else:
        print("No items currently need restocking.")


# ================= MAIN PROGRAM =================

filepath = "data/athletic_transactions.txt"
lines = read_batch_file(filepath)

# Validation
print("\n========== VALIDATION RESULTS ==========")
validate_line(lines)

# Transaction processing
print("\n========== TRANSACTION PROCESSING ==========")
inventory = process_transactions(lines)

# Final inventory
print("\n========== FINAL INVENTORY ==========")
print_summary(inventory)

# Export inventory
print("\n========== EXPORTING INVENTORY ==========")
export_to_json(inventory)
