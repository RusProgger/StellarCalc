"""StellarCalc — калькулятор космических перелётов."""

from __future__ import annotations

from .constants import APP_NAME, APP_VERSION
from .calculator import (
    TravelInputError,
    TravelResult,
    calculate_travel,
    format_number,
    light_years_to_km,
    parse_number,
)

__all__ = [
    "APP_NAME",
    "APP_VERSION",
    "TravelInputError",
    "TravelResult",
    "calculate_travel",
    "format_number",
    "light_years_to_km",
    "parse_number",
]
