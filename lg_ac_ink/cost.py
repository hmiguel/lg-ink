from datetime import datetime

from lg_ac_ink.models import ACMonthlyCost, MonthlyCostSummary
from lg_ac_ink.thinq_client import ThinQClient

DEFAULT_RATE_PER_KWH = 0.15


def previous_month(year: int, month: int) -> tuple[int, int]:
    if month == 1:
        return year - 1, 12
    return year, month - 1


def calculate_monthly_costs(
    client: ThinQClient, year: int, month: int, rate_per_kwh: float = DEFAULT_RATE_PER_KWH
) -> list[ACMonthlyCost]:
    costs = []
    for device in client.get_devices():
        kwh = client.get_monthly_usage_kwh(device.id, year, month)
        costs.append(ACMonthlyCost(device=device, kwh=kwh, cost=kwh * rate_per_kwh))
    return costs


def build_monthly_cost_summary(
    client: ThinQClient, year: int, month: int, rate_per_kwh: float = DEFAULT_RATE_PER_KWH
) -> MonthlyCostSummary:
    costs = calculate_monthly_costs(client, year, month, rate_per_kwh)
    prev_year, prev_month = previous_month(year, month)
    previous_costs = calculate_monthly_costs(client, prev_year, prev_month, rate_per_kwh)
    previous_total = sum(c.cost for c in previous_costs)
    return MonthlyCostSummary(
        year=year,
        month=month,
        costs=costs,
        previous_month_total_cost=previous_total,
        retrieved_at=datetime.now(),
    )
