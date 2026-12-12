"""Decision fields computed in code (ADR-029).

Urgency is date arithmetic and the human-approval flag follows from the chosen action, the
amount and the supplier under the policy. Neither needs judgement, so the system computes them
with the policy engine. The model's own values are kept next to them and graded separately.
"""

from __future__ import annotations

from invoice_agent.models import Action, ExceptionCase, Urgency, World
from invoice_agent.policy_engine import PolicyEngine


class EngineRules:
    def __init__(self, engine: PolicyEngine, world: World) -> None:
        self._engine = engine
        self._world = world

    def urgency(self, case: ExceptionCase) -> Urgency:
        return self._engine.urgency(case)

    def requires_human_approval(self, action: Action, case: ExceptionCase) -> bool:
        return self._engine.requires_human_approval(action, case, self._world)
