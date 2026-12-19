# Code Generation Plan - Module 2

## Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Find all rule headings using `RULE_ID_PATTERN.finditer(text)`
- [x] Store each match's start position, rule_id (group 1), and title (group 2)
- [x] Loop through matches with index to get "this match" and "next match"
- [x] Extract text slice from end of current heading to start of next heading (or end of text for last rule)
- [x] Find where the heading ends (after the newline following the ### line)
- [x] Strip whitespace from the extracted text
- [x] Build `full_content = f"{rule_id} {title}\n\n{text}"`
- [x] Append dict with rule_id, title, text, full_content to results list
- [x] Return the list

**Validation:** Run `uv run pytest tests/test_module2.py::test_the_handbook_splits_into_its_12_rules` and `test_each_rule_has_its_id_title_and_text`

---

## Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `embedding = embed_question(question)` to get query vector
- [x] Call `collection = open_collection()` to get Chroma collection
- [x] Query with `results = collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] Extract data from results structure: `ids[0]`, `distances[0]`, `metadatas[0]`
- [x] Check if results are empty, return empty list if so
- [x] Loop through results and build passage dicts:
  - Extract metadata fields: rule_id, title, text, source
  - Calculate score: `max(0.0, min(1.0, 1 - distance))`
  - Create dict with all fields including score
- [x] Return list of passage dicts (Chroma already returns them best-first)

**Validation:** Run `uv run pytest tests/test_module2.py::test_the_closest_rule_comes_first` and `test_passages_are_best_first_with_all_their_fields`

---

## Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Use `RULE_ID.findall(reply)` to find all rule IDs mentioned in the reply text
- [x] Build set of valid rule IDs: `valid_ids = {p["rule_id"] for p in passages}`
- [x] Initialize empty result list and seen set for deduplication
- [x] Loop through found IDs in order:
  - If ID is in valid_ids and not in seen set:
    - Add to result list
    - Add to seen set
- [x] Return the result list

**Validation:** Run `uv run pytest tests/test_module2.py::test_only_rule_ids_the_search_found_are_kept` and `test_a_made_up_rule_is_never_shown_as_a_source`

---

## Step 4: Run all unit tests
- [x] Execute `uv run pytest tests/test_module2.py -v`
- [x] Verify all non-live tests pass
- [x] Check the output summary line shows all passed

---

## Step 5: Build the index with real data
- [x] Execute `uv run build_index.py`
- [x] Wait for it to complete (downloads, cleans, embeds, stores)
- [x] Verify final output shows "Rules indexed: 12"

---

## Step 6: Test real queries via CLI
- [x] Execute `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify response cites FIN-001 in the citations section
- [x] Execute `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify no citation appears for FIN-099 (made-up rule)

---

## Step 7: Run code quality checks
- [x] Execute `uv run check.py`
- [x] Verify all checks pass (formatting, linting, type checking)
- [x] Fix any issues if checks fail

---

## Step 8: Write test report
- [x] Document all test results with actual output
- [x] Quote the exact terminal output for each verification step
- [x] Confirm all success criteria are met
