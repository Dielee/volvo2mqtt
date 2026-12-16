import os
import sys
import unittest
from datetime import datetime, timedelta, timezone
from unittest.mock import Mock, patch

import requests

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

with patch.dict(os.environ, {"CONF_BABELLOCALE": "en_US"}):
    import volvo
    from const import CAR_LOCK_URL, CAR_UNLOCK_URL, CLIMATE_START_URL, CLIMATE_STOP_URL


class CommandRequestTests(unittest.TestCase):
    def setUp(self):
        self.session = requests.Session()
        self.session.headers.update({"content-type": "application/json"})
        self.addCleanup(self.session.close)
        response = Mock(status_code=200, text="{}")
        response.json.return_value = {}
        self.start_patch("volvo.session", self.session)
        self.send = self.start_patch("volvo.session.send", Mock(return_value=response))
        self.start_patch("volvo.util.TZ", timezone.utc)
        self.start_patch(
            "volvo.token_expires_at",
            datetime.now(timezone.utc) + timedelta(hours=1),
            create=True,
        )
        self.start_patch("volvo.parse_api_data", Mock(return_value=None))

    def start_patch(self, target, value, **kwargs):
        patcher = patch(target, value, **kwargs)
        self.addCleanup(patcher.stop)
        return patcher.start()

    def test_lock_and_unlock_send_valid_empty_json(self):
        for url in (CAR_LOCK_URL, CAR_UNLOCK_URL):
            with self.subTest(url=url):
                self.send.reset_mock()
                volvo.api_call(url, "POST", "test-vin")

                self.send.assert_called_once()
                request = self.send.call_args.args[0]
                self.assertEqual(request.url, url.format("test-vin"))
                self.assertEqual(request.method, "POST")
                self.assertEqual(request.headers["content-type"], "application/json")
                self.assertEqual(request.headers["Content-Length"], "2")
                self.assertEqual(request.body, b"{}")
                self.assertEqual(self.send.call_args.kwargs["timeout"], 20)

    def test_climate_commands_send_valid_empty_json(self):
        for url in (CLIMATE_START_URL, CLIMATE_STOP_URL):
            with self.subTest(url=url):
                self.send.reset_mock()
                volvo.api_call(url, "POST", "test-vin")

                self.send.assert_called_once()
                request = self.send.call_args.args[0]
                self.assertEqual(request.url, url.format("test-vin"))
                self.assertEqual(request.method, "POST")
                self.assertEqual(request.headers["content-type"], "application/json")
                self.assertEqual(request.headers["Content-Length"], "2")
                self.assertEqual(request.body, b"{}")
                self.assertEqual(self.send.call_args.kwargs["timeout"], 20)


class ParseEnergyApiDataTests(unittest.TestCase):
    """Energy state properties may be returned as an error object without `value`."""

    ERROR_PROPERTY = {
        "status": "ERROR",
        "code": "PROPERTY_NOT_FOUND",
        "message": "No valid value could be found for the requested resource",
    }
    ENERGY_SENSORS = (
        "battery_charge_level",
        "electric_range",
        "charging_system_status",
        "charging_connection_status",
        "estimated_charging_time",
        "estimated_charging_finish_time",
    )

    def test_error_property_without_value_is_treated_as_missing(self):
        for sensor_id in self.ENERGY_SENSORS:
            with self.subTest(sensor_id=sensor_id):
                data = {
                    "batteryChargeLevel": dict(self.ERROR_PROPERTY),
                    "electricRange": dict(self.ERROR_PROPERTY),
                    "chargingStatus": dict(self.ERROR_PROPERTY),
                    "chargerConnectionStatus": dict(self.ERROR_PROPERTY),
                    "estimatedChargingTimeToTargetBatteryChargeLevel": dict(self.ERROR_PROPERTY),
                }
                self.assertIsNone(volvo.parse_api_data(data, sensor_id))

    def test_estimated_charging_time_error_while_charging(self):
        data = {
            "chargingStatus": {"status": "OK", "value": "CHARGING"},
            "estimatedChargingTimeToTargetBatteryChargeLevel": dict(self.ERROR_PROPERTY),
        }
        self.assertEqual(volvo.parse_api_data(data, "estimated_charging_time"), "")
        self.assertIsNone(volvo.parse_api_data(data, "estimated_charging_finish_time"))

    def test_valid_energy_values_are_still_parsed(self):
        data = {
            "batteryChargeLevel": {"status": "OK", "value": 80},
            "chargingStatus": {"status": "OK", "value": "CHARGING"},
            "estimatedChargingTimeToTargetBatteryChargeLevel": {"status": "OK", "value": 42},
        }
        self.assertEqual(volvo.parse_api_data(data, "battery_charge_level"), 80)
        self.assertEqual(volvo.parse_api_data(data, "charging_system_status"), "Charging")
        self.assertEqual(volvo.parse_api_data(data, "estimated_charging_time"), 42)


if __name__ == "__main__":
    unittest.main()
