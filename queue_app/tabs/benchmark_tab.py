import tkinter as tk
from tkinter import font as tkfont
from tkinter import messagebox, ttk

from ..dialogs import ParamsDialog
from ..metody.swietlik.benchmarks import BENCHMARKS, run_benchmark
from ..metody.swietlik.optimization import FireflySettings
from ..constants import (
    ACCENT,
    BORDER,
    CARD_BG,
    GOOD_FG,
    MUTED,
    PANEL_BG,
    ROW_ALT_BG,
    TEXT,
)
from ..widgets import vertical_separator


class BenchmarkResults(tk.Frame):
    def __init__(self, parent):
        super().__init__(
            parent,
            bg=PANEL_BG,
            highlightthickness=1,
            highlightbackground=BORDER,
        )
        base = tkfont.nametofont("TkDefaultFont")
        family = base.actual("family")
        size = max(abs(int(base.cget("size"))), 10)
        self.fonts = {
            "body": tkfont.Font(self, family=family, size=size),
            "bold": tkfont.Font(self, family=family, size=size, weight="bold"),
            "small": tkfont.Font(self, family=family, size=size - 1),
            "head": tkfont.Font(self, family=family, size=size + 2, weight="bold"),
            "value": tkfont.Font(self, family=family, size=size + 7, weight="bold"),
        }

        header = tk.Frame(self, bg=PANEL_BG)
        header.pack(fill="x", padx=12, pady=(10, 4))
        tk.Label(
            header,
            text="Wyniki testu",
            bg=PANEL_BG,
            fg=TEXT,
            font=self.fonts["head"],
            anchor="w",
        ).pack(fill="x")
        tk.Label(
            header,
            text="Podsumowanie jakości rozwiązania i ustawień użytych w bieżącym teście.",
            bg=PANEL_BG,
            fg=MUTED,
            font=self.fonts["small"],
            anchor="w",
        ).pack(fill="x")

        body = tk.Frame(self, bg=PANEL_BG)
        body.pack(fill="both", expand=True)
        self.canvas = tk.Canvas(body, bg=PANEL_BG, highlightthickness=0)
        scrollbar = ttk.Scrollbar(body, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.content = tk.Frame(self.canvas, bg=PANEL_BG)
        window = self.canvas.create_window((0, 0), window=self.content, anchor="nw")
        self.content.bind(
            "<Configure>",
            lambda _event: self.canvas.configure(scrollregion=self.canvas.bbox("all")),
        )
        self.canvas.bind(
            "<Configure>",
            lambda event: self.canvas.itemconfigure(window, width=event.width),
        )
        for sequence in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            self.bind_all(sequence, self._on_wheel, add="+")
        self._empty()

    def _empty(self):
        tk.Label(
            self.content,
            text="Wybierz funkcję, ustaw parametry i uruchom test, aby zobaczyć wyniki.",
            bg=PANEL_BG,
            fg=MUTED,
            font=self.fonts["body"],
            anchor="w",
        ).pack(fill="x", padx=12, pady=14)

    def show(self, result):
        for child in self.content.winfo_children():
            child.destroy()

        cards = tk.Frame(self.content, bg=PANEL_BG)
        cards.pack(fill="x", padx=12, pady=(8, 0))
        status = "Cel osiągnięty" if result.converged else "Limit iteracji"
        status_color = GOOD_FG if result.converged else ACCENT
        values = (
            ("Najlepsza wartość f(x)", f"{result.value:.8g}", ACCENT),
            ("Różnica od minimum", f"{abs(result.value):.8g}", ACCENT),
            ("Status", status, status_color),
            ("Oceny funkcji", str(result.evaluations), ACCENT),
        )
        for column, (caption, value, color) in enumerate(values):
            cards.columnconfigure(column, weight=1, uniform="benchmark-cards")
            card = tk.Frame(
                cards,
                bg=CARD_BG,
                highlightthickness=1,
                highlightbackground=BORDER,
            )
            card.grid(
                row=0,
                column=column,
                sticky="nsew",
                padx=(0 if column == 0 else 8, 0),
            )
            tk.Frame(card, bg=color, height=4).pack(fill="x")
            tk.Label(
                card,
                text=caption,
                bg=CARD_BG,
                fg=MUTED,
                font=self.fonts["small"],
                anchor="w",
            ).pack(fill="x", padx=10, pady=(8, 0))
            tk.Label(
                card,
                text=value,
                bg=CARD_BG,
                fg=color,
                font=self.fonts["value"],
                anchor="w",
            ).pack(fill="x", padx=10, pady=(0, 8))

        tk.Label(
            self.content,
            text="Szczegóły testu",
            bg=PANEL_BG,
            fg=TEXT,
            font=self.fonts["head"],
            anchor="w",
        ).pack(fill="x", padx=12, pady=(14, 6))
        details = tk.Frame(
            self.content,
            bg=CARD_BG,
            highlightthickness=1,
            highlightbackground=BORDER,
        )
        details.pack(fill="x", padx=12, pady=(0, 12))

        settings = result.settings
        coordinates = ", ".join(f"{value:.6f}" for value in result.position[:10])
        if result.dimension > 10:
            coordinates += ", …"
        rows = [
            ("Funkcja testowa", result.function.label),
            ("Wymiar", str(result.dimension)),
            ("Zakres", f"[{result.function.lower:g}, {result.function.upper:g}]"),
            ("Znane minimum", f"xᵢ = {result.function.optimum_coordinate:g}, f(x) = 0"),
            ("Tolerancja", f"{result.tolerance:g}"),
            ("Iteracje", f"{len(result.history) - 1}/{settings.iterations}"),
            ("Wielkość roju", str(settings.fireflies)),
            ("Parametry ruchu", f"β₀ = {settings.beta0:g}, γ = {settings.gamma:g} "
             f"({settings.gamma_mode})"),
            ("Krok losowy", f"[{settings.u_min:g}, {settings.u_max:g}]"),
            ("Ziarno", str(settings.seed) if settings.seed else "losowe"),
            ("Znaleziony punkt", f"[{coordinates}]"),
        ]
        for index, (label, value) in enumerate(rows):
            background = CARD_BG if index % 2 == 0 else ROW_ALT_BG
            row = tk.Frame(details, bg=background)
            row.pack(fill="x")
            row.columnconfigure(1, weight=1)
            tk.Label(
                row,
                text=label,
                bg=background,
                fg=MUTED,
                font=self.fonts["body"],
                anchor="w",
                width=22,
            ).grid(row=0, column=0, padx=(10, 8), pady=5, sticky="w")
            tk.Label(
                row,
                text=value,
                bg=background,
                fg=TEXT,
                font=self.fonts["bold"],
                anchor="w",
                justify="left",
                wraplength=680,
            ).grid(row=0, column=1, padx=(0, 10), pady=5, sticky="ew")
        self.canvas.yview_moveto(0)

    def _on_wheel(self, event):
        widget = self.winfo_containing(event.x_root, event.y_root)
        while widget is not None and widget is not self:
            widget = widget.master
        if widget is None:
            return
        if event.num == 4:
            step = -2
        elif event.num == 5:
            step = 2
        else:
            step = -2 if event.delta > 0 else 2
        self.canvas.yview_scroll(step, "units")


class BenchmarkTab(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)

        top = ttk.Frame(self)
        top.pack(fill="x", padx=10, pady=10)

        controls = ttk.LabelFrame(top, text="Funkcja testowa", padding=10)
        controls.pack(side="left", fill="x", expand=True)
        controls.columnconfigure(1, weight=1)

        self.function = tk.StringVar(value=next(iter(BENCHMARKS)))
        ttk.Label(controls, text="Funkcja:").grid(row=0, column=0, sticky="e", padx=(0, 8), pady=4)
        self.function_select = ttk.Combobox(
            controls, textvariable=self.function, values=list(BENCHMARKS), state="readonly"
        )
        self.function_select.grid(row=0, column=1, sticky="ew", pady=4)
        self.function_select.bind("<<ComboboxSelected>>", self._update_description)

        ttk.Label(controls, text="Wymiar:").grid(row=1, column=0, sticky="e", padx=(0, 8), pady=4)
        self.dimension = tk.StringVar(value="5")
        ttk.Spinbox(controls, textvariable=self.dimension, from_=1, to=100, width=8
                    ).grid(row=1, column=1, sticky="w", pady=4)

        ttk.Label(controls, text="Tolerancja celu:").grid(
            row=2, column=0, sticky="e", padx=(0, 8), pady=4
        )
        self.tolerance = tk.StringVar(value="1e-3")
        ttk.Entry(controls, textvariable=self.tolerance, width=12).grid(
            row=2, column=1, sticky="w", pady=4
        )

        self.description = ttk.Label(controls, anchor="w")
        self.description.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(6, 0))
        self._update_description()

        vertical_separator(top)

        actions = ttk.Frame(top)
        actions.pack(side="left", padx=(10, 0))
        ttk.Button(actions, text="Ustawienia parametrów",
                   command=self.open_settings).pack(fill="x", pady=(0, 8))
        ttk.Button(actions, text="Uruchom test",
                   command=self.test).pack(fill="x")

        self.settings = ParamsDialog.DEFAULTS.copy()
        self.results = BenchmarkResults(self)
        self.results.pack(fill="both", expand=True, padx=10, pady=(5, 10))

    def _update_description(self, _event=None):
        spec = BENCHMARKS[self.function.get()]
        details = {
            "Hiper-elipsoida": "f(x) = suma i·x_i²; minimum w punkcie zerowym.",
            "Rastrigin": "f(x) = 10n + suma[x_i² − 10 cos(2πx_i)]; minimum w zerze.",
            "Schwefel": "Minimum w pobliżu x_i = 420.9687; silnie wielomodalna.",
        }[spec.label]
        self.description.configure(
            text=f"{details} Zakres: [{spec.lower:g}, {spec.upper:g}]"
        )

    def open_settings(self):
        dialog = ParamsDialog(self.winfo_toplevel(), self.settings)
        self.wait_window(dialog)
        if dialog.result is not None:
            self.settings = dialog.result

    def test(self):
        try:
            dimension = int(self.dimension.get())
            tolerance = float(self.tolerance.get().replace(",", "."))
            settings = FireflySettings.from_dict(self.settings)
            result = run_benchmark(self.function.get(), dimension, settings, tolerance)
        except (ValueError, KeyError) as error:
            messagebox.showerror("Błąd", str(error))
            return

        self.results.show(result)