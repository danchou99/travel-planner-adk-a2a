"""
schemas/itinerary.py — Final assembled travel itinerary model.

The HostAgent assembles this from all three agent responses.
This is the top-level output consumed by the Streamlit UI.
"""

from datetime import date
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field

from src.schemas.activity import ActivityItem
from src.schemas.flight import FlightOption
from src.schemas.hotel import HotelOption


class BudgetSummary(BaseModel):
    """Budget breakdown and comparison against user's limit."""

    total_budget: float = Field(..., description="User's stated total budget in USD")
    flight_allocation: float = Field(..., description="Budget allocated to flights (USD)")
    accommodation_allocation: float = Field(..., description="Budget allocated to hotels (USD)")
    activities_allocation: float = Field(..., description="Budget allocated to activities (USD)")
    estimated_flight_cost: float = Field(default=0.0)
    estimated_accommodation_cost: float = Field(default=0.0)
    estimated_activities_cost: float = Field(default=0.0)
    estimated_total: float = Field(default=0.0, description="Best-estimate total spend")
    remaining_budget: float = Field(default=0.0, description="Budget minus estimated total")
    is_over_budget: bool = Field(default=False)
    notes: List[str] = Field(default_factory=list, description="Budget tips and warnings")


class TripOverview(BaseModel):
    """High-level summary of the trip."""

    origin: str
    destination: str
    start_date: date
    end_date: date
    duration_nights: int
    travelers: int
    travel_style: str
    interests: List[str]
    accommodation_pref: str


class DayPlan(BaseModel):
    """Activities grouped by day."""

    day: int
    date: date
    activities: List[ActivityItem]


class FinalItinerary(BaseModel):
    """
    Complete travel plan assembled by the HostAgent.

    This is the authoritative output structure consumed by the UI
    and downloadable as JSON.
    """

    trip_overview: TripOverview
    recommended_flights: List[FlightOption] = Field(default_factory=list)
    recommended_hotels: List[HotelOption] = Field(default_factory=list)
    daily_itinerary: List[DayPlan] = Field(default_factory=list)
    budget_summary: Optional[BudgetSummary] = None
    warnings: List[str] = Field(default_factory=list, description="Budget or data quality alerts")
    assumptions: List[str] = Field(default_factory=list, description="Assumptions made by agents")
    agent_statuses: Dict[str, str] = Field(
        default_factory=dict, description="Status of each specialized agent"
    )
    raw_data: Optional[Dict[str, Any]] = Field(
        default=None, description="Raw agent payloads for debugging"
    )
