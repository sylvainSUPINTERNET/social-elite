import sys


def main() -> None:
    # Avoid UnicodeEncodeError on Windows when output is redirected (cp1252).
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")

    from tui.cli import app

    app()
