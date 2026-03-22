from typing import Iterable

from .models import Tree


def parse_number(text: str) -> float:
    cleaned = text.strip().replace(",", ".").replace("%", "")
    if not cleaned:
        raise ValueError("Пустое поле ввода.")
    return float(cleaned)


def parse_int(text: str, field_name: str) -> int:
    value = parse_number(text)
    if not float(value).is_integer():
        raise ValueError(f"Поле '{field_name}' должно быть целым числом.")
    return int(value)


def parse_percent(text: str) -> float:
    value = parse_number(text)
    return value / 100.0 if abs(value) > 1 else value


def format_decimal(value: float, digits: int = 12) -> str:
    return f"{value:.{digits}f}"


def format_percent(value: float, digits: int = 4) -> str:
    return f"{value * 100:.{digits}f}%"


def format_price(value: float) -> str:
    return f"{value:.12f}  ({format_percent(value)})"


def tree_to_text(title: str, tree: Tree, as_percent: bool = False) -> str:
    lines = [title]
    if not tree:
        return "\n".join(lines)

    width = len(tree[-1])
    cell_width = 16 if as_percent else 14

    for time_index, level in enumerate(tree):
        indent = " " * ((width - len(level)) * (cell_width // 2))
        cells = _format_cells(level, cell_width, as_percent)
        lines.append(f"t={time_index:>2}: {indent}{cells}")

    return "\n".join(lines)


def _format_cells(level: Iterable[float], cell_width: int, as_percent: bool) -> str:
    if as_percent:
        return " ".join(f"{format_percent(value):>{cell_width}}" for value in level)
    return " ".join(f"{value:>{cell_width}.10f}" for value in level)
