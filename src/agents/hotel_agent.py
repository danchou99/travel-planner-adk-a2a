"""
agents/hotel_agent.py — Specialized agent for accommodation recommendations.

Produces style-aware hotel options ranked by budget fit, rating, and reviews.
"""

from typing import Any, List

from src.agents.base_agent import BaseAgent
from src.schemas.hotel import HotelOption
from src.schemas.request import TravelRequest
from src.services.mock_hotels import generate_mock_hotels
from src.services.ranking import rank_hotels


class HotelAgent(BaseAgent):
    """
    ADK Agent — Accommodation Recommendations.

    Input  : TravelRequest (shared A2A contract)
    Output : List[HotelOption] stored in AgentResponse.data

    Replace `generate_mock_hotels` with a real hotel API call
    (e.g. Booking.com, Hotels.com) to go live.
    """

    def _execute(self, request: TravelRequest) -> List[Any]:
        """Generate and rank hotel options for the given request."""
        hotels: List[HotelOption] = generate_mock_hotels(request)
        ranked: List[HotelOption] = rank_hotels(hotels, request)
        self._logger.info("HotelAgent found %d options; top score=%.2f", len(ranked), ranked[0].score if ranked else 0)
        return [h.model_dump() for h in ranked]
