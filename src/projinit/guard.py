"""The team-guard hook: keep the lead, the workers and the evaluator inside their scopes.

@doc: knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제
"""

from projinit.config import Project


def guard(project: Project, event: dict) -> str | None:
    """Return why a tool call must be blocked, or None to allow it.

    @doc: knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제
    @stub: M9-T4
    """
    raise NotImplementedError


def team_guard_main(argv: list[str] | None = None) -> int:
    """Run the team-guard hook on the JSON from stdin; return 2 to block.

    @doc: knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제
    @stub: M9-T4
    """
    raise NotImplementedError
