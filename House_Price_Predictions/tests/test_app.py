import sys
import unittest
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_DIR))

import house_predictions_app  # noqa: E402


class HousePriceAppTestCase(unittest.TestCase):
    def setUp(self):
        self.client = house_predictions_app.app.test_client()

    def test_health(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["service"], "house-price-predictor")
        self.assertIn("knowledge_graph", response.get_json()["capabilities"])

    def test_knowledge_catalog(self):
        response = self.client.get("/knowledge/catalog")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Property", response.get_json()["ontology"]["entity_types"])

    def test_predict_valid_payload(self):
        response = self.client.post(
            "/predict",
            json={
                "Area": 60,
                "Frontage": 5,
                "Access Road": 6,
                "Floors": 3,
                "Bedrooms": 3,
                "Bathrooms": 2,
                "City": "Hà Nội",
                "District": "Cầu Giấy",
            },
        )
        self.assertEqual(response.status_code, 200)
        result = response.get_json()
        self.assertGreater(result["price"], 0)
        self.assertGreaterEqual(len(result["knowledge_graph"]["nodes"]), 9)
        self.assertGreaterEqual(len(result["knowledge_graph"]["edges"]), 8)
        self.assertFalse(result["valuation_insights"]["location_used_by_model"])
        self.assertGreater(
            result["financing_scenario"]["estimated_monthly_payment_million"],
            0,
        )

    def test_predict_rejects_out_of_range_value(self):
        response = self.client.post("/predict", json={"Area": -1})
        self.assertEqual(response.status_code, 400)


if __name__ == "__main__":
    unittest.main()
