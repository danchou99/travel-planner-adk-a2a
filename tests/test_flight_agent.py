"""tests/test_flight_agent.py — Unit tests for FlightAgent."""

import pytest
from src.agents.flight_agent import FlightAgent
from src.schemas.flight import FlightOption
from src.schemas.response import AgentResponse


class TestFlightAgent:
    def setup_method(self):
        self.agent = FlightAgent()

    def test_returns_agent_response(self, base_request):
        resp = self.agent.process(base_request)
        assert isinstance(resp, AgentResponse)

    def test_status_is_success(self, base_request):
        resp = self.agent.process(base_request)
        assert resp.status == "success"
        assert resp.is_success

    def test_returns_at_least_three_options(self, base_request):
        resp = self.agent.process(base_request)
        assert resp.data is not None
        assert len(resp.data) >= 3

    def test_flight_schema_valid(self, base_request):
        resp = self.agent.process(base_request)
        for item in resp.data:
            flight = FlightOption(**item)
            assert flight.price_per_person > 0
            assert flight.total_price > 0
            assert flight.duration_mins > 0
            assert 0.0 <= flight.score <= 10.0

    def test_sorted_by_score_descending(self, base_request):
        resp = self.agent.process(base_request)
        scores = [item["score"] for item in resp.data]
        assert scores == sorted(scores, reverse=True)

    def test_agent_name(self):
        assert self.agent.agent_name == "FlightAgent"

    def test_total_price_equals_per_person_times_travelers(self, base_request):
        resp = self.agent.process(base_request)
        for item in resp.data:
            expected = round(item["price_per_person"] * base_request.travelers, 2)
            assert abs(item["total_price"] - expected) < 0.10  # allow rounding tolerance
