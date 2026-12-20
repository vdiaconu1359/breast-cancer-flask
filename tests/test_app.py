"""Regression checks for the HTML form, model wiring, and invalid input."""

import unittest

from app import app
from schema import FEATURES


class ApplicationTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_form_has_all_features(self):
        page = self.client.get("/")
        self.assertEqual(page.status_code, 200)
        for name in FEATURES:
            self.assertIn(f'name="{name}"', page.get_data(as_text=True))

    def test_health(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json, {"status": "ok"})

    def test_form_classifies_low_and_high_scores(self):
        for score, expected in (("1", "Benign"), ("10", "Malignant")):
            with self.subTest(score=score):
                response = self.client.post("/predict", data=dict.fromkeys(FEATURES, score))
                self.assertEqual(response.status_code, 200)
                page = response.get_data(as_text=True)
                self.assertIn("Model prediction", page)
                self.assertIn(f"<p>{expected}</p>", page)

    def test_invalid_decimal_and_missing_scores(self):
        values = dict.fromkeys(FEATURES, "5")
        values["ClumpThickness"] = "2.5"
        del values["Mitoses"]
        response = self.client.post("/predict", data=values)
        self.assertEqual(response.status_code, 400)
        page = response.get_data(as_text=True)
        self.assertIn("ClumpThickness-error", page)
        self.assertIn("Mitoses-error", page)
        self.assertNotIn("Model prediction", page)


if __name__ == "__main__":
    unittest.main()
