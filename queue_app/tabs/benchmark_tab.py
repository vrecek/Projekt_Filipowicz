import tkinter as tk
from tkinter import messagebox, ttk

from ..dialogs import ParamsDialog
from ..metody.swietlik.benchmarks import BENCHMARKS, format_benchmark_report, run_benchmark
from ..metody.swietlik.optimization import FireflySettings
from ..widgets import vertical_separator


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
        self.output = tk.Text(self, wrap="word", height=14, padx=12, pady=10,
                              state="disabled", font=("Consolas", 10))
        self.output.pack(fill="both", expand=True, padx=10, pady=(5, 10))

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
            report = format_benchmark_report(result)
        except (ValueError, KeyError) as error:
            messagebox.showerror("Błąd", str(error))
            return

        self.output.configure(state="normal")
        self.output.delete("1.0", "end")
        self.output.insert("1.0", report)
        self.output.configure(state="disabled")