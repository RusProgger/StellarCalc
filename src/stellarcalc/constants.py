"""Константы StellarCalc: физика космических перелётов и оформление окна.

Значения скорости света и количества часов в году взяты из исходного
файла main.c без изменений, чтобы результаты расчётов совпадали.
"""

from __future__ import annotations

APP_NAME = "StellarCalc"
APP_VERSION = "1.0.0"
WINDOW_TITLE = "StellarCalc — калькулятор космических перелётов"

# --- Физические константы (как в main.c) ---------------------------------
LIGHT_SPEED_KM_S = 299_792.458
SECONDS_PER_HOUR = 3_600.0
HOURS_PER_YEAR = 8_760.0
HOURS_PER_DAY = 24.0

# Сколько километров в одном световом году:
# c (км/с) * секунд в часе * часов в году.
KM_PER_LIGHT_YEAR = LIGHT_SPEED_KM_S * SECONDS_PER_HOUR * HOURS_PER_YEAR

# --- Геометрия окна ------------------------------------------------------
WINDOW_WIDTH = 760
WINDOW_HEIGHT = 700
TITLE_BAR_HEIGHT = 44
BODY_PADDING_X = 28
BODY_PADDING_Y = 22
CORNER_RADIUS = 16
ENTRY_HEIGHT = 44
BUTTON_HEIGHT = 48

# --- Палитра «космической» темы -----------------------------------------
COLOR_BACKGROUND = "#0A0F1E"
COLOR_TITLE_BAR = "#070B16"
COLOR_PANEL = "#101A30"
COLOR_PANEL_BORDER = "#22345A"
COLOR_TEXT = "#EAF0FF"
COLOR_MUTED = "#8C9CC4"
COLOR_ACCENT = "#4FD1FF"
COLOR_ACCENT_HOVER = "#7BE0FF"
COLOR_ACCENT_TEXT = "#04121E"
COLOR_DANGER = "#FF6B81"
COLOR_SUCCESS = "#6EE7B7"
COLOR_HOVER = "#1A2743"
COLOR_DIVIDER = "#1B2946"

FONT_FAMILY = "Segoe UI"
