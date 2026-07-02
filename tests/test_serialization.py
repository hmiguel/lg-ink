from datetime import datetime

from lg_ac_ink.models import ACDevice, ACMonthlyCost, MonthlyCostSummary
from lg_ac_ink.serialization import summary_from_dict, summary_to_dict


def test_summary_round_trips_through_dict():
    summary = MonthlyCostSummary(
        year=2026,
        month=7,
        costs=[
            ACMonthlyCost(device=ACDevice(id="living-room", name="Living Room"), kwh=180.0, cost=27.0),
        ],
        previous_month_total_cost=44.0,
        retrieved_at=datetime(2026, 7, 2, 14, 35),
    )

    restored = summary_from_dict(summary_to_dict(summary))

    assert restored == summary
