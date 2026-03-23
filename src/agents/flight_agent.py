"""
agents/flight_agent.py — Specialized agent for flight recommendations.

Fetches (or generates in mock mode) flight options, ranks them by
value-for-money and convenience, then returns the top results wrapped
in the standard AgentResponse envelope.
"""

from typing import Any, List

from src.agents.base_agent import BaseAgent
from src.schemas.flight import FlightOption
from src.schemas.request import TravelRequest
from src.services.mock_flights import generate_mock_flights
from src.services.ranking import rank_flights


class FlightAgent(BaseAgent):
    """
    ADK Agent — Flight Recommendations.

    Input  : TravelRequest (shared A2A contract)
    Output : List[FlightOption] stored in AgentResponse.data

    In mock mode (MOCK_MODE=true) data is generated deterministically.
    Replace `generate_mock_flights` with a real API call (e.g. Amadeus)
    to upgrade to live data without changing any other code.
    """

    def _execute(self, request: TravelRequest) -> List[Any]:
        """Generate and rank flight options for the given request."""
        flights: List[FlightOption] = generate_mock_flights(request)
        ranked: List[FlightOption] = rank_flights(flights, request)
        self._logger.info("FlightAgent found %d options; top score=%.2f", len(ranked), ranked[0].score if ranked else 0)
        # Return as list of dicts so AgentResponse serialises cleanly to JSON
        return [f.model_dump() for f in ranked]
