"""
schemas/activity.py — Pydantic models for daily activity items.
"""

from pydantic import BaseModel, Field


class ActivityItem(BaseModel):
    """A single activity suggestion for a given day."""

    day: int = Field(..., ge=1, description="Trip day number (1-indexed)")
    time_slot: str = Field(..., description="'Morning', 'Afternoon', or 'Evening'")
    name: str = Field(..., description="Activity name")
    category: str = Field(..., description="E.g. 'Sightseeing', 'Food', 'Adventure'")
    description: str = Field(..., description="Short description of the activity")
    estimated_cost: float = Field(default=0.0, ge=0.0, description="Per-person cost in USD")
    is_free: bool = Field(default=False, description="True if the activity is free")
    duration_hours: float = Field(default=2.0, gt=0, description="Approximate duration in hours")
    tips: str = Field(default="", description="Local tips or booking advice")
