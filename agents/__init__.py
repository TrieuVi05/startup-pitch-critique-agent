"""Gói điều phối hệ thống đa tác tử (Multi-Agent) bằng CrewAI."""

from agents.crew_manager import (
    ValidationResult,
    build_conversation_context,
    create_critical_investor_agent,
    create_product_architect_agent,
    run_validation_crew,
)

__all__ = [
    "ValidationResult",
    "build_conversation_context",
    "create_critical_investor_agent",
    "create_product_architect_agent",
    "run_validation_crew",
]
