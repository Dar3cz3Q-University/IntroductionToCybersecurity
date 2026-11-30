from pathlib import Path

from crypto import BlumBlumShub, VernamBbsEncryptor
from experiment import RandomnessExperiment
from nist import BlockFrequencyTest, LongestRunOfOnesTest, MonobitTest, RunsTest, SerialTest
from report import ConsoleReport


class Lab2Application:
    def __init__(
        self,
        message_path: Path,
        prime_bits: int = 512,
        stream_count: int = 30,
        stream_length: int = 100_000,
    ) -> None:
        self.message_path = message_path
        self.generator = BlumBlumShub.with_random_primes(prime_bits)
        self.encryptor = VernamBbsEncryptor(self.generator)

        # TODO: Check how this works
        self.experiment = RandomnessExperiment(
            self.generator,
            tests=[MonobitTest(), BlockFrequencyTest(), RunsTest(), LongestRunOfOnesTest(), SerialTest()],
            stream_count=stream_count,
            stream_length=stream_length,
        )

        # TODO: Check
        self.report = ConsoleReport()

    def run(self) -> None:
        self.report.print_generator(self.generator)

        plaintext = self.message_path.read_text(encoding="utf-8").strip()
        self.report.print_encryption(self.encryptor.round_trip(plaintext))

        self.report.print_experiment(self.experiment.run())
