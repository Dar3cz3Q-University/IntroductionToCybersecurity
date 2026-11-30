from crypto import BlumBlumShub, EncryptionResult, format_bits
from experiment import ExperimentResult
from nist import SIGNIFICANCE_LEVEL, TestResult


class ConsoleReport:
    def __init__(self, bit_preview: int = 64, seed_preview: int = 12) -> None:
        self.bit_preview = bit_preview
        self.seed_preview = seed_preview

    def print_generator(self, generator: BlumBlumShub) -> None:
        self._header("BBS generator parameters")
        for name, value in (("p", generator.p), ("q", generator.q), ("n", generator.n)):
            print(f"{name} ({value.bit_length()} bits) = {value}\n")

    def print_encryption(self, result: EncryptionResult) -> None:
        self._header("Vernam cipher with BBS key")
        print(f"Plaintext:              {result.plaintext}")
        print(f"Plaintext length:       {len(result.plaintext_bits)} bits")
        print(f"Key seed:               {self._short_seed(result.seed)}")
        print(f"Plaintext (bits):       {format_bits(result.plaintext_bits, self.bit_preview)}")
        print(f"Key fragment:           {format_bits(result.key, self.bit_preview)}")
        print(f"Ciphertext fragment:    {format_bits(result.ciphertext, self.bit_preview)}")
        print(f"Decrypted text:         {result.decrypted_text}")
        print(f"Match:                  {'YES' if result.matches else 'NO'}")

    def print_experiment(self, result: ExperimentResult) -> None:
        self._header(f"NIST tests (α = {SIGNIFICANCE_LEVEL}) — p-values for each stream")
        names = result.test_names
        print(" | ".join(["No", f"{'Seed':<{self.seed_preview + 1}}", " Length", *(f"{n:^21}" for n in names)]))
        for stream in result.streams:
            cells = [
                f"{stream.index:>2}",
                self._short_seed(stream.seed),
                f"{stream.length:>7}",
                *(f"{self._format_test(r):^21}" for r in stream.test_results),
            ]
            print(" | ".join(cells))

        self._header("PASS/FAIL summary")
        print(" | ".join(["No", *(f"{n:^15}" for n in names), "   All   "]))
        for stream in result.streams:
            cells = [f"{stream.index:>2}", *(f"{self._verdict(r):^15}" for r in stream.test_results)]
            cells.append(f"{'PASS' if stream.passed_all else 'FAIL':^9}")
            print(" | ".join(cells))

        self._header("Percentage of passing streams")
        total = len(result.streams)
        for name in names:
            print(f"{name:<16} {result.pass_count(name):>2}/{total}  ({result.pass_rate(name):.1f}%)")
        passed_all = sum(stream.passed_all for stream in result.streams)
        print(f"{'All tests':<16} {passed_all:>2}/{total}  ({100 * passed_all / total:.1f}%)")

    def _short_seed(self, seed: int) -> str:
        return f"{seed:x}"[:self.seed_preview] + "…"

    @staticmethod
    def _format_test(result: TestResult) -> str:
        p_values = "/".join(f"{p:.4f}" for p in result.p_values)
        return f"{p_values} {ConsoleReport._verdict(result)}"

    @staticmethod
    def _verdict(result: TestResult) -> str:
        return "PASS" if result.passed else "FAIL"

    @staticmethod
    def _header(title: str) -> None:
        print(f"\n{'=' * 10} {title} {'=' * 10}\n")
