"""
schemas/request.py — Canonical travel request shared across all agents.

This is the single source of truth for user input. All specialized agents
receive this object (the A2A contract for inbound data).
"""

from datetime import date
from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, Field, model_validator


class TravelStyle(str, Enum):
    """Budget sensitivity of the trip."""
    BUDGET = "budget"
    BALANCED = "balanced"
    LUXURY = "luxury"


class Interest(str, Enum):
    """Traveller interest categories."""
    ADVENTURE = "adventure"
    FOOD = "food"
    SIGHTSEEING = "sightseeing"
    NIGHTLIFE = "nightlife"
    FAMILY = "family"
    CULTURE = "culture"
    NATURE = "nature"


class AccommodationPref(str, Enum):
    """Preferred accommodation style."""
    HOTEL = "hotel"
    HOSTEL = "hostel"
    APARTMENT = "apartment"
    RESORT = "resort"
    BOUTIQUE = "boutique"
    ANY = "any"


class TravelRequest(BaseModel):
    """
    Normalised travel request passed to all specialized agents.

    This model is the A2A input contract — every agent receives this
    same structure, ensuring a consistent interface regardless of
    which transport (HTTP, queue, in-process) is used.
    """

    origin: str = Field(..., min_length=2, description="Departure city or airport code")
    destination: str = Field(..., min_length=2, description="Destination city")
    start_date: date = Field(..., description="Trip start date (YYYY-MM-DD)")
    end_date: date = Field(..., description="Trip end date (YYYY-MM-DD)")
    budget: float = Field(..., gt=0, description="Total budget in USD for all travelers")
    travelers: int = Field(default=1, ge=1, le=20, description="Number of travelers")
    travel_style: TravelStyle = Field(default=TravelStyle.BALANCED)
    interests: List[Interest] = Field(default_factory=list, description="Activity interests")
    accommodation_pref: AccommodationPref = Field(default=AccommodationPref.ANY)
    notes: Optional[str] = Field(default=None, description="Special requirements or notes")

    @model_validator(mode="after")
    def end_after_start(self) -> "TravelRequest":
        if self.end_date <= self.start_date:
            raise ValueError("end_date must be after start_date")
        return self

    @property
    def duration_nights(self) -> int:
        """Number of nights for the trip."""
        return (self.end_date - self.start_date).days

    @property
    def budget_per_person(self) -> float:
        """Total budget divided by traveler count."""
        return self.budget / self.travelers
