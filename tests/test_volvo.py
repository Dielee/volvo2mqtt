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


if __name__ == "__main__":
    unittest.main()
