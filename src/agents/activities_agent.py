"""
agents/activities_agent.py — Specialized agent for day-wise activity planning.

Generates a full daily itinerary aligned with the user's interests and
trip duration, mixing free and paid activities across time slots.
"""

from typing import Any, List

from src.agents.base_agent import BaseAgent
from src.schemas.activity import ActivityItem
from src.schemas.request import TravelRequest
from src.services.mock_activities import generate_mock_activities


class ActivitiesAgent(BaseAgent):
    """
    ADK Agent — Activities & Daily Itinerary.

    Input  : TravelRequest (shared A2A contract)
    Output : List[ActivityItem] stored in AgentResponse.data, sorted by day then time_slot.

    Replace `generate_mock_activities` with a real activities API
    (e.g. Viator, GetYourGuide) to go live.
    """

    _TIME_ORDER = {"Morning": 0, "Afternoon": 1, "Evening": 2}

    def _execute(self, request: TravelRequest) -> List[Any]:
        """Generate day-wise activities sorted by day and time slot."""
        activities: List[ActivityItem] = generate_mock_activities(request)
        activities.sort(key=lambda a: (a.day, self._TIME_ORDER.get(a.time_slot, 3)))
        self._logger.info(
            "ActivitiesAgent generated %d activities across %d days.",
            len(activities), request.duration_nights,
        )
        return [a.model_dump() for a in activities]
