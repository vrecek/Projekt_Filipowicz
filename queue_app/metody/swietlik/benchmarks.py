import math
import random
from collections.abc import Callable
from dataclasses import dataclass

from .firefly import firefly_algorithm
from .optimization import FireflySettings, GAMMA_MODES

SCHWEFEL_OPTIMUM_COORDINATE = 420.9687462275036
SCHWEFEL_MINIMUM = 418.9828872724338


def hyper_ellipsoid(values):
    return sum((index + 1) * value ** 2 for index, value in enumerate(values))


def rastrigin(values):
    return 10 * len(values) + sum(
        value ** 2 - 10 * math.cos(2 * math.pi * value) for value in values
    )


def schwefel(values):
    return SCHWEFEL_MINIMUM * len(values) - sum(
        value * math.sin(math.sqrt(abs(value))) for value in values
    )


@dataclass(frozen=True)
class BenchmarkFunction:
    label: str
    objective: Callable[[list[float]], float]
    lower: float
    upper: float
    optimum_coordinate: float


BENCHMARKS = {
    "Hiper-elipsoida": BenchmarkFunction("Hiper-elipsoida", hyper_ellipsoid,
                                         -5.12, 5.12, 0.0),
    "Rastrigin": BenchmarkFunction("Rastrigin", rastrigin, -5.12, 5.12, 0.0),
    "Schwefel": BenchmarkFunction("Schwefel", schwefel, -500.0, 500.0,
                                   SCHWEFEL_OPTIMUM_COORDINATE),
}


@dataclass
class BenchmarkResult:
    function: BenchmarkFunction
    dimension: int
    settings: FireflySettings
    position: list
    value: float
    evaluations: int
    history: list
    tolerance: float
    converged: bool


def run_benchmark(function_name, dimension, settings, tolerance=1e-6):
    if function_name not in BENCHMARKS:
        raise ValueError("Nieznana funkcja testowa.")
    if dimension < 1 or dimension > 100:
        raise ValueError("Wymiar funkcji musi należeć do przedziału [1, 100].")
    if not math.isfinite(tolerance) or tolerance < 0:
        raise ValueError("Tolerancja musi być skończoną liczbą nieujemną.")
    settings.validate()

    function = BENCHMARKS[function_name]
    lower = [function.lower] * dimension
    upper = [function.upper] * dimension
    rng = random.Random(settings.seed) if settings.seed else random.Random()
    result = firefly_algorithm(
        function.objective, lower, upper,
        n_fireflies=settings.fireflies, iterations=settings.iterations,
        beta0=settings.beta0, gamma=settings.gamma,
        gamma_mode=GAMMA_MODES[settings.gamma_mode],
        u_min=settings.u_min, u_max=settings.u_max, rng=rng,
        target_value=0.0, target_tolerance=tolerance,
    )
    return BenchmarkResult(function, dimension, settings, result.best_position,
                           result.best_value, result.evaluations,
                           [value for value, _ in result.history], tolerance,
                           result.converged)


def format_benchmark_report(result):
    s = result.settings
    coordinates = ", ".join(f"{value:.6f}" for value in result.position[:10])
    if result.dimension > 10:
        coordinates += ", ..."
    return "\n".join([
        f"TEST ALGORYTMU ŚWIETLIKA: {result.function.label}",
        "-" * 56,
        f"Wymiar: {result.dimension}",
        f"Dziedzina: [{result.function.lower:g}, {result.function.upper:g}]",
        f"Znane minimum: x_i = {result.function.optimum_coordinate:g}, f(x) = 0",
        f"Tolerancja stopu: {result.tolerance:g}",
        f"Znalezione f(x): {result.value:.10f}",
        f"Różnica od minimum: {abs(result.value):.10f}",
        f"Znaleziony punkt: [{coordinates}]",
        f"Oceny funkcji: {result.evaluations}",
        f"Iteracje: {len(result.history) - 1}/{s.iterations} "
        f"({'przedwczesny stop' if result.converged else 'osiągnięto limit'}), "
        f"Rój: {s.fireflies}, β0: {s.beta0:g}, γ: {s.gamma:g}, "
        f"tryb γ: {s.gamma_mode}",
        f"Krok losowy: [{s.u_min:g}, {s.u_max:g}], ziarno: "
        f"{s.seed if s.seed else 'losowe'}",
    ])