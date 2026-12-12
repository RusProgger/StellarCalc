"""Чистая логика StellarCalc — без зависимостей от GUI.

Здесь повторяется расчёт из исходного main.c:

    distance_km = distance_ly * c * 3600 * 8760
    time_hours  = distance_km / speed_kmh
    time_years  = time_hours / 8760

Модуль можно тестировать отдельно от интерфейса.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

try:  # импорт как части пакета stellarcalc
    from .constants import (
        HOURS_PER_DAY,
        HOURS_PER_YEAR,
        KM_PER_LIGHT_YEAR,
        LIGHT_SPEED_KM_S,
        SECONDS_PER_HOUR,
    )
except ImportError:  # запуск main.py напрямую из папки src/stellarcalc
    from constants import (  # type: ignore[no-redef]
        HOURS_PER_DAY,
        HOURS_PER_YEAR,
        KM_PER_LIGHT_YEAR,
        LIGHT_SPEED_KM_S,
        SECONDS_PER_HOUR,
    )


class TravelInputError(ValueError):
    """Некорректные данные, введённые пользователем."""


@dataclass(frozen=True, slots=True)
class TravelResult:
    """Результат расчёта космического перелёта."""

    distance_ly: float
    speed_kmh: float
    distance_km: float
    time_hours: float
    time_days: float
    time_years: float


def light_years_to_km(distance_ly: float) -> float:
    """Переводит световые годы в километры."""
    if not math.isfinite(distance_ly):
        raise TravelInputError("Расстояние должно быть конечным числом.")
    if distance_ly < 0:
        raise TravelInputError("Расстояние не может быть отрицательным.")
    return distance_ly * KM_PER_LIGHT_YEAR


def calculate_travel(distance_ly: float, speed_kmh: float) -> TravelResult:
    """Считает расстояние и время полёта для заданной скорости.

    Параметры:
        distance_ly: расстояние в световых годах (>= 0);
        speed_kmh: скорость корабля в км/ч (> 0).

    Исключения:
        TravelInputError: если данные не являются числами или выходят
        за допустимые пределы (как проверка в main.c).
    """
    if not math.isfinite(distance_ly):
        raise TravelInputError("Расстояние должно быть конечным числом.")
    if not math.isfinite(speed_kmh):
        raise TravelInputError("Скорость должна быть конечным числом.")
    if distance_ly < 0:
        raise TravelInputError("Расстояние не может быть отрицательным.")
    if speed_kmh <= 0:
        raise TravelInputError("Скорость должна быть больше нуля.")

    distance_km = light_years_to_km(distance_ly)
    time_hours = distance_km / speed_kmh
    time_years = time_hours / HOURS_PER_YEAR

    return TravelResult(
        distance_ly=distance_ly,
        speed_kmh=speed_kmh,
        distance_km=distance_km,
        time_hours=time_hours,
        time_days=time_hours / HOURS_PER_DAY,
        time_years=time_years,
    )


def parse_number(raw_value: str, field_name: str = "Значение") -> float:
    """Преобразует строку из поля ввода в число.

    Пониимает пробелы и запятую как десятичный разделитель,
    чтобы «4,37» и «4.37» давали одинаковый результат.
    """
    normalized = (
        raw_value.strip()
        .replace("\u00a0", "")
        .replace("\u202f", "")
        .replace(" ", "")
        .replace(",", ".")
    )
    if not normalized:
        raise TravelInputError(f"Введите {field_name}.")

    try:
        value = float(normalized)
    except ValueError:
        raise TravelInputError(
            f"{field_name}: введите число, например 4.37."
        ) from None

    if not math.isfinite(value):
        raise TravelInputError(f"{field_name}: число слишком большое.")
    return value


_SUPERSCRIPT_TRANSLATION = str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻")


def _scientific(value: float) -> str:
    """Красивая запись очень больших чисел: 1.23·10¹⁵."""
    exponent = int(math.floor(math.log10(abs(value))))
    mantissa = value / (10 ** exponent)
    return f"{mantissa:.2f}·10{str(exponent).translate(_SUPERSCRIPT_TRANSLATION)}"


def format_number(value: float, unit: str = "") -> str:
    """Форматирует число для интерфейса: пробелы в разрядах, 2 знака."""
    if not math.isfinite(value):
        return "—"

    magnitude = abs(value)
    if magnitude != 0 and (magnitude >= 1e18 or magnitude < 0.005):
        text = _scientific(value)
    else:
        text = f"{value:,.2f}".replace(",", "\u202f")

    return f"{text} {unit}".strip()


__all__ = [
    "TravelInputError",
    "TravelResult",
    "calculate_travel",
    "format_number",
    "light_years_to_km",
    "parse_number",
]
