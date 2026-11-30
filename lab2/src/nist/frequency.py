import math

from .base import NistTest
from .special import igamc


class MonobitTest(NistTest):
    name = "Monobit"

    def _p_values(self, bits: list[int]) -> list[float]:
        n = len(bits)
        s_n = 2 * sum(bits) - n
        s_obs = abs(s_n) / math.sqrt(n)
        return [math.erfc(s_obs / math.sqrt(2))]


class BlockFrequencyTest(NistTest):
    name = "Block Frequency"

    def __init__(self, block_size: int = 1280) -> None:
        self.block_size = block_size

    def _p_values(self, bits: list[int]) -> list[float]:
        m = self.block_size
        block_count = len(bits) // m
        chi_squared = 4 * m * sum(
            (sum(bits[i * m:(i + 1) * m]) / m - 0.5) ** 2 for i in range(block_count)
        )
        return [igamc(block_count / 2, chi_squared / 2)]
