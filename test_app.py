import unittest
from unittest.mock import patch

from app import app


class CurrencyApiTests(unittest.TestCase):
    def setUp(self):
        app.testing = True
        self.client = app.test_client()
        self.rates = {"USD": 1.0, "RWF": 1300.0, "EUR": 0.92}

    def test_home_page_loads(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Currency converter", response.data)

    def test_convert_same_currency(self):
        with patch("app.get_rates", return_value=(self.rates, "fallback")):
            response = self.client.get("/api/convert?from=USD&to=USD&amount=12.5")
        self.assertEqual(response.status_code, 200)
        self.assertAlmostEqual(response.get_json()["result"], 12.5)

    def test_convert_uses_rate(self):
        with patch("app.get_rates", return_value=(self.rates, "fallback")):
            response = self.client.get("/api/convert?from=USD&to=RWF&amount=2")
        body = response.get_json()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(body["result"], 2600.0)
        self.assertEqual(body["source"], "fallback")

    def test_rejects_bad_amount(self):
        response = self.client.get("/api/convert?from=USD&to=RWF&amount=abc")
        self.assertEqual(response.status_code, 400)

    def test_rejects_negative_amount(self):
        response = self.client.get("/api/convert?from=USD&to=RWF&amount=-5")
        self.assertEqual(response.status_code, 400)

    def test_rejects_unknown_target(self):
        with patch("app.get_rates", return_value=(self.rates, "fallback")):
            response = self.client.get("/api/convert?from=USD&to=XYZ")
        self.assertEqual(response.status_code, 400)

    def test_rates_endpoint(self):
        with patch("app.get_rates", return_value=(self.rates, "fallback")):
            response = self.client.get("/api/rates?base=USD")
        self.assertEqual(response.status_code, 200)
        self.assertIn("RWF", response.get_json()["rates"])


if __name__ == "__main__":
    unittest.main()