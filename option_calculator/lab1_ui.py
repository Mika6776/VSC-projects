import tkinter as tk
from tkinter import messagebox, ttk
from tkinter.scrolledtext import ScrolledText
from typing import Optional

from .formatting import (
    format_decimal,
    format_price,
    parse_int,
    parse_number,
    parse_percent,
)
from .lab1_calculator import calculate_lab1
from .lab1_models import (
    Lab1Inputs,
    Lab1Result,
    OPTION_LABEL_TO_TYPE,
    OPTION_TYPE_LABELS,
)


class Lab1CalculatorFrame(ttk.Frame):
    def __init__(self, master: tk.Misc) -> None:
        super().__init__(master, padding=12)

        self.n_var = tk.StringVar(value="15")
        self.T_var = tk.StringVar(value="0.25")
        self.S0_var = tk.StringVar(value="100")
        self.r_var = tk.StringVar(value="12")
        self.sigma_var = tk.StringVar(value="30")
        self.strike_var = tk.StringVar(value="100")
        self.k_var = tk.StringVar(value="5")
        self.option_type_label_var = tk.StringVar(value=OPTION_TYPE_LABELS["put"])
        self.status_var = tk.StringVar(
            value="Лаба 1: акция, европейский/американский опцион и американский опцион на фьючерс."
        )

        self._build_ui()
        self.calculate()

    def _build_ui(self) -> None:
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        input_box = ttk.LabelFrame(self, text="Параметры лабораторной 1", padding=12)
        input_box.grid(row=0, column=0, sticky="ew")
        for column_index in range(4):
            input_box.columnconfigure(column_index, weight=1)

        fields = [
            ("n", self.n_var, "Число периодов"),
            ("T", self.T_var, "Горизонт в годах"),
            ("S0", self.S0_var, "Начальная цена акции"),
            ("r", self.r_var, "Безрисковая ставка"),
            ("sigma", self.sigma_var, "Волатильность"),
            ("E", self.strike_var, "Страйк опциона"),
            ("k", self.k_var, "Экспирация опциона на фьючерс"),
        ]

        for index, (caption, variable, hint) in enumerate(fields):
            row = (index // 4) * 3
            column = index % 4
            ttk.Label(input_box, text=caption).grid(row=row, column=column, sticky="w", padx=(0, 8))
            entry = ttk.Entry(input_box, textvariable=variable)
            entry.grid(row=row + 1, column=column, sticky="ew", padx=(0, 8), pady=(0, 10))
            entry.bind("<Return>", self.calculate)
            ttk.Label(input_box, text=hint).grid(
                row=row + 2,
                column=column,
                sticky="w",
                padx=(0, 8),
                pady=(0, 10),
            )

        ttk.Label(input_box, text="Тип опциона").grid(row=3, column=3, sticky="w", padx=(0, 8))
        option_box = ttk.Combobox(
            input_box,
            textvariable=self.option_type_label_var,
            state="readonly",
            values=list(OPTION_TYPE_LABELS.values()),
        )
        option_box.grid(row=4, column=3, sticky="ew", padx=(0, 8), pady=(0, 10))
        option_box.bind("<<ComboboxSelected>>", self.calculate)

        buttons = ttk.Frame(input_box)
        buttons.grid(row=6, column=2, columnspan=2, sticky="e")

        ttk.Button(buttons, text="Рассчитать", command=self.calculate).grid(
            row=0,
            column=0,
        )

        self.status_label = tk.Label(
            input_box,
            textvariable=self.status_var,
            anchor="w",
            fg="#0a5d2a",
            bg=self.winfo_toplevel().cget("bg"),
        )
        self.status_label.grid(row=7, column=0, columnspan=4, sticky="ew", pady=(8, 0))

        result_box = ttk.LabelFrame(self, text="Результаты", padding=10)
        result_box.grid(row=1, column=0, sticky="nsew", pady=(12, 0))
        result_box.rowconfigure(0, weight=1)
        result_box.columnconfigure(0, weight=1)

        self.summary_text = ScrolledText(result_box, wrap="word", font=("Consolas", 11))
        self.summary_text.grid(row=0, column=0, sticky="nsew")
        self.summary_text.configure(state="disabled")

    def load_variant_tsp1(self) -> None:
        self.n_var.set("15")
        self.T_var.set("0.25")
        self.S0_var.set("100")
        self.r_var.set("12")
        self.sigma_var.set("30")
        self.strike_var.set("100")
        self.k_var.set("5")
        self.option_type_label_var.set(OPTION_TYPE_LABELS["put"])
        self.calculate()

    def read_inputs(self) -> Lab1Inputs:
        return Lab1Inputs(
            n=parse_int(self.n_var.get(), "n"),
            T=parse_number(self.T_var.get()),
            S0=parse_number(self.S0_var.get()),
            r=parse_percent(self.r_var.get()),
            sigma=parse_percent(self.sigma_var.get()),
            strike=parse_number(self.strike_var.get()),
            k=parse_int(self.k_var.get(), "k"),
            option_type=OPTION_LABEL_TO_TYPE[self.option_type_label_var.get()],
        )

    def calculate(self, event: Optional[tk.Event] = None) -> None:
        del event

        try:
            inputs = self.read_inputs()
            results = calculate_lab1(inputs)
            self._render_results(inputs, results)
            self._set_status("Расчет лабораторной 1 выполнен.", is_error=False)
        except ValueError as error:
            self._set_status(str(error), is_error=True)
            self._set_text(self.summary_text, "")
        except Exception as error:  # pragma: no cover
            self._set_status("Произошла непредвиденная ошибка.", is_error=True)
            messagebox.showerror("Ошибка", str(error))

    def _render_results(self, inputs: Lab1Inputs, results: Lab1Result) -> None:
        option_type = self.option_type_label_var.get()
        comparison = "Американский дороже" if results.american_price > results.european_price else "Цены совпадают"
        if results.american_price < results.european_price:
            comparison = "Европейский дороже"

        summary_lines = [
            "Контрольные значения лабораторной 1",
            "",
            f"Тип опциона = {option_type}",
            f"dt = {format_decimal(inputs.dt, 6)}",
            f"u = {format_decimal(results.u)}",
            f"d = {format_decimal(results.d)}",
            f"c = exp(r * dt) = {format_decimal(results.c)}",
            f"p = {format_decimal(results.p)}",
            f"q = {format_decimal(results.q)}",
            "",
            f"Цена европейского {option_type} на акцию = {format_price(results.european_price)}",
            f"Цена американского {option_type} на акцию = {format_price(results.american_price)}",
            f"Сравнение = {comparison}",
            "",
            f"Цена фьючерса на акцию, f0 = {format_price(results.futures_price)}",
            f"Цена американского {option_type} на фьючерс = {format_price(results.futures_option_price)}",
        ]

        self._set_text(self.summary_text, "\n".join(summary_lines))

    def _set_status(self, text: str, is_error: bool) -> None:
        self.status_var.set(text)
        self.status_label.configure(fg="#9b1c1c" if is_error else "#0a5d2a")

    @staticmethod
    def _set_text(widget: ScrolledText, text: str) -> None:
        widget.configure(state="normal")
        widget.delete("1.0", tk.END)
        widget.insert("1.0", text)
        widget.configure(state="disabled")
