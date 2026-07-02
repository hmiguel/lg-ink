from datetime import datetime

from lg_ac_ink.models import ACDevice, ACMonthlyCost, MonthlyCostSummary


def summary_to_dict(summary: MonthlyCostSummary) -> dict:
    return {
        "year": summary.year,
        "month": summary.month,
        "previous_month_total_cost": summary.previous_month_total_cost,
        "retrieved_at": summary.retrieved_at.isoformat(),
        "costs": [
            {
                "device_id": c.device.id,
                "device_name": c.device.name,
                "kwh": c.kwh,
                "cost": c.cost,
            }
            for c in summary.costs
        ],
    }


def summary_from_dict(data: dict) -> MonthlyCostSummary:
    costs = [
        ACMonthlyCost(
            device=ACDevice(id=c["device_id"], name=c["device_name"]),
            kwh=c["kwh"],
            cost=c["cost"],
        )
        for c in data["costs"]
    ]
    return MonthlyCostSummary(
        year=data["year"],
        month=data["month"],
        costs=costs,
        previous_month_total_cost=data["previous_month_total_cost"],
        retrieved_at=datetime.fromisoformat(data["retrieved_at"]),
    )
