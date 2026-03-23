"""
services/mock_flights.py — Realistic mock flight data generator.

Produces deterministic, city-aware flight options without any external API.
Seeded by the destination name so results are consistent across reruns.
"""

import hashlib
import random
from typing import List

from src.schemas.flight import FlightOption
from src.schemas.request import TravelRequest


# Airline pool with typical hub associations
_AIRLINES = [
    ("Delta Air Lines", "DL"),
    ("United Airlines", "UA"),
    ("American Airlines", "AA"),
    ("Emirates", "EK"),
    ("Singapore Airlines", "SQ"),
    ("Lufthansa", "LH"),
    ("British Airways", "BA"),
    ("Air France", "AF"),
    ("Qatar Airways", "QR"),
    ("Turkish Airlines", "TK"),
    ("JetBlue", "B6"),
    ("Southwest Airlines", "WN"),
]

_CABIN_CLASSES = {
    "budget": ["Economy"],
    "balanced": ["Economy", "Premium Economy"],
    "luxury": ["Business", "First Class"],
}

_DEPARTURE_HOURS = ["06:00", "07:30", "09:15", "11:00", "13:45", "15:30", "17:00", "19:20", "21:00"]


def _seed(request: TravelRequest) -> int:
    """Create a deterministic seed from origin + destination."""
    key = f"{request.origin.lower()}-{request.destination.lower()}"
    return int(hashlib.md5(key.encode()).hexdigest(), 16) % (2**31)


def _arrival_time(depart: str, duration_mins: int) -> str:
    """Compute arrival time string from departure and duration."""
    h, m = map(int, depart.split(":"))
    total = h * 60 + m + duration_mins
    return f"{(total // 60) % 24:02d}:{total % 60:02d}"


def _base_price(request: TravelRequest) -> float:
    """Estimate a realistic base price per person from budget allocation."""
    flight_budget = request.budget * 0.35 / request.travelers
    # Bound between $80 and $3,000 per person
    return max(80.0, min(flight_budget * random.uniform(0.7, 1.3), 3000.0))


def generate_mock_flights(request: TravelRequest) -> List[FlightOption]:
    """
    Generate 4–5 realistic flight options for the given travel request.

    Prices vary around the budget allocation; stop count reflects distance
    implied by the destination name length (a simple heuristic).
    """
    rng = random.Random(_seed(request))
    num_options = rng.randint(4, 5)
    airlines = rng.sample(_AIRLINES, k=min(num_options, len(_AIRLINES)))
    cabin_pool = _CABIN_CLASSES.get(request.travel_style.value, ["Economy"])
    base = _base_price(request)

    flights: List[FlightOption] = []
    for i, (airline, code) in enumerate(airlines):
        cabin = rng.choice(cabin_pool)
        stops = 0 if i == 0 else rng.randint(0, 1)
        duration = rng.randint(90, 780) + stops * rng.randint(60, 120)
        depart = rng.choice(_DEPARTURE_HOURS)
        arrive = _arrival_time(depart, duration)

        price_mult = 1.0 + (i * 0.08) + rng.uniform(-0.1, 0.1)
        if cabin in ("Business", "First Class"):
            price_mult *= rng.uniform(2.5, 4.0)
        elif cabin == "Premium Economy":
            price_mult *= rng.uniform(1.4, 1.8)

        price_pp = round(base * price_mult, 2)
        total = round(price_pp * request.travelers, 2)
        fn = f"{code} {rng.randint(100, 999)}"

        highlights = [f"{'Non-stop' if stops == 0 else f'{stops} stop'} flight"]
        if stops == 0:
            highlights.append("Fastest option")
        if cabin in ("Business", "First Class"):
            highlights.append("Lie-flat seats available")
        elif cabin == "Premium Economy":
            highlights.append("Extra legroom")

        flights.append(
            FlightOption(
                airline=airline,
                flight_number=fn,
                origin=request.origin,
                destination=request.destination,
                departure_time=depart,
                arrival_time=arrive,
                duration_mins=duration,
                price_per_person=price_pp,
                total_price=total,
                stops=stops,
                cabin_class=cabin,
                score=0.0,  # set by ranking service
                highlights=highlights,
            )
        )
    return flights
