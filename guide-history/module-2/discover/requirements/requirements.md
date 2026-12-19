# Requirements - Module 2: RAG over the Handbook

## Goal

Enable FinnacleDesk to answer Finance questions using the company handbook instead of Gemini's general knowledge. The desk must show only verified sources so the Finance team can audit every answer.

## Functional Requirements

### FR1: Parse handbook into rules
**Requirement:** `split_into_rules()` must extract all 12 rules from the handbook, each with:
- `rule_id`: The rule identifier (e.g., "FIN-001")
- `title`: The rule title (e.g., "Meals")
- `text`: The rule's content from the end of its heading to the start of the next rule heading, whitespace trimmed
- `full_content`: The embedded text in format `"{rule_id} {title}\n\n{text}"`

**How it works:** The function uses the given `RULE_ID_PATTERN` regex (`### \*\*([A-Z]+-\d{3}) (.+?)\*\*`) to find rule headings. Each rule's text includes everything after its heading until the next heading that matches the pattern.

**Test:** `test_the_handbook_splits_into_its_12_rules` verifies 12 rules are found, and `test_each_rule_has_its_id_title_and_text` checks FIN-001 has "2,500" in its text but not "FIN-003" (proving text boundaries are correct).

---

### FR2: Search handbook by semantic similarity
**Requirement:** `search()` must return the TOP_K (5) handbook passages closest to a question, ordered by relevance (best first). Each passage contains:
- `rule_id`, `title`, `text`, `source`: From the passage's metadata in Chroma
- `score`: A float from 0.0 to 1.0, calculated as `max(0.0, min(1.0, 1 - cosine_distance))`

**How it works:** The function calls `embed_question()` to convert the question to a vector, then queries the Chroma collection (opened by `open_collection()`) with cosine distance. Scores are clamped to ensure they stay in the 0-1 range.

**Test:** `test_the_closest_rule_comes_first` verifies FIN-003 is first when the fake embedder points to it, and `test_passages_are_best_first_with_all_their_fields` confirms passages are sorted by score (descending) with all required fields.

---

### FR3: Filter citations to verified rules only
**Requirement:** `found_rule_ids()` must return only rule IDs that both: (a) the AI reply mentions, and (b) the search actually found. Rule IDs are returned in the order the reply first mentions them, deduplicated.

**How it works:** The function scans the reply text with the `RULE_ID` regex (`\b[A-Z]+-\d{3}\b`) to find all mentioned IDs, keeps only those that appear in the passages list, preserves first-mention order, and removes duplicates. No AI call is used—this is plain Python string processing.

**Test:** `test_only_rule_ids_the_search_found_are_kept` verifies that when a reply mentions "FIN-099 and FIN-001" but the search only found ["FIN-001", "FIN-003"], only ["FIN-001"] is returned. The test `test_a_made_up_rule_is_never_shown_as_a_source` confirms the full integration: even if Gemini invents FIN-099, it doesn't appear in citations.

---

## Guardrails

### G1: No hallucinated sources
**What must never happen:** A made-up rule ID (e.g., FIN-099 when only FIN-001 through FIN-014 and AUTO-001 exist) must never appear as a source citation.

**How code enforces it:** `found_rule_ids()` acts as a filter—it only returns IDs present in the `passages` list that came from the actual search. Even if Gemini invents a plausible-sounding rule ID, the function will exclude it because it's not in the search results.

**Test:** `test_a_made_up_rule_is_never_shown_as_a_source` explicitly checks that FIN-099 (which doesn't exist) never appears in citations even when Gemini mentions it in the reply.

---

### G2: Accurate text boundaries
**What must never happen:** A rule's text must not include the next rule's content.

**How code enforces it:** `split_into_rules()` stops each rule's text at the start of the next heading that matches `RULE_ID_PATTERN`. This ensures rules don't overlap or swallow each other.

**Test:** `test_each_rule_has_its_id_title_and_text` verifies that FIN-001's text does not contain "FIN-003", proving the boundary is correctly placed.

---

### G3: Score validity
**What must never happen:** Search scores must stay between 0.0 and 1.0.

**How code enforces it:** `search()` applies `max(0.0, min(1.0, 1 - cosine_distance))` to clamp scores, even if Chroma returns unexpected distance values.

**Test:** `test_passages_are_best_first_with_all_their_fields` checks that all scores satisfy `0.0 <= score <= 1.0`.

---

## Summary

This module implements retrieval-augmented generation (RAG) for FinnacleDesk. Instead of relying on Gemini's training data, the desk searches the handbook for relevant rules, gives them as context to Gemini, and shows only the rules that the search actually found. This ensures every citation is verifiable by the Finance team.

The three functions work together: `split_into_rules()` prepares the handbook for indexing, `search()` finds relevant rules by meaning (semantic search using embeddings), and `found_rule_ids()` acts as a truth filter to prevent hallucinated sources.
