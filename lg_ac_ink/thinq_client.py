from abc import ABC, abstractmethod
from datetime import date

from lg_ac_ink.models import ACDevice


class ThinQClient(ABC):
    @abstractmethod
    def get_device_ids(self) -> list[str]: ...

    @abstractmethod
    def get_device_details(self, device_id: str) -> ACDevice: ...

    @abstractmethod
    def get_monthly_usage_kwh(self, device_id: str, year: int, month: int) -> float: ...

    def get_devices(self) -> list[ACDevice]:
        return [self.get_device_details(device_id) for device_id in self.get_device_ids()]


class MockThinQClient(ThinQClient):
    PREVIOUS_MONTH_MULTIPLIER = 0.85

    def __init__(self, base_usage_by_device_id: dict[str, float] | None = None) -> None:
        self._device_names_by_id = {
            "living-room": "Living Room",
            "bedroom-1": "Bedroom 1",
            "bedroom-2": "Bedroom 2",
        }
        self._base_usage_by_device_id = base_usage_by_device_id or {
            "living-room": 180.0,
            "bedroom-1": 95.0,
            "bedroom-2": 70.0,
        }

    def get_device_ids(self) -> list[str]:
        return list(self._device_names_by_id.keys())

    def get_device_details(self, device_id: str) -> ACDevice:
        return ACDevice(id=device_id, name=self._device_names_by_id[device_id])

    def get_monthly_usage_kwh(self, device_id: str, year: int, month: int) -> float:
        base = self._base_usage_by_device_id[device_id]
        today = date.today()
        is_current_month = (year, month) == (today.year, today.month)
        multiplier = 1.0 if is_current_month else self.PREVIOUS_MONTH_MULTIPLIER
        return round(base * multiplier, 1)
