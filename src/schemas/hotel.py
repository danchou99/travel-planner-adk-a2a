"""
schemas/hotel.py — Pydantic models for accommodation options.
"""

from typing import List

from pydantic import BaseModel, Field


class HotelOption(BaseModel):
    """A single hotel/stay recommendation returned by the Accommodation Agent."""

    name: str = Field(..., description="Property name")
    location: str = Field(..., description="Neighborhood or address")
    nightly_rate: float = Field(..., gt=0, description="Price per night in USD")
    total_cost: float = Field(..., gt=0, description="Total stay cost for all travelers and nights")
    rating: float = Field(..., ge=1.0, le=5.0, description="Star rating (1–5)")
    review_score: float = Field(..., ge=0.0, le=10.0, description="Guest review score out of 10")
    room_type: str = Field(..., description="E.g. 'Standard Double', 'Suite'")
    amenities: List[str] = Field(default_factory=list, description="Featured amenities")
    cancellation_policy: str = Field(default="Free cancellation", description="Cancellation terms")
    score: float = Field(default=0.0, ge=0.0, le=10.0, description="Recommendation score 0-10")
    highlights: List[str] = Field(default_factory=list, description="Key selling points")
