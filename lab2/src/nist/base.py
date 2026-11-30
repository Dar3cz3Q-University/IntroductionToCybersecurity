from abc import ABC, abstractmethod
from dataclasses import dataclass

SIGNIFICANCE_LEVEL = 0.01


@dataclass(frozen=True)
class TestResult:
    test_name: str
    p_values: tuple[float, ...]

    @property
    def passed(self) -> bool:
        return all(p >= SIGNIFICANCE_LEVEL for p in self.p_values)


class NistTest(ABC):
    name: str

    def run(self, bits: list[int]) -> TestResult:
        return TestResult(self.name, tuple(self._p_values(bits)))

    @abstractmethod
    def _p_values(self, bits: list[int]) -> list[float]:
        ...
