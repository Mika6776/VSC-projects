import tkinter as tk
from tkinter import ttk

from .lab1_ui import Lab1CalculatorFrame
from .lab2_ui import Lab2CalculatorFrame


class OptionCalculatorApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Калькулятор по лабораторным: опционы и ZCB")
        self.geometry("1280x820")
        self.minsize(1040, 700)

        self._configure_style()
        self._build_ui()

    def _configure_style(self) -> None:
        style = ttk.Style(self)
        if "vista" in style.theme_names():
            style.theme_use("vista")

    def _build_ui(self) -> None:
        root = ttk.Frame(self, padding=12)
        root.pack(fill="both", expand=True)
        root.columnconfigure(0, weight=1)
        root.rowconfigure(1, weight=1)

        ttk.Label(
            root,
            text="Единое приложение для лабораторной 1 и лабораторной 2",
            font=("Segoe UI", 12, "bold"),
        ).grid(row=0, column=0, sticky="w", pady=(0, 8))

        notebook = ttk.Notebook(root)
        notebook.grid(row=1, column=0, sticky="nsew")

        lab1_frame = Lab1CalculatorFrame(notebook)
        lab2_frame = Lab2CalculatorFrame(notebook)

        notebook.add(lab1_frame, text="Лаба 1: акция и опционы")
        notebook.add(lab2_frame, text="Лаба 2: ZCB, форвард, фьючерс")
