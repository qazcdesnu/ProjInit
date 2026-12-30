"""The tests fix the language so that the computer's language setting does not change their results.

@doc: knowledge/semantic/design/Language.md#6-두-언어가-어긋나지-않게-하는-검사
"""

import os

os.environ["PROJINIT_LANGUAGE"] = "ko"

# The agent running the tests (Claude Code sets CLAUDECODE) must not change what the commands print (I78).
for _name in ("CLAUDECODE", "CODEX_THREAD_ID", "ANTIGRAVITY_AGENT", "ANTIGRAVITY_CONVERSATION_ID"):
    os.environ.pop(_name, None)
