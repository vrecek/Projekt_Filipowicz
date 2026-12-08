import tkinter as tk
from tkinter import ttk


class OptionsTab(ttk.Frame):
    FONT_SIZES = tuple(range(8, 18))

    def __init__(self, parent, font_size, on_font_size_change):
        super().__init__(parent, padding=16)
        self.font_size = tk.StringVar(value=str(font_size))
        self.on_font_size_change = on_font_size_change

        section = ttk.LabelFrame(self, text="Wygląd", padding=12)
        section.pack(fill="x", anchor="n")

        ttk.Label(section, text="Rozmiar czcionki").grid(
            row=0, column=0, sticky="w", padx=(0, 12), pady=4
        )
        self.font_size_combo = ttk.Combobox(
            section,
            textvariable=self.font_size,
            values=self.FONT_SIZES,
            state="readonly",
            width=6,
        )
        self.font_size_combo.grid(row=0, column=1, sticky="w", pady=4)
        self.font_size_combo.bind("<<ComboboxSelected>>", self._apply_font_size)

        ttk.Label(
            section,
            text="Zmiana rozmiaru czcionki dotyczy całej aplikacji.",
        ).grid(row=1, column=0, columnspan=2, sticky="w", pady=(8, 0))

    def _apply_font_size(self, _event=None):
        self.on_font_size_change(int(self.font_size.get()))
