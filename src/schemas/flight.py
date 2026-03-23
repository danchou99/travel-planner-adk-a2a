"""
schemas/flight.py — Pydantic models for flight options.
"""

from pydantic import BaseModel, Field


class FlightOption(BaseModel):
    """A single flight recommendation returned by the Flight Agent."""

    airline: str = Field(..., description="Airline name")
    flight_number: str = Field(..., description="Flight identifier, e.g. 'AA 101'")
    origin: str = Field(..., description="Departure airport/city")
    destination: str = Field(..., description="Arrival airport/city")
    departure_time: str = Field(..., description="Departure time, e.g. '08:30'")
    arrival_time: str = Field(..., description="Arrival time, e.g. '14:15'")
    duration_mins: int = Field(..., gt=0, description="Total flight duration in minutes")
    price_per_person: float = Field(..., gt=0, description="Cost per traveler in USD")
    total_price: float = Field(..., gt=0, description="Total cost for all travelers in USD")
    stops: int = Field(default=0, ge=0, description="Number of layovers")
    cabin_class: str = Field(default="Economy", description="Cabin class")
    score: float = Field(default=0.0, ge=0.0, le=10.0, description="Recommendation score 0-10")
    highlights: list[str] = Field(default_factory=list, description="Key selling points")
