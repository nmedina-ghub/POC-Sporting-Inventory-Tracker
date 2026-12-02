
"""
Sporting Goods Inventory Tracker.

Helps a store manager track product quantities, men's and women's sizes,
and low-stock items by processing ADD, REMOVE, and SEARCH transactions.
Validates transactions and exports the final inventory to JSON.

Run from the repository's top-level folder:
    python3 analysis/inventory.py
"""

import json

# Stores the accepted gender size options for products.
# WHY: Jordan needs to track men's and women's products separately.
# Only (M) and (W) are treated as gender sizes. Other descriptions,
# such as (Soccer) or (Boxing), remain part of the product name.
VALID_GENDER_SIZES = ["M", "W"]


class SportsInventoryItem:
    """Represents one sporting goods inventory item."""

    def __init__(self, name, quantity, category, gender_size=None, low_stock_limit=10):
        """Initializes an inventory item with its details."""

        # Stores the product name so Jordan can identify the item.
        self.name = name

        # Stores the available quantity so the manager can check current stock.
        self.quantity = quantity

        # Stores the category to organize products and keep category information consistent.
        self.category = category

        # Stores M or W separately so each gender size version has its own record.
        # Items without a gender size use None.
        self.gender_size = gender_size

        # Sets the quantity below which the item is considered low in stock.
        # WHY: A default limit of 10 gives the manager a consistent starting rule.
        self.low_stock_limit = low_stock_limit

    def is_low_stock(self):
        """Checks whether the item's quantity is below its low-stock limit."""

        # Compares current stock with the item's limit.
        # WHY: Keeping this rule in one method lets the summary identify low stock
        # items consistently instead of repeating the comparison in multiple places.
        return self.quantity < self.low_stock_limit


def read_batch_file(filepath):
    """Reads transaction lines from a batch file."""

    # Opens the transaction file so the program can access the store's inventory updates.
    with open(filepath, "r") as file:

        # Reads every transaction line into a list.
        # WHY: The validation function needs to check each transaction before processing.
        lines = file.readlines()

    # Returns the transaction list so other functions can use it.
    return lines


def separate_gender_size(name):
    """Separates M or W from the end of an item name when present."""

    # Starts with no gender size because many products do not have one.
    gender_size = None

    # Checks whether the product name ends with parentheses.
    if "(" in name and name.endswith(")"):

        # Reads the text inside the final parentheses, removes extra spaces,
        # and converts it to uppercase so M and W are recognized consistently.
        possible_gender_size = name.rsplit("(", 1)[1][:-1].strip().upper()

        # Only separates the ending when it is M or W.
        # WHY: Product descriptions such as Cleats (Soccer) and Hand Wraps (Boxing)
        # must remain complete product names instead of being mistaken for sizes.
        if possible_gender_size in VALID_GENDER_SIZES:

            # Saves the accepted gender size separately from the product name.
            gender_size = possible_gender_size

            # Removes the gender size parentheses from the product name.
            name = name.rsplit("(", 1)[0].strip()

    # Returns the cleaned product name and its gender size.
    # WHY: Other functions can use both values to identify the exact inventory record.
    return name, gender_size


def validate_line(lines):
    """Checks transaction formatting and verifies inventory availability."""

    # Creates a temporary inventory to simulate transaction changes.
    # WHY: Validation must check whether each REMOVE or SEARCH is possible
    # based on earlier valid transactions without changing the actual inventory.
    inventory = {}

    # Tracks the category assigned to each product name.
    # WHY: The same product should not have conflicting categories across sizes.
    inventory_categories = {}

    # Stores only transactions that pass validation.
    # WHY: process_transactions() receives approved transactions,
    # so it does not need to repeat the validation checks.
    valid_lines = []

    # Checks each transaction and numbers rows starting at 1.
    # WHY: Row numbers help Jordan identify problems in the original transaction file.
    for row_number, line in enumerate(lines, start=1):

        # Removes extra spaces and newline characters before checking the transaction.
        line = line.strip()

        # Rejects blank rows because they do not contain a usable transaction.
        if not line:
            print(f"Row {row_number} | False | Blank line |")

        else:

            # Splits the transaction into separate fields using commas.
            parts = line.split(",")

            # Reads the transaction command and standardizes its capitalization.
            command = parts[0].strip().upper()

            # Assumes the transaction is valid until a check identifies a problem.
            valid = True

            # Stores the reason when a transaction fails validation.
            reason = ""

            # Checks ADD transactions that create or restock inventory.
            if command == "ADD":

                # ADD requires a command, product name, quantity, and category.
                if len(parts) != 4:
                    valid = False
                    reason = "Incorrect number of fields"

                else:

                    # Reads the product name and converts it to lowercase for consistent matching.
                    name = parts[1].strip().lower()

                    # Separates M/W so each gender size version can be tracked independently.
                    name, gender_size = separate_gender_size(name)

                    # Keeps the quantity as text until it is checked and converted.
                    quantity_text = parts[2].strip()

                    # Reads the product category.
                    category = parts[3].strip()

                    # Rejects an ADD without a product name.
                    if not name:
                        valid = False
                        reason = "Missing item name"

                    # Rejects an ADD without a category.
                    elif not category:
                        valid = False
                        reason = "Missing category"

                    # Converts the quantity to an integer and checks that it is positive.
                    else:
                        try:
                            quantity = int(quantity_text)

                            # Rejects zero or negative quantities because stock additions
                            # must represent a positive number of units.
                            if quantity <= 0:
                                valid = False
                                reason = "Quantity must be greater than zero"

                        # Handles quantities that cannot be converted into whole numbers.
                        except ValueError:
                            valid = False
                            reason = "Invalid quantity"

                    # Checks category consistency only after the basic ADD information is valid.
                    if valid:

                        # Checks whether this product name already has a recorded category.
                        if name in inventory_categories:

                            # Rejects a different category for the same product.
                            # WHY: Men's and women's versions of one product should
                            # still belong to the same category.
                            if inventory_categories[name] != category.lower():
                                valid = False
                                reason = "Category does not match existing item"

                        # Records the category only if the transaction passes the checks.
                        if valid:
                            inventory_categories[name] = category.lower()

                            # Combines the product name and gender size into one inventory key.
                            # WHY: Running Shoes (M) and Running Shoes (W) must have
                            # separate quantities instead of being combined into one record.
                            item_key = (name, gender_size)

                            # Adds the new quantity to the simulated record if it already exists.
                            if item_key in inventory:
                                inventory[item_key] += quantity

                            else:
                                # Creates a simulated record for a product or size not yet added.
                                inventory[item_key] = quantity

            # Checks REMOVE transactions that take products out of stock.
            elif command == "REMOVE":

                # REMOVE requires a command, product name, and quantity.
                if len(parts) != 3:
                    valid = False
                    reason = "Incorrect number of fields"

                else:

                    # Reads and normalizes the product name for consistent matching.
                    name = parts[1].strip().lower()

                    # Separates M/W to identify the exact product size record.
                    name, gender_size = separate_gender_size(name)

                    # Reads the requested removal quantity as text before conversion.
                    quantity_text = parts[2].strip()

                    # Rejects a REMOVE without a product name.
                    if not name:
                        valid = False
                        reason = "Missing item name"

                    else:

                        # Attempts to convert the requested quantity into a whole number.
                        try:
                            quantity = int(quantity_text)

                            # Rejects zero or negative removals because a removal
                            # must represent a positive number of units.
                            if quantity <= 0:
                                valid = False
                                reason = "Quantity must be greater than zero"

                        # Handles removal quantities that are not valid integers.
                        except ValueError:
                            valid = False
                            reason = "Invalid quantity"

                        # Checks inventory availability only if the name and quantity are valid.
                        if valid:

                            # Identifies the exact product and gender size record.
                            item_key = (name, gender_size)

                            # Rejects a removal if the product size record has not been added.
                            if item_key not in inventory:
                                valid = False
                                reason = "Item does not exist"

                            # Rejects a removal that requests more units than are available.
                            # WHY: This prevents the store's inventory from becoming negative.
                            elif inventory[item_key] < quantity:
                                valid = False
                                reason = "Not enough stock"

                            # Updates simulated stock only when the removal passes all checks.
                            else:
                                inventory[item_key] -= quantity

            # Checks SEARCH transactions that look up a product.
            elif command == "SEARCH":

                # SEARCH requires a command and a product name.
                if len(parts) != 2:
                    valid = False
                    reason = "Incorrect number of fields"

                else:

                    # Reads and normalizes the product name.
                    name = parts[1].strip().lower()

                    # Separates M/W so the search checks the requested size.
                    name, gender_size = separate_gender_size(name)

                    # Rejects a SEARCH without a product name.
                    if not name:
                        valid = False
                        reason = "Missing item name"

                    # Checks whether the requested product size record exists.
                    else:
                        item_key = (name, gender_size)

                        # Rejects searches for products that have not been added.
                        if item_key not in inventory:
                            valid = False
                            reason = "Item does not exist"

            # Rejects commands other than ADD, REMOVE, or SEARCH.
            else:
                valid = False
                reason = "Invalid command"

            # Prints the result, reason, and original transaction for easy review.
            # WHY: Jordan can identify which rows need to be corrected in the file.
            print(f"Row {row_number} | {valid} | {reason} | {line}")

            # Keeps only transactions that passed validation.
            if valid:
                valid_lines.append(line)

    # Returns approved transactions to the main program.
    # WHY: Processing receives only valid transactions, avoiding duplicate validation.
    return valid_lines


def find_item(items, name, gender_size=None):
    """Finds an inventory item by name and optional gender size."""

    # Checks each inventory object one at a time.
    for item in items:

        # Matches the product name without case sensitivity and checks its gender size.
        # WHY: A search or update for the men's version must not accidentally
        # return the women's version of the same product.
        if item.name.lower() == name.lower() and item.gender_size == gender_size:

            # Returns the matching inventory object so it can be read or updated.
            return item

    # Returns None when no matching product size record is found.
    return None


def process_transactions(valid_lines):
    """Processes transactions that have already passed validation."""

    # Receives only approved transactions.
    # WHY: Keeping validation separate avoids repeating the same checks
    # and lets this function focus on updating the actual inventory.
    inventory = []

    # Processes each approved transaction.
    for line in valid_lines:

        # Splits each approved transaction into its fields.
        parts = line.split(",")

        # Reads the command and standardizes capitalization.
        command = parts[0].strip().upper()

        # ADD: Creates a new inventory record or restocks an existing one.
        if command == "ADD":
            name = parts[1].strip()

            # Separates the product name from its men's or women's size.
            name, gender_size = separate_gender_size(name)

            # Reads the approved quantity and category.
            quantity = int(parts[2].strip())
            category = parts[3].strip()

            # Checks whether this exact product and gender size record already exists.
            existing_item = find_item(inventory, name, gender_size)

            if existing_item:
                # Increases the existing quantity instead of creating a duplicate record.
                # WHY: Repeated ADD transactions should restock the same product size item.
                existing_item.quantity += quantity

                print(
                    f"Updated: {name} | "
                    f"Gender Size: {gender_size or '-'} | "
                    f"Quantity: {existing_item.quantity}"
                )
            else:
                # Creates a new inventory object when this product size record is not present.
                new_item = SportsInventoryItem(
                    name, quantity, category, gender_size
                )
                inventory.append(new_item)

                print(
                    f"Added: {name} | "
                    f"Gender Size: {gender_size or '-'} | "
                    f"Quantity: {quantity}"
                )

        # REMOVE: Subtracts the requested quantity from an existing inventory record.
        elif command == "REMOVE":
            name = parts[1].strip()
            name, gender_size = separate_gender_size(name)
            quantity = int(parts[2].strip())

            # Finds the correct product and gender size record before updating stock.
            existing_item = find_item(inventory, name, gender_size)

            # Subtracts the approved quantity from the item's available stock.
            # WHY: The validation function has already confirmed that enough stock exists.
            existing_item.quantity -= quantity

            print(
                f"Removed: {name} | "
                f"Gender Size: {gender_size or '-'} | "
                f"Quantity: {existing_item.quantity}"
            )

        # SEARCH: Finds a product and displays its current inventory information.
        elif command == "SEARCH":
            name = parts[1].strip()
            name, gender_size = separate_gender_size(name)

            # Finds the exact product size record requested by the manager.
            existing_item = find_item(inventory, name, gender_size)

            # Displays the item's current details so the manager can check availability.
            print(
                f"Found: {existing_item.name} | "
                f"Gender Size: {existing_item.gender_size or '-'} | "
                f"Quantity: {existing_item.quantity} | "
                f"Category: {existing_item.category}"
            )

    # Returns the completed inventory so it can be summarized and exported.
    return inventory


def export_to_json(items, filepath="inventory.json"):
    """Exports inventory items to a JSON file."""

    # Converts each inventory object into a dictionary containing the fields to save.
    # WHY: JSON stores simple data, so the class objects must be converted
    # into dictionaries before they can be written to the file.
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

        # Writes the inventory as readable JSON with indentation.
        json.dump(data, file, indent=4)

    # Confirms where the inventory data was saved.
    print(f"Inventory exported to {filepath}")


def print_summary(items):
    """Prints the inventory summary and a separate low-stock list."""

    # Prints the title and column headings for the inventory table.
    # WHY: The manager can review product names, sizes, quantities, categories,
    # and stock status in one organized summary.
    print("\n========== INVENTORY SUMMARY ==========")
    print(
        f"{'ITEM':<30} "
        f"{'GENDER SIZE':<15} "
        f"{'QUANTITY':<10} "
        f"{'CATEGORY':<15} "
        f"{'STOCK STATUS'}"
    )

    # Displays each inventory record in the list.
    for item in items:

        # Uses a dash when the item does not have a gender size value.
        gender_size = item.gender_size or "-"

        # Uses the class method to check whether the item is below its stock limit.
        if item.is_low_stock():
            stock_status = "LOW STOCK"

        else:
            # Labels items at or above the threshold as OK.
            stock_status = "OK"

        # Prints the item information in aligned columns for easier reading.
        print(
            f"{item.name:<30} "
            f"{gender_size:<15} "
            f"{item.quantity:<10} "
            f"{item.category:<15} "
            f"{stock_status}"
        )

    # Creates a separate list containing only items below their low stock limits.
    # WHY: Jordan can quickly identify products that may need restocking
    # without having to scan every inventory record.
    low_stock_items = [item for item in items if item.is_low_stock()]

    # Prints the heading for the separate low-stock section.
    print("\n========== LOW STOCK ITEMS ==========")

    # Checks whether any inventory records are below their stock limits.
    if low_stock_items:

        # Displays each product that needs the manager's attention.
        for item in low_stock_items:

            # Shows a dash for products without a gender size value.
            gender_size = item.gender_size or "-"

            # Prints the low stock product details.
            print(
                f"{item.name} | "
                f"Gender Size: {gender_size} | "
                f"Quantity: {item.quantity} | "
                f"Category: {item.category}"
            )

    else:
        # Lets the manager know when no products are below their stock limits.
        print("No low-stock items.")

    # Displays the number of inventory records.
    # WHY: This gives the manager a quick count of the unique product size records.
    print(f"\nTotal unique items: {len(items)}")


# Runs the main workflow only when this file is run directly.
# WHY: If another Python file imports this file to use its class or functions,
# the inventory workflow will not automatically run a second time.
if __name__ == "__main__":

    # Reads the store's transaction file.
    transactions = read_batch_file("data/athletic_transactions.txt")

    # Validates the transactions and keeps only the approved rows.
    # WHY: Checking the data first prevents invalid updates from reaching the inventory.
    print("\n========== VALIDATION RESULTS ==========")
    valid_transactions = validate_line(transactions)

    # Processes the approved transactions and updates the inventory.
    # WHY: Validation has already rejected invalid rows, so processing
    # does not need to repeat those checks.
    print("\n========== PROCESSING TRANSACTIONS ==========")
    inventory = process_transactions(valid_transactions)

    # Displays the completed inventory and identifies low stock products.
    print_summary(inventory)

    # Exports the completed inventory so the results can be saved and used later.
    export_to_json(inventory)
