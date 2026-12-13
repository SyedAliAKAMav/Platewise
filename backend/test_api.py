import tempfile
import unittest
from pathlib import Path
from fastapi.testclient import TestClient
from backend.api import create_app


class NutritionTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.client = TestClient(create_app(Path(self.tmp.name) / "test.sqlite3"))
        self.addCleanup(self.client.close)

    def test_catalogue(self):
        self.assertEqual(len(self.client.get('/api/foods').json()), 41)

    def test_calculation(self):
        result = self.client.post('/api/nutrition', json={'rows': [
            {'id': 'avocado', 'grams': 100}, {'id': 'oil', 'grams': 13.5}
        ]}).json()
        self.assertAlmostEqual(result['nutrients']['kcal'], 279.34)
        self.assertAlmostEqual(result['nutrients']['fat'], 28.2)
        self.assertEqual(result['engine'], 'python-sqlite')

    def test_custom_label(self):
        result = self.client.post('/api/nutrition', json={'rows': [
            {'id': '', 'grams': 75, 'custom': {'kcal': 200, 'protein': 10,
                'carbs': 20, 'fat': 9, 'fibre': 2}}
        ]}).json()
        self.assertEqual(result['nutrients']['kcal'], 150)

    def test_reject_bad_inputs(self):
        for row in [{'id': 'unknown', 'grams': 100}, {'id': 'oil', 'grams': -1},
                    {'id': "' OR 1=1 --", 'grams': 10}, {'id': 'oil', 'grams': 5001}]:
            self.assertEqual(self.client.post('/api/nutrition', json={'rows': [row]}).status_code, 422)

    def test_no_extra_meal_data(self):
        self.assertEqual(self.client.post('/api/nutrition', json={
            'rows': [{'id': 'oil', 'grams': 10}], 'photo': 'not accepted'
        }).status_code, 422)
