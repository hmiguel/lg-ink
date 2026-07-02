from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class ACDevice:
    id: str
    name: str


@dataclass(frozen=True)
class ACMonthlyCost:
    device: ACDevice
    kwh: float
    cost: float


@dataclass(frozen=True)
class MonthlyCostSummary:
    year: int
    month: int
    costs: list[ACMonthlyCost]
    previous_month_total_cost: float
    retrieved_at: datetime

    @property
    def total_cost(self) -> float:
        return sum(c.cost for c in self.costs)
