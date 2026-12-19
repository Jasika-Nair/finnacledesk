"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

import re
import re
from datetime import date


def _format_rupees(amount: float) -> str:
    """Format amount as rupees with comma separators (e.g., 1200 → '₹1,200')."""
    if float(amount).is_integer():
        return f"₹{int(amount):,}"
    return f"₹{amount:,.2f}"


def _normalize_vendor(vendor: str) -> str:
    """Normalize vendor: lowercase, whitespace collapsed to single spaces."""
    return re.sub(r"\s+", " ", (vendor or "").strip()).lower()


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Parse the expense date
    expense_date = date.fromisoformat(claim["expense_date"])
    
    # Build duplicate detection set
    duplicate_set = {
        (_normalize_vendor(earlier["vendor"]), earlier["expense_date"])
        for earlier in earlier_claims
    }
    
    # Initialize checks list
    checks = []
    
    # FIN-001: Meal limit check
    grade = claim["grade"]
    meal_limits = rules["meal_limit"]
    
    if not grade or grade not in meal_limits:
        # Unknown grade - fails the check
        checks.append({
            "rule_id": "FIN-001",
            "name": "Meal limit",
            "checked": f"no limit known for grade '{grade}'",
            "passed": False
        })
    else:
        limit = meal_limits[grade]
        amount = claim["amount"]
        checks.append({
            "rule_id": "FIN-001",
            "name": "Meal limit",
            "checked": f"{_format_rupees(amount)} against the grade {grade} limit of {_format_rupees(limit)}",
            "passed": amount <= limit
        })
    
    # FIN-003: Deadline check
    max_age_days = rules["max_age_days"]
    age_days = (today - expense_date).days
    checks.append({
        "rule_id": "FIN-003",
        "name": "Deadline (30 days)",
        "checked": f"{age_days} days old, limit is {max_age_days} days",
        "passed": age_days <= max_age_days
    })
    
    # FIN-008: Duplicate check
    normalized_vendor = _normalize_vendor(claim["vendor"])
    is_duplicate = (normalized_vendor, claim["expense_date"]) in duplicate_set
    checks.append({
        "rule_id": "FIN-008",
        "name": "Duplicate check",
        "checked": f"vendor '{claim['vendor']}' on {claim['expense_date']} against earlier claims",
        "passed": not is_duplicate
    })
    
    # Determine decision and decided_by
    fin001_passed = checks[0]["passed"]
    fin003_passed = checks[1]["passed"]
    fin008_passed = checks[2]["passed"]
    
    if not fin008_passed:
        # Duplicate - refused
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003_passed:
        # Past deadline - refused
        decision = "refused"
        decided_by = "FIN-003"
    elif fin001_passed and fin003_passed and fin008_passed:
        # All checks passed - approved
        decision = "approved"
        decided_by = "AUTO-001"
    else:
        # Any other failure (over limit, unknown grade) - manager review
        decision = "manager_review"
        decided_by = ""
    
    return {"decision": decision, "decided_by": decided_by, "checks": checks}
