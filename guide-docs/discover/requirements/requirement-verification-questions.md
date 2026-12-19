# Requirements Verification Questions - Module 3a

## Question 1: Empty Results Handling
When an employee has no expense claims (like E999 who doesn't exist, or a new employee with no claims yet), what should the tool return?

A. An empty list `[]` (recommended)  
B. A JSON object with a message like `{"claims": [], "message": "No claims found"}`  
C. Raise an error saying "No claims found"  
D. Other (please describe)

**Recommended:** A - An empty list keeps the response format consistent and simple. The model can interpret an empty list naturally.

[Answer]: A

---

## Question 2: Error Response Format
When a call has no asker_id in the metadata, what error should the tool raise?

A. `ValueError("No asker_id in request metadata")` (recommended)  
B. `RuntimeError("Missing asker_id")`  
C. Return an error JSON like `{"error": "asker_id required"}`  
D. Other (please describe)

**Recommended:** A - ValueError is the standard Python exception for invalid function inputs, and the message clearly states what's missing and where.

[Answer]: A

---

## Question 3: CSV Reading Approach
How should the tool read expense_claims.csv?

A. Use Python's built-in `csv.DictReader` to read the file on each call (recommended)  
B. Load the CSV into memory once when the server starts  
C. Use pandas to read and filter the CSV  
D. Other (please describe)

**Recommended:** A - DictReader is in the standard library, reads the file fresh each time (so tests see updates), and matches the simplicity of this learning module. Pandas adds a heavy dependency for a simple CSV read.

[Answer]: A

---

## Question 4: Date Sorting Order
The requirement says "newest first". The CSV has expense_date and submitted_on. Which date should control the sort order?

A. Sort by submitted_on descending (recommended)  
B. Sort by expense_date descending  
C. Sort by claim_id descending (they appear sequential)  
D. Other (please describe)

**Recommended:** A - "submitted_on" is when the claim entered the system, which is the natural timeline for "my claims". A claim for an older expense can be submitted recently.

[Answer]: B

---

## Question 5: Amount Field Type
The CSV has amount as a plain number like 650. Should the tool return it as:

A. An integer when whole, float when decimal (recommended)  
B. Always as an integer (drop any decimals)  
C. Always as a string to avoid JSON precision issues  
D. Other (please describe)

**Recommended:** A - Return the amount as Python naturally reads it. The description will state "amounts in rupees" so the model understands the unit.

[Answer]: D-Return amounts as numeric values, preserving whole numbers as integers and decimals as floats. Do not convert amounts into strings or add the ₹ symbol. For example, 650 should be returned as `650`, not `"650"` or `"₹650"`.

---

## Assumptions

1. **Data file location:** The expense_claims.csv is at `data/expense_claims.csv` relative to the project root (confirmed from test requirements).

2. **Field passthrough:** Every field in the CSV (claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on) goes into the JSON output as-is, with no transformation except sorting.

3. **No validation of claim content:** The tool doesn't validate if a claim's data is complete (e.g., decided_by can be empty for pending claims). It returns what the CSV contains.

4. **Case-sensitive employee_id matching:** Employee IDs like E017 are matched exactly as written in the CSV (case-sensitive).

5. **Tool naming:** The tool is called `get_my_expense_claims` (plural) even though some employees may have zero or one claim, because the return type is always a list.
