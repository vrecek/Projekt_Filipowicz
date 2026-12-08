import math
import tkinter as tk
from tkinter import font as tkfont
from tkinter import ttk

from ..constants import (
    ACCENT,
    BAD_FG,
    BORDER,
    CARD_BG,
    GOOD_FG,
    MUTED,
    PANEL_BG,
    ROW_ALT_BG,
    TEXT,
)
from ..model import format_metric


class ComparisonResults(tk.Frame):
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
            "Comparison.Treeview",
            background=CARD_BG,
            fieldbackground=CARD_BG,
            foreground=TEXT,
            rowheight=27,
            font=self.fonts["body"],
            borderwidth=0,
        )
        style.configure(
            "Comparison.Treeview.Heading",
            background="#e7eaf0",
            foreground=TEXT,
            font=self.fonts["bold"],
            relief="flat",
        )
        style.map(
            "Comparison.Treeview",
            background=[("selected", ACCENT)],
            foreground=[("selected", "white")],
        )

    def _empty_state(self):
        for child in self.content.winfo_children():
            child.destroy()
        tk.Label(
            self.content,
            text="Uzupełnij dane obu systemów i wybierz „Porównaj”, aby zobaczyć wyniki.",
            bg=PANEL_BG,
            fg=MUTED,
            font=self.fonts["body"],
            anchor="w",
        ).pack(fill="x", padx=14, pady=18)

    def show(self, before, after, prob_indices, objective_costs):
        for child in self.content.winfo_children():
            child.destroy()

        before_z = after_z = None
        if objective_costs is not None:
            c1, c2, revenue = objective_costs
            before_z = c1 * before.m + c2 * before.v_sr - revenue * before.A
            after_z = c1 * after.m + c2 * after.v_sr - revenue * after.A

        self._summary_cards(before_z, after_z)
        tk.Label(
            self.content,
            text="Zmiana (%) = (po − przed) / |przed|; znak + oznacza wzrost wartości.",
            bg=PANEL_BG,
            fg=MUTED,
            font=self.fonts["small"],
            anchor="w",
        ).pack(fill="x", padx=12, pady=(8, 0))
        self._section("Szczegółowe wyniki")
        if objective_costs is not None:
            text = (
                f"Z = C1 × m + C2 × v_śr − R × A"
                f"   ·   C1={c1:g}, C2={c2:g}, R={revenue:g}"
                "   ·   niższe Z oznacza lepszy wynik"
            )
        else:
            text = "Koszt i zysk są dostępne po przejściu z zakładki Optymalizacja."
        tk.Label(
            self.content,
            text=text,
            bg=PANEL_BG,
            fg=MUTED,
            font=self.fonts["small"],
            anchor="w",
        ).pack(fill="x", padx=12, pady=(0, 6))
        self._metric_table(before, after, prob_indices, before_z, after_z)
        self.canvas.yview_moveto(0)

    def _summary_cards(self, before_z, after_z):
        self._section("Podsumowanie")
        row = tk.Frame(self.content, bg=PANEL_BG)
        row.pack(fill="x", padx=12)
        if before_z is None:
            before_profit = after_profit = "—"
            improvement = "—"
            improvement_color = MUTED
        else:
            before_profit = format_metric(-before_z, 2)
            after_profit = format_metric(-after_z, 2)
            improvement = self._objective_improvement(before_z, after_z)
            improvement_color = (
                GOOD_FG if self._objective_gain(before_z, after_z) >= 0 else BAD_FG
            )

        cards = [
            (
                "Zysk netto · przed",
                before_profit,
                MUTED if before_z is None else GOOD_FG if before_z <= 0 else BAD_FG,
            ),
            (
                "Zysk netto · po",
                after_profit,
                MUTED if after_z is None else GOOD_FG if after_z <= 0 else BAD_FG,
            ),
            ("Poprawa wg funkcji celu", improvement, improvement_color),
        ]
        for column, (caption, value, color) in enumerate(cards):
            row.columnconfigure(column, weight=1, uniform="summary")
            card = tk.Frame(
                row,
                bg=CARD_BG,
                highlightthickness=1,
                highlightbackground=BORDER,
            )
            card.grid(row=0, column=column, sticky="nsew", padx=(0 if column == 0 else 8, 0))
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

    def _section(self, text):
        tk.Label(
            self.content,
            text=text,
            bg=PANEL_BG,
            fg=TEXT,
            font=self.fonts["head"],
            anchor="w",
        ).pack(fill="x", padx=12, pady=(14, 6))

    def _metric_table(self, before, after, prob_indices, before_z, after_z):
        table_frame = tk.Frame(
            self.content,
            bg=CARD_BG,
            highlightthickness=1,
            highlightbackground=BORDER,
        )
        table_frame.pack(fill="x", padx=12, pady=(0, 12))

        columns = ("metric", "before", "after", "change")
        self.metric_table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=12,
            style="Comparison.Treeview",
        )
        headings = (
            ("metric", "Wskaźnik", 250, "w"),
            ("before", "Przed optymalizacją", 150, "e"),
            ("after", "Po optymalizacji", 150, "e"),
            ("change", "Zmiana (%)", 100, "e"),
        )
        for key, title, width, anchor in headings:
            self.metric_table.heading(key, text=title)
            self.metric_table.column(key, width=width, anchor=anchor, stretch=key == "metric")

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
            self.metric_table.insert(
                "", "end", values=(title, "", "", ""), tags=("section",)
            )
            index += 1

        def add_metric(title, value_before, value_after, display_before=None,
                       display_after=None):
            nonlocal index
            self.metric_table.insert(
                "",
                "end",
                values=(
                    title,
                    format_metric(value_before) if display_before is None else display_before,
                    format_metric(value_after) if display_after is None else display_after,
                    self._percent_change(value_before, value_after),
                ),
                tags=("even" if index % 2 == 0 else "odd",),
            )
            index += 1

        add_section("Parametry systemu")
        add_metric("Intensywność zgłoszeń  λ", before.lam, after.lam)
        add_metric("Intensywność obsługi  μ", before.mu, after.mu)
        add_metric("Liczba kanałów  m", before.m, after.m)
        add_metric("Maksymalna liczba zgłoszeń  N", before.N, after.N)

        add_section("Prawdopodobieństwa i wykorzystanie")
        add_metric("Współczynnik obciążenia  ρ", before.ro, after.ro)
        add_metric("Pusty system  p₀", before.p0, after.p0)
        for k in prob_indices:
            if k != 0:
                add_metric(f"Stan systemu  p{k}", before.probability(k), after.probability(k))
        before_wait = math.fsum(before.p[before.m + 1:])
        after_wait = math.fsum(after.p[after.m + 1:])
        add_metric("Stan z kolejką  P(k > m)", before_wait, after_wait)
        add_metric(
            "System pełny  pN",
            before.probability(before.N),
            after.probability(after.N),
        )
        add_metric(
            "Wykorzystanie kanałów",
            before.util,
            after.util,
            f"{before.util:.2%}",
            f"{after.util:.2%}",
        )

        add_section("Przepustowość i czas")
        add_metric("Absolutna przepustowość  A", before.A, after.A)
        add_metric("Średnia liczba zgłoszeń  n_śr", before.n_sr, after.n_sr)
        add_metric("Średnia długość kolejki  v_śr", before.v_sr, after.v_sr)
        add_metric("Średni czas oczekiwania w kolejce  tf_śr", before.tf_sr, after.tf_sr)
        add_metric("Średni czas w systemie  ts_śr", before.ts_sr, after.ts_sr)
        add_metric("Średnia liczba zajętych kanałów  m0_śr", before.m0_sr, after.m0_sr)

        if before_z is not None and after_z is not None:
            add_section("Koszt i zysk")
            add_metric("Funkcja kosztu  Z", before_z, after_z)
            add_metric("Zysk netto  −Z", -before_z, -after_z)

    @staticmethod
    def _percent_change(before, after):
        if before == 0:
            return "0.00%" if after == 0 else "n/d"
        return f"{(after - before) / abs(before):+.2%}"

    @staticmethod
    def _objective_gain(before_z, after_z):
        if before_z == 0:
            if after_z == 0:
                return 0
            return float("inf") if after_z < 0 else float("-inf")
        return (before_z - after_z) / abs(before_z)

    def _objective_improvement(self, before_z, after_z):
        if before_z == 0:
            return "0.00%" if after_z == 0 else "n/d"
        return f"{self._objective_gain(before_z, after_z):+.2%}"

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
