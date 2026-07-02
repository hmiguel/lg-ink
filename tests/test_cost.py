from datetime import date

from lg_ac_ink.cost import build_monthly_cost_summary, calculate_monthly_costs, previous_month
from lg_ac_ink.thinq_client import MockThinQClient


def test_previous_month_handles_year_rollover():
    assert previous_month(2026, 1) == (2025, 12)
    assert previous_month(2026, 7) == (2026, 6)


def test_calculate_monthly_costs_applies_rate():
    client = MockThinQClient(
        base_usage_by_device_id={"living-room": 100.0, "bedroom-1": 0.0, "bedroom-2": 0.0}
    )
    today = date.today()

    costs = calculate_monthly_costs(client, today.year, today.month, rate_per_kwh=0.20)
    living_room_cost = next(c for c in costs if c.device.id == "living-room")

    assert living_room_cost.kwh == 100.0
    assert living_room_cost.cost == 20.0


def test_build_monthly_cost_summary_includes_previous_month_total():
    client = MockThinQClient(
        base_usage_by_device_id={"living-room": 100.0, "bedroom-1": 0.0, "bedroom-2": 0.0}
    )
    today = date.today()

    summary = build_monthly_cost_summary(client, today.year, today.month, rate_per_kwh=0.20)

    assert summary.total_cost == 20.0
    assert summary.previous_month_total_cost == 17.0
