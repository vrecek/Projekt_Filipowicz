import tkinter as tk
from tkinter import font as tkfont
from tkinter import ttk

from .constants import APP_TITLE, BANNER_BG, BANNER_FG, CARD_BG, MODEL_NAME, WINDOW_BG
from .tabs import AnalysisTab, BenchmarkTab, CompareTab, OptimizationTab, OptionsTab

DEFAULT_FONT_SIZE = 10


class QueueApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry("1000x720")
        self.minsize(1, 500)
        self.configure(bg=WINDOW_BG)
        self._base_font_size = max(
            abs(int(tkfont.nametofont("TkDefaultFont").cget("size"))), 1
        )
        self._current_font_size = self._base_font_size
        self._font_base_sizes = {}
        self._capture_font_sizes()
        self._configure_styles()

        self.banner = tk.Label(
            self, text=MODEL_NAME, bg=BANNER_BG, fg=BANNER_FG,
            font=("Segoe UI", 22), pady=14,
        )
        self.banner.pack(fill="x", padx=10, pady=(10, 0))
        self.set_font_size(DEFAULT_FONT_SIZE)

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=5)

        self.analysis_tab = AnalysisTab(self.notebook)
        self.compare_tab = CompareTab(self.notebook)
        self.optimization_tab = OptimizationTab(
            self.notebook, on_go_to_compare=self.show_optimized_system
        )
        self.benchmark_tab = BenchmarkTab(self.notebook)
        self.options_tab = OptionsTab(
            self.notebook, DEFAULT_FONT_SIZE, self.set_font_size
        )

        self.notebook.add(self.analysis_tab, text="Analiza")
        self.notebook.add(self.compare_tab, text="Porównanie")
        self.notebook.add(self.optimization_tab, text="Optymalizacja")
        self.notebook.add(self.benchmark_tab, text="Test algorytmu świetlika")
        self.notebook.add(self.options_tab, text="Opcje")

    def _capture_font_sizes(self):
        for name in tkfont.names(self):
            if name in self._font_base_sizes:
                continue
            font = tkfont.nametofont(name, root=self)
            size = int(font.cget("size"))
            self._font_base_sizes[name] = (
                size * self._base_font_size / self._current_font_size
            )

    def _configure_styles(self):
        style = ttk.Style(self)
        style.configure("TButton", padding=(10, 6))
        style.configure("TEntry", padding=(6, 4), fieldbackground=CARD_BG)
        style.configure("TSpinbox", padding=(6, 4), fieldbackground=CARD_BG)
        style.configure("TCombobox", padding=(5, 3), fieldbackground=CARD_BG)

    def set_font_size(self, size):
        self._capture_font_sizes()
        scale = size / self._base_font_size
        for name, base_size in self._font_base_sizes.items():
            target_size = max(1, round(abs(base_size) * scale))
            if base_size < 0:
                target_size = -target_size
            tkfont.nametofont(name, root=self).configure(size=target_size)
        self.banner.configure(
            font=("Segoe UI", max(12, round(22 * size / DEFAULT_FONT_SIZE)))
        )
        self._current_font_size = size

    def show_optimized_system(self, result):
        self.compare_tab.set_optimized_system(
            result.lam, result.mu, result.m, result.N,
            result.c1, result.c2, result.revenue,
        )
        self.notebook.select(self.compare_tab)
