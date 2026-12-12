from rsa import KeyPair, block_to_int, decrypt, encrypt, generate_keypair, int_to_block, split_into_blocks

SMALL_KEY_BITS = 64
REPEATED_MESSAGE = "ABCDEFGHIJ" + "ABCDEFGHIJ" + "KLMNOPQRST"


def demo_message_not_less_than_n(block: str) -> None:
    """A 10-char ASCII block has up to 80 bits, so a 64-bit modulus gives m >= n."""
    key = generate_keypair(SMALL_KEY_BITS)
    m = block_to_int(block)
    c = encrypt(m, key.e, key.n)
    recovered = decrypt(c, key.d, key.n)

    print(f"=== Demo: m >= n ({SMALL_KEY_BITS}-bit key) ===")
    print(f"block       = {block!r}")
    print(f"m           = {m} ({m.bit_length()} bits)")
    print(f"n           = {key.n} ({key.bits} bits), m >= n: {m >= key.n}")
    print(f"c           = {c}")
    print(f"decrypt(c)  = {recovered}")
    print(f"m mod n     = {m % key.n}")
    print(f"decrypt(c) == m: {recovered == m}")
    print(f"decrypt(c) as bytes: {recovered.to_bytes((recovered.bit_length() + 7) // 8, 'big')!r}\n")


def demo_identical_blocks(key: KeyPair) -> None:
    print("=== Demo: identical plaintext blocks (textbook RSA, no padding) ===")
    ciphertexts = []
    for index, block in enumerate(split_into_blocks(REPEATED_MESSAGE)):
        c = encrypt(block_to_int(block), key.e, key.n)
        ciphertexts.append(c)
        print(f"[{index}] {block!r} -> c={hex(c)[:34]}...")
    print(f"c[0] == c[1]: {ciphertexts[0] == ciphertexts[1]}")
    print(f"c[0] == c[2]: {ciphertexts[0] == ciphertexts[2]}")
    print(f"decrypt(c[1]) = {int_to_block(decrypt(ciphertexts[1], key.d, key.n))!r}\n")
