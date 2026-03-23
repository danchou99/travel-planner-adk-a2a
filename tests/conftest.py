"""tests/conftest.py — Shared pytest fixtures."""

from datetime import date

import pytest

from src.schemas.request import AccommodationPref, Interest, TravelRequest, TravelStyle


@pytest.fixture()
def base_request() -> TravelRequest:
    """A valid TravelRequest used across all agent tests."""
    return TravelRequest(
        origin="New York",
        destination="Paris",
        start_date=date(2026, 6, 1),
        end_date=date(2026, 6, 8),
        budget=4000.0,
        travelers=2,
        travel_style=TravelStyle.BALANCED,
        interests=[Interest.SIGHTSEEING, Interest.FOOD, Interest.CULTURE],
        accommodation_pref=AccommodationPref.HOTEL,
        notes=None,
    )
