"""Allow running EE Toolkit as ``python -m ee_toolkit``."""

from .cli import main

if __name__ == "__main__":
    raise SystemExit(main())
