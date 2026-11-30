from dataclasses import dataclass

from crypto import BlumBlumShub
from nist import NistTest, TestResult


@dataclass(frozen=True)
class StreamResult:
    index: int
    seed: int
    length: int
    test_results: tuple[TestResult, ...]

    @property
    def passed_all(self) -> bool:
        return all(result.passed for result in self.test_results)


@dataclass(frozen=True)
class ExperimentResult:
    test_names: tuple[str, ...]
    streams: tuple[StreamResult, ...]

    def pass_count(self, test_name: str) -> int:
        return sum(
            result.passed
            for stream in self.streams
            for result in stream.test_results
            if result.test_name == test_name
        )

    def pass_rate(self, test_name: str) -> float:
        return 100 * self.pass_count(test_name) / len(self.streams)


class RandomnessExperiment:
    def __init__(
        self,
        generator: BlumBlumShub,
        tests: list[NistTest],
        stream_count: int = 30,
        stream_length: int = 100_000,
    ) -> None:
        self.generator = generator
        self.tests = tests
        self.stream_count = stream_count
        self.stream_length = stream_length

    def run(self) -> ExperimentResult:
        streams = tuple(self._run_stream(index) for index in range(1, self.stream_count + 1))
        return ExperimentResult(tuple(test.name for test in self.tests), streams)

    def _run_stream(self, index: int) -> StreamResult:
        seed = self.generator.random_seed()
        bits = self.generator.generate(seed, self.stream_length)
        results = tuple(test.run(bits) for test in self.tests)
        return StreamResult(index, seed, len(bits), results)
