"""Application entry point."""

from src.core.engine import Engine


def main() -> None:
    engine = Engine()
    result = engine.run("Hello from built executable!")
    print(result)

    # Keep console open
    input("\nPress Enter to exit...")


if __name__ == "__main__":
    main()
