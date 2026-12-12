"""Тесты чистой логики StellarCalc (без запуска GUI)."""

from __future__ import annotations

import math
import sys
import unittest
from pathlib import Path

# Делаем пакет stellarcalc импортируемым при запуске из корня проекта.
SRC_DIR = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC_DIR))

from stellarcalc.calculator import (  # noqa: E402
    TravelInputError,
    calculate_travel,
    format_number,
    light_years_to_km,
    parse_number,
)
from stellarcalc.constants import (  # noqa: E402
    HOURS_PER_YEAR,
    KM_PER_LIGHT_YEAR,
)


class LightYearsToKmTests(unittest.TestCase):
    def test_one_light_year(self) -> None:
        self.assertAlmostEqual(
            light_years_to_km(1.0), KM_PER_LIGHT_YEAR, places=6
        )
        # Как в main.c: год = 8760 часов (365 дней), поэтому
        # 1 св. год ≈ 9.454 трлн км.
        self.assertAlmostEqual(light_years_to_km(1.0), 9.454254955488e12, delta=1.0)

    def test_zero_distance(self) -> None:
        self.assertEqual(light_years_to_km(0.0), 0.0)

    def test_negative_distance_is_rejected(self) -> None:
        with self.assertRaises(TravelInputError):
            light_years_to_km(-1.0)

    def test_infinite_distance_is_rejected(self) -> None:
        with self.assertRaises(TravelInputError):
            light_years_to_km(math.inf)


class CalculateTravelTests(unittest.TestCase):
    def test_alpha_centauri_at_40000_kmh(self) -> None:
        result = calculate_travel(4.37, 40_000.0)

        expected_km = 4.37 * KM_PER_LIGHT_YEAR
        expected_hours = expected_km / 40_000.0

        self.assertAlmostEqual(result.distance_km, expected_km, places=2)
        self.assertAlmostEqual(result.time_hours, expected_hours, places=2)
        self.assertAlmostEqual(
            result.time_years, expected_hours / HOURS_PER_YEAR, places=6
        )
        self.assertAlmostEqual(
            result.time_days, expected_hours / 24.0, places=6
        )

    def test_matches_c_formula_for_zero_distance(self) -> None:
        result = calculate_travel(0.0, 29_9792.458)

        self.assertEqual(result.distance_km, 0.0)
        self.assertEqual(result.time_hours, 0.0)
        self.assertEqual(result.time_years, 0.0)
        self.assertEqual(result.time_days, 0.0)

    def test_negative_distance_is_rejected(self) -> None:
        with self.assertRaises(TravelInputError):
            calculate_travel(-0.5, 1000.0)

    def test_zero_speed_is_rejected(self) -> None:
        with self.assertRaises(TravelInputError):
            calculate_travel(1.0, 0.0)

    def test_negative_speed_is_rejected(self) -> None:
        with self.assertRaises(TravelInputError):
            calculate_travel(1.0, -100.0)

    def test_nan_speed_is_rejected(self) -> None:
        with self.assertRaises(TravelInputError):
            calculate_travel(1.0, math.nan)


class ParseNumberTests(unittest.TestCase):
    def test_dot_decimal(self) -> None:
        self.assertEqual(parse_number("4.37", "расстояние"), 4.37)

    def test_comma_decimal(self) -> None:
        self.assertEqual(parse_number("4,37", "расстояние"), 4.37)

    def test_spaces_are_ignored(self) -> None:
        self.assertEqual(parse_number(" 1 000 000 ", "скорость"), 1_000_000.0)

    def test_empty_value_is_rejected(self) -> None:
        with self.assertRaises(TravelInputError):
            parse_number("   ", "расстояние")

    def test_text_is_rejected(self) -> None:
        with self.assertRaises(TravelInputError):
            parse_number("быстро", "скорость")

    def test_infinity_is_rejected(self) -> None:
        with self.assertRaises(TravelInputError):
            parse_number("inf", "скорость")


class FormatNumberTests(unittest.TestCase):
    def test_grouping(self) -> None:
        self.assertEqual(format_number(1234.5, "км"), "1\u202f234.50 км")

    def test_scientific_notation(self) -> None:
        self.assertEqual(format_number(1.23e19, "км"), "1.23·10¹⁹ км")

    def test_zero(self) -> None:
        self.assertEqual(format_number(0.0, "ч"), "0.00 ч")

    def test_not_a_number(self) -> None:
        self.assertEqual(format_number(math.inf, "км"), "—")


if __name__ == "__main__":
    unittest.main()
