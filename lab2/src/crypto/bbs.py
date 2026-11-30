import math
import secrets

from .primes import is_blum_prime, random_blum_prime


class BlumBlumShub:
    def __init__(self, p: int, q: int) -> None:
        if p == q:
            raise ValueError("p and q must be different")
        for prime in (p, q):
            if not is_blum_prime(prime):
                raise ValueError(f"{prime} is not a Blum prime")
        self.p = p
        self.q = q
        self.n = p * q

    @classmethod
    def with_random_primes(cls, prime_bits: int = 512) -> "BlumBlumShub":
        p = random_blum_prime(prime_bits)
        q = random_blum_prime(prime_bits)
        while q == p:
            q = random_blum_prime(prime_bits)
        return cls(p, q)

    def random_seed(self) -> int:
        while True:
            seed = secrets.randbelow(self.n - 2) + 2
            if math.gcd(seed, self.n) == 1:
                return seed

    def generate(self, seed: int, length: int) -> list[int]:
        if not 1 <= seed < self.n:
            raise ValueError("seed must be in range [1, n-1]")
        n = self.n
        x = seed * seed % n
        bits = []
        for _ in range(length):
            x = x * x % n
            bits.append(x & 1)
        return bits
