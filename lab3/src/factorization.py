import time
from dataclasses import dataclass
from math import gcd, isqrt

# How often (in iterations) the time limit is checked.
DEADLINE_CHECK_INTERVAL = 4096


@dataclass(frozen=True)
class FactorizationResult:
    method: str
    n: int
    p: int | None
    q: int | None
    iterations: int
    seconds: float
    timed_out: bool

    @property
    def success(self) -> bool:
        return self.p is not None


def trial_division(n: int, time_limit: float) -> FactorizationResult:
    """Divides n by 2 and then by every odd d <= sqrt(n). Cost ~ sqrt(n) iterations."""
    start = time.perf_counter()
    deadline = start + time_limit
    iterations = 0

    def result(p: int | None, timed_out: bool = False) -> FactorizationResult:
        q = n // p if p is not None else None
        return FactorizationResult("trial_division", n, p, q, iterations, time.perf_counter() - start, timed_out)

    iterations += 1
    if n % 2 == 0:
        return result(2)

    limit = isqrt(n)
    for d in range(3, limit + 1, 2):
        iterations += 1
        if n % d == 0:
            return result(d)
        if iterations % DEADLINE_CHECK_INTERVAL == 0 and time.perf_counter() > deadline:
            return result(None, timed_out=True)
    return result(None)


def pollard_rho(n: int, time_limit: float) -> FactorizationResult:
    """Pollard's rho with Floyd cycle detection, f(x) = x^2 + c mod n. Cost ~ n^(1/4) iterations."""
    start = time.perf_counter()
    deadline = start + time_limit
    iterations = 0

    def result(p: int | None, timed_out: bool = False) -> FactorizationResult:
        q = n // p if p is not None else None
        return FactorizationResult("pollard_rho", n, p, q, iterations, time.perf_counter() - start, timed_out)

    if n % 2 == 0:
        return result(2)

    # Deterministic start values for reproducibility; on failure (d == n) retry with the next c.
    for c in range(1, n):
        x = y = 2
        d = 1
        while d == 1:
            iterations += 1
            x = (x * x + c) % n
            y = (y * y + c) % n
            y = (y * y + c) % n
            d = gcd(abs(x - y), n)
            if iterations % DEADLINE_CHECK_INTERVAL == 0 and time.perf_counter() > deadline:
                return result(None, timed_out=True)
        if d != n:
            return result(min(d, n // d))
    return result(None)
