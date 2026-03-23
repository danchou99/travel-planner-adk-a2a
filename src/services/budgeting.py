"""
services/budgeting.py — Budget allocation and summary generation.

Splits the user's total budget across flights, accommodation, and activities
using a 35 / 40 / 25 ratio. Computes estimated spend from agent outputs and
produces user-friendly warnings when over budget.
"""

from typing import List

from src.schemas.activity import ActivityItem
from src.schemas.flight import FlightOption
from src.schemas.hotel import HotelOption
from src.schemas.itinerary import BudgetSummary
from src.schemas.request import TravelRequest

# Fixed budget allocation ratios
FLIGHT_RATIO = 0.35
ACCOMMODATION_RATIO = 0.40
ACTIVITIES_RATIO = 0.25


def compute_budget_summary(
    request: TravelRequest,
    flights: List[FlightOption],
    hotels: List[HotelOption],
    activities: List[ActivityItem],
) -> BudgetSummary:
    """
    Compute a BudgetSummary from agent outputs.

    Uses the top-ranked (first) flight and hotel options for estimation.
    Activity costs are summed across all days for all travelers.
    """
    total = request.budget

    # Allocations
    flight_alloc = round(total * FLIGHT_RATIO, 2)
    accom_alloc = round(total * ACCOMMODATION_RATIO, 2)
    act_alloc = round(total * ACTIVITIES_RATIO, 2)

    # Estimates from top recommendations
    est_flight = flights[0].total_price if flights else 0.0
    est_hotel = hotels[0].total_cost if hotels else 0.0
    est_activities = round(
        sum(a.estimated_cost for a in activities) * request.travelers, 2
    ) if activities else 0.0

    est_total = round(est_flight + est_hotel + est_activities, 2)
    remaining = round(total - est_total, 2)
    is_over = remaining < 0

    notes: List[str] = []

    # Contextual tips
    if is_over:
        notes.append(
            f"⚠️ Estimated spend (${est_total:,.0f}) exceeds your budget by ${abs(remaining):,.0f}. "
            "Consider choosing a cheaper flight or hotel option below."
        )
    elif remaining < total * 0.10:
        notes.append(
            f"💡 You're cutting it close — only ${remaining:,.0f} remaining. "
            "Keep some buffer for meals and transport."
        )
    else:
        notes.append(f"✅ Estimated total (${est_total:,.0f}) fits within your budget with ${remaining:,.0f} to spare.")

    if request.budget_per_person < 300:
        notes.append("💰 Budget per person is quite low — mock prices may be higher in reality.")

    if not flights:
        notes.append("ℹ️ No flight data available — flight cost estimate is $0.")
    if not hotels:
        notes.append("ℹ️ No hotel data available — accommodation estimate is $0.")

    return BudgetSummary(
        total_budget=total,
        flight_allocation=flight_alloc,
        accommodation_allocation=accom_alloc,
        activities_allocation=act_alloc,
        estimated_flight_cost=est_flight,
        estimated_accommodation_cost=est_hotel,
        estimated_activities_cost=est_activities,
        estimated_total=est_total,
        remaining_budget=remaining,
        is_over_budget=is_over,
        notes=notes,
    )
