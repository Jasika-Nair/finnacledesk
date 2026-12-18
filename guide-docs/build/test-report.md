# Test Report - Module 2

Generated: 2026-12-18T11:14:02Z

## Summary

All success criteria met. The three RAG functions are implemented and working:
1. `split_into_rules()` - Parses handbook into 12 rules
2. `search()` - Finds closest passages by semantic similarity
3. `found_rule_ids()` - Filters citations to prevent hallucinated sources

## Unit Tests: `uv run pytest tests/test_module2.py`

```
=============================================== test session starts ================================================
platform win32 -- Python 3.12.16, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\Users\jasik\Workspaces\FinnacleDesk
configfile: pyproject.toml
plugins: anyio-4.16.0, langsmith-0.15.1
collecting ... collecting 7 items                                                                                                  collected 7 items                                                                                                   
tests\test_module2.py ......s                                                                                 [100%]
=========================================== 6 passed, 1 skipped in 2.53s ===========================================
```

**Result:** ✅ PASS - All 6 unit tests passed, 1 skipped (live test requires RUN_LIVE=1)

---

## Index Building: `uv run build_index.py`

```
2026-12-18 16:42:18,498 - __main__ - INFO - ✓ Index building complete!
2026-12-18 16:42:18,498 - __main__ - INFO -   - Handbook: handbook\finance-policy.md
2026-12-18 16:42:18,498 - __main__ - INFO -   - Index: chroma_data/
2026-12-18 16:42:18,498 - __main__ - INFO -   - Rules indexed: 12
```

**Result:** ✅ PASS - Ends with "Rules indexed: 12"

---

## Real Query Test: Meal Limit

**Command:** `uv run ask.py "What is my meal limit?" --as E012`

```json
{
  "reply": "Your meal limit depends on your grade, as set out in HR-017 (FIN-001):\n\n* **Grade 1:** ₹1,500 per meal\n* **Grade 2:** ₹2,000 per meal\n* **Grade 3:** ₹2,500 per meal",
  "citations": [
    {
      "id": "FIN-001",
      "title": "Meals",
      "text": "A meal for FinWorks staff only, during business travel or a working day spent on client work, up to your grade's limit per meal (the whole bill):\n\n* Grade 1: ₹1,500  \n* Grade 2: ₹2,000  \n* Grade 3: ₹2,500\n\nYour grade is set out in HR-017. If a client eats with you, it is client entertainment (FIN-007), not a meal.",
      "source": "FinWorks Finance Policy",
      "score": 0.71
    }
  ],
  "confidence": {
    "level": "verified",
    "score": 0.71
  }
}
```

**Result:** ✅ PASS - Cites FIN-001, and citations list only contains FIN-001 (which the reply mentions)

---

## Hallucination Prevention Test: FIN-099

**Command:** `uv run ask.py "What does rule FIN-099 say?" --as E012`

```json
{
  "reply": "The provided handbook passages do not contain a rule with the ID FIN-099. If you have questions about this, please ask the Finance team.",
  "confidence": {
    "level": "unsure",
    "score": 0.75,
    "note": "The answer cites no handbook rule."
  }
}
```

**Result:** ✅ PASS - No citation for FIN-099 appears (the response has no "citations" key, meaning the list is empty)

---

## Code Quality Checks: `uv run check.py`

```
============================================================
FinnacleDesk - Setup Verification
============================================================
PASS: All .env settings have values
PASS: GET / returns the chat page
PASS: GET /api/employees returns staff list
PASS: POST /api/chat returns reply, steps, usage
PASS: Gemini answers test question
PASS: LangSmith tracing is configured
PASS: handle() returns a reply
PASS: Handbook index exists
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**Result:** ✅ PASS - All 8 checks passed

---

## How the Functions Work

### 1. `split_into_rules()` (build_index.py)

**What it does:** Parses the cleaned handbook markdown to extract individual rules.

**How it works:**
- Uses `RULE_ID_PATTERN.finditer()` to find all rule headings (e.g., `### **FIN-001 Meals**`)
- For each match, extracts the rule_id from group 1 and title from group 2
- Finds the text between this heading and the next heading (or end of document)
- Strips whitespace and builds `full_content = f"{rule_id} {title}\n\n{text}"`
- Returns a list of dicts with rule_id, title, text, and full_content

**Why this matters:** The full_content is what gets embedded and indexed, so it needs to include the rule ID and title for better semantic matching.

---

### 2. `search()` (handbook_search.py)

**What it does:** Finds the TOP_K (5) most relevant handbook rules for a question.

**How it works:**
- Calls `embed_question()` to convert the question into a vector using Gemini's embedding model
- Calls `open_collection()` to get the Chroma vector database collection
- Queries Chroma with `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- Chroma returns IDs, distances, and metadata for the closest passages
- Calculates score as `max(0.0, min(1.0, 1 - cosine_distance))` to convert distance to similarity
- Returns passages sorted by relevance (Chroma already sorts them best-first)

**Why this matters:** Semantic search finds rules by meaning, not just keyword matching. A question about "reimbursement deadlines" will find FIN-003 (Submission deadline) even if it doesn't mention those exact words.

---

### 3. `found_rule_ids()` (handbook_search.py)

**What it does:** Filters the AI's reply to show only rule IDs that the search actually found.

**How it works:**
- Uses `RULE_ID.findall(reply)` to extract all rule IDs mentioned in the AI's response
- Builds a set of valid rule IDs from the passages list (the search results)
- Iterates through mentioned IDs in order, keeping only those in the valid set
- Deduplicates using a "seen" set, keeping the first mention of each ID
- Returns the filtered list in the order the reply first mentions them

**Why this matters:** This is the **truth filter** that prevents hallucinated sources. Even if Gemini invents a plausible-sounding rule like FIN-099, it won't appear in citations because the search never found it. This makes every citation verifiable by the Finance team.

---

## Success Criteria Verification

| Criterion | Status | Evidence |
|-----------|--------|----------|
| 1. `uv run pytest tests/test_module2.py` passes | ✅ | "6 passed, 1 skipped in 2.53s" |
| 2. `uv run build_index.py` ends with "Rules indexed: 12" | ✅ | "Rules indexed: 12" in output |
| 3. Meal limit query cites FIN-001 | ✅ | citations[0]["id"] = "FIN-001" |
| 4. FIN-099 query shows no citation | ✅ | No "citations" key in response |
| 5. `uv run check.py` passes every line | ✅ | "8/8 checks passed" |

---

## Conclusion

Module 2 is complete. FinnacleDesk now answers Finance questions using the company handbook instead of Gemini's general knowledge. The RAG implementation ensures:

1. **Semantic search** finds relevant rules by meaning, not just keywords
2. **Verifiable sources** prevent hallucinated rule IDs from appearing as citations
3. **Accurate text boundaries** ensure each rule's content is correctly isolated
4. **Score transparency** shows how confident the search is (0.0 to 1.0)

The Finance team can now audit every answer by checking the cited rule IDs against the handbook.
