import math

from .base import NistTest
from .special import igamc


class SerialTest(NistTest):
    name = "Serial"

    def __init__(self, pattern_length: int = 5) -> None:
        self.pattern_length = pattern_length

    def _p_values(self, bits: list[int]) -> list[float]:
        n, m = len(bits), self.pattern_length
        if m >= math.floor(math.log2(n)) - 2:
            raise ValueError(f"pattern length m={m} is too large for n={n}")

        psi_m, psi_m1, psi_m2 = (self._psi_squared(bits, length) for length in (m, m - 1, m - 2))
        delta1 = psi_m - psi_m1
        delta2 = psi_m - 2 * psi_m1 + psi_m2
        return [igamc(2 ** (m - 2), delta1 / 2), igamc(2 ** (m - 3), delta2 / 2)]

    @staticmethod
    def _psi_squared(bits: list[int], length: int) -> float:
        if length <= 0:
            return 0.0
        n = len(bits)
        mask = (1 << length) - 1
        counts = [0] * (1 << length)

        extended = bits + bits[:length - 1]
        value = 0
        for bit in extended[:length - 1]:
            value = (value << 1) | bit
        for bit in extended[length - 1:]:
            value = ((value << 1) | bit) & mask
            counts[value] += 1

        return (1 << length) / n * sum(c * c for c in counts) - n
