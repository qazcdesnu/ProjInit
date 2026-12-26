"""The projinit command and the subcommands that the hooks of a project call.

@doc: knowledge/semantic/design/Checkers.md#1-실행-방법
"""

import sys
from collections.abc import Callable
from importlib import import_module
from pathlib import Path

from projinit import board, check_commits, check_pr_order, guard, init, memory, records, report, run_checks, session_context, team, upgrade, workflow
from projinit.config import CONFIG_FILE, ConfigError, load_config
from projinit.system import use_utf8_streams

_SUBCOMMANDS: dict[str, Callable[[list[str] | None], int]] = {
    "check": run_checks.main,
    "commit-msg": lambda args: _commit_msg(args or []),
    "commits": check_commits.main,
    "pr-order": check_pr_order.main,
    "init": init.main,
    "upgrade": upgrade.main,
    "context": session_context.main,
    "workflow": workflow.main,
    "memory": memory.main,
    "team": team.main,
    "task": records.main,
    "trace": lambda args: _lazy("trace", args),
    "tasks": lambda args: _lazy("tasks", args),
    "handoff": lambda args: _lazy("handoff", args),
    "worktree": lambda args: _lazy("worktree", args),
    "rules": lambda args: _lazy("rules", args),
    "feedback": lambda args: _lazy("feedback", args),
    "help": lambda args: _lazy("help", args),
    "status": lambda args: _lazy("status", args),
    "issue": lambda args: records.command_main("issue", args),
    "event": lambda args: records.command_main("event", args),
    "fact": lambda args: records.command_main("fact", args),
    "run": lambda args: records.command_main("run", args),
    "team-board": board.team_board_main,
    "team-guard": guard.team_guard_main,
    "team-report": report.team_report_main,
}


def _lazy(module: str, args: list[str]) -> int:
    return import_module(f"projinit.{module}").main(args)


def _use_project_language(args: list[str]) -> None:
    # The subcommand builds its --help and argument errors before it reads the settings, so read the language first.
    root = Path(".")
    for index, argument in enumerate(args):
        # Both forms argparse takes: --root <path> and --root=<path>.
        if argument == "--root" and index + 1 < len(args):
            root = Path(args[index + 1])
            break
        if argument.startswith("--root="):
            root = Path(argument.removeprefix("--root="))
            break
    if (root / CONFIG_FILE).is_file():
        try:
            load_config(root)
        except (ConfigError, OSError, UnicodeDecodeError):
            pass


def _commit_msg(args: list[str]) -> int:
    # The message exists only at this stage, so the rule change gate checks what the commit keeps here.
    message = check_commits.main(["--message-file", *args])
    return max(message, _lazy("check_rules", ["--message-file", *args]))


def main(argv: list[str] | None = None) -> int:
    """Hand the remaining arguments to the module behind the subcommand; return its exit code.

    @doc: knowledge/semantic/design/Checkers.md#1-실행-방법
    @doc: knowledge/semantic/design/Learning.md#122-이어-붙인-곳
    @doc: knowledge/semantic/design/Guide.md#32-projinit---help와-명령의-종류
    @doc: knowledge/semantic/design/Language.md#98-메시지-표
    """
    use_utf8_streams()
    arguments = sys.argv[1:] if argv is None else list(argv)
    if not arguments or arguments[0] in ("-h", "--help"):
        from projinit.help import usage

        print(usage(), end="")
        return 0
    name, rest = arguments[0], arguments[1:]
    if name not in _SUBCOMMANDS:
        from projinit.help import unknown_command

        print(unknown_command(name), end="", file=sys.stderr)
        return 2
    _use_project_language(rest)
    return _SUBCOMMANDS[name](rest)


if __name__ == "__main__":
    sys.exit(main())
