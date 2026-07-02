import base64
import uuid

import requests

from lg_ac_ink.models import ACDevice
from lg_ac_ink.thinq_client import ThinQClient

API_KEY = "v6GFvkweNo7DK7yD3ylIZ9w52aKBU0eJ7wLXkSR3"
AC_DEVICE_TYPE = "DEVICE_AIR_CONDITIONER"


def _generate_message_id() -> str:
    return base64.urlsafe_b64encode(uuid.uuid4().bytes).rstrip(b"=").decode("ascii")


def _extract_monthly_kwh(usage_result: dict) -> float:
    # energyUsage is in Wh, not kWh: a live value of 894 for a single day
    # would be an impossible kWh figure for one AC unit, and LG's own Home
    # Assistant integration maps this same "energy this/last month" data to
    # Wh sensors.
    total_wh = sum(entry["energyUsage"] for entry in usage_result["dataList"])
    return round(total_wh / 1000, 2)


class RealThinQClient(ThinQClient):
    def __init__(
        self,
        base_url: str,
        pat_token: str,
        country_code: str,
        client_id: str | None = None,
    ) -> None:
        self._base_url = base_url.rstrip("/")
        self._pat_token = pat_token
        self._country_code = country_code
        self._client_id = client_id or str(uuid.uuid4())
        self._device_cache: dict[str, ACDevice] | None = None

    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self._pat_token}",
            "x-message-id": _generate_message_id(),
            "x-country": self._country_code,
            "x-client-id": self._client_id,
            "x-api-key": API_KEY,
        }

    def _get(self, path: str, params: dict | None = None) -> dict:
        response = requests.get(
            f"{self._base_url}{path}", headers=self._headers(), params=params
        )
        response.raise_for_status()
        return response.json()

    def _load_devices(self) -> dict[str, ACDevice]:
        if self._device_cache is None:
            data = self._get("/devices")
            self._device_cache = {
                item["deviceId"]: ACDevice(id=item["deviceId"], name=item["deviceInfo"]["alias"])
                for item in data["response"]
                if item["deviceInfo"]["deviceType"] == AC_DEVICE_TYPE
            }
        return self._device_cache

    def get_device_ids(self) -> list[str]:
        return list(self._load_devices().keys())

    def get_device_details(self, device_id: str) -> ACDevice:
        return self._load_devices()[device_id]

    def get_monthly_usage_kwh(self, device_id: str, year: int, month: int) -> float:
        period = f"{year:04d}{month:02d}"
        data = self._get(
            f"/devices/energy/{device_id}/usage",
            params={"period": "MONTHLY", "startDate": period, "endDate": period},
        )
        return _extract_monthly_kwh(data["response"]["result"])
