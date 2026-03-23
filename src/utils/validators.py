"""
utils/validators.py — Input validation helpers.

Provides reusable validation functions for travel request fields.
All functions raise ValueError with descriptive messages on failure.
"""

from datetime import date
from typing import Any


def validate_date_range(start_date: date, end_date: date) -> None:
    """Ensure end_date is after start_date and start_date is not in the past."""
    today = date.today()
    if start_date < today:
        raise ValueError(
            f"Start date {start_date} must not be in the past (today is {today})."
        )
    if end_date <= start_date:
        raise ValueError(
            f"End date {end_date} must be after start date {start_date}."
        )


def validate_budget(budget: float, travelers: int) -> None:
    """Ensure budget is positive and reasonable per traveler."""
    if budget <= 0:
        raise ValueError("Budget must be a positive number.")
    per_person = budget / max(travelers, 1)
    if per_person < 100:
        raise ValueError(
            f"Budget per person (${per_person:.0f}) seems too low for a meaningful trip."
        )


def validate_travelers(count: int) -> None:
    """Ensure traveler count is between 1 and 20."""
    if not (1 <= count <= 20):
        raise ValueError("Traveler count must be between 1 and 20.")


def validate_non_empty(value: Any, field_name: str) -> None:
    """Ensure string value is non-empty."""
    if not value or (isinstance(value, str) and not value.strip()):
        raise ValueError(f"'{field_name}' must not be empty.")
