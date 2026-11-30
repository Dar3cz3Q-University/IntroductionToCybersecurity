from pathlib import Path

from app import Lab2Application

MESSAGE_PATH = Path(__file__).resolve().parent.parent / "data" / "message.txt"


def main() -> None:
    Lab2Application(MESSAGE_PATH).run()


if __name__ == "__main__":
    main()
