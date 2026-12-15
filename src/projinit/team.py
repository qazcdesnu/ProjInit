"""Team settings: the scopes of the lead and the worker roles, and the team command that changes them.

@doc: knowledge/semantic/design/Checkers.md#19-팀-설정
"""

from projinit.config import Project, TeamConfig

# @doc: knowledge/semantic/design/Checkers.md#19-팀-설정
EVALUATOR = "evaluator"
# @doc: knowledge/semantic/design/Checkers.md#19-팀-설정
DEFAULT_LEAD_PATHS = ("{knowledge}/prospective/**", "{knowledge}/episodic/**", "{knowledge}/semantic/Facts.md", "{knowledge}/index.md")
# @doc: knowledge/semantic/design/Checkers.md#19-팀-설정
DEFAULT_SHARED_READ = (
    "{entry}",
    "{knowledge}/index.md",
    "{knowledge}/procedural/**",
    "{knowledge}/episodic/Board.md",
    "projinit.toml",
)


def lead_paths(project: Project) -> tuple[str, ...]:
    """Return the globs the lead writes.

    @doc: knowledge/semantic/design/Checkers.md#19-팀-설정
    @stub: M9-T2
    """
    raise NotImplementedError


def shared_read(project: Project) -> tuple[str, ...]:
    """Return the globs every worker may read.

    @doc: knowledge/semantic/design/Checkers.md#19-팀-설정
    @stub: M9-T2
    """
    raise NotImplementedError


def matches(relative: str, globs: tuple[str, ...]) -> bool:
    """Return whether a root-relative path matches one of the globs.

    @doc: knowledge/semantic/design/Checkers.md#19-팀-설정
    @stub: M9-T2
    """
    raise NotImplementedError


def unowned_files(project: Project) -> list[str]:
    """Return the tracked files no role and not the lead may write.

    @doc: knowledge/semantic/design/Checkers.md#19-팀-설정
    @stub: M9-T2
    """
    raise NotImplementedError


def render_team_section(team: TeamConfig) -> list[str]:
    """Return the TOML lines of the team table and its role tables.

    @doc: knowledge/semantic/design/Checkers.md#19-팀-설정
    @stub: M9-T2
    """
    raise NotImplementedError


def replace_team_section(text: str, team: TeamConfig) -> str:
    """Return the settings text with the team tables replaced, keeping the other tables.

    @doc: knowledge/semantic/design/Checkers.md#19-팀-설정
    @stub: M9-T2
    """
    raise NotImplementedError


def main(argv: list[str] | None = None) -> int:
    """Show the team settings or change the roles; return the exit code.

    @doc: knowledge/semantic/design/Checkers.md#19-팀-설정
    @stub: M9-T2
    """
    raise NotImplementedError
