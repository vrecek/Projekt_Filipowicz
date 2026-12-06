from tkinter import messagebox, ttk

from ..model import analyse_system, format_metric, parse_float, parse_int
from ..widgets import ParamForm, RangePanel, ResultsTable, vertical_separator


class CompareTab(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)

        top = ttk.Frame(self)
        top.pack(fill="x", padx=10, pady=10)

        self.params = ParamForm(
            top,
            [
                ("Intensywność strumienia zgłoszeń lam", "1.000", 0.1),
                ("Średnia intensywność obsługi mi", "1.000", 0.1),
                ("Liczba kanałów obsługi", 2, 1),
                ("Maksymalna liczba zgłoszeń", 4, 1),
            ],
            columns=2,
            headers=["System 1:", "System 2:"],
        )
        self.params.pack(side="left", fill="x", expand=True)

        vertical_separator(top)

        self.range_panel = RangePanel(top, "Porównaj", self.compare, max_to=4)
        self.range_panel.pack(side="left")

        self.params.vars[3][0].trace_add("write", self._sync_max_to)
        self.params.vars[3][1].trace_add("write", self._sync_max_to)

        self.results = ResultsTable(self, columns=2, headers=["System 1:", "System 2:"])
        self.results.pack(fill="both", expand=True, padx=10, pady=(5, 10))

    def _sync_max_to(self, *_args):
        valid_ns = []
        for col in (0, 1):
            try:
                val = parse_int(self.params.vars[3][col].get(), "N")
                if val >= 1:
                    valid_ns.append(val)
            except ValueError:
                pass
        if valid_ns:
            self.range_panel.set_max_to(max(valid_ns))

    def _analyse_column(self, col: int, label: str):
        try:
            lam = parse_float(self.params.vars[0][col].get(), "intensywność zgłoszeń lam")
            mu = parse_float(self.params.vars[1][col].get(), "średnia intensywność obsługi mi")
            m = parse_int(self.params.vars[2][col].get(), "liczba kanałów obsługi")
            N = parse_int(self.params.vars[3][col].get(), "maksymalna liczba zgłoszeń")
            return analyse_system(lam, mu, m, N)
        except ValueError as error:
            raise ValueError(f"{label}: {error}") from None

    def compare(self):
        try:
            res1 = self._analyse_column(0, "System 1")
            res2 = self._analyse_column(1, "System 2")

            calc_probs = self.range_panel.calc_probabilities.get()
            if calc_probs:
                k_from = parse_int(self.range_panel.range_from.get(), "zakres od")
                k_to = parse_int(self.range_panel.range_to.get(), "zakres do")
                max_n = max(res1.N, res2.N)
                if k_from < 0 or k_to < 0:
                    raise ValueError(
                        "Zakres indeksów prawdopodobieństw nie może zawierać wartości ujemnych."
                    )
                if k_from > k_to:
                    raise ValueError(
                        f"Początek zakresu prawdopodobieństw (od = {k_from}) "
                        f"nie może przekraczać końca zakresu (do = {k_to})."
                    )
                if k_to > max_n:
                    raise ValueError(
                        f"Koniec zakresu prawdopodobieństw (do = {k_to}) nie może przekraczać "
                        f"maksymalnej liczby zgłoszeń max(N1, N2) = {max_n}."
                    )
                prob_indices = list(range(k_from, k_to + 1))
            else:
                prob_indices = []
        except ValueError as error:
            messagebox.showerror("Błąd", str(error))
            return

        self.results.set_probability_rows(prob_indices)
        self.results.set("ro", format_metric(res1.ro), format_metric(res2.ro))
        self.results.set("p0", format_metric(res1.p0), format_metric(res2.p0))
        for k in prob_indices:
            if k != 0:
                self.results.set(
                    f"p{k}",
                    format_metric(res1.probability(k)),
                    format_metric(res2.probability(k)),
                )
        self.results.set("A", format_metric(res1.A), format_metric(res2.A))
        self.results.set("n_śr", format_metric(res1.n_sr), format_metric(res2.n_sr))
        self.results.set("v_śr", format_metric(res1.v_sr), format_metric(res2.v_sr))
        self.results.set("tf_śr", format_metric(res1.tf_sr), format_metric(res2.tf_sr))
        self.results.set("ts_śr", format_metric(res1.ts_sr), format_metric(res2.ts_sr))
        self.results.set("m0_śr", format_metric(res1.m0_sr), format_metric(res2.m0_sr))
