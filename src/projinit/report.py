"""The team-report hook: check worker reports and evaluations, and track the agents at work.

@doc: knowledge/semantic/design/Checkers.md#22-보고와-평가-검사
"""

from projinit.config import Project, Role


def parse_section(text: str, title: str) -> dict[str, str] | None:
    """Return the fields of the last section with this title, or None.

    @doc: knowledge/semantic/design/Checkers.md#22-보고와-평가-검사
    @stub: M9-T5
    """
    raise NotImplementedError


def check_worker_report(project: Project, role: Role, text: str) -> list[str]:
    """Return the problems of a worker report.

    @doc: knowledge/semantic/design/Checkers.md#22-보고와-평가-검사
    @stub: M9-T5
    """
    raise NotImplementedError


def check_evaluation(project: Project, text: str) -> list[str]:
    """Return the problems of an evaluation.

    @doc: knowledge/semantic/design/Checkers.md#22-보고와-평가-검사
    @stub: M9-T5
    """
    raise NotImplementedError


def last_message(event: dict) -> str:
    """Return the last answer of the agent that is stopping.

    @doc: knowledge/semantic/design/Checkers.md#22-보고와-평가-검사
    @stub: M9-T5
    """
    raise NotImplementedError


def running_agents(project: Project) -> list[str]:
    """Return the IDs of the team agents at work.

    @doc: knowledge/semantic/design/Checkers.md#22-보고와-평가-검사
    @stub: M9-T5
    """
    raise NotImplementedError


def team_report_main(argv: list[str] | None = None) -> int:
    """Run the team-report hook on the JSON from stdin; return 2 to send the agent back.

    @doc: knowledge/semantic/design/Checkers.md#22-보고와-평가-검사
    @stub: M9-T5
    """
    raise NotImplementedError
