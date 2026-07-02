from datetime import datetime

from lg_ac_ink.i18n import Language
from lg_ac_ink.models import ACDevice, ACMonthlyCost, MonthlyCostSummary
from lg_ac_ink.palette import DisplayMode
from lg_ac_ink.renderer import render


def _sample_summary() -> MonthlyCostSummary:
    costs = [
        ACMonthlyCost(device=ACDevice(id="living-room", name="Living Room"), kwh=180.0, cost=27.0),
        ACMonthlyCost(device=ACDevice(id="bedroom-1", name="Bedroom 1"), kwh=95.0, cost=14.25),
        ACMonthlyCost(device=ACDevice(id="bedroom-2", name="Bedroom 2"), kwh=70.0, cost=10.5),
    ]
    return MonthlyCostSummary(
        year=2026,
        month=7,
        costs=costs,
        previous_month_total_cost=44.0,
        retrieved_at=datetime(2026, 7, 2, 14, 35),
    )


def test_render_returns_image_of_requested_size():
    image = render(_sample_summary(), (800, 480))
    assert image.size == (800, 480)


def test_render_accepts_portuguese_language():
    image = render(_sample_summary(), (800, 480), language=Language.PT)
    assert image.size == (800, 480)


def test_render_accepts_color_mode():
    image = render(_sample_summary(), (800, 480), mode=DisplayMode.COLOR)
    assert image.size == (800, 480)
