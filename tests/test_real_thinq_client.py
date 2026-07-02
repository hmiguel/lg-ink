from unittest.mock import MagicMock, patch

from lg_ac_ink.real_thinq_client import RealThinQClient, _extract_monthly_kwh, _generate_message_id


def test_generate_message_id_is_22_chars_url_safe():
    message_id = _generate_message_id()
    assert len(message_id) == 22
    assert "=" not in message_id


@patch("lg_ac_ink.real_thinq_client.requests.get")
def test_get_devices_filters_to_air_conditioners(mock_get):
    mock_response = MagicMock()
    mock_response.json.return_value = {
        "response": [
            {
                "deviceId": "ac-1",
                "deviceInfo": {"deviceType": "DEVICE_AIR_CONDITIONER", "alias": "Living Room"},
            },
            {
                "deviceId": "fridge-1",
                "deviceInfo": {"deviceType": "DEVICE_REFRIGERATOR", "alias": "Kitchen Fridge"},
            },
        ]
    }
    mock_get.return_value = mock_response

    client = RealThinQClient(base_url="https://example.com", pat_token="token", country_code="PT")
    devices = client.get_devices()

    assert len(devices) == 1
    assert devices[0].id == "ac-1"
    assert devices[0].name == "Living Room"


def test_extract_monthly_kwh_converts_wh_to_kwh():
    usage_result = {
        "dataList": [{"usedDate": "202607", "energyUsage": 894}],
        "property": ["energyUsage"],
    }

    assert _extract_monthly_kwh(usage_result) == 0.89


def test_extract_monthly_kwh_sums_multiple_entries():
    usage_result = {
        "dataList": [
            {"usedDate": "202607", "energyUsage": 894},
            {"usedDate": "202607", "energyUsage": 106},
        ],
    }

    assert _extract_monthly_kwh(usage_result) == 1.0


@patch("lg_ac_ink.real_thinq_client.requests.get")
def test_get_monthly_usage_kwh_calls_correct_endpoint(mock_get):
    mock_response = MagicMock()
    mock_response.json.return_value = {
        "response": {
            "resultCode": "0000",
            "result": {"dataList": [{"usedDate": "202607", "energyUsage": 894}]},
        }
    }
    mock_get.return_value = mock_response

    client = RealThinQClient(base_url="https://example.com", pat_token="token", country_code="PT")
    kwh = client.get_monthly_usage_kwh("ac-1", 2026, 7)

    assert kwh == 0.89
    called_url = mock_get.call_args.args[0]
    assert called_url == "https://example.com/devices/energy/ac-1/usage"
    called_params = mock_get.call_args.kwargs["params"]
    assert called_params == {"period": "MONTHLY", "startDate": "202607", "endDate": "202607"}
