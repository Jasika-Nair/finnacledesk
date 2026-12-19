# Requirement Verification Questions - Module 2

## Question 1: Rule text boundaries
When splitting rules, should a rule's text include everything up to (but not including) the next heading that matches `RULE_ID_PATTERN`, or should it stop at ANY heading (including section headings like `## Expense rules`)?

**Options:**
- A. Stop at the next rule heading only (next match of `RULE_ID_PATTERN`)
- B. Stop at any heading (## or ###)
- C. Stop at the next ### heading regardless of pattern match
- D. Other (please describe)

**Recommended:** A - The pattern indicates we only care about rule headings, and the handbook structure shows rules under section headings.

**Reasoning:** Looking at the handbook, section headings like `## Expense rules` organize rules but aren't part of the rule text. Each rule's content runs until the next rule heading.

[Answer]: A

---

## Question 2: Score clamping
The score formula is "1 minus cosine distance, kept between 0 and 1". Should I clamp negative values to 0, or can I assume Chroma's cosine distance is always between 0 and 2?

**Options:**
- A. Clamp: `max(0.0, min(1.0, 1 - distance))`
- B. Simple subtraction: `1 - distance` (trust Chroma)
- C. Only clamp the lower bound: `max(0.0, 1 - distance)`
- D. Other (please describe)

**Recommended:** A - Defensive programming ensures the score stays in the documented range even if Chroma's behavior changes.

**Reasoning:** The requirement says "kept between 0 and 1", which suggests explicit bounds checking.

[Answer]:A

---

## Question 3: Rule ID extraction order
When extracting rule IDs from the reply, should I preserve the order they first appear in the reply text (left to right), or sort them in some other way?

**Options:**
- A. Order of first appearance in the reply (left to right)
- B. Order they appear in the passages list (by search relevance)
- C. Alphabetical order
- D. Other (please describe)

**Recommended:** A - "in the order the reply first names them" is explicit about using the reply's order.

**Reasoning:** The requirement says "in the order the reply first names them", which means scanning the reply text from start to finish.

[Answer]:A

---

## Question 4: Empty results handling
If the search finds no results (empty collection or no matches), should `search()` return an empty list, or is this impossible given the handbook always has 12 rules?

**Options:**
- A. Return empty list `[]`
- B. This cannot happen in normal operation
- C. Raise an exception
- D. Other (please describe)

**Recommended:** A - Defensive programming. Even though the index should have 12 rules, returning an empty list is cleaner than assuming it's impossible.

**Reasoning:** Tests use a fake index with only 4 rules, so the code should handle variable collection sizes gracefully.

[Answer]:A

---

## Question 5: Multiple mentions of the same rule ID
If the reply mentions FIN-001 three times, should it appear once in the returned list (deduplicated), or three times?

**Options:**
- A. Once (deduplicated, first position only)
- B. Three times (all occurrences)
- C. Once, but positioned by the last mention
- D. Other (please describe)

**Recommended:** A - The test shows `["FIN-001"]` not `["FIN-001", "FIN-001"]`, and the handler builds citations from the list, which shouldn't have duplicates.

**Reasoning:** Citations are unique sources. The test `test_only_rule_ids_the_search_found_are_kept` shows each ID appears once.

[Answer]:A

---

## Question 6: Case sensitivity for rule ID matching
Should rule ID extraction be case-sensitive (only "FIN-001") or case-insensitive (also match "fin-001")?

**Options:**
- A. Case-sensitive (FIN-001, AUTO-001, etc.)
- B. Case-insensitive (also match fin-001, Fin-001)
- C. Normalize to uppercase
- D. Other (please describe)

**Recommended:** A - The pattern `RULE_ID` regex is `\b[A-Z]+-\d{3}\b`, which only matches uppercase letters.

**Reasoning:** The handbook uses uppercase exclusively, and the given regex pattern requires uppercase.

[Answer]:A

---

## Assumptions

1. **The handbook format is stable**: Rules always use the pattern `### **RULE_ID Title**` or `### RULE_ID Title` after cleaning.

2. **Chroma query returns all requested results**: When we ask for TOP_K results, Chroma returns up to TOP_K results (or fewer if the collection is smaller).

3. **The passages list structure**: Each passage dict from `search()` will have at minimum: `rule_id`, `title`, `text`, `source`, and `score` keys.

4. **Rule text is non-empty**: Every rule in the handbook has some text content between its heading and the next heading.

5. **UTF-8 encoding**: All text processing assumes UTF-8 encoding, which is already used in the existing code.

6. **Whitespace normalization**: Leading and trailing whitespace should be stripped from rule text, but internal whitespace (paragraphs, line breaks) is preserved.
