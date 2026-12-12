BLOCK_SIZE = 10


def validate_ascii(text: str) -> None:
    if not text.isascii() or not text.isprintable():
        raise ValueError("Message must contain only printable ASCII characters")


def split_into_blocks(text: str, block_size: int = BLOCK_SIZE) -> list[str]:
    return [text[i : i + block_size] for i in range(0, len(text), block_size)]


def block_to_int(block: str) -> int:
    # Each ASCII character is one base-256 digit (big-endian).
    return int.from_bytes(block.encode("ascii"), "big")


def int_to_block(number: int) -> str:
    # Printable ASCII never contains a 0x00 byte, so the length is recoverable from the number itself.
    length = (number.bit_length() + 7) // 8
    return number.to_bytes(length, "big").decode("ascii")
