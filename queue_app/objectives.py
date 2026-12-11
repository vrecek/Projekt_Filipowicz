# objectives.py
"""Funkcje celu optymalizacji (minimalizowane) i bieżący wybór użytkownika."""
import math

PROFIT = "Z = C1·m + C2·v_śr − R·A  (obecna)"
SLIDE = "f(m) ze slajdu, waga (j − m)"
SLIDE_LITERAL = "f(m) ze slajdu, dosłownie (waga m)"
OBJECTIVES = (PROFIT, SLIDE, SLIDE_LITERAL)

_selected = PROFIT


def get_objective():
    return _selected


def set_objective(name):
    global _selected
    if name not in OBJECTIVES:
        raise ValueError("Nieznana funkcja celu.")
    _selected = name


def evaluate_objective(name, metrics, lam, mu, m, N, c1, c2, revenue):
    """Wartość funkcji celu dla słownika charakterystyk zwróconego przez compute()."""
    if name == PROFIT:
        return c1 * m + c2 * metrics["v"] - revenue * metrics["A"]

    # f(m) = C1·m + C2/(1+ρ) · [ρN + Σ_{j>m} waga·p_j];  zysk R nie występuje
    p = metrics["p"]
    if name == SLIDE:
        tail = math.fsum((j - m) * p[j] for j in range(m + 1, N + 1))
    elif name == SLIDE_LITERAL:
        tail = m * math.fsum(p[m + 1:])
    else:
        raise ValueError("Nieznana funkcja celu.")
    rho = lam / mu
    return c1 * m + c2 / (1 + rho) * (rho * N + tail)