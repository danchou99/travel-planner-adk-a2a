"""
agents/base_agent.py — Abstract base class for all specialized agents.

Defines the ADK-style agent interface: every agent exposes a single
`process(request)` method that returns a normalised AgentResponse.

The base class also provides:
  - retry logic with exponential backoff
  - uniform error wrapping so HostAgent always receives a valid envelope
  - structured logging for every agent invocation
"""

import time
from abc import ABC, abstractmethod
from functools import wraps
from typing import Any, Callable

from src.config.settings import settings
from src.schemas.request import TravelRequest
from src.schemas.response import AgentResponse
from src.utils.logger import get_logger

logger = get_logger(__name__)


def _with_retry(max_retries: int = 3, backoff_base: float = 0.5) -> Callable:
    """
    Decorator factory that retries the wrapped method on exception.

    Args:
        max_retries:  Maximum number of attempts (including first try).
        backoff_base: Base seconds for exponential backoff between retries.
    """
    def decorator(fn: Callable) -> Callable:
        @wraps(fn)
        def wrapper(self: "BaseAgent", request: TravelRequest) -> AgentResponse:
            last_exc: Exception | None = None
            for attempt in range(1, max_retries + 1):
                try:
                    return fn(self, request)
                except Exception as exc:  # noqa: BLE001
                    last_exc = exc
                    wait = backoff_base * (2 ** (attempt - 1))
                    logger.warning(
                        "[%s] Attempt %d/%d failed: %s. Retrying in %.1fs…",
                        self.agent_name, attempt, max_retries, exc, wait,
                    )
                    if attempt < max_retries:
                        time.sleep(wait)
            # All retries exhausted
            logger.error("[%s] All %d retries failed. Last error: %s", self.agent_name, max_retries, last_exc)
            return AgentResponse(
                agent_name=self.agent_name,
                status="error",
                data=None,
                error=str(last_exc),
            )
        return wrapper
    return decorator


class BaseAgent(ABC):
    """
    ADK-style base agent.

    All specialized agents (FlightAgent, HotelAgent, ActivitiesAgent)
    inherit from this class and implement `_execute`.

    The public `process` method wraps `_execute` with retry/error handling,
    ensuring that HostAgent always receives a well-formed AgentResponse.
    """

    def __init__(self) -> None:
        self._logger = get_logger(self.__class__.__name__)

    @property
    def agent_name(self) -> str:
        """Unique name identifying this agent."""
        return self.__class__.__name__

    @abstractmethod
    def _execute(self, request: TravelRequest) -> Any:
        """
        Core agent logic. Override in subclasses.

        Returns:
            Any serialisable object that becomes `AgentResponse.data`.
        """

    @_with_retry(max_retries=settings.max_retries)
    def process(self, request: TravelRequest) -> AgentResponse:
        """
        Public A2A entry-point. Calls `_execute` and wraps the result.

        Any exception raised by `_execute` is caught by the retry decorator.
        """
        self._logger.info("[%s] Processing request for %s → %s", self.agent_name, request.origin, request.destination)
        data = self._execute(request)
        self._logger.info("[%s] Completed successfully.", self.agent_name)
        return AgentResponse(
            agent_name=self.agent_name,
            status="success",
            data=data,
        )
