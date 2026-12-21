"""Run the cost metrics as `python -m tests.metrics`.

@doc: knowledge/semantic/design/Metrics.md#21-구현
"""

import sys

from tests.metrics.measure import main

if __name__ == "__main__":
    sys.exit(main())
