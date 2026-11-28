"""Unit tests for skills/food-intake-logger/scripts/validate_rows.py."""

from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPT_PATH = REPO_ROOT / "skills" / "food-intake-logger" / "scripts" / "validate_rows.py"
sys.path.insert(0, str(SCRIPT_PATH.parent))

from validate_rows import scale_macros, validate_food_row  # noqa: E402


class TestFoodIntakeLoggerValidator(unittest.TestCase):
    def test_scale_macros_linear_rounding(self) -> None:
        scaled = scale_macros(
            base_amount=115.0,
            amount=180.0,
            calories=90.0,
            protein=9.0,
            carbs=5.0,
            fat=4.5,
        )
        self.assertEqual(
            scaled,
            {"amount": 180, "calories": 141, "protein": 14.1, "carbs": 7.8, "fat": 7.0},
        )

    def test_valid_whole_food_and_low_calorie_vegetable(self) -> None:
        row, errs = validate_food_row(
            {
                "date": "2026/11/28",
                "ingredient": "celery (raw)",
                "amount": 30,
                "unit": "g",
                "calories": 4,
                "protein": 0.2,
                "carbs": 0.9,
                "fat": 0.1,
                "meal": "Lunch",
                "confidence": "estimated",
            },
            1,
        )
        self.assertEqual(errs, [])
        self.assertIsNotNone(row)

    def test_valid_spirit_with_abv(self) -> None:
        row, errs = validate_food_row(
            {
                "date": "2026/11/28",
                "ingredient": "vodka (40% ABV)",
                "amount": 45,
                "unit": "ml",
                "calories": 97,
                "protein": 0.0,
                "carbs": 0.0,
                "fat": 0.0,
                "meal": "Dinner",
                "confidence": "estimated",
            },
            1,
        )
        self.assertEqual(errs, [])
        self.assertIsNotNone(row)

    def test_rejects_mass_ceiling_and_atwater_and_string_units(self) -> None:
        # String unit inside numeric field
        _, errs_str = validate_food_row(
            {
                "date": "2026/11/28",
                "ingredient": "chicken breast (cooked)",
                "amount": "160g",
                "unit": "g",
                "calories": 264,
                "protein": 49.6,
                "carbs": 0.0,
                "fat": 5.8,
                "meal": "Dinner",
                "confidence": "estimated",
            },
            1,
        )
        self.assertTrue(any("plain positive number" in e for e in errs_str))

        # Mass ceiling violation (55g protein in 40g food)
        _, errs_mass = validate_food_row(
            {
                "date": "2026/11/28",
                "ingredient": "protein powder",
                "amount": 40,
                "unit": "g",
                "calories": 220,
                "protein": 55.0,
                "carbs": 0.0,
                "fat": 0.0,
                "meal": "Snack",
                "confidence": "exact",
            },
            1,
        )
        self.assertTrue(any("mass ceiling violated" in e for e in errs_mass))

        # Atwater violation (500 kcal reported for 100 kcal of macros)
        _, errs_atw = validate_food_row(
            {
                "date": "2026/11/28",
                "ingredient": "white rice (cooked)",
                "amount": 150,
                "unit": "g",
                "calories": 500,
                "protein": 4.0,
                "carbs": 20.0,
                "fat": 0.5,
                "meal": "Dinner",
                "confidence": "estimated",
            },
            1,
        )
        self.assertTrue(any("Atwater check failed" in e for e in errs_atw))

    def test_cli_validate_stdin_and_daily_totals(self) -> None:
        payload = [
            {
                "date": "2026/11/28",
                "ingredient": "Greek yogurt (Acme Organic)",
                "amount": 180,
                "unit": "g",
                "calories": 141,
                "protein": 14.1,
                "carbs": 7.8,
                "fat": 7.0,
                "meal": "Breakfast",
                "confidence": "staple",
            },
            {
                "date": "2026/11/28",
                "ingredient": "raspberries (raw)",
                "amount": 80,
                "unit": "g",
                "calories": 42,
                "protein": 1.0,
                "carbs": 9.6,
                "fat": 0.5,
                "meal": "Breakfast",
                "confidence": "exact",
            },
        ]
        proc = subprocess.run(
            [sys.executable, str(SCRIPT_PATH), "validate", "--input", "-"],
            input=json.dumps(payload),
            text=True,
            capture_output=True,
            check=True,
        )
        out = json.loads(proc.stdout)
        self.assertTrue(out["valid"])
        self.assertEqual(out["meal_total"]["calories"], 183)
        self.assertEqual(out["daily_total"]["protein"], 15.1)


if __name__ == "__main__":
    unittest.main()
