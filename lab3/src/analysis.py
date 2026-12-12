import csv
from collections import defaultdict

import matplotlib.pyplot as plt
import numpy as np

from benchmark import RESULTS_PATH, TIME_LIMIT

DATA_DIR = RESULTS_PATH.parent
TIME_PLOT_PATH = DATA_DIR / "factorization_time.png"
FIT_PLOT_PATH = DATA_DIR / "curve_fit.png"
EXTRAPOLATION_BITS = [96, 128, 256, 2048, 3072, 4096]
SECONDS_PER_YEAR = 365.25 * 24 * 3600


def load_results() -> list[dict]:
    with RESULTS_PATH.open() as file:
        return list(csv.DictReader(file))


def summarize(rows: list[dict]) -> dict[str, dict[int, dict]]:
    """Per method and key size: number of attempts/successes, mean time and iterations of the successful ones."""
    grouped: dict[str, dict[int, list[dict]]] = defaultdict(lambda: defaultdict(list))
    for row in rows:
        grouped[row["method"]][int(row["bits"])].append(row)

    summary: dict[str, dict[int, dict]] = {}
    for method, by_bits in grouped.items():
        summary[method] = {}
        for bits, attempts in sorted(by_bits.items()):
            ok = [row for row in attempts if row["status"] == "success"]
            summary[method][bits] = {
                "attempts": len(attempts),
                "successes": len(ok),
                "statuses": sorted({row["status"] for row in attempts}),
                "mean_seconds": np.mean([float(row["seconds"]) for row in ok]) if ok else None,
                "mean_iterations": np.mean([int(row["iterations"]) for row in ok]) if ok else None,
            }
    return summary


def fully_solved(stats: dict[int, dict]) -> tuple[np.ndarray, np.ndarray]:
    """Key sizes where every attempt succeeded; a mean over only the fast successes would be biased."""
    points = [(bits, s["mean_seconds"]) for bits, s in stats.items() if s["successes"] == s["attempts"]]
    bits, seconds = zip(*points)
    return np.array(bits, dtype=float), np.array(seconds)


def pick_more_efficient(summary: dict[str, dict[int, dict]]) -> str:
    """More fully solved key sizes wins; on a tie, lower total time on those sizes."""
    def score(method: str) -> tuple[int, float]:
        bits, seconds = fully_solved(summary[method])
        return len(bits), -seconds.sum()

    return max(summary, key=score)


def r_squared(actual: np.ndarray, predicted: np.ndarray) -> float:
    ss_res = np.sum((actual - predicted) ** 2)
    ss_tot = np.sum((actual - actual.mean()) ** 2)
    return 1 - ss_res / ss_tot


def fit_models(bits: np.ndarray, seconds: np.ndarray) -> dict[str, dict]:
    """Fits t(b) for b = key size in bits. Power and exponential are fitted as straight lines in log space."""
    log_t = np.log(seconds)

    a, c = np.polyfit(bits, seconds, 1)
    linear = lambda b, a=a, c=c: a * b + c

    k, log_a = np.polyfit(np.log(bits), log_t, 1)
    power = lambda b, k=k, log_a=log_a: np.exp(log_a) * b**k

    r, log_a2 = np.polyfit(bits, log_t, 1)
    exponential = lambda b, r=r, log_a2=log_a2: np.exp(log_a2 + r * b)

    models = {
        "linear": (linear, f"t = {a:.3e}*b + {c:.3e}"),
        "power": (power, f"t = {np.exp(log_a):.3e} * b^{k:.2f}"),
        "exponential": (exponential, f"t = {np.exp(log_a2):.3e} * e^({r:.4f}*b)  (x2 every {np.log(2) / r:.2f} bits)"),
    }

    fits = {}
    for name, (func, formula) in models.items():
        predicted = func(bits)
        # Times span several orders of magnitude, so R^2 in log space is the main criterion;
        # a linear fit can predict t <= 0, for which log is undefined.
        log_r2 = r_squared(log_t, np.log(predicted)) if np.all(predicted > 0) else float("nan")
        fits[name] = {"func": func, "formula": formula, "r2": r_squared(seconds, predicted), "log_r2": log_r2}
    return fits


def format_duration(seconds: float) -> str:
    if seconds < 1:
        return f"{seconds * 1000:.3f} ms"
    if seconds < SECONDS_PER_YEAR:
        return f"{seconds:.3e} s"
    return f"{seconds:.3e} s (~{seconds / SECONDS_PER_YEAR:.3e} years)"


def print_summary(summary: dict[str, dict[int, dict]]) -> None:
    print("=== Results per key size ===")
    print(f"{'method':15} {'bits':>4} {'solved':>7} {'mean time':>14} {'mean iterations':>16}  statuses")
    for method, by_bits in summary.items():
        for bits, s in by_bits.items():
            time = format_duration(s["mean_seconds"]) if s["mean_seconds"] is not None else "-"
            iterations = f"{s['mean_iterations']:.0f}" if s["mean_iterations"] is not None else "-"
            solved = f"{s['successes']}/{s['attempts']}"
            print(f"{method:15} {bits:>4} {solved:>7} {time:>14} {iterations:>16}  {','.join(s['statuses'])}")
    print()


def print_fits(method: str, fits: dict[str, dict], best: str) -> None:
    print(f"=== Curve fitting for {method} ===")
    for name, fit in fits.items():
        print(f"{name:12} R2 = {fit['r2']:.4f}   R2(log t) = {fit['log_r2']:.4f}   {fit['formula']}")
    print(f"Best fit (highest R2 in log space): {best}\n")


def print_extrapolation(fits: dict[str, dict], best: str) -> None:
    print("=== Extrapolated factorization time ===")
    print(f"{'bits':>5}  " + "  ".join(f"{name:>36}" for name in fits))
    for bits in EXTRAPOLATION_BITS:
        cells = []
        for name, fit in fits.items():
            with np.errstate(over="ignore"):
                value = float(fit["func"](float(bits)))
            text = format_duration(value) if value > 0 and np.isfinite(value) else ("> 1.8e+308 s (float overflow)" if value > 0 else "<= 0")
            cells.append(f"{text + (' *' if name == best else ''):>36}")
        print(f"{bits:>5}  " + "  ".join(cells))
    print("(* = best fit)\n")


def plot_times(rows: list[dict], summary: dict[str, dict[int, dict]]) -> None:
    fig, ax = plt.subplots(figsize=(8, 5))
    for method, by_bits in summary.items():
        ok = [row for row in rows if row["method"] == method and row["status"] == "success"]
        timeouts = [row for row in rows if row["method"] == method and row["status"] == "timeout"]
        (line,) = ax.plot(
            [b for b, s in by_bits.items() if s["mean_seconds"] is not None],
            [s["mean_seconds"] for s in by_bits.values() if s["mean_seconds"] is not None],
            marker="o",
            label=f"{method} (mean of successes)",
        )
        ax.scatter([int(r["bits"]) for r in ok], [float(r["seconds"]) for r in ok], color=line.get_color(), alpha=0.3, s=15)
        if timeouts:
            ax.scatter(
                [int(r["bits"]) for r in timeouts],
                [TIME_LIMIT] * len(timeouts),
                color=line.get_color(),
                marker="x",
                s=60,
                label=f"{method} timeout (not a real time)",
            )
    ax.axhline(TIME_LIMIT, color="gray", linestyle="--", linewidth=1, label=f"time limit ({TIME_LIMIT:.0f} s)")
    ax.set_yscale("log")
    ax.set_xlabel("key size (bits)")
    ax.set_ylabel("factorization time (s)")
    ax.set_title("RSA modulus factorization time vs key size")
    ax.grid(True, which="both", alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(TIME_PLOT_PATH, dpi=150)
    plt.close(fig)


def plot_fits(method: str, bits: np.ndarray, seconds: np.ndarray, fits: dict[str, dict]) -> None:
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.scatter(bits, seconds, color="black", zorder=3, label=f"{method} (measured mean)")
    xs = np.linspace(bits.min(), 128, 300)
    for name, fit in fits.items():
        ys = fit["func"](xs)
        mask = ys > 0
        log_r2 = "n/a (t <= 0)" if np.isnan(fit["log_r2"]) else f"{fit['log_r2']:.3f}"
        ax.plot(xs[mask], ys[mask], label=f"{name} (R2 = {fit['r2']:.3f}, R2 log = {log_r2})")
    ax.axvline(bits.max(), color="gray", linestyle=":", linewidth=1, label="end of measured data")
    ax.set_yscale("log")
    ax.set_xlabel("key size (bits)")
    ax.set_ylabel("factorization time (s)")
    ax.set_title(f"Curve fitting and extrapolation: {method}")
    ax.grid(True, which="both", alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(FIT_PLOT_PATH, dpi=150)
    plt.close(fig)


def main() -> None:
    rows = load_results()
    summary = summarize(rows)
    print_summary(summary)
    plot_times(rows, summary)

    method = pick_more_efficient(summary)
    bits, seconds = fully_solved(summary[method])
    fits = fit_models(bits, seconds)
    best = max(fits, key=lambda name: np.nan_to_num(fits[name]["log_r2"], nan=-np.inf))
    print_fits(method, fits, best)
    print_extrapolation(fits, best)
    plot_fits(method, bits, seconds, fits)

    print(f"Saved plots: {TIME_PLOT_PATH.name}, {FIT_PLOT_PATH.name}")


if __name__ == "__main__":
    main()
