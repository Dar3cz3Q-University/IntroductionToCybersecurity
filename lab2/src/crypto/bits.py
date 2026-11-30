ENCODING = "utf-8"


def text_to_bits(text: str) -> list[int]:
    return [(byte >> shift) & 1 for byte in text.encode(ENCODING) for shift in range(7, -1, -1)]


def bits_to_text(bits: list[int]) -> str:
    if len(bits) % 8:
        raise ValueError("number of bits must be a multiple of 8")
    data = bytes(
        int("".join(map(str, bits[i:i + 8])), 2) for i in range(0, len(bits), 8)
    )
    return data.decode(ENCODING)


def format_bits(bits: list[int], limit: int | None = None) -> str:
    shown = "".join(map(str, bits[:limit]))
    return shown + "…" if limit is not None and len(bits) > limit else shown
