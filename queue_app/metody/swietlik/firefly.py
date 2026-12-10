# # https://home.agh.edu.pl/~slukasik/pub/021_Lukasik_KAEiOG2011(presentation).pdf

import math
import random
from dataclasses import dataclass, field

GAMMA_FIXED = "fixed"
GAMMA_RMAX = "rmax"      # gamma = gamma0 / r_max
GAMMA_RMAX2 = "rmax2"    # gamma = gamma0 / r_max^2


@dataclass
class FireflyResult:
    best_position: list
    best_value: float
    history: list = field(default_factory=list)
    evaluations: int = 0
    gamma: float = 0.0
    converged: bool = False


def firefly_algorithm(objective, lower, upper, n_fireflies=30, iterations=40,
                      beta0=1.0, gamma=0.8, gamma_mode=GAMMA_RMAX2,
                      u_min=-0.05, u_max=0.05, rng=None, target_value=None,
                      target_tolerance=0.0):
    if not lower or len(lower) != len(upper):
        raise ValueError("lower and upper must have the same non-zero dimension")
    if any(not math.isfinite(lo) or not math.isfinite(hi) or lo > hi
           for lo, hi in zip(lower, upper)):
        raise ValueError("Bounds must be finite and lower must not exceed upper")
    if any(not math.isfinite(hi - lo) for lo, hi in zip(lower, upper)):
        raise ValueError("Bound ranges must be finite")
    if isinstance(n_fireflies, bool) or not isinstance(n_fireflies, int) or n_fireflies < 2:
        raise ValueError("n_fireflies must be an integer greater than or equal to 2")
    if isinstance(iterations, bool) or not isinstance(iterations, int) or iterations < 1:
        raise ValueError("iterations must be a positive integer")
    if not math.isfinite(beta0) or not 0 <= beta0 <= 1:
        raise ValueError("beta0 must be finite and in [0, 1]")
    if not math.isfinite(gamma) or gamma < 0:
        raise ValueError("gamma must be finite and non-negative")
    if not math.isfinite(u_min) or not math.isfinite(u_max) or u_min > u_max:
        raise ValueError("u_min and u_max must be finite and u_min must not exceed u_max")
    if target_tolerance < 0 or not math.isfinite(target_tolerance):
        raise ValueError("target_tolerance must be a finite non-negative number")
    if target_value is not None and not math.isfinite(target_value):
        raise ValueError("target_value must be finite")

    rng = random.Random() if rng is None else rng
    dim = len(lower)
    span = [hi - lo for lo, hi in zip(lower, upper)]
    r_max = math.hypot(*span)

    if gamma_mode not in (GAMMA_FIXED, GAMMA_RMAX, GAMMA_RMAX2):
        raise ValueError(f"Unknown gamma_mode: {gamma_mode!r}")
    if gamma_mode == GAMMA_FIXED:
        g = gamma
    elif r_max == 0:
        g = 0.0
    elif gamma_mode == GAMMA_RMAX:
        g = gamma / r_max
    elif gamma_mode == GAMMA_RMAX2:
        g = gamma / r_max / r_max
    calls = 0

    def evaluate(x):
        nonlocal calls
        calls += 1
        value = float(objective(x[:]))
        if not math.isfinite(value):
            raise ValueError("objective must return a finite value")
        return value

    def clip(x):
        return [min(max(v, lo), hi) for v, lo, hi in zip(x, lower, upper)]

    def random_step():
        return [rng.uniform(u_min, u_max) * span[k] for k in range(dim)]

    pop = [[rng.uniform(lo, hi) for lo, hi in zip(lower, upper)]
           for _ in range(n_fireflies)]
    cost = [evaluate(x) for x in pop]

    best_i = min(range(n_fireflies), key=cost.__getitem__)
    best_x, best_c = pop[best_i][:], cost[best_i]
    history = [(best_c, best_x[:])]
    converged = (target_value is not None
                 and best_c <= target_value + target_tolerance)

    for _ in range(iterations):
        if converged:
            break
        next_pop = []
        next_cost = []
        for i in range(n_fireflies):
            candidate = pop[i][:]
            for j in range(n_fireflies):
                if cost[j] < cost[i]:
                    distance = math.hypot(
                        *(candidate[k] - pop[j][k] for k in range(dim))
                    )
                    r2 = distance * distance
                    beta = beta0 if g == 0 else beta0 * math.exp(-g * r2)
                    u = random_step()
                    candidate = clip([
                        candidate[k] + beta * (pop[j][k] - candidate[k]) + u[k]
                        for k in range(dim)
                    ])

            candidate_cost = cost[i] if candidate == pop[i] else evaluate(candidate)
            next_pop.append(candidate)
            next_cost.append(candidate_cost)
            if candidate_cost < best_c:
                best_x, best_c = candidate[:], candidate_cost

        pop, cost = next_pop, next_cost
        converged = (target_value is not None
                     and best_c <= target_value + target_tolerance)

        history.append((best_c, best_x[:]))

    return FireflyResult(best_x, best_c, history, calls, g, converged)
