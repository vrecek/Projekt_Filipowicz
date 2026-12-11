"""Moduł analityczny zamkniętego systemu kolejkowego M/M/m/FIFO/N/F.

Model opisuje markowowski system zamknięty ze skończonym źródłem zgłoszeń:
- M: wykładniczy rozkład czasu generowania zgłoszenia przez pojedyncze źródło (parametr λ > 0),
- M: wykładniczy rozkład czasu obsługi pojedynczego zgłoszenia (parametr μ > 0),
- m: liczba równoległych, identycznych kanałów obsługi (1 ≤ m ≤ N),
- FIFO: regulamin obsługi w kolejności przybycia (First In, First Out),
- N: maksymalna liczba zgłoszeń w systemie równa liczebności populacji źródeł (N ≥ 1),
- F: skończona populacja źródeł zgłoszeń (system zamknięty).
"""
#model.py
from dataclasses import dataclass
import math


@dataclass(frozen=True)
class SystemCharacteristics:
    """Wyniki analizy stacjonarnej systemu zamkniętego M/M/m/FIFO/N/F."""

    lam: float
    mu: float
    m: int
    N: int
    ro: float
    p: tuple[float, ...]
    p0: float
    A: float
    n_sr: float
    v_sr: float
    tf_sr: float
    ts_sr: float
    m0_sr: float
    util: float

    def probability(self, k: int) -> float:
        """Zwraca prawdopodobieństwo stacjonarne stanu k (0.0 dla k > N)."""
        if k < 0:
            raise ValueError("Indeks stanu k nie może być ujemny.")
        if k > self.N:
            return 0.0
        return self.p[k]

    def probabilities_in_range(self, k_from: int, k_to: int) -> dict[int, float]:
        """Zwraca słownik prawdopodobieństw {k: p_k} dla k ∈ [k_from, k_to]."""
        return get_probability_range(self.p, k_from, k_to)

    def to_dict(self) -> dict:
        """Zwraca słownik charakterystyk zgodny z modułem optymalizacji."""
        return {
            "ro": self.ro,
            "p": list(self.p),
            "p0": self.p0,
            "A": self.A,
            "n": self.n_sr,
            "v": self.v_sr,
            "tf": self.tf_sr,
            "ts": self.ts_sr,
            "m0": self.m0_sr,
            "util": self.util,
        }


def parse_float(value, name: str) -> float:
    """Konwertuje tekst (z kropką lub przecinkiem) na skończoną liczbę zmiennoprzecinkową."""
    try:
        num = float(str(value).strip().replace(",", "."))
    except ValueError:
        raise ValueError(f"Nieprawidłowa wartość liczbowa: {name}.") from None
    if not math.isfinite(num):
        raise ValueError(f"Wartość musi być skończona: {name}.")
    return num


def parse_int(value, name: str) -> int:
    """Konwertuje wartość na liczbę całkowitą, odrzucając ułamki."""
    text = str(value).strip().replace(",", ".")
    if not text:
        raise ValueError(f"Nieprawidłowa wartość całkowita: {name}.")
    try:
        return int(text)
    except ValueError:
        try:
            num = float(text)
        except ValueError:
            raise ValueError(f"Nieprawidłowa wartość całkowita: {name}.") from None
        if math.isfinite(num) and num.is_integer():
            return int(num)
        raise ValueError(f"Wartość musi być liczbą całkowitą: {name}.") from None


def format_metric(value: float, decimals: int = 8) -> str:
    """Formatuje wartość charakterystyki lub prawdopodobieństwa do wyświetlenia w tabeli."""
    if not math.isfinite(value):
        return str(value)
    if value == 0.0:
        return f"{0.0:.{decimals}f}"
    abs_val = abs(value)
    if abs_val < 10 ** (-decimals + 1) or abs_val >= 1e8:
        return f"{value:.6e}"
    return f"{value:.{decimals}f}"


def validate_params(lam: float, mu: float, m: int, N: int) -> None:
    """Weryfikuje poprawność parametrów wejściowych modelu M/M/m/FIFO/N/F."""
    if not (math.isfinite(lam) and math.isfinite(mu)) or lam <= 0 or mu <= 0:
        raise ValueError("Intensywności λ oraz μ muszą być dodatnie.")
    if isinstance(m, bool) or isinstance(N, bool) or not isinstance(m, int) or not isinstance(N, int):
        raise ValueError("Liczba kanałów (m) i maksymalna liczba zgłoszeń (N) muszą być całkowite.")
    if m < 1 or N < 1:
        raise ValueError("Liczba kanałów i zgłoszeń musi być ≥ 1.")
    if m > N:
        raise ValueError(
            f"Liczba kanałów obsługi (m = {m}) nie może przekraczać "
            f"maksymalnej liczby zgłoszeń (N = {N})."
        )


def calculate_probabilities(lam: float, mu: float, m: int, N: int) -> list[float]:
    """Wyznacza rozkład prawdopodobieństw stacjonarnych p_0, p_1, ..., p_N.

    Dla procesu narodzin i śmierci w systemie zamkniętym M/M/m/FIFO/N/F:
      - intensywność przejścia k-1 -> k wynosi: λ_{k-1} = (N - k + 1) * λ
      - intensywność przejścia k -> k-1 wynosi: μ_k = min(k, m) * μ

    Stąd:
      - p_k = C(N, k) * ρ^k * p_0                           dla 0 ≤ k ≤ m,
      - p_k = [N! / ((N - k)! * m! * m^(k - m))] * ρ^k * p_0 dla m < k ≤ N,
    gdzie ρ = λ / μ. Obliczenia prowadzone są w skali logarytmicznej w celu
    uniknięcia nadmiaru/niedomiaru zmiennoprzecinkowego dla dużych wartości N.
    """
    validate_params(lam, mu, m, N)

    log_lam = math.log(lam)
    log_mu = math.log(mu)

    log_w = [0.0] * (N + 1)
    for k in range(1, N + 1):
        active_channels = k if k < m else m
        log_w[k] = (
            log_w[k - 1]
            + math.log(N - k + 1)
            + log_lam
            - math.log(active_channels)
            - log_mu
        )

    max_log = max(log_w)
    weights = [math.exp(lw - max_log) for lw in log_w]
    total = math.fsum(weights)
    return [w / total for w in weights]


def get_probability_range(probabilities, k_from: int, k_to: int) -> dict[int, float]:
    """Zwraca wycinek prawdopodobieństw p_k dla zakresu indeksów [k_from, k_to]."""
    max_k = len(probabilities) - 1
    if k_from < 0 or k_to < 0:
        raise ValueError("Zakres indeksów prawdopodobieństw nie może zawierać wartości ujemnych.")
    if k_from > k_to:
        raise ValueError(
            f"Początek zakresu prawdopodobieństw (od = {k_from}) "
            f"nie może przekraczać końca zakresu (do = {k_to})."
        )
    if k_to > max_k:
        raise ValueError(
            f"Koniec zakresu prawdopodobieństw (do = {k_to}) "
            f"nie może przekraczać maksymalnej liczby zgłoszeń (N = {max_k})."
        )
    return {k: probabilities[k] for k in range(k_from, k_to + 1)}


def analyse_system(lam: float, mu: float, m: int, N: int) -> SystemCharacteristics:
    """Oblicza prawdopodobieństwa stanów oraz charakterystyki systemu M/M/m/FIFO/N/F."""
    p = calculate_probabilities(lam, mu, m, N)

    ro = lam / mu
    p0 = p[0]

    # Średnia liczba zgłoszeń w systemie: n_śr = sum_{k=0..N} k * p_k
    n_sr = math.fsum(k * pk for k, pk in enumerate(p))

    # Średnia długość kolejki: v_śr = sum_{k=m+1..N} (k - m) * p_k
    v_sr = math.fsum((k - m) * pk for k, pk in enumerate(p) if k > m)

    # Średnia liczba zajętych kanałów obsługi: m0_śr = sum_{k=1..N} min(k, m) * p_k
    m0_sr = math.fsum((k if k < m else m) * pk for k, pk in enumerate(p))

    # Średnia liczba źródeł przebywających poza systemem (bez odejmowania N - n_sr,
    # co zapobiega utracie cyfr znaczących przy bardzo dużym obciążeniu ρ >> 1):
    idle_sources = math.fsum((N - k) * pk for k, pk in enumerate(p))

    # Absolutna przepustowość systemu: A = λ * (N - n_śr) = μ * m0_śr.
    # Wybór równoważnej postaci eliminuje niedomiar zarówno dla λ >> μ, jak i λ << μ:
    A = mu * m0_sr if lam >= mu else lam * idle_sources

    # Średnie czasy oczekiwania w kolejce i przebywania w systemie (wzory Little'a):
    tf_sr = v_sr / A if A > 0.0 else float("inf")
    ts_sr = n_sr / A if A > 0.0 else float("inf")

    # Stopień wykorzystania kanałów obsługi:
    util = m0_sr / m

    return SystemCharacteristics(
        lam=lam,
        mu=mu,
        m=m,
        N=N,
        ro=ro,
        p=tuple(p),
        p0=p0,
        A=A,
        n_sr=n_sr,
        v_sr=v_sr,
        tf_sr=tf_sr,
        ts_sr=ts_sr,
        m0_sr=m0_sr,
        util=util,
    )


def compute(lam: float, mu: float, m: int, N: int) -> dict:
    """Interfejs słownikowy wykorzystywany m.in. przez moduł optymalizacji."""
    m_eff = min(m, N) if m >= 1 and N >= 1 else m
    return analyse_system(lam, mu, m_eff, N).to_dict()
