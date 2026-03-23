"""
services/mock_hotels.py — Realistic mock hotel data generator.

Produces deterministic, style-aware hotel recommendations without any
external API calls. Seeded by destination + travel_style for consistency.
"""

import hashlib
import random
from typing import List

from src.schemas.hotel import HotelOption
from src.schemas.request import TravelRequest

_BUDGET_HOTELS = [
    ("City Budget Inn", 55.0, 3.0, 7.2, "Standard Twin"),
    ("BackPacker's Hub", 35.0, 2.5, 7.8, "Dorm Room"),
    ("The Cozy Hostel", 45.0, 3.0, 8.1, "Private Double"),
    ("Urban Stay Express", 65.0, 3.5, 7.5, "Standard Double"),
    ("Economy Suites", 70.0, 3.5, 7.6, "Studio Suite"),
]

_BALANCED_HOTELS = [
    ("Premier Comfort Hotel", 120.0, 4.0, 8.4, "Superior Double"),
    ("Central Park Residences", 145.0, 4.0, 8.6, "Deluxe Room"),
    ("Harbour View Hotel", 135.0, 4.0, 8.3, "Harbour View Room"),
    ("City Grand Hotel", 160.0, 4.5, 8.7, "Club Room"),
    ("The Boutique Stay", 130.0, 4.0, 8.9, "Boutique Double"),
]

_LUXURY_HOTELS = [
    ("The Grand Palace Hotel", 380.0, 5.0, 9.4, "Deluxe Suite"),
    ("Ritz Carlton", 450.0, 5.0, 9.6, "Executive Suite"),
    ("Four Seasons Resort", 520.0, 5.0, 9.7, "Premium King"),
    ("The Dynasty Collection", 340.0, 5.0, 9.2, "Signature Suite"),
    ("Aman Residences", 680.0, 5.0, 9.8, "Garden Villa"),
]

_AMENITIES = {
    "budget": [["WiFi", "24h Reception", "Luggage Storage"], ["WiFi", "Shared Kitchen"], ["WiFi", "Lockers"]],
    "balanced": [
        ["WiFi", "Pool", "Gym", "Restaurant", "Room Service"],
        ["WiFi", "Breakfast Included", "Concierge", "Business Centre"],
        ["WiFi", "Spa", "Bar", "City View"],
    ],
    "luxury": [
        ["WiFi", "Infinity Pool", "Spa & Wellness", "Fine Dining", "Butler Service", "Airport Transfer"],
        ["WiFi", "Rooftop Pool", "Michelin Restaurant", "Private Bar", "Concierge"],
        ["WiFi", "Private Beach", "Yacht Charter", "Personal Trainer", "Limousine"],
    ],
}

_NEIGHBORHOODS = [
    "City Centre", "Old Town", "Waterfront District", "Cultural Quarter",
    "Business Bay", "Beachfront", "Historic District", "Arts District",
]


def _seed(request: TravelRequest) -> int:
    key = f"{request.destination.lower()}-{request.travel_style.value}"
    return int(hashlib.md5(key.encode()).hexdigest(), 16) % (2**31)


def generate_mock_hotels(request: TravelRequest) -> List[HotelOption]:
    """
    Generate 4–5 hotel options matching the travel style and budget.

    Prices are adjusted proportionally to the accommodation budget slice
    so options always feel relevant to the user's stated budget.
    """
    rng = random.Random(_seed(request))
    style = request.travel_style.value

    pool = {"budget": _BUDGET_HOTELS, "balanced": _BALANCED_HOTELS, "luxury": _LUXURY_HOTELS}[style]
    amenity_pool = _AMENITIES[style]

    # Scale nightly rate to user's accommodation budget
    accom_budget = request.budget * 0.40 / request.travelers / max(request.duration_nights, 1)
    scale = max(0.5, min(accom_budget / pool[0][1], 3.0))

    hotels: List[HotelOption] = []
    for name, base_rate, stars, review, room_type in pool:
        rate = round(base_rate * scale * rng.uniform(0.9, 1.1), 2)
        total = round(rate * request.duration_nights * request.travelers, 2)
        neighborhood = rng.choice(_NEIGHBORHOODS)
        amenities = rng.choice(amenity_pool)
        policy = rng.choice(["Free cancellation", "Non-refundable (-15%)", "Free cancellation until 48h before"])

        highlights = [f"{stars:.0f}-star property", f"Rated {review}/10 by guests"]
        if "Breakfast Included" in amenities:
            highlights.append("Breakfast included")
        if "Pool" in amenities or "Infinity Pool" in amenities:
            highlights.append("Pool access")

        hotels.append(
            HotelOption(
                name=f"{name} {request.destination}",
                location=f"{neighborhood}, {request.destination}",
                nightly_rate=rate,
                total_cost=total,
                rating=stars,
                review_score=review,
                room_type=room_type,
                amenities=amenities,
                cancellation_policy=policy,
                score=0.0,
                highlights=highlights,
            )
        )
    return hotels
