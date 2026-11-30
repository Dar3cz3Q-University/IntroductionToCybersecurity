from dataclasses import dataclass

from .bbs import BlumBlumShub
from .bits import bits_to_text, text_to_bits


class VernamCipher:
    def __init__(self, key: list[int]) -> None:
        self.key = key

    def encrypt(self, bits: list[int]) -> list[int]:
        return self._xor(bits)

    def decrypt(self, bits: list[int]) -> list[int]:
        return self._xor(bits)

    def _xor(self, bits: list[int]) -> list[int]:
        if len(self.key) < len(bits):
            raise ValueError("key is shorter than the message")
        return [bit ^ key_bit for bit, key_bit in zip(bits, self.key)]


@dataclass(frozen=True)
class EncryptionResult:
    plaintext: str
    plaintext_bits: list[int]
    seed: int
    key: list[int]
    ciphertext: list[int]
    decrypted_text: str

    @property
    def matches(self) -> bool:
        return self.plaintext == self.decrypted_text


class VernamBbsEncryptor:
    def __init__(self, generator: BlumBlumShub) -> None:
        self.generator = generator

    def round_trip(self, plaintext: str) -> EncryptionResult:
        plaintext_bits = text_to_bits(plaintext)
        seed = self.generator.random_seed()
        key = self.generator.generate(seed, len(plaintext_bits))
        cipher = VernamCipher(key)

        ciphertext = cipher.encrypt(plaintext_bits)
        decrypted_text = bits_to_text(cipher.decrypt(ciphertext))

        return EncryptionResult(plaintext, plaintext_bits, seed, key, ciphertext, decrypted_text)
