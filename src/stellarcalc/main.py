"""Графический интерфейс StellarCalc на CustomTkinter.

Окно безрамочное и фиксированного размера: из системных действий
доступны только «свернуть» и «закрыть». Кнопки максимизации нет,
размер окна изменить нельзя.
"""

from __future__ import annotations

import sys
import tkinter as tk
from pathlib import Path

import customtkinter as ctk
from PIL import Image, ImageTk

if __package__ in (None, ""):  # запуск: python src/stellarcalc/main.py
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import constants as cfg
    from calculator import (
        TravelInputError,
        TravelResult,
        calculate_travel,
        format_number,
        parse_number,
    )
else:  # запуск: python -m stellarcalc.main
    from . import constants as cfg
    from .calculator import (
        TravelInputError,
        TravelResult,
        calculate_travel,
        format_number,
        parse_number,
    )


PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
ASSETS_DIR = PROJECT_ROOT / "assets"
ICON_PATH = ASSETS_DIR / "icon.png"


class StellarCalcApp(ctk.CTk):
    """Главное окно калькулятора космических перелётов."""

    PRESETS = (
        ("Проксима 4.24", 4.24),
        ("Сириус 8.60", 8.60),
        ("Галактика 26 000", 26_000.0),
    )

    def __init__(self) -> None:
        super().__init__(fg_color=cfg.COLOR_PANEL_BORDER)

        self._drag_offset_x = 0
        self._drag_offset_y = 0
        self._restore_borderless = False
        self._window_icon: ImageTk.PhotoImage | None = None
        self._title_icon: ctk.CTkImage | None = None

        self._setup_window()
        self._load_icon()

        # Тонкая рамка вокруг всего окна.
        self._shell = ctk.CTkFrame(
            self, fg_color=cfg.COLOR_BACKGROUND, corner_radius=0
        )
        self._shell.pack(fill="both", expand=True, padx=1, pady=1)
        self._shell.grid_columnconfigure(0, weight=1)
        self._shell.grid_rowconfigure(1, weight=1)

        self._build_title_bar()
        self._build_body()

        self.bind("<Map>", self._on_window_mapped)
        self.bind("<Return>", self._on_enter_pressed)
        self.after(120, self.distance_entry.focus_set)

    # ------------------------------------------------------------------
    # Окно
    # ------------------------------------------------------------------
    def _setup_window(self) -> None:
        self.title(cfg.APP_NAME)
        self.resizable(False, False)
        self.overrideredirect(True)

        self.update_idletasks()
        x = (self.winfo_screenwidth() - cfg.WINDOW_WIDTH) // 2
        y = max(40, (self.winfo_screenheight() - cfg.WINDOW_HEIGHT) // 3)
        self.geometry(f"{cfg.WINDOW_WIDTH}x{cfg.WINDOW_HEIGHT}+{x}+{y}")

    def _load_icon(self) -> None:
        if not ICON_PATH.exists():
            return

        try:
            image = Image.open(ICON_PATH).convert("RGBA")
            self._title_icon = ctk.CTkImage(
                light_image=image, dark_image=image, size=(24, 24)
            )
            preview = image.resize((64, 64), Image.Resampling.LANCZOS)
            self._window_icon = ImageTk.PhotoImage(preview)
            self.iconphoto(True, self._window_icon)
        except Exception:  # иконка не критична для работы приложения
            self._title_icon = None

    # ------------------------------------------------------------------
    # Заголовок окна (вместо системного)
    # ------------------------------------------------------------------
    def _build_title_bar(self) -> None:
        bar = ctk.CTkFrame(
            self._shell,
            height=cfg.TITLE_BAR_HEIGHT,
            corner_radius=0,
            fg_color=cfg.COLOR_TITLE_BAR,
        )
        bar.grid(row=0, column=0, sticky="ew")
        bar.grid_propagate(False)
        bar.grid_columnconfigure(1, weight=1)

        brand = ctk.CTkFrame(bar, fg_color="transparent")
        brand.grid(row=0, column=0, sticky="w", padx=(14, 0), pady=7)

        if self._title_icon is not None:
            icon_label = ctk.CTkLabel(
                brand, text="", image=self._title_icon, width=24
            )
        else:
            icon_label = ctk.CTkLabel(
                brand,
                text="✦",
                width=24,
                font=ctk.CTkFont(family=cfg.FONT_FAMILY, size=18),
                text_color=cfg.COLOR_ACCENT,
            )
        icon_label.pack(side="left", padx=(0, 8))

        title_first = ctk.CTkLabel(
            brand,
            text="Stellar",
            font=ctk.CTkFont(family=cfg.FONT_FAMILY, size=14, weight="bold"),
            text_color=cfg.COLOR_TEXT,
        )
        title_first.pack(side="left")
        title_second = ctk.CTkLabel(
            brand,
            text="Calc",
            font=ctk.CTkFont(family=cfg.FONT_FAMILY, size=14, weight="bold"),
            text_color=cfg.COLOR_ACCENT,
        )
        title_second.pack(side="left")

        controls = ctk.CTkFrame(bar, fg_color="transparent")
        controls.grid(row=0, column=2, sticky="e", padx=(0, 10), pady=7)

        minimize_button = ctk.CTkButton(
            controls,
            text="—",
            width=34,
            height=28,
            corner_radius=8,
            fg_color="transparent",
            hover_color=cfg.COLOR_HOVER,
            text_color=cfg.COLOR_MUTED,
            font=ctk.CTkFont(family=cfg.FONT_FAMILY, size=15),
            command=self._minimize_window,
        )
        minimize_button.pack(side="left", padx=(0, 4))

        close_button = ctk.CTkButton(
            controls,
            text="✕",
            width=34,
            height=28,
            corner_radius=8,
            fg_color="transparent",
            hover_color="#4A1B2B",
            text_color=cfg.COLOR_MUTED,
            font=ctk.CTkFont(family=cfg.FONT_FAMILY, size=13),
            command=self._close_window,
        )
        close_button.pack(side="left")

        # Тонкая линия под заголовком.
        ctk.CTkFrame(
            bar, height=1, corner_radius=0, fg_color=cfg.COLOR_DIVIDER
        ).place(relx=0, rely=1.0, relwidth=1, anchor="sw")

        for widget in (bar, brand, icon_label, title_first, title_second):
            widget.bind("<Button-1>", self._start_drag)
            widget.bind("<B1-Motion>", self._drag_window)

    # ------------------------------------------------------------------
    # Основное содержимое
    # ------------------------------------------------------------------
    def _build_body(self) -> None:
        body = ctk.CTkFrame(self._shell, fg_color="transparent", corner_radius=0)
        body.grid(row=1, column=0, sticky="nsew")
        body.grid_columnconfigure(0, weight=1)
        body.grid_rowconfigure(4, weight=1)

        header = ctk.CTkFrame(body, fg_color="transparent")
        header.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=cfg.BODY_PADDING_X,
            pady=(cfg.BODY_PADDING_Y, 0),
        )
        ctk.CTkLabel(
            header,
            text="Космический перелёт",
            font=ctk.CTkFont(family=cfg.FONT_FAMILY, size=25, weight="bold"),
            text_color=cfg.COLOR_TEXT,
            anchor="w",
        ).pack(fill="x")
        ctk.CTkLabel(
            header,
            text="Световые годы, скорость корабля и время в пути — в одном расчёте.",
            font=ctk.CTkFont(family=cfg.FONT_FAMILY, size=13),
            text_color=cfg.COLOR_MUTED,
            anchor="w",
        ).pack(fill="x", pady=(2, 0))

        input_card = ctk.CTkFrame(
            body,
            fg_color=cfg.COLOR_PANEL,
            corner_radius=cfg.CORNER_RADIUS,
            border_width=1,
            border_color=cfg.COLOR_PANEL_BORDER,
        )
        input_card.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=cfg.BODY_PADDING_X,
            pady=(16, 0),
        )
        input_card.grid_columnconfigure(0, weight=1, uniform="fields")
        input_card.grid_columnconfigure(1, weight=1, uniform="fields")

        field_font = ctk.CTkFont(family=cfg.FONT_FAMILY, size=11, weight="bold")
        self._add_caption(
            input_card, "РАССТОЯНИЕ, СВ. ЛЕТ", row=0, column=0,
            padx=(18, 8), font=field_font,
        )
        self._add_caption(
            input_card, "СКОРОСТЬ, КМ/Ч", row=0, column=1,
            padx=(8, 18), font=field_font,
        )

        self.distance_var = tk.StringVar()
        self.speed_var = tk.StringVar()

        self.distance_entry = self._create_entry(
            input_card, self.distance_var, "например, 4.37"
        )
        self.distance_entry.grid(
            row=1, column=0, sticky="ew", padx=(18, 8), pady=(6, 0)
        )
        self.speed_entry = self._create_entry(
            input_card, self.speed_var, "например, 40 000"
        )
        self.speed_entry.grid(
            row=1, column=1, sticky="ew", padx=(8, 18), pady=(6, 0)
        )

        presets = ctk.CTkFrame(input_card, fg_color="transparent")
        presets.grid(
            row=2, column=0, columnspan=2, sticky="w", padx=18, pady=(12, 0)
        )
        ctk.CTkLabel(
            presets,
            text="Примеры:",
            font=ctk.CTkFont(family=cfg.FONT_FAMILY, size=11),
            text_color=cfg.COLOR_MUTED,
        ).pack(side="left", padx=(0, 4))
        for label, value in self.PRESETS:
            ctk.CTkButton(
                presets,
                text=label,
                height=26,
                corner_radius=8,
                fg_color="transparent",
                hover_color=cfg.COLOR_HOVER,
                border_width=1,
                border_color=cfg.COLOR_PANEL_BORDER,
                text_color=cfg.COLOR_MUTED,
                font=ctk.CTkFont(family=cfg.FONT_FAMILY, size=11),
                command=lambda v=value: self._apply_preset(v),
            ).pack(side="left", padx=4)

        self.message_label = ctk.CTkLabel(
            input_card,
            text=" ",
            font=ctk.CTkFont(family=cfg.FONT_FAMILY, size=12),
            text_color=cfg.COLOR_MUTED,
            anchor="w",
            justify="left",
        )
        self.message_label.grid(
            row=3,
            column=0,
            columnspan=2,
            sticky="ew",
            padx=18,
            pady=(8, 14),
        )

        self.calculate_button = ctk.CTkButton(
            body,
            text="Рассчитать полёт",
            height=cfg.BUTTON_HEIGHT,
            corner_radius=12,
            fg_color=cfg.COLOR_ACCENT,
            hover_color=cfg.COLOR_ACCENT_HOVER,
            text_color=cfg.COLOR_ACCENT_TEXT,
            font=ctk.CTkFont(family=cfg.FONT_FAMILY, size=15, weight="bold"),
            command=self._calculate,
        )
        self.calculate_button.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=cfg.BODY_PADDING_X,
            pady=(14, 0),
        )

        result_card = ctk.CTkFrame(
            body,
            fg_color=cfg.COLOR_PANEL,
            corner_radius=cfg.CORNER_RADIUS,
            border_width=1,
            border_color=cfg.COLOR_PANEL_BORDER,
        )
        result_card.grid(
            row=3,
            column=0,
            sticky="ew",
            padx=cfg.BODY_PADDING_X,
            pady=(14, 0),
        )
        result_card.grid_columnconfigure(0, weight=1, uniform="result")
        result_card.grid_columnconfigure(1, weight=1, uniform="result")

        ctk.CTkLabel(
            result_card,
            text="Результат расчёта",
            font=ctk.CTkFont(family=cfg.FONT_FAMILY, size=14, weight="bold"),
            text_color=cfg.COLOR_TEXT,
            anchor="w",
        ).grid(row=0, column=0, sticky="w", padx=18, pady=(14, 9))

        self.status_label = ctk.CTkLabel(
            result_card,
            text="ожидание",
            font=ctk.CTkFont(family=cfg.FONT_FAMILY, size=11, weight="bold"),
            text_color=cfg.COLOR_MUTED,
            anchor="e",
        )
        self.status_label.grid(
            row=0, column=1, sticky="e", padx=18, pady=(14, 9)
        )

        ctk.CTkFrame(
            result_card, height=1, corner_radius=0, fg_color=cfg.COLOR_DIVIDER
        ).grid(row=1, column=0, columnspan=2, sticky="ew", padx=18)

        self.result_labels: dict[str, ctk.CTkLabel] = {}
        tiles = (
            ("distance", "Расстояние, км", 0, 0, False),
            ("hours", "Время, часы", 0, 1, False),
            ("days", "Время, дни", 1, 0, False),
            ("years", "Время, годы", 1, 1, True),
        )
        for key, caption, row, column, highlighted in tiles:
            padx = (18, 8) if column == 0 else (8, 18)
            pady = (10, 0) if row == 0 else (10, 14)
            self._add_result_tile(
                result_card, key, caption, row, column, padx, pady, highlighted
            )

        footer = ctk.CTkFrame(body, fg_color="transparent")
        footer.grid(
            row=4,
            column=0,
            sticky="sew",
            padx=cfg.BODY_PADDING_X,
            pady=(10, 14),
        )
        ctk.CTkLabel(
            footer,
            text=f"{cfg.APP_NAME} {cfg.APP_VERSION}",
            font=ctk.CTkFont(family=cfg.FONT_FAMILY, size=11),
            text_color=cfg.COLOR_MUTED,
        ).pack(side="left")
        ctk.CTkLabel(
            footer,
            text="1 св. год ≈ 9,454 · 10¹² км   ·   c = 299 792,458 км/с",
            font=ctk.CTkFont(family=cfg.FONT_FAMILY, size=11),
            text_color=cfg.COLOR_MUTED,
        ).pack(side="right")

    def _add_caption(
        self,
        parent: ctk.CTkFrame,
        text: str,
        *,
        row: int,
        column: int,
        padx: tuple[int, int],
        font: ctk.CTkFont,
    ) -> None:
        ctk.CTkLabel(
            parent,
            text=text,
            font=font,
            text_color=cfg.COLOR_MUTED,
            anchor="w",
        ).grid(row=row, column=column, sticky="w", padx=padx, pady=(16, 0))

    def _create_entry(
        self,
        parent: ctk.CTkFrame,
        variable: tk.StringVar,
        placeholder: str,
    ) -> ctk.CTkEntry:
        entry = ctk.CTkEntry(
            parent,
            textvariable=variable,
            placeholder_text=placeholder,
            height=cfg.ENTRY_HEIGHT,
            corner_radius=10,
            border_width=1,
            border_color=cfg.COLOR_PANEL_BORDER,
            fg_color="#0B1326",
            text_color=cfg.COLOR_TEXT,
            placeholder_text_color="#5B6B8F",
            font=ctk.CTkFont(family=cfg.FONT_FAMILY, size=15),
        )
        entry.bind("<KeyRelease>", lambda _event: self._clear_error())
        return entry

    def _add_result_tile(
        self,
        parent: ctk.CTkFrame,
        key: str,
        caption: str,
        row: int,
        column: int,
        padx: tuple[int, int],
        pady: tuple[int, int],
        highlighted: bool,
    ) -> None:
        tile = ctk.CTkFrame(
            parent,
            fg_color="#0C1528",
            corner_radius=10,
            border_width=1,
            border_color=cfg.COLOR_DIVIDER,
        )
        tile.grid(
            row=row + 2, column=column, sticky="ew", padx=padx, pady=pady
        )

        caption_color = (
            cfg.COLOR_ACCENT if highlighted else cfg.COLOR_MUTED
        )
        ctk.CTkLabel(
            tile,
            text=caption,
            font=ctk.CTkFont(family=cfg.FONT_FAMILY, size=11, weight="bold"),
            text_color=caption_color,
            anchor="w",
        ).pack(fill="x", padx=12, pady=(8, 0))

        value_label = ctk.CTkLabel(
            tile,
            text="—",
            font=ctk.CTkFont(
                family=cfg.FONT_FAMILY,
                size=17 if highlighted else 14,
                weight="bold",
            ),
            text_color=cfg.COLOR_ACCENT if highlighted else cfg.COLOR_TEXT,
            anchor="w",
        )
        value_label.pack(fill="x", padx=12, pady=(1, 9))
        self.result_labels[key] = value_label

    # ------------------------------------------------------------------
    # Логика интерфейса
    # ------------------------------------------------------------------
    def _calculate(self) -> None:
        self._clear_error()

        try:
            distance_ly = parse_number(
                self.distance_var.get(), "расстояние"
            )
        except TravelInputError as error:
            self._show_error(str(error), self.distance_entry)
            return

        try:
            speed_kmh = parse_number(self.speed_var.get(), "скорость")
        except TravelInputError as error:
            self._show_error(str(error), self.speed_entry)
            return

        try:
            result = calculate_travel(distance_ly, speed_kmh)
        except TravelInputError as error:
            entry = (
                self.distance_entry
                if str(error).startswith("Расстояние")
                else self.speed_entry
            )
            self._show_error(str(error), entry)
            return

        self._show_result(result)

    def _show_result(self, result: TravelResult) -> None:
        self.result_labels["distance"].configure(
            text=format_number(result.distance_km, "км")
        )
        self.result_labels["hours"].configure(
            text=format_number(result.time_hours, "ч")
        )
        self.result_labels["days"].configure(
            text=format_number(result.time_days, "д")
        )
        self.result_labels["years"].configure(
            text=format_number(result.time_years, "лет")
        )

        self.status_label.configure(text="готово", text_color=cfg.COLOR_SUCCESS)
        self.message_label.configure(
            text=(
                f"Расстояние {format_number(result.distance_ly, 'св. лет')} "
                f"при скорости {format_number(result.speed_kmh, 'км/ч')}"
            ),
            text_color=cfg.COLOR_MUTED,
        )

    def _show_error(self, message: str, entry: ctk.CTkEntry) -> None:
        self.message_label.configure(text=message, text_color=cfg.COLOR_DANGER)
        self.status_label.configure(text="ошибка", text_color=cfg.COLOR_DANGER)
        entry.configure(border_color=cfg.COLOR_DANGER)
        entry.focus_set()

        for label in self.result_labels.values():
            label.configure(text="—")

    def _clear_error(self) -> None:
        self.message_label.configure(text=" ", text_color=cfg.COLOR_MUTED)
        self.distance_entry.configure(border_color=cfg.COLOR_PANEL_BORDER)
        self.speed_entry.configure(border_color=cfg.COLOR_PANEL_BORDER)

    def _apply_preset(self, value: float) -> None:
        if value >= 1000:
            text = f"{value:,.0f}".replace(",", " ")
        else:
            text = f"{value:g}"
        self.distance_var.set(text)
        self._clear_error()
        self.speed_entry.focus_set()

    def _on_enter_pressed(self, _event: tk.Event) -> None:
        self._calculate()

    # ------------------------------------------------------------------
    # Управление окном
    # ------------------------------------------------------------------
    def _minimize_window(self) -> None:
        # Безрамочное окно на Windows не попадает на панель задач, пока
        # остаётся overrideredirect. Кратковременно возвращаем системную
        # рамку на время сворачивания, а после восстановления убираем её.
        if sys.platform == "win32":
            self._restore_borderless = True
            self.overrideredirect(False)
        self.iconify()

    def _on_window_mapped(self, event: tk.Event) -> None:
        if event.widget is not self:
            return
        if self._restore_borderless and self.state() == "normal":
            self._restore_borderless = False
            self.after(10, lambda: self.overrideredirect(True))

    def _close_window(self) -> None:
        self.destroy()

    def _start_drag(self, event: tk.Event) -> None:
        self._drag_offset_x = event.x_root - self.winfo_x()
        self._drag_offset_y = event.y_root - self.winfo_y()

    def _drag_window(self, event: tk.Event) -> None:
        x = event.x_root - self._drag_offset_x
        y = event.y_root - self._drag_offset_y
        self.geometry(f"+{x}+{y}")


def main() -> None:
    ctk.set_appearance_mode("dark")

    if sys.platform == "win32":
        try:
            import ctypes

            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
                "StellarCalc.App.1.0"
            )
        except Exception:
            pass

    app = StellarCalcApp()
    app.mainloop()


if __name__ == "__main__":
    main()
