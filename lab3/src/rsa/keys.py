from dataclasses import dataclass

from .primes import random_prime

DEFAULT_E = 65537


@dataclass(frozen=True)
class KeyPair:
    p: int
    q: int
    n: int
    phi: int
    e: int
    d: int

    @property
    def bits(self) -> int:
        return self.n.bit_length()


def extended_gcd(a: int, b: int) -> tuple[int, int, int]:
    """Returns (g, x, y) such that a*x + b*y = g = gcd(a, b)."""
    old_r, r = a, b
    old_x, x = 1, 0
    old_y, y = 0, 1
    while r != 0:
        quotient = old_r // r
        old_r, r = r, old_r - quotient * r
        old_x, x = x, old_x - quotient * x
        old_y, y = y, old_y - quotient * y
    return old_r, old_x, old_y


def mod_inverse(a: int, m: int) -> int:
    g, x, _ = extended_gcd(a, m)
    if g != 1:
        raise ValueError(f"{a} has no inverse modulo {m}")
    return x % m


def generate_keypair(bits: int = 2048, e: int = DEFAULT_E) -> KeyPair:
    half = bits // 2
    while True:
        p = random_prime(half)
        q = random_prime(bits - half)
        if p == q:
            continue
        phi = (p - 1) * (q - 1)
        if extended_gcd(e, phi)[0] != 1:
            continue
        n = p * q
        return KeyPair(p=p, q=q, n=n, phi=phi, e=e, d=mod_inverse(e, phi))
