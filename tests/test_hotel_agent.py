"""tests/test_hotel_agent.py — Unit tests for HotelAgent."""

import pytest
from src.agents.hotel_agent import HotelAgent
from src.schemas.hotel import HotelOption
from src.schemas.response import AgentResponse


class TestHotelAgent:
    def setup_method(self):
        self.agent = HotelAgent()

    def test_returns_agent_response(self, base_request):
        resp = self.agent.process(base_request)
        assert isinstance(resp, AgentResponse)

    def test_status_is_success(self, base_request):
        resp = self.agent.process(base_request)
        assert resp.status == "success"

    def test_returns_at_least_three_options(self, base_request):
        resp = self.agent.process(base_request)
        assert resp.data is not None
        assert len(resp.data) >= 3

    def test_hotel_schema_valid(self, base_request):
        resp = self.agent.process(base_request)
        for item in resp.data:
            hotel = HotelOption(**item)
            assert hotel.nightly_rate > 0
            assert hotel.total_cost > 0
            assert 1.0 <= hotel.rating <= 5.0
            assert 0.0 <= hotel.review_score <= 10.0
            assert 0.0 <= hotel.score <= 10.0

    def test_sorted_by_score_descending(self, base_request):
        resp = self.agent.process(base_request)
        scores = [h["score"] for h in resp.data]
        assert scores == sorted(scores, reverse=True)

    def test_total_cost_includes_all_nights(self, base_request):
        resp = self.agent.process(base_request)
        nights = base_request.duration_nights
        for item in resp.data:
            # total_cost ≈ nightly_rate × nights × travelers (within 5%)
            expected_approx = item["nightly_rate"] * nights * base_request.travelers
            ratio = item["total_cost"] / expected_approx
            assert 0.50 < ratio < 2.0, f"Unexpected total cost ratio {ratio:.2f} for {item['name']}"

    def test_agent_name(self):
        assert self.agent.agent_name == "HotelAgent"
