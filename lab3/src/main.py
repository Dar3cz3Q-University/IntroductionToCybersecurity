from pathlib import Path

from rsa import block_to_int, int_to_block, split_into_blocks, validate_ascii

MESSAGE_PATH = Path(__file__).resolve().parent.parent / "data" / "message.txt"


def main() -> None:
    message = MESSAGE_PATH.read_text(encoding="ascii").strip()
    validate_ascii(message)

    blocks = split_into_blocks(message)
    print(f"Message length: {len(message)} chars, {len(blocks)} blocks\n")

    for index, block in enumerate(blocks):
        number = block_to_int(block)
        assert int_to_block(number) == block
        print(f"[{index:2}] {block!r:14} -> {number}")


if __name__ == "__main__":
    main()
