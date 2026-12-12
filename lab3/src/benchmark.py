import csv
from pathlib import Path

from factorization import FactorizationResult, pollard_rho, trial_division
from rsa import generate_keypair

RESULTS_PATH = Path(__file__).resolve().parent.parent / "data" / "factorization_results.csv"
KEY_SIZES = [32, 40, 48, 56, 64, 72, 80, 88, 96, 128]
MODULI_PER_SIZE = 3
TIME_LIMIT = 300.0
METHODS = [trial_division, pollard_rho]
FIELDS = ["bits", "sample", "method", "status", "seconds", "iterations", "n", "p", "q"]


def status_of(result: FactorizationResult) -> str:
    if result.success:
        return "success"
    return "timeout" if result.timed_out else "failed"


def run() -> list[dict]:
    rows = []
    # A method that timed out on every modulus of a size is not run for larger sizes (it would only time out again).
    given_up: set[str] = set()

    for bits in KEY_SIZES:
        # Both methods get exactly the same moduli.
        moduli = [generate_keypair(bits).n for _ in range(MODULI_PER_SIZE)]

        for method in METHODS:
            name = method.__name__
            if name in given_up:
                rows += [
                    {"bits": bits, "sample": i, "method": name, "status": "skipped", "n": n}
                    for i, n in enumerate(moduli)
                ]
                print(f"{bits:4} bits  {name:15} skipped (timed out on all moduli of a smaller size)")
                continue

            timeouts = 0
            for i, n in enumerate(moduli):
                result = method(n, TIME_LIMIT)
                status = status_of(result)
                timeouts += result.timed_out
                rows.append(
                    {
                        "bits": bits,
                        "sample": i,
                        "method": name,
                        "status": status,
                        "seconds": f"{result.seconds:.6f}",
                        "iterations": result.iterations,
                        "n": n,
                        "p": result.p,
                        "q": result.q,
                    }
                )
                print(
                    f"{bits:4} bits  {name:15} #{i}  {status:8} "
                    f"{result.seconds:10.4f} s  {result.iterations:>12} it"
                )
            if timeouts == MODULI_PER_SIZE:
                given_up.add(name)
    return rows


def save(rows: list[dict]) -> None:
    with RESULTS_PATH.open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    print(f"Time limit per attempt: {TIME_LIMIT:.0f} s, moduli per size: {MODULI_PER_SIZE}\n")
    rows = run()
    save(rows)
    print(f"\nSaved {len(rows)} rows to {RESULTS_PATH}")


if __name__ == "__main__":
    main()
