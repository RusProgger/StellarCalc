# StellarCalc

Калькулятор космических перелётов: считает расстояние в километрах и время
полёта в часах, днях и годах для заданной скорости корабля.

Проект консольной программы `main.c` переписанный на Python 3 с современным
интерфейсом на **CustomTkinter**. Формулы и константы сохранены без
изменений, поэтому результаты совпадают с оригиналом.

<p align="center">
  <img src="assets/icon.png" alt="Иконка StellarCalc" width="128">
</p>

## Возможности

- ввод расстояния в световых годах и скорости в км/ч;
- расстояние в километрах;
- время полёта в часах, днях и годах;
- быстрые примеры: Проксима Центавра, Сириус, центр Галактики;
- понятные сообщения об ошибках ввода;
- поддержка запятой как десятичного разделителя и пробелов в числах;
- расчёт по клавише `Enter`;
- тёмная «космическая» тема;
- безрамочное окно фиксированного размера: доступны только
  **свернуть** и **закрыть**, кнопки максимизации нет;
- окно можно перетаскивать за заголовок.

## Формулы

Как в исходном `main.c`:

```text
LIGHT_SPEED   = 299 792.458 км/с
HOURS_IN_YEAR = 8 760 ч

distance_km = distance_ly * LIGHT_SPEED * 3600 * HOURS_IN_YEAR
time_hours  = distance_km / speed_kmh
time_years  = time_hours / HOURS_IN_YEAR
```

> В оригинале год считается равным 8760 часам (365 дней). Поэтому
> 1 световой год ≈ 9,454 · 10¹² км, а не «классические» 9,46 · 10¹² км,
> которые получаются для юлианского года (8766 часов). Это сделано
> намеренно, чтобы порт полностью повторял расчёты C-программы.

## Структура проекта

```text
StellarCalc/
├── src/
│   └── stellarcalc/
│       ├── __init__.py
│       ├── main.py          # интерфейс CustomTkinter
│       ├── calculator.py    # чистая логика расчёта
│       └── constants.py     # физические константы и палитра
├── assets/
│   └── icon.png
├── tests/
│   └── test_calculator.py
├── main.c                   # исходная C-программа (для сверки)
├── README.md
├── requirements.txt
├── LICENSE
└── .gitignore
```

## Требования

- Python 3.10 или новее;
- Windows, macOS или Linux с графической средой (проверено на Windows 10/11).

## Установка

```powershell
cd "$env:USERPROFILE\Desktop\StellarCalc"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

В cmd вместо активации PowerShell:

```bat
cd %USERPROFILE%\Desktop\StellarCalc
python -m venv .venv
.venv\Scripts\activate.bat
pip install -r requirements.txt
```

## Запуск

Из корня проекта:

```powershell
python src\stellarcalc\main.py
```

Или как модуль:

```powershell
cd src
python -m stellarcalc.main
```

## Тесты

Тесты проверяют только логику и не требуют запуска окна:

```powershell
python -m unittest discover -s tests -v
```

Если установлен `pytest`:

```powershell
pytest tests -q
```

## Управление окном

- перетаскивание — за верхнюю панель с названием;
- **—** — свернуть (окно остаётся на панели задач);
- **✕** — закрыть;
- изменения размера и разворот на весь экран отключены;
- `Enter` в поле ввода запускает расчёт.

## Лицензия

Проект распространяется по лицензии MIT. Подробности — в файле
[LICENSE](LICENSE).
