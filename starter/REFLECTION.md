# Written Reflection

## Assumptions (Question, Assumption, Risk)

1. Assumption 1
   - Does the inventory need to update when a customer purchases an item?
   - The quantity should decrease when an item is sold.
   - Inventory numbers could become inaccurate if sales aren't recorded.

2. Assumption 2
   - How many products will the system track?
   - Each product and size will have its own inventory record.
   - Inventory could become confusing or inaccurate if products and sizes aren't entered separately. I would check that products with different sizes have separate records.

## The 3+ edge cases you found and handled

1. Edge Case #1 Blank Lines: Rows 25 and 95 contain blank lines. My code marks them as False during validation and skips them during processing. It does not fix the lines.

2. Edge Case #3 ADD quantity that isn't a number: Rows 147 and 155 contain quantities that aren't numbers. My code catches the ValueError, marks the lines as False during validation, and skips them during processing.

3. Edge Case #10 REMOVE with no quantity field: Row 374 is missing the quantity field. My code fails the field-count check, marks the line as False, and skips it during processing.

## Function scope

A variable created inside a function is local to that function, so it doesn't automatically change a variable outside of it. This helps prevent functions from accidentally changing other parts of my code. If variables were visible everywhere, one function could overwrite another function's variables, causing unexpected results or errors.

## Search complexity: linear scan vs. dict lookup

My inventory is stored in a list of SportsInventoryItem objects. My find_item() function uses a for loop to search through the list, checking each item's name and gender size until it finds a match.

This is a linear scan, so its time complexity is O(n). With about 25–26 inventory records, the search only has to check a relatively small number of items. If the inventory grows to 10,000 items, find_item() may have to check up to 10,000 records to find an item, especially if the item is near the end of the list or doesn't exist. This means the search takes longer as the inventory grows. A dictionary lookup would be faster on average, at O(1), but my current code uses a list and linear search.

## AI-assisted edge-case discovery

I would ask an AI assistant, “Review my sporting goods inventory tracker and transaction file, and suggest additional edge cases that could cause incorrect inventory updates, such as unusual item names, invalid quantities, missing fields, or category mismatches.” I would check its suggestions by creating test transactions in a separate test file and running them through my validation and processing functions to confirm that invalid transactions are rejected and the inventory quantities remain unchanged.

## One real AI prompt, checked

Does my code answer all of the manager's QARs? Can the manager easily see what is in stock by gender size (M/W), search for a specific item and see if it's available, identify low-stock items and what needs to be restocked, and ensure incorrect transactions or category mismatches are rejected? Review my code and test results to see if everything works as expected, if anything is missing, and give me a test I can run myself to check that my code works correctly.

Technique: Task / Context / Evidence / Output. The task is checking whether my code meets the QARs. The context is my sporting goods inventory tracker and the manager's needs. The evidence is my code and its inventory results. The output is an explanation of whether the QARs are met, anything missing, and a test I can run myself.

What came back: The code supports the manager's QARs by keeping gender sizes separate, allowing item searches, displaying inventory quantities, identifying low-stock items, and rejecting invalid transactions.

How I checked it: I reran my program using my transaction data and checked that the final inventory contained 26 unique records, the low-stock list showed the correct items, and the JSON export worked. I also tested category mismatches.

What the check showed: The answer was correct based on my testing. I kept the gender-size separation, low-stock reporting, validation checks, and JSON export. My tests confirmed that category mismatches were rejected instead of incorrectly updating inventory.