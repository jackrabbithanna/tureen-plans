"""WP-200: the small process's entry, as a launcher's `search-provider` branch would be: its first line is the
process's first mark."""
import time
STARTED = time.monotonic()
import os  # noqa: E402
import sys  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import small_provider  # noqa: E402

small_provider.main(STARTED)
