from Crypto.Util.number import getPrime, isPrime


def is_blum_prime(candidate: int) -> bool:
    return candidate % 4 == 3 and isPrime(candidate)


def random_blum_prime(bits: int) -> int:
    while True:
        candidate = getPrime(bits)
        if candidate % 4 == 3:
            return candidate
