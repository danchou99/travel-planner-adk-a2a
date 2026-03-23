"""
services/ranking.py — Scoring and ranking logic for agent recommendations.

Assigns a 0–10 score to each flight and hotel option based on budget fit,
quality indicators, and convenience. Higher score = better recommendation.
"""

from typing import List

from src.schemas.flight import FlightOption
from src.schemas.hotel import HotelOption
from src.schemas.request import TravelRequest


def rank_flights(flights: List[FlightOption], request: TravelRequest) -> List[FlightOption]:
    """
    Score and rank FlightOption list by value for money + convenience.

    Scoring weights:
      40% — price versus budget allocation
      30% — fewer stops (direct preferred)
      30% — shorter duration
    """
    if not flights:
        return flights

    flight_budget = request.budget * 0.35  # 35% of total for flights
    prices = [f.total_price for f in flights]
    durations = [f.duration_mins for f in flights]
    price_range = max(prices) - min(prices) or 1
    dur_range = max(durations) - min(durations) or 1

    for flight in flights:
        # Price score: closer to budget allocation = higher score
        price_diff = abs(flight.total_price - flight_budget)
        price_score = max(0.0, 10.0 - (price_diff / flight_budget) * 10) if flight_budget > 0 else 5.0
        price_score = min(price_score, 10.0)

        # Stop score
        stop_score = 10.0 if flight.stops == 0 else max(0.0, 10.0 - flight.stops * 4.0)

        # Duration score (shorter = better)
        dur_score = 10.0 - ((flight.duration_mins - min(durations)) / dur_range * 10)

        flight.score = round(0.4 * price_score + 0.3 * stop_score + 0.3 * dur_score, 2)

    return sorted(flights, key=lambda f: f.score, reverse=True)


def rank_hotels(hotels: List[HotelOption], request: TravelRequest) -> List[HotelOption]:
    """
    Score and rank HotelOption list by value, rating, and budget fit.

    Scoring weights:
      40% — total cost versus accommodation budget allocation
      35% — guest review score (out of 10)
      25% — star rating (normalised)
    """
    if not hotels:
        return hotels

    accom_budget = request.budget * 0.40

    for hotel in hotels:
        # Cost fit score
        cost_diff = abs(hotel.total_cost - accom_budget)
        cost_score = max(0.0, 10.0 - (cost_diff / accom_budget) * 10) if accom_budget > 0 else 5.0
        cost_score = min(cost_score, 10.0)

        # Review score (already out of 10)
        review_score = hotel.review_score

        # Star rating normalised to 10
        star_score = (hotel.rating / 5.0) * 10.0

        hotel.score = round(0.40 * cost_score + 0.35 * review_score + 0.25 * star_score, 2)

    return sorted(hotels, key=lambda h: h.score, reverse=True)
