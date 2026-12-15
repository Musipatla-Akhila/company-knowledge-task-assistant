from langchain_core.tools import tool

@tool
def calculate_remaining_leaves(total_leaves: int, used_leaves: int) -> str:
    """Calculate remaining leaves after an employee uses some leave days."""
    if total_leaves < 0 or used_leaves < 0:
        return "Leave values cannot be negative."
    if used_leaves > total_leaves:
        return "Used leaves cannot exceed total leaves."
    return str(total_leaves - used_leaves)
