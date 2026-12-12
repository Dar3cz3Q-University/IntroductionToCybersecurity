# Textbook RSA (no padding). Inputs are not checked against n on purpose,
# so that the m >= n case can be demonstrated.


def encrypt(m: int, e: int, n: int) -> int:
    return pow(m, e, n)


def decrypt(c: int, d: int, n: int) -> int:
    return pow(c, d, n)
