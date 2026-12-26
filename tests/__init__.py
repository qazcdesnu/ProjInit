"""The tests fix the language so that the computer's language setting does not change their results.

@doc: knowledge/semantic/design/Language.md#6-두-언어가-어긋나지-않게-하는-검사
"""

import os

os.environ["PROJINIT_LANGUAGE"] = "ko"
