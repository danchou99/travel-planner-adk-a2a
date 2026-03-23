"""
schemas/response.py — Generic agent response wrapper.

Every specialized agent wraps its output in AgentResponse so the
HostAgent can uniformly handle successes and failures.
"""

from datetime import datetime, timezone
from typing import Any, Optional

from pydantic import BaseModel, Field


class AgentResponse(BaseModel):
    """
    Standard A2A response envelope returned by every specialized agent.

    Fields
    ------
    agent_name  : Identifies which agent produced this response.
    status      : 'success' | 'partial' | 'error'
    data        : The agent's result payload (type varies per agent).
    error       : Human-readable error message when status != 'success'.
    timestamp   : UTC wall-clock time the response was produced.
    """

    agent_name: str = Field(..., description="Name of the producing agent")
    status: str = Field(default="success", description="'success', 'partial', or 'error'")
    data: Optional[Any] = Field(default=None, description="Agent result payload")
    error: Optional[str] = Field(default=None, description="Error message if any")
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    @property
    def is_success(self) -> bool:
        return self.status == "success"

    @property
    def is_error(self) -> bool:
        return self.status == "error"
