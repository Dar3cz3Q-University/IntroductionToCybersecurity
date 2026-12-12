from pathlib import Path

from demos import demo_identical_blocks, demo_message_not_less_than_n
from rsa import block_to_int, decrypt, encrypt, generate_keypair, int_to_block, split_into_blocks, validate_ascii

MESSAGE_PATH = Path(__file__).resolve().parent.parent / "data" / "message.txt"
KEY_BITS = 2048


def main() -> None:
    key = generate_keypair(KEY_BITS)
    print(f"RSA key: n has {key.bits} bits (p: {key.p.bit_length()} bits, q: {key.q.bit_length()} bits)")
    print(f"e = {key.e}")
    print(f"e*d mod phi = {key.e * key.d % key.phi}\n")

    message = MESSAGE_PATH.read_text(encoding="ascii").strip()
    validate_ascii(message)

    blocks = split_into_blocks(message)
    print(f"Message length: {len(message)} chars, {len(blocks)} blocks\n")

    plaintexts = [block_to_int(block) for block in blocks]
    ciphertexts = [encrypt(m, key.e, key.n) for m in plaintexts]
    decrypted = [int_to_block(decrypt(c, key.d, key.n)) for c in ciphertexts]

    for index, (block, m, c, result) in enumerate(zip(blocks, plaintexts, ciphertexts, decrypted)):
        status = "OK" if result == block else "MISMATCH"
        print(f"[{index:2}] {block!r:14} m={m:<26} c={hex(c)[:18]}...  -> {result!r:14} {status}")

    matches = sum(result == block for result, block in zip(decrypted, blocks))
    print(f"\nVerification: {matches}/{len(blocks)} blocks match")
    print(f"Decrypted message: {''.join(decrypted)}\n")

    demo_message_not_less_than_n(blocks[0])
    demo_identical_blocks(key)


if __name__ == "__main__":
    main()
