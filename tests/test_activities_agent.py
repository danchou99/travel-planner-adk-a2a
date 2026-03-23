"""tests/test_activities_agent.py — Unit tests for ActivitiesAgent."""

import pytest
from src.agents.activities_agent import ActivitiesAgent
from src.schemas.activity import ActivityItem
from src.schemas.response import AgentResponse


class TestActivitiesAgent:
    def setup_method(self):
        self.agent = ActivitiesAgent()

    def test_returns_agent_response(self, base_request):
        resp = self.agent.process(base_request)
        assert isinstance(resp, AgentResponse)

    def test_status_is_success(self, base_request):
        resp = self.agent.process(base_request)
        assert resp.status == "success"

    def test_returns_activities_for_each_day(self, base_request):
        resp = self.agent.process(base_request)
        days_covered = {item["day"] for item in resp.data}
        expected_days = set(range(1, base_request.duration_nights + 1))
        assert days_covered == expected_days

    def test_activity_schema_valid(self, base_request):
        resp = self.agent.process(base_request)
        for item in resp.data:
            act = ActivityItem(**item)
            assert act.day >= 1
            assert act.time_slot in ("Morning", "Afternoon", "Evening")
            assert act.estimated_cost >= 0
            assert act.duration_hours > 0

    def test_free_activities_have_zero_cost(self, base_request):
        resp = self.agent.process(base_request)
        for item in resp.data:
            if item["is_free"]:
                assert item["estimated_cost"] == 0.0

    def test_sorted_by_day_and_time_slot(self, base_request):
        resp = self.agent.process(base_request)
        _ORDER = {"Morning": 0, "Afternoon": 1, "Evening": 2}
        keys = [(item["day"], _ORDER.get(item["time_slot"], 3)) for item in resp.data]
        assert keys == sorted(keys)

    def test_agent_name(self):
        assert self.agent.agent_name == "ActivitiesAgent"
