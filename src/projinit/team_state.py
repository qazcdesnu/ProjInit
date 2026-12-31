"""What the team hooks remember between calls, in the git folder: who is at work, what had changed when they began, and which worker an Antigravity conversation is.

@doc: knowledge/semantic/design/Checkers.md#26-세-에이전트의-팀-hook-m28-t7
"""

import hashlib
import os
import re
import shutil
import subprocess
import time
from pathlib import Path

from projinit.config import Project, Role, role_of, slot_names
from projinit.local_state import read_state, write_state
from projinit.team import EVALUATOR, lead_paths, matches

_STALE_SECONDS = 3600
_POLL_SECONDS = 0.05
_PEER = "peer-"
# @doc: knowledge/semantic/design/Checkers.md#26-세-에이전트의-팀-hook-m28-t7
SENT_BACK = "sent-back"
# @doc: knowledge/semantic/design/Checkers.md#26-세-에이전트의-팀-hook-m28-t7
REPORTED = "reported"


def _git_folder(root: Path, option: str) -> Path:
    found = subprocess.run(["git", "-C", str(root), "rev-parse", option], capture_output=True, encoding="utf-8")
    folder = Path(found.stdout.strip()) if found.returncode == 0 and found.stdout.strip() else Path(".git")
    return folder if folder.is_absolute() else root / folder


def _name(agent_id: str) -> str:
    return re.sub(r"[^A-Za-z0-9_.-]", "_", agent_id)


def team_state_dir(project: Project) -> Path:
    """Return the folder inside the git directory where the team hooks keep their state.

    @doc: knowledge/semantic/design/Checkers.md#20-blackboard
    """
    return _git_folder(project.root, "--git-dir") / "projinit" / "team"


def is_member(project: Project, event: dict) -> bool:
    """Return whether a hook event comes from a worker slot or the evaluator of a team that is on.

    @doc: knowledge/semantic/design/Checkers.md#26-세-에이전트의-팀-hook-m28-t7
    """
    team = project.config.team
    agent_type = event.get("agent_type") or ""
    return bool(team.enabled and event.get("agent_id") and (agent_type == EVALUATOR or agent_type in slot_names(team)))


def changed_files(root: Path) -> set[str] | None:
    """Return the files that differ from the last commit, both names of a renamed one, or None outside git.

    @doc: knowledge/semantic/design/Checkers.md#22-보고와-평가-검사
    """
    listed = subprocess.run(
        ["git", "-C", str(root), "status", "--porcelain", "-z", "--untracked-files=all", "--no-renames"],
        capture_output=True,
        encoding="utf-8",
        errors="replace",
    )
    return {entry[3:] for entry in listed.stdout.split("\0") if entry} if listed.returncode == 0 else None


def _digest(path: Path) -> str:
    """Return the hash of a file's content, or an empty string when there is no such file."""
    try:
        data = os.fsencode(os.readlink(path)) if path.is_symlink() else path.read_bytes()
    except OSError:
        return ""
    return hashlib.sha256(data).hexdigest()


def _running_dir(project: Project) -> Path:
    return team_state_dir(project) / "running"


def _notes_dir(project: Project, agent_id: str) -> Path:
    return team_state_dir(project) / "notes" / _name(agent_id)


def add_note(project: Project, agent_id: str, note: str) -> None:
    """Remember something about an agent until it starts work again.

    Each note is its own file, so hooks that run at the same time do not undo each other.

    @doc: knowledge/semantic/design/Checkers.md#26-세-에이전트의-팀-hook-m28-t7
    """
    folder = _notes_dir(project, agent_id)
    try:
        folder.mkdir(parents=True, exist_ok=True)
        (folder / note).touch()
    except OSError:
        pass


def has_note(project: Project, agent_id: str, note: str) -> bool:
    """Return whether add_note remembered this about an agent.

    @doc: knowledge/semantic/design/Checkers.md#26-세-에이전트의-팀-hook-m28-t7
    """
    return (_notes_dir(project, agent_id) / note).is_file()


def mark_working(project: Project, event: dict, restart: bool = False) -> None:
    """Mark the team agent of a hook event as at work, with the files that had changed by then; refresh the mark it has.

    Only a start or a tool about to run may call this: a hook that comes after the end would bring the mark back.

    @doc: knowledge/semantic/design/Checkers.md#26-세-에이전트의-팀-hook-m28-t7
    """
    if not is_member(project, event):
        return
    agent_id, agent_type = event["agent_id"], event["agent_type"]
    marker = _running_dir(project) / _name(agent_id)
    try:
        # A mark left alone for so long is from work whose end no hook saw, so its list of changed files is old.
        if not restart and _is_fresh(marker):
            os.utime(marker)
            return
    except OSError:
        pass
    shutil.rmtree(_notes_dir(project, agent_id), ignore_errors=True)
    state: dict[str, object] = {"agent_type": agent_type}
    if agent_type != EVALUATOR and (changed := changed_files(project.root)) is not None:
        state["changed"] = {path: _digest(project.root / path) for path in sorted(changed)}
    write_state(marker, state)


def refresh_mark(project: Project, event: dict) -> None:
    """Refresh the mark of the team agent of a hook event if it has one.

    @doc: knowledge/semantic/design/Checkers.md#26-세-에이전트의-팀-hook-m28-t7
    """
    if is_member(project, event):
        try:
            os.utime(_running_dir(project) / _name(event["agent_id"]))
        except OSError:
            pass


def _is_fresh(marker: Path) -> bool:
    return marker.is_file() and time.time() - marker.stat().st_mtime < _STALE_SECONDS


def _markers(project: Project) -> list[Path]:
    folder = _running_dir(project)
    if not folder.is_dir():
        return []
    found = []
    for path in sorted(folder.iterdir()):
        try:
            if path.suffix != ".tmp" and _is_fresh(path):
                found.append(path)
        except OSError:
            continue  # another hook just removed it
    return found


def running_agents(project: Project) -> list[str]:
    """Return the IDs of the team agents at work.

    @doc: knowledge/semantic/design/Checkers.md#22-보고와-평가-검사
    """
    return [path.name for path in _markers(project)]


def finish_working(project: Project, agent_id: str) -> None:
    """Remove the mark of an agent at work and tell the others at work that its slot worked beside them.

    @doc: knowledge/semantic/design/Checkers.md#26-세-에이전트의-팀-hook-m28-t7
    """
    marker = _running_dir(project) / _name(agent_id)
    slot = read_state(marker).get("agent_type")
    if isinstance(slot, str):
        for other in _markers(project):
            if other != marker:
                add_note(project, other.name, _PEER + slot)
    # The notes stay until the agent works again: one that wakes up after its report is not asked for another.
    marker.unlink(missing_ok=True)


def outside_changes(project: Project, agent_id: str, role: Role) -> list[str]:
    """Return the files changed since a worker began that lie outside its role, the lead's paths and the roles at work beside it.

    @doc: knowledge/semantic/design/Checkers.md#26-세-에이전트의-팀-hook-m28-t7
    """
    marker = _running_dir(project) / _name(agent_id)
    before = read_state(marker).get("changed")
    now = changed_files(project.root)
    if not isinstance(before, dict) or now is None:
        return []
    beside = {read_state(other).get("agent_type") for other in _markers(project) if other != marker}
    notes = _notes_dir(project, agent_id)
    if notes.is_dir():
        beside |= {note.name.removeprefix(_PEER) for note in notes.iterdir() if note.name.startswith(_PEER)}
    others = [role_of(project.config.team, slot) for slot in beside if isinstance(slot, str)]
    allowed = role.paths + lead_paths(project) + tuple(glob for other in others if other for glob in other.paths)
    found = [
        path
        for path in sorted(now | set(before))
        # git names a repository or worktree inside this one only as a folder.
        if not path.endswith("/") and not matches(path, allowed) and before.get(path) != _digest(project.root / path)
    ]
    return [path for path in found if not _made_by_projinit(project, path)] if found else []


def _made_by_projinit(project: Project, path: str) -> bool:
    """Return whether a file is just as ProjInit makes it, as after the lead changed the team spec."""
    from projinit.managed import BASE_DIR, managed_texts
    from projinit.template import TemplateError, is_team_agent

    relative = path.removeprefix(f"{BASE_DIR}/")
    try:
        text = managed_texts(project).get(relative)
        if text is None:
            # A role definition that is gone is one the team spec no longer has.
            return is_team_agent(relative) and not (project.root / path).exists()
        return (project.root / path).read_bytes() == text.encode()
    except (OSError, TemplateError):
        return False


def _conversation(root: Path, conversation: str) -> Path:
    # A worker in another worktree looks here too, so it is the folder all worktrees share.
    return _git_folder(root, "--git-common-dir") / "projinit" / "team" / "conversations" / _name(conversation)


def remember_conversation(root: Path, conversation: str, agent_type: str, lead: str) -> None:
    """Write which subagent an Antigravity conversation is, who leads it and which project it works for.

    @doc: knowledge/semantic/design/Checkers.md#26-세-에이전트의-팀-hook-m28-t7
    @doc: knowledge/semantic/design/Team.md#183-구현-m28-t7
    """
    write_state(_conversation(root, conversation), {"agent_type": agent_type, "lead": lead, "root": str(root)})


def find_conversation(root: Path, conversation: str, wait: float = 0.0) -> dict[str, str] | None:
    """Return what remember_conversation wrote of a conversation, waiting for it that many seconds, or None.

    @doc: knowledge/semantic/design/Checkers.md#26-세-에이전트의-팀-hook-m28-t7
    @doc: knowledge/semantic/design/Team.md#183-구현-m28-t7
    """
    path = _conversation(root, conversation)
    end = time.monotonic() + wait
    while True:
        record = {key: value for key, value in read_state(path).items() if isinstance(value, str) and value}
        if {"agent_type", "root"} <= record.keys():
            return record
        if time.monotonic() >= end:
            return None
        time.sleep(_POLL_SECONDS)
