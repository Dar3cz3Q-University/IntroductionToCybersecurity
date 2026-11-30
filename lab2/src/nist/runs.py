import math
from itertools import groupby

from .base import NistTest
from .special import igamc


class RunsTest(NistTest):
    name = "Runs"

    def _p_values(self, bits: list[int]) -> list[float]:
        n = len(bits)
        pi = sum(bits) / n
        if abs(pi - 0.5) >= 2 / math.sqrt(n):
            return [0.0]  # prerequisite (Monobit test) not met

        v_obs = 1 + sum(bits[k] != bits[k + 1] for k in range(n - 1))
        numerator = abs(v_obs - 2 * n * pi * (1 - pi))
        denominator = 2 * math.sqrt(2 * n) * pi * (1 - pi)
        return [math.erfc(numerator / denominator)]


# (minimum n, M, lowest v class, class probabilities) — NIST SP 800-22, 2.4.4 and 3.4
_LONGEST_RUN_PARAMETERS = (
    (750_000, 10_000, 10, (0.0882, 0.2092, 0.2483, 0.1933, 0.1208, 0.0675, 0.0727)),
    (6_272, 128, 4, (0.1174, 0.2430, 0.2493, 0.1752, 0.1027, 0.1124)),
    (128, 8, 1, (0.2148, 0.3672, 0.2305, 0.1875)),
)


class LongestRunOfOnesTest(NistTest):
    name = "Longest Run"

    def _p_values(self, bits: list[int]) -> list[float]:
        n = len(bits)
        m, min_class, probabilities = self._parameters_for(n)
        k = len(probabilities) - 1
        block_count = n // m

        frequencies = [0] * (k + 1)
        for i in range(block_count):
            longest = self._longest_run_of_ones(bits[i * m:(i + 1) * m])
            frequencies[min(max(longest - min_class, 0), k)] += 1

        chi_squared = sum(
            (v - block_count * pi) ** 2 / (block_count * pi)
            for v, pi in zip(frequencies, probabilities)
        )
        return [igamc(k / 2, chi_squared / 2)]

    @staticmethod
    def _parameters_for(n: int) -> tuple[int, int, tuple[float, ...]]:
        for min_length, m, min_class, probabilities in _LONGEST_RUN_PARAMETERS:
            if n >= min_length:
                return m, min_class, probabilities
        raise ValueError("test requires at least 128 bits")

    @staticmethod
    def _longest_run_of_ones(block: list[int]) -> int:
        return max((len(list(run)) for bit, run in groupby(block) if bit), default=0)
