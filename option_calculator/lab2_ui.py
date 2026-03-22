import tkinter as tk
from tkinter import messagebox, ttk
from tkinter.scrolledtext import ScrolledText
from typing import Optional

from .calculator import calculate_model
from .formatting import (
    format_decimal,
    format_percent,
    format_price,
    parse_int,
    parse_number,
    parse_percent,
)
from .models import (
    CalculationResult,
    ModelInputs,
)


class Lab2CalculatorFrame(ttk.Frame):
    def __init__(self, master: tk.Misc) -> None:
        super().__init__(master, padding=12)

        self.n_var = tk.StringVar(value="10")
        self.T_var = tk.StringVar(value="10")
        self.r0_var = tk.StringVar(value="5")
        self.sigma_var = tk.StringVar(value="10")
        self.t_var = tk.StringVar(value="6")
        self.k_var = tk.StringVar(value="3")
        self.strike_1_var = tk.StringVar(value="70")
        self.strike_2_var = tk.StringVar(value="80")
        self.status_var = tk.StringVar(
            value="Лаба 2: ZCB, форвард, фьючерс и американский опцион на фьючерс."
        )

        self._build_ui()
        self.calculate()

    def _build_ui(self) -> None:
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        input_box = ttk.LabelFrame(self, text="Параметры лабораторной 2", padding=12)
        input_box.grid(row=0, column=0, sticky="ew")
        for column_index in range(4):
            input_box.columnconfigure(column_index, weight=1)

        fields = [
            ("n", self.n_var, "Число периодов / срок бескупонной облигации ZCB_n"),
            ("T", self.T_var, "Горизонт в годах"),
            ("r0", self.r0_var, "Начальная ставка"),
            ("sigma", self.sigma_var, "Волатильность"),
            ("t", self.t_var, "Экспирация форварда на ZCB_n"),
            ("k", self.k_var, "Экспирация фьючерса на ZCB_n"),
            ("Strike 1", self.strike_1_var, "Первый страйк"),
            ("Strike 2", self.strike_2_var, "Второй страйк"),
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

        buttons = ttk.Frame(input_box)
        buttons.grid(row=7, column=2, columnspan=2, sticky="e")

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
        self.status_label.grid(row=9, column=0, columnspan=4, sticky="ew", pady=(8, 0))

        result_box = ttk.LabelFrame(self, text="Результаты", padding=10)
        result_box.grid(row=1, column=0, sticky="nsew", pady=(12, 0))
        result_box.rowconfigure(0, weight=1)
        result_box.columnconfigure(0, weight=1)

        self.summary_text = ScrolledText(result_box, wrap="word", font=("Consolas", 11))
        self.summary_text.grid(row=0, column=0, sticky="nsew")
        self.summary_text.configure(state="disabled")

    def load_variant_5(self) -> None:
        self.n_var.set("10")
        self.T_var.set("10")
        self.r0_var.set("5")
        self.sigma_var.set("10")
        self.t_var.set("6")
        self.k_var.set("3")
        self.strike_1_var.set("70")
        self.strike_2_var.set("80")
        self.calculate()

    def read_inputs(self) -> ModelInputs:
        return ModelInputs(
            n=parse_int(self.n_var.get(), "n"),
            T=parse_number(self.T_var.get()),
            r0=parse_percent(self.r0_var.get()),
            sigma=parse_percent(self.sigma_var.get()),
            t=parse_int(self.t_var.get(), "t"),
            k=parse_int(self.k_var.get(), "k"),
            strike_1=parse_percent(self.strike_1_var.get()),
            strike_2=parse_percent(self.strike_2_var.get()),
        )

    def calculate(self, event: Optional[tk.Event] = None) -> None:
        del event

        try:
            inputs = self.read_inputs()
            results = calculate_model(inputs, "excel")
            self._render_results(inputs, results)
            self._set_status("Расчет лабораторной 2 выполнен.", is_error=False)
        except ValueError as error:
            self._set_status(str(error), is_error=True)
            self._set_text(self.summary_text, "")
        except Exception as error:  # pragma: no cover
            self._set_status("Произошла непредвиденная ошибка.", is_error=True)
            messagebox.showerror("Ошибка", str(error))

    def _render_results(self, inputs: ModelInputs, results: CalculationResult) -> None:
        summary_lines = [
            "Контрольные значения модели",
            "ZCB = бескупонная облигация",
            "",
            f"dt = {format_decimal(inputs.dt, 6)}",
            f"u = {format_decimal(results.u)}",
            f"d = {format_decimal(results.d)}",
            f"p = {format_decimal(results.p)}",
            f"q = {format_decimal(results.q)}",
            "",
            f"Цена ZCB_{inputs.n} = P(0, {inputs.n}) = {format_price(results.zcb_n_tree[0][0])}",
            f"Цена ZCB_{inputs.t} = P(0, {inputs.t}) = {format_price(results.zcb_t_tree[0][0])}",
            f"Форвард на ZCB_{inputs.n}, F0 = {format_price(results.forward_price)}",
            f"Фьючерс на ZCB_{inputs.n}, f0 = {format_price(results.futures_tree[0][0])}",
            "",
            f"American Call, E1 = {format_percent(inputs.strike_1)}",
            f"C0(E1) = {format_price(results.option_price_1)}",
            "",
            f"American Call, E2 = {format_percent(inputs.strike_2)}",
            f"C0(E2) = {format_price(results.option_price_2)}",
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
