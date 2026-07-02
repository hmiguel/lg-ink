import json
from datetime import date

from lg_ac_ink.client_factory import build_thinq_client
from lg_ac_ink.real_thinq_client import RealThinQClient


def main() -> None:
    client = build_thinq_client()
    if not isinstance(client, RealThinQClient):
        print("THINQ_PAT is not set - build_thinq_client() returned the mock client.")
        return

    devices = client.get_devices()
    print(f"Found {len(devices)} AC device(s):")
    for device in devices:
        print(f"  id={device.id!r} name={device.name!r}")

    if not devices:
        return

    today = date.today()
    period = f"{today.year:04d}{today.month:02d}"
    raw = client._get(
        f"/devices/energy/{devices[0].id}/usage",
        params={"period": "MONTHLY", "startDate": period, "endDate": period},
    )
    print("\nRaw energy usage response for first device:")
    print(json.dumps(raw, indent=2))


if __name__ == "__main__":
    main()
