"""
utils/helpers.py — General-purpose utility functions.

Provides date arithmetic, formatting, and JSON serialisation helpers
used across agents and the Streamlit UI.
"""

import json
from datetime import date, datetime
from typing import Any


def trip_duration_days(start_date: date, end_date: date) -> int:
    """Return the number of nights for a trip."""
    return max((end_date - start_date).days, 1)


def format_currency(amount: float, symbol: str = "$") -> str:
    """Format a float as a currency string, e.g. $1,234.56."""
    return f"{symbol}{amount:,.2f}"


def format_duration_mins(minutes: int) -> str:
    """Convert minutes to a human-readable duration, e.g. '5h 30m'."""
    hours, mins = divmod(minutes, 60)
    if hours and mins:
        return f"{hours}h {mins}m"
    if hours:
        return f"{hours}h"
    return f"{mins}m"


class _DateEncoder(json.JSONEncoder):
    """JSON encoder that handles date/datetime objects."""

    def default(self, obj: Any) -> Any:
        if isinstance(obj, (date, datetime)):
            return obj.isoformat()
        return super().default(obj)


def to_json(obj: Any, indent: int = 2) -> str:
    """Serialise any Pydantic model or dict to a JSON string."""
    if hasattr(obj, "model_dump"):
        data = obj.model_dump()
    elif hasattr(obj, "__dict__"):
        data = obj.__dict__
    else:
        data = obj
    return json.dumps(data, indent=indent, cls=_DateEncoder, default=str)


def safe_get(mapping: dict, *keys: str, default: Any = None) -> Any:
    """Safely traverse nested dicts with a fallback default."""
    current: Any = mapping
    for key in keys:
        if not isinstance(current, dict):
            return default
        current = current.get(key, default)
    return current
