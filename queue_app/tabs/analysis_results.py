import math
import tkinter as tk
from tkinter import font as tkfont
from tkinter import ttk
#analysis_results.py
from ..constants import (
    ACCENT,
    BORDER,
    CARD_BG,
    MUTED,
    PANEL_BG,
    ROW_ALT_BG,
    TEXT,
)
from ..model import format_metric


class AnalysisResults(tk.Frame):
    def __init__(self, parent):
        super().__init__(
            parent,
            bg=PANEL_BG,
            highlightthickness=1,
            highlightbackground=BORDER,
        )
        self.fonts = self._make_fonts()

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

        self._configure_treeview_style()
        self._empty_state()

    def _make_fonts(self):
        base = tkfont.nametofont("TkDefaultFont")
        family = base.actual("family")
        size = max(abs(int(base.cget("size"))), 10)
        return {
            "body": tkfont.Font(self, family=family, size=size),
            "bold": tkfont.Font(self, family=family, size=size, weight="bold"),
            "small": tkfont.Font(self, family=family, size=size - 1),
            "head": tkfont.Font(self, family=family, size=size + 2, weight="bold"),
            "value": tkfont.Font(self, family=family, size=size + 8, weight="bold"),
        }

    def _configure_treeview_style(self):
        style = ttk.Style(self)
        style.configure(
            "Analysis.Treeview",
            background=CARD_BG,
            fieldbackground=CARD_BG,
            foreground=TEXT,
            rowheight=27,
            font=self.fonts["body"],
            borderwidth=0,
        )
        style.configure(
            "Analysis.Treeview.Heading",
            background="#e7eaf0",
            foreground=TEXT,
            font=self.fonts["bold"],
            relief="flat",
        )
        style.map(
            "Analysis.Treeview",
            background=[("selected", ACCENT)],
            foreground=[("selected", "white")],
        )

    def _empty_state(self):
        tk.Label(
            self.content,
            text="Wprowadź parametry systemu i wybierz „Analizuj”, aby zobaczyć wyniki.",
            bg=PANEL_BG,
            fg=MUTED,
            font=self.fonts["body"],
            anchor="w",
        ).pack(fill="x", padx=14, pady=18)

    def show(self, result, prob_indices):
        for child in self.content.winfo_children():
            child.destroy()

        self._section("Podsumowanie")
        cards = tk.Frame(self.content, bg=PANEL_BG)
        cards.pack(fill="x", padx=12)
        self._summary_card(cards, 0, "Przepustowość systemu", format_metric(result.A, 4))
        self._summary_card(cards, 1, "Wykorzystanie kanałów", f"{result.util:.2%}")
        self._summary_card(cards, 2, "Pusty system  p₀", f"{result.p0:.2%}")

        self._section("Szczegółowe wyniki")
        self._metric_table(result, prob_indices)
        self.canvas.yview_moveto(0)

    def _summary_card(self, parent, column, caption, value):
        parent.columnconfigure(column, weight=1, uniform="summary")
        card = tk.Frame(
            parent,
            bg=CARD_BG,
            highlightthickness=1,
            highlightbackground=BORDER,
        )
        card.grid(row=0, column=column, sticky="nsew", padx=(0 if column == 0 else 8, 0))
        tk.Frame(card, bg=ACCENT, height=4).pack(fill="x")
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
            fg=ACCENT,
            font=self.fonts["value"],
            anchor="w",
        ).pack(fill="x", padx=10, pady=(0, 8))

    def _section(self, text):
        tk.Label(
            self.content,
            text=text,
            bg=PANEL_BG,
            fg=TEXT,
            font=self.fonts["head"],
            anchor="w",
        ).pack(fill="x", padx=12, pady=(14, 6))

    def _metric_table(self, result, prob_indices):
        table_frame = tk.Frame(
            self.content,
            bg=CARD_BG,
            highlightthickness=1,
            highlightbackground=BORDER,
        )
        table_frame.pack(fill="x", padx=12, pady=(0, 12))

        self.metric_table = ttk.Treeview(
            table_frame,
            columns=("metric", "value"),
            show="headings",
            height=14,
            style="Analysis.Treeview",
        )
        self.metric_table.heading("metric", text="Wskaźnik")
        self.metric_table.heading("value", text="Wartość")
        self.metric_table.column("metric", width=440, anchor="w", stretch=True)
        self.metric_table.column("value", width=180, anchor="e", stretch=False)

        scrollbar = ttk.Scrollbar(
            table_frame, orient="vertical", command=self.metric_table.yview
        )
        self.metric_table.configure(yscrollcommand=scrollbar.set)
        self.metric_table.pack(side="left", fill="x", expand=True, padx=1, pady=1)
        scrollbar.pack(side="right", fill="y")
        self.metric_table.tag_configure(
            "section", background=ACCENT, foreground="white", font=self.fonts["bold"]
        )
        self.metric_table.tag_configure("even", background=CARD_BG)
        self.metric_table.tag_configure("odd", background=ROW_ALT_BG)

        index = 0

        def add_section(title):
            nonlocal index
            self.metric_table.insert("", "end", values=(title, ""), tags=("section",))
            index += 1

        def add_metric(title, value, display=None):
            nonlocal index
            self.metric_table.insert(
                "",
                "end",
                values=(title, format_metric(value) if display is None else display),
                tags=("even" if index % 2 == 0 else "odd",),
            )
            index += 1

        add_section("Parametry systemu")
        add_metric("Intensywność zgłoszeń  λ", result.lam)
        add_metric("Intensywność obsługi  μ", result.mu)
        add_metric("Liczba kanałów  m", result.m)
        add_metric("Maksymalna liczba zgłoszeń  N", result.N)

        add_section("Prawdopodobieństwa i wykorzystanie")
        add_metric("Współczynnik obciążenia  ρ", result.ro)
        add_metric("Pusty system  p₀", result.p0)
        for k in prob_indices:
            if k != 0:
                add_metric(f"Stan systemu  p{k}", result.probability(k))
        queue_probability = math.fsum(result.p[result.m + 1:])
        add_metric("Stan z kolejką  P(k > m)", queue_probability)
        add_metric("System pełny  pN", result.probability(result.N))
        add_metric("Wykorzystanie kanałów", result.util, f"{result.util:.2%}")
        add_metric("Średnia liczba zajętych kanałów  m0_śr", result.m0_sr)

        add_section("Przepustowość i czas")
        add_metric("Absolutna przepustowość  A", result.A)
        add_metric("Średnia liczba zgłoszeń  n_śr", result.n_sr)
        add_metric("Średnia długość kolejki  v_śr", result.v_sr)
        add_metric("Średni czas oczekiwania w kolejce  tf_śr", result.tf_sr)
        add_metric("Średni czas w systemie  ts_śr", result.ts_sr)

    def _on_wheel(self, event):
        widget = self.winfo_containing(event.x_root, event.y_root)
        while widget is not None and widget is not self:
            if isinstance(widget, ttk.Treeview):
                return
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
