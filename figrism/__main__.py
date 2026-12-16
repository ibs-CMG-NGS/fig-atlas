"""``python -m figrism`` == ``figrism`` (works without installing the package)."""
import sys

from .cli import main

sys.exit(main())
