import tkinter as tk
from tkinter import ttk

from .constants import RESULT_ROWS

BASE_HEAD_ROWS = [
    ("Wsp. obciążenia stanowiska obsługi", "ro"),
    None,
    ("Prawdopodobieństwo", "p0"),
]

BASE_TAIL_ROWS = [
    None,
    ("Absolutna przepustowość systemu", "A"),
    ("Średnia liczba zgłoszeń w systemie", "n_śr"),
    ("Średnia długość kolejki", "v_śr"),
    ("Średni czas oczekiwania w kolejce", "tf_śr"),
    ("Średni czas oczekiwania w systemie", "ts_śr"),
    ("Średnia liczba kanałów obsługujących", "m0_śr"),
]


def build_result_rows(prob_indices=None):
    """Buduje listę wierszy tabeli wyników dla zadanego zakresu indeksów prawdopodobieństw."""
    if prob_indices is None:
        return list(RESULT_ROWS)
    extra_probs = [("Prawdopodobieństwo", f"p{k}") for k in prob_indices if k != 0]
    return BASE_HEAD_ROWS + extra_probs + BASE_TAIL_ROWS


class ParamForm(ttk.Frame):
    def __init__(self, parent, fields, columns=1, headers=None):
        super().__init__(parent)
        self.vars = []

        first_row = 0
        if headers:
            for j, text in enumerate(headers):
                ttk.Label(self, text=text).grid(
                    row=0, column=j, sticky="w", padx=(0 if j == 0 else 10, 0)
                )
            first_row = 1

        for i, (label, default, step) in enumerate(fields):
            row_vars = []
            for j in range(columns):
                var = tk.StringVar(value=str(default))
                ttk.Spinbox(
                    self, textvariable=var, from_=0, to=9999, increment=step, width=10
                ).grid(row=first_row + i, column=j, pady=5, sticky="w", padx=(0, 10))
                row_vars.append(var)
            self.vars.append(row_vars)
            ttk.Label(self, text=label).grid(row=first_row + i, column=columns, sticky="w")


class RangePanel(ttk.Frame):
    def __init__(self, parent, button_text, command, max_to="∞"):
        super().__init__(parent)

        self.calc_probabilities = tk.BooleanVar(value=True)
        self.range_from = tk.StringVar(value="1")
        self.range_to = tk.StringVar(value="2")
        self.max_to_var = tk.StringVar(value=str(max_to))

        ttk.Checkbutton(
            self,
            text="Oblicz prawdopodobieństwa",
            variable=self.calc_probabilities,
            command=self._toggle_spinboxes,
        ).grid(row=0, column=0, columnspan=4, sticky="w", pady=(0, 6))

        ttk.Label(self, text="od").grid(row=1, column=0, sticky="e", padx=4)
        self.spin_from = ttk.Spinbox(
            self, textvariable=self.range_from, from_=0, to=9999, width=6
        )
        self.spin_from.grid(row=1, column=1, pady=3)
        ttk.Label(self, text="Max do:").grid(row=1, column=2, sticky="w", padx=8)

        ttk.Label(self, text="do").grid(row=2, column=0, sticky="e", padx=4)
        self.spin_to = ttk.Spinbox(
            self, textvariable=self.range_to, from_=0, to=9999, width=6
        )
        self.spin_to.grid(row=2, column=1, pady=3)
        ttk.Label(self, textvariable=self.max_to_var).grid(
            row=2, column=2, sticky="w", padx=8
        )

        ttk.Button(self, text=button_text, command=command).grid(
            row=3, column=0, columnspan=4, sticky="ew", pady=(14, 0)
        )

    def _toggle_spinboxes(self):
        state = "normal" if self.calc_probabilities.get() else "disabled"
        self.spin_from.configure(state=state)
        self.spin_to.configure(state=state)

    def set_max_to(self, value):
        self.max_to_var.set(str(value))


class ResultsTable(ttk.LabelFrame):
    def __init__(self, parent, columns=1, headers=None):
        super().__init__(parent, text="")
        self.columns = columns
        self.headers = headers
        self.vars = {}
        self._row_signature = None
        self._scrollable = False

        bg = ttk.Style(self).lookup("TFrame", "background") or "#f0f0f0"
        self.canvas = tk.Canvas(self, bg=bg, highlightthickness=0, bd=0)
        self.scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        self.canvas.pack(side="left", fill="both", expand=True)

        self.inner = ttk.Frame(self.canvas)
        self.inner.columnconfigure(0, weight=1)
        self._window_id = self.canvas.create_window((0, 0), window=self.inner, anchor="nw")

        self.inner.bind("<Configure>", self._on_configure)
        self.canvas.bind("<Configure>", self._on_canvas_configure)
        for sequence in ("<MouseWheel>", "<Button-4>", "<Button-5>"):
            self.bind_all(sequence, self._on_wheel, add="+")

        self.set_probability_rows(None)

    def _on_canvas_configure(self, event):
        self.canvas.itemconfigure(self._window_id, width=event.width)
        self._update_scrollbar()

    def _on_configure(self, _event=None):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        self._update_scrollbar()

    def _update_scrollbar(self):
        req_h = self.inner.winfo_reqheight()
        vis_h = self.canvas.winfo_height()
        need_scroll = vis_h > 10 and req_h > vis_h
        if need_scroll and not self._scrollable:
            self.scrollbar.pack(side="right", fill="y")
            self._scrollable = True
        elif not need_scroll and self._scrollable:
            self.scrollbar.pack_forget()
            self.canvas.yview_moveto(0)
            self._scrollable = False

    def _on_wheel(self, event):
        if not self._scrollable:
            return
        widget = self.winfo_containing(event.x_root, event.y_root)
        inside = False
        while widget is not None:
            if widget is self:
                inside = True
                break
            widget = widget.master
        if not inside:
            return
        if event.num == 4:
            step = -2
        elif event.num == 5:
            step = 2
        else:
            step = -2 if event.delta > 0 else 2
        self.canvas.yview_scroll(step, "units")

    def set_probability_rows(self, prob_indices=None):
        """Aktualizuje układ wierszy tabeli zgodnie z wybranym zakresem prawdopodobieństw."""
        rows = build_result_rows(prob_indices)
        signature = tuple(item[1] if item is not None else None for item in rows)
        if signature == self._row_signature:
            return
        self._row_signature = signature

        for child in self.inner.winfo_children():
            child.destroy()
        self.vars = {}

        row_offset = 0
        if self.headers:
            for c, header in enumerate(self.headers):
                ttk.Label(self.inner, text=header).grid(
                    row=0, column=2 + c, padx=4, pady=(4, 2), sticky="e"
                )
            row_offset = 1

        for r, item in enumerate(rows, start=row_offset):
            if item is None:
                ttk.Label(self.inner, text="").grid(row=r, column=0)
                continue
            label, key = item
            ttk.Label(self.inner, text=label).grid(
                row=r, column=0, sticky="w", padx=6, pady=2
            )
            ttk.Label(self.inner, text=key).grid(row=r, column=1, sticky="e", padx=6)
            row_vars = []
            for c in range(self.columns):
                var = tk.StringVar(value="0")
                ttk.Entry(
                    self.inner,
                    textvariable=var,
                    state="readonly",
                    width=24 if self.columns == 1 else 18,
                    justify="right",
                ).grid(row=r, column=2 + c, padx=4, pady=2)
                row_vars.append(var)
            self.vars[key] = row_vars

        self.inner.update_idletasks()
        self._on_configure()

    def set(self, key, *values):
        for var, value in zip(self.vars[key], values):
            var.set(str(value))


def vertical_separator(parent):
    ttk.Separator(parent, orient="vertical").pack(side="left", fill="y", padx=15)
