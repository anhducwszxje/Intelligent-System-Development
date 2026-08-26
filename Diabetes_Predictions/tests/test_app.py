import sys
import unittest
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_DIR))

import diabetes_app  # noqa: E402


class DiabetesAppTestCase(unittest.TestCase):
    def setUp(self):
        self.client = diabetes_app.app.test_client()

    def test_health(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["service"], "diabetes-predictor")
        self.assertIn("knowledge_graph", response.get_json()["capabilities"])

    def test_knowledge_catalog(self):
        response = self.client.get("/diabetes/v1/knowledge/catalog")
        self.assertEqual(response.status_code, 200)
        self.assertIn("PatientProfile", response.get_json()["ontology"]["entity_types"])

    def test_predict_valid_payload(self):
        response = self.client.post(
            "/diabetes/v1/predict",
            json={"Glucose": 130, "BMI": 31, "Age": 45},
        )
        self.assertEqual(response.status_code, 200)
        result = response.get_json()
        self.assertIn(result["prediction"], (0, 1))
        self.assertAlmostEqual(
            result["diabetes_probability"] + result["healthy_probability"],
            100.0,
            places=1,
        )
        self.assertGreaterEqual(len(result["knowledge_graph"]["nodes"]), 7)
        self.assertGreaterEqual(len(result["knowledge_graph"]["edges"]), 6)
        self.assertTrue(result["recommendations"])

    def test_predict_rejects_out_of_range_value(self):
        response = self.client.post(
            "/diabetes/v1/predict",
            json={"Glucose": 0, "BMI": 31, "Age": 45},
        )
        self.assertEqual(response.status_code, 400)


if __name__ == "__main__":
    unittest.main()
