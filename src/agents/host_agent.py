"""
agents/host_agent.py — Orchestrator / coordinator agent.

The HostAgent implements the A2A coordinator pattern:
  1. Validate and normalise the incoming TravelRequest
  2. Dispatch to all three specialized agents (sequential for clarity)
  3. Collect AgentResponse envelopes, tolerating partial failures
  4. Merge, rank, and assemble the FinalItinerary
  5. Run budget analysis
  6. Return FinalItinerary (or raise on catastrophic failure)

Design notes
─────────────
• Dispatching is sequential today; wrapping `_dispatch_all` in asyncio
  gather() is a natural next step for production scale-out.
• All partial failures are captured in `FinalItinerary.warnings` rather
  than crashing — the UI can display degraded results gracefully.
"""

from datetime import timedelta
from typing import Any, Dict, List, Optional, Tuple

from src.agents.activities_agent import ActivitiesAgent
from src.agents.flight_agent import FlightAgent
from src.agents.hotel_agent import HotelAgent
from src.schemas.activity import ActivityItem
from src.schemas.flight import FlightOption
from src.schemas.hotel import HotelOption
from src.schemas.itinerary import DayPlan, FinalItinerary, TripOverview
from src.schemas.request import TravelRequest
from src.schemas.response import AgentResponse
from src.services.budgeting import compute_budget_summary
from src.utils.logger import get_logger
from src.utils.validators import (
    validate_budget,
    validate_date_range,
    validate_non_empty,
    validate_travelers,
)

logger = get_logger(__name__)


class HostAgent:
    """
    A2A Coordinator Agent — assembles the complete travel itinerary.

    Usage::

        host = HostAgent()
        itinerary = host.run(travel_request)
    """

    def __init__(self) -> None:
        self._flight_agent = FlightAgent()
        self._hotel_agent = HotelAgent()
        self._activities_agent = ActivitiesAgent()

    # ── Public API ───────────────────────────────────────────────────────────

    def run(self, request: TravelRequest) -> FinalItinerary:
        """
        Orchestrate the full travel planning pipeline.

        Args:
            request: Validated TravelRequest from the UI.

        Returns:
            FinalItinerary with all recommendations and budget summary.

        Raises:
            ValueError: If the request fails basic validation.
        """
        self._validate(request)
        logger.info("HostAgent orchestrating trip: %s → %s (%d nights)",
                    request.origin, request.destination, request.duration_nights)

        # Step 1 — Dispatch to specialized agents
        flight_resp, hotel_resp, activity_resp = self._dispatch_all(request)

        # Step 2 — Extract data with fallback handling
        flights, hotel_warnings = self._extract_flights(flight_resp)
        hotels, hotel_warn2 = self._extract_hotels(hotel_resp)
        activities, act_warnings = self._extract_activities(activity_resp)

        warnings = hotel_warnings + hotel_warn2 + act_warnings

        # Step 3 — Compute budget
        budget_summary = compute_budget_summary(request, flights, hotels, activities)
        if budget_summary.is_over_budget:
            warnings.append(
                f"Budget alert: estimated cost ${budget_summary.estimated_total:,.0f} "
                f"exceeds budget by ${abs(budget_summary.remaining_budget):,.0f}."
            )

        # Step 4 — Build daily itinerary grouped by day
        daily = self._build_daily_itinerary(request, activities)

        # Step 5 — Assemble FinalItinerary
        overview = TripOverview(
            origin=request.origin,
            destination=request.destination,
            start_date=request.start_date,
            end_date=request.end_date,
            duration_nights=request.duration_nights,
            travelers=request.travelers,
            travel_style=request.travel_style.value,
            interests=[i.value for i in request.interests],
            accommodation_pref=request.accommodation_pref.value,
        )

        assumptions = [
            "Prices are indicative estimates based on mock data.",
            "Flight times are representative and may not reflect accurate schedules.",
            "Hotel rates are per-room, per-night (not per-person) unless stated.",
            "Activity costs are per-person estimates.",
            f"Budget split: {int(35)}% flights / {int(40)}% accommodation / {int(25)}% activities.",
        ]
        if request.notes:
            assumptions.append(f"User notes: {request.notes}")

        itinerary = FinalItinerary(
            trip_overview=overview,
            recommended_flights=flights,
            recommended_hotels=hotels,
            daily_itinerary=daily,
            budget_summary=budget_summary,
            warnings=warnings,
            assumptions=assumptions,
            agent_statuses={
                "FlightAgent": flight_resp.status,
                "HotelAgent": hotel_resp.status,
                "ActivitiesAgent": activity_resp.status,
            },
        )

        logger.info("HostAgent complete — %d flights, %d hotels, %d days planned.",
                    len(flights), len(hotels), len(daily))
        return itinerary

    # ── Private helpers ───────────────────────────────────────────────────────

    def _validate(self, request: TravelRequest) -> None:
        """Run lightweight validation before dispatching agents."""
        validate_non_empty(request.origin, "origin")
        validate_non_empty(request.destination, "destination")
        validate_date_range(request.start_date, request.end_date)
        validate_travelers(request.travelers)
        validate_budget(request.budget, request.travelers)

    def _dispatch_all(
        self, request: TravelRequest
    ) -> Tuple[AgentResponse, AgentResponse, AgentResponse]:
        """Call all three specialized agents and return their responses."""
        logger.info("Dispatching FlightAgent…")
        flight_resp = self._flight_agent.process(request)

        logger.info("Dispatching HotelAgent…")
        hotel_resp = self._hotel_agent.process(request)

        logger.info("Dispatching ActivitiesAgent…")
        activity_resp = self._activities_agent.process(request)

        return flight_resp, hotel_resp, activity_resp

    def _extract_flights(
        self, resp: AgentResponse
    ) -> Tuple[List[FlightOption], List[str]]:
        """Parse flight data from AgentResponse, returning warnings on failure."""
        if resp.is_error or not resp.data:
            return [], [f"⚠️ FlightAgent failed: {resp.error or 'No data returned.'}"]
        try:
            return [FlightOption(**item) for item in resp.data], []
        except Exception as exc:  # noqa: BLE001
            return [], [f"⚠️ Could not parse flight data: {exc}"]

    def _extract_hotels(
        self, resp: AgentResponse
    ) -> Tuple[List[HotelOption], List[str]]:
        """Parse hotel data from AgentResponse, returning warnings on failure."""
        if resp.is_error or not resp.data:
            return [], [f"⚠️ HotelAgent failed: {resp.error or 'No data returned.'}"]
        try:
            return [HotelOption(**item) for item in resp.data], []
        except Exception as exc:  # noqa: BLE001
            return [], [f"⚠️ Could not parse hotel data: {exc}"]

    def _extract_activities(
        self, resp: AgentResponse
    ) -> Tuple[List[ActivityItem], List[str]]:
        """Parse activity data from AgentResponse, returning warnings on failure."""
        if resp.is_error or not resp.data:
            return [], [f"⚠️ ActivitiesAgent failed: {resp.error or 'No data returned.'}"]
        try:
            return [ActivityItem(**item) for item in resp.data], []
        except Exception as exc:  # noqa: BLE001
            return [], [f"⚠️ Could not parse activity data: {exc}"]

    def _build_daily_itinerary(
        self, request: TravelRequest, activities: List[ActivityItem]
    ) -> List[DayPlan]:
        """Group activities by day and pair with the calendar date."""
        days_map: Dict[int, List[ActivityItem]] = {}
        for act in activities:
            days_map.setdefault(act.day, []).append(act)

        daily: List[DayPlan] = []
        for day_num in sorted(days_map.keys()):
            calendar_date = request.start_date + timedelta(days=day_num - 1)
            daily.append(DayPlan(day=day_num, date=calendar_date, activities=days_map[day_num]))

        return daily
