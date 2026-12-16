
# Sporting Goods Inventory Tracker (POC)

This project is a basic inventory tracker for a sporting goods store. I built it using Python and object-oriented programming (OOP). It helps keep track of products, check men's and women's sizes separately, and find items that are running low.

## Business Scenario

The stakeholder for this project is Jordan, a sporting goods store manager. Jordan needs a way to see what products are in stock, check different sizes, and know when something needs to be restocked.

For this project, I decided to keep men's (M) and women's (W) products as separate inventory records. This makes it easier to check the quantity for each size instead of combining them.

## What It Does

The program reads a transaction file and handles different inventory actions:

- **ADD:** Adds a new item or increases the quantity of an item already in the inventory.
- **REMOVE:** Takes away from the quantity when items are sold or removed, as long as there is enough stock.
- **SEARCH:** Finds an item and shows its quantity, category, and gender size if it has one.
- **Validation:** Checks for problems like missing information, incorrect formatting, invalid quantities, and items that are not in stock.
- **Low-stock report:** Shows items with fewer than 10 units.
- **JSON export:** Saves the final inventory in `inventory.json`.

## Findings

After running the program, the final inventory had **26 unique records**.

The low-stock report showed two items:

| Item | Quantity | Stock Status |
|---|---:|---|
| Athletic Shorts | 0 | Low Stock |
| Ankle Braces | 1 | Low Stock |

The program also flagged **23 invalid transaction rows**. These included blank lines, invalid quantities, attempts to remove more stock than was available, items that did not exist, an invalid command, incorrect field counts, and a missing item name.

These transactions were rejected or skipped so they would not cause incorrect inventory changes. The program also checks that an existing item is not added under a different category.

The final inventory was exported to `inventory.json`.

## Key Decisions

- **Name:** Keeps track of the product name so it can be searched.
- **Quantity:** Shows how many units are available and changes when items are added or removed.
- **Category:** Helps organize products and keeps the category consistent.
- **Gender size:** Keeps men's (M) and women's (W) inventory separate.
- **Low-stock limit:** I chose 10 as the default amount for identifying items that need restocking.

One assumption I made was that each product and gender size should have its own record. I also assumed that when an item is sold or removed, its quantity should go down.

## Search Approach

I used a list to store the `SportsInventoryItem` objects. The `find_item()` function uses a `for` loop to go through the list and compare the product name and gender size until it finds a match.

This is called a **linear search**, which has O(n) time complexity. This means the program may have to check more items as the inventory gets bigger. A dictionary could make searching faster, but I kept the list for this version of the project.

## How to Run

From the main project folder, run:

```bash
python3 analysis/inventory.py
```

The program reads the transactions from the `data/` folder, checks them, updates the inventory, prints the final summary and low-stock report, and saves the results to `inventory.json`.

## Reflection

Working on this project helped me understand how classes and objects can be used to organize information. I also got more practice using functions, loops, conditionals, and `try/except` to handle different situations.

One thing I learned was that checking the transaction data is just as important as updating the inventory. Testing different situations helped me catch problems like invalid quantities and attempts to remove more items than were available.

I used AI to help me understand parts of my code and find ways to simplify it. I reviewed the suggestions and made sure the changes still matched what we learned in Module 1. After making the changes, I ran the full transaction file again and compared the results with my earlier run. I got the same 26 inventory records, 2 low-stock items, and 23 invalid transaction rows.

If I had more time, I would add more automated tests and look into using a dictionary to make searching faster as the inventory grows.

For more details about my project decisions and testing, see [REFLECTION.md](analysis/REFLECTION.md).
