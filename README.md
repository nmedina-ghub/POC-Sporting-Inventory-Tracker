# Sporting Goods Inventory Tracker (POC)

A proof of concept (POC) inventory tracker built with Python and object-oriented programming (OOP) concepts to help a sporting goods store manager track stock, search products by gender size, and identify low-stock items.

## Business Scenario

The stakeholder for this project is Jordan, a sporting goods store manager who needs an accurate and organized way to track inventory. Products may have different sizes, including men's (M) and women's (W), and each size needs to be tracked separately.

The goal of this proof of concept is to make it easier to check product availability, monitor stock levels, identify low-stock items, and prevent incorrect inventory updates.

## What It Does

The program reads a transaction file and processes inventory operations:

- **ADD:** Adds new inventory or increases the quantity of an existing item.
- **REMOVE:** Decreases inventory when items are removed, provided enough stock is available.
- **SEARCH:** Looks up a specific item and displays its quantity, category, and gender size when applicable.
- **Validation:** Checks transactions for incorrect formatting, invalid quantities, missing information, unavailable items, insufficient stock, and category mismatches.
- **Low-stock reporting:** Identifies items with quantities below the low-stock threshold.
- **JSON export:** Saves the final inventory to `inventory.json`.

## Findings

The program's final run produced **26 unique inventory records**.

The low-stock report identified:

| Item | Quantity | Stock Status |
|---|---:|---|
| Athletic Shorts | 0 | Low Stock |
| Ankle Braces | 1 | Low Stock |

Validation flagged **23 invalid transaction rows**, including blank lines, invalid quantities, removal attempts with insufficient stock, attempts to remove nonexistent items, an invalid command, incorrect field counts, and a missing item name. These invalid transactions were rejected or skipped instead of incorrectly updating inventory.

The program also rejects category mismatches to help keep inventory organized and consistent.

The final inventory was successfully exported to `inventory.json`.

## Key Decisions

- **Name:** Stores the product name so the item can be identified and searched.
- **Quantity:** Tracks how many units are available and allows inventory to increase or decrease.
- **Category:** Organizes products and prevents items from being added under inconsistent categories.
- **Gender size:** Separates men's (M) and women's (W) products so each size type has its own inventory record.
- **Low-stock limit:** Uses a default threshold of 10 to identify items that may need restocking.

My main assumption was that each product and gender size should have its own inventory record. This prevents quantities for different sizes from being combined and makes searches more accurate.

## Search Approach

My inventory is stored in a list of `SportsInventoryItem` objects. The `find_item()` function uses a `for` loop to check each item by name and gender size until it finds a match.

This is a **linear search with O(n) time complexity**. As the inventory grows, the function may need to check more records to find an item. A dictionary lookup could improve search speed to O(1) on average, but my current implementation uses a list and linear search.

## How to Run

Run the program from the repository's top-level folder using:

```bash
python3 analysis/inventory.py
```

The program reads the transaction file from the `data/` folder, validates and processes the transactions, displays the inventory summary and low-stock report, and exports the final inventory to `inventory.json`.

## Reflection

- I learned how to use classes and objects to organize inventory information and how to use functions to separate validation, processing, searching, and reporting.
- I learned how important input validation and edge-case testing are for preventing inaccurate inventory updates.
- I would improve the project by adding more automated tests and using a dictionary for faster item searches as the inventory grows.

For more details about my project decisions, testing, and learning, see [REFLECTION.md](analysis/REFLECTION.md).

