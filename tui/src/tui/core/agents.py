"""Agent management (stub for now)."""

from dataclasses import dataclass


@dataclass
class Agent:
    account: str


def start_agent(account: str) -> Agent:
    # TODO: actual start logic
    return Agent(account=account)
