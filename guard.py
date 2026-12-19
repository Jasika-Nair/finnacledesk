"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re

# Pattern to match employee IDs: E or e followed by 3 or 4 digits as a complete word
EMPLOYEE_ID_PATTERN = re.compile(r'\b[Ee]\d{3,4}\b')


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012 or E1234; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Find all employee IDs in the text
    found_ids = EMPLOYEE_ID_PATTERN.findall(text)
    
    if not found_ids:
        # No employee IDs found, let it through
        return None
    
    # Check if any found ID belongs to another employee (case-insensitive comparison)
    asker_upper = asker_id.upper()
    for found_id in found_ids:
        if found_id.upper() != asker_upper:
            # Found an ID that's not the asker's
            return {
                "title": "Only your own claims",
                "reason": "You can only see your own expense claims. Other employees' claims are private."
            }
    
    # All found IDs are the asker's own
    return None
