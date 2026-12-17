"""Package entry point for running the CLI via python -m src."""

import sys

from src.cli import main

if __name__ == "__main__":
    sys.exit(main())
