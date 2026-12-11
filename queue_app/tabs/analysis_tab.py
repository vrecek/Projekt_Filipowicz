from tkinter import messagebox, ttk
#analysis_tab.py
from ..model import analyse_system, parse_float, parse_int
from ..widgets import ParamForm, RangePanel, vertical_separator
from .analysis_results import AnalysisResults


class AnalysisTab(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)

        top = ttk.Frame(self)
        top.pack(fill="x", padx=10, pady=10)

        self.params = ParamForm(
            top,
            [
                ("Intensywność strumienia zgłoszeń lam", "1.000", 0.1),
                ("Średnia intensywność obsługi mi", "1.000", 0.1),
                ("Liczba kanałów obsługi", 4, 1),
                ("Maksymalna liczba zgłoszeń", 6, 1),
            ],
        )
        self.params.pack(side="left", fill="x", expand=True)

        vertical_separator(top)

        self.range_panel = RangePanel(top, "Analizuj", self.analyse, max_to=6)
        self.range_panel.pack(side="left")

        self.params.vars[3][0].trace_add("write", self._sync_max_to)

        self.results = AnalysisResults(self)
        self.results.pack(fill="both", expand=True, padx=10, pady=(5, 10))

    def _sync_max_to(self, *_args):
        try:
            n_val = parse_int(self.params.vars[3][0].get(), "N")
            if n_val >= 1:
                self.range_panel.set_max_to(n_val)
        except ValueError:
            pass

    def analyse(self):
        try:
            lam = parse_float(self.params.vars[0][0].get(), "intensywność zgłoszeń lam")
            mu = parse_float(self.params.vars[1][0].get(), "średnia intensywność obsługi mi")
            m = parse_int(self.params.vars[2][0].get(), "liczba kanałów obsługi")
            N = parse_int(self.params.vars[3][0].get(), "maksymalna liczba zgłoszeń")

            calc_probs = self.range_panel.calc_probabilities.get()
            if calc_probs:
                k_from = parse_int(self.range_panel.range_from.get(), "zakres od")
                k_to = parse_int(self.range_panel.range_to.get(), "zakres do")

            res = analyse_system(lam, mu, m, N)

            if calc_probs:
                res.probabilities_in_range(k_from, k_to)
                prob_indices = list(range(k_from, k_to + 1))
            else:
                prob_indices = []
        except ValueError as error:
            messagebox.showerror("Błąd", str(error))
            return

        self.results.show(res, prob_indices)
