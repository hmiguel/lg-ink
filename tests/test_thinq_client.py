from datetime import date

from lg_ac_ink.thinq_client import MockThinQClient


def test_mock_client_returns_three_device_ids():
    client = MockThinQClient()
    assert len(client.get_device_ids()) == 3


def test_mock_client_resolves_device_details_by_id():
    client = MockThinQClient()
    details = client.get_device_details("living-room")
    assert details.id == "living-room"
    assert details.name == "Living Room"


def test_get_devices_combines_ids_and_details():
    client = MockThinQClient()
    devices = client.get_devices()
    assert len(devices) == 3
    assert {d.name for d in devices} == {"Living Room", "Bedroom 1", "Bedroom 2"}


def test_mock_client_returns_current_month_usage_at_base_value():
    client = MockThinQClient(base_usage_by_device_id={"living-room": 100.0})
    today = date.today()
    assert client.get_monthly_usage_kwh("living-room", today.year, today.month) == 100.0


def test_mock_client_returns_lower_usage_for_previous_month():
    client = MockThinQClient(base_usage_by_device_id={"living-room": 100.0})
    assert client.get_monthly_usage_kwh("living-room", 2020, 1) == 85.0
