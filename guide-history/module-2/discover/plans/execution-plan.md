# Execution Plan - Module 2

## Files to Change

### 1. `build_index.py` - Implement `split_into_rules()`
**What:** Fill in the function that parses the cleaned handbook markdown into a list of rule dictionaries.

**Changes:**
- Use `RULE_ID_PATTERN.finditer()` to find all rule headings (line positions and captured groups)
- For each match, extract rule_id (group 1) and title (group 2)
- Extract text from end of this heading to start of next heading (or end of text)
- Strip whitespace from the text
- Build full_content as `f"{rule_id} {title}\n\n{text}"`
- Return list of dicts with keys: rule_id, title, text, full_content

**Why this order:** This must work before we can build the index, which is needed for the search function.

---

### 2. `handbook_search.py` - Implement `search()`
**What:** Fill in the function that finds the TOP_K most relevant handbook passages for a question.

**Changes:**
- Call `embed_question(question)` to get the query vector
- Call `open_collection()` to get the Chroma collection
- Query the collection with `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- Extract results from Chroma's response structure
- For each result, build a passage dict with:
  - rule_id, title, text, source from metadata
  - score calculated as `max(0.0, min(1.0, 1 - distance))`
- Return the list of passages (already ordered by Chroma, best first)

**Why this order:** The search function must work before we can test the full RAG pipeline.

---

### 3. `handbook_search.py` - Implement `found_rule_ids()`
**What:** Fill in the function that extracts verified rule IDs from the AI's reply.

**Changes:**
- Use `RULE_ID.findall(reply)` to find all rule IDs mentioned in the reply
- Build a set of rule IDs that exist in the passages list (for fast lookup)
- Iterate through found IDs in order, keeping only those in the passages set
- Use a set to track already-seen IDs for deduplication (keep first mention only)
- Return the filtered, ordered, deduplicated list

**Why this order:** This is the final piece that completes the RAG pipeline and can only be tested once search works.

---

## Tests to Write

No additional tests needed beyond the locked `tests/test_module2.py`. The existing tests cover:
- Splitting the handbook into 12 rules
- Correct rule boundaries (FIN-001 doesn't contain FIN-003)
- Search returns closest passage first with correct score
- Passages are sorted best-first with all required fields
- Only verified rule IDs are kept
- Made-up rules never appear as sources
- Live test with real index (optional, requires RUN_LIVE=1)

---

## What We Will NOT Do

- **Not changing** the download, embedding, or Chroma storage logic in `build_index.py`
- **Not changing** `open_collection()` or `embed_question()` in `handbook_search.py`
- **Not changing** `handler.py`, `main.py`, or any UI files
- **Not modifying** the locked test file `tests/test_module2.py`
- **Not adding** configuration options or environment variables
- **Not optimizing** the search algorithm beyond the basic cosine similarity
- **Not handling** special cases like markdown formatting in rule text (cleaned by given function)
- **Not implementing** caching, pagination, or advanced RAG features (future modules)

---

## Verification Steps

After implementing the three functions:

1. **Run unit tests:** `uv run pytest tests/test_module2.py` - all tests pass (live test skipped)
2. **Build the index:** `uv run build_index.py` - should end with "Rules indexed: 12"
3. **Test real query:** `uv run ask.py "What is my meal limit?" --as E012` - should cite FIN-001
4. **Test hallucination prevention:** `uv run ask.py "What does rule FIN-099 say?" --as E012` - should show no citation for FIN-099
5. **Run code quality checks:** `uv run check.py` - all checks pass

Each verification uses real output to confirm the functions work correctly in the full system.
