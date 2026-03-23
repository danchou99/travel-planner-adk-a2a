"""tests/test_host_agent.py — Unit tests for HostAgent orchestration."""

from datetime import date
from unittest.mock import MagicMock, patch

import pytest

from src.agents.host_agent import HostAgent
from src.schemas.itinerary import FinalItinerary
from src.schemas.request import TravelRequest, TravelStyle, AccommodationPref
from src.schemas.response import AgentResponse


class TestHostAgent:
    def setup_method(self):
        self.host = HostAgent()

    def test_full_orchestration_returns_final_itinerary(self, base_request):
        result = self.host.run(base_request)
        assert isinstance(result, FinalItinerary)

    def test_itinerary_has_flights(self, base_request):
        result = self.host.run(base_request)
        assert len(result.recommended_flights) >= 3

    def test_itinerary_has_hotels(self, base_request):
        result = self.host.run(base_request)
        assert len(result.recommended_hotels) >= 3

    def test_itinerary_has_daily_plans(self, base_request):
        result = self.host.run(base_request)
        assert len(result.daily_itinerary) == base_request.duration_nights

    def test_budget_summary_populated(self, base_request):
        result = self.host.run(base_request)
        assert result.budget_summary is not None
        assert result.budget_summary.total_budget == base_request.budget
        bs = result.budget_summary
        assert bs.flight_allocation + bs.accommodation_allocation + bs.activities_allocation == pytest.approx(base_request.budget, rel=0.01)

    def test_agent_statuses_present(self, base_request):
        result = self.host.run(base_request)
        assert "FlightAgent" in result.agent_statuses
        assert "HotelAgent" in result.agent_statuses
        assert "ActivitiesAgent" in result.agent_statuses

    def test_partial_failure_handled_gracefully(self, base_request):
        """If FlightAgent errors, HostAgent should still return a result with a warning."""
        error_response = AgentResponse(
            agent_name="FlightAgent",
            status="error",
            data=None,
            error="Simulated API timeout",
        )
        with patch.object(self.host._flight_agent, "process", return_value=error_response):
            result = self.host.run(base_request)
        assert isinstance(result, FinalItinerary)
        assert result.recommended_flights == []
        assert any("FlightAgent" in w for w in result.warnings)

    def test_validation_rejects_past_start_date(self):
        bad_request = TravelRequest(
            origin="NYC",
            destination="London",
            start_date=date(2020, 1, 1),
            end_date=date(2020, 1, 10),
            budget=2000.0,
            travelers=1,
            travel_style=TravelStyle.BALANCED,
            accommodation_pref=AccommodationPref.ANY,
        )
        with pytest.raises(ValueError):
            self.host.run(bad_request)

    def test_trip_overview_correct(self, base_request):
        result = self.host.run(base_request)
        ov = result.trip_overview
        assert ov.origin == base_request.origin
        assert ov.destination == base_request.destination
        assert ov.duration_nights == base_request.duration_nights
        assert ov.travelers == base_request.travelers
