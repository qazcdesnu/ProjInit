"""Read the project settings file that tells the checkers where things are.

@doc: knowledge/semantic/design/Checkers.md#11-설정
"""

import re
import tomllib
from dataclasses import dataclass, replace
from pathlib import Path

from projinit import lang
from projinit.lang import t

# @doc: knowledge/semantic/design/Checkers.md#11-설정
CONFIG_FILE = "projinit.toml"
# @doc: knowledge/semantic/design/Checkers.md#11-설정
INDEX_NAME = "index.md"
# @doc: knowledge/semantic/design/Checkers.md#11-설정
KNOWLEDGE_KINDS = ("procedural", "semantic", "episodic", "prospective")
# @doc: knowledge/semantic/design/Checkers.md#11-설정
DOC_KINDS = {
    "DocumentationRule.md": "procedural",
    "CodeRule.md": "procedural",
    "Traceability.md": "procedural",
    "TaskRule.md": "procedural",
    "CommitRule.md": "procedural",
    "PullRequestRule.md": "procedural",
    "MaterialRule.md": "procedural",
    "VerificationTools.md": "procedural",
    "ProductVision.md": "semantic",
    "Architecture.md": "semantic",
    "Reference.md": "semantic",
    "Facts.md": "semantic",
    "Board.md": "episodic",
    "Ongoing.md": "episodic",
    "Done.md": "episodic",
    "AutonomousRunLog.md": "episodic",
    "Roadmap.md": "prospective",
    "Issue.md": "prospective",
    "ReviewQueue.md": "prospective",
}
# @doc: knowledge/semantic/design/Checkers.md#11-설정
AGENTS = ("claude", "codex", "antigravity")
# @doc: knowledge/semantic/design/Checkers.md#11-설정
CLAUDE_ENTRY = "CLAUDE.md"
# @doc: knowledge/semantic/design/Checkers.md#11-설정
PR_UNITS = ("task", "milestone")
# @doc: knowledge/semantic/design/Checkers.md#11-설정
QUESTION_MODES = ("now", "batch")

# @doc: knowledge/semantic/design/Learning.md#141-설정과-명령
FEEDBACK_MODES = ("off", "batch", "now")

# @doc: knowledge/semantic/design/Checkers.md#11-설정
TEAM_ISOLATIONS = ("none", "worktree")

# (table, key) in the settings file -> Config field and whether it holds a list of strings (None: a boolean).
_KEYS = {
    ("projinit", "version"): ("version", False),
    ("projinit", "source"): ("source", False),
    ("projinit", "command"): ("command", False),
    ("projinit", "agents"): ("agents", True),
    ("projinit", "language"): ("language", False),
    ("paths", "knowledge"): ("knowledge", False),
    ("paths", "entry"): ("entry", False),
    ("paths", "code_roots"): ("code_roots", True),
    ("paths", "reference"): ("reference", False),
    ("paths", "legacy"): ("legacy", False),
    ("paths", "private"): ("private", False),
    ("paths", "data"): ("data", False),
    ("check", "commands"): ("check_commands", True),
    ("check", "commit_baseline"): ("commit_baseline", False),
    ("check", "reuse_passed"): ("reuse_passed", None),
    ("workflow", "pr_unit"): ("pr_unit", False),
    ("workflow", "questions"): ("questions", False),
    ("workflow", "host_branches"): ("host_branches", True),
    ("workflow", "upgrade_pr"): ("upgrade_pr", None),
    ("rules", "check_paths"): ("rule_check_paths", True),
    ("feedback", "mode"): ("feedback", False),
}
# (table, key) in the settings file -> Config field that holds a whole number of 1 or more.
_POSITIVE_KEYS = {("workflow", "stop_limit"): "stop_limit"}
_TOML_LINE_RE = re.compile(r"line (\d+)")
_ARCHIVE_RE = re.compile(r"(?:Done|Events)-M\d+\.md")


def doc_kind(name: str) -> str:
    """Return the memory kind folder of a document, given its old docs-relative path.

    @doc: knowledge/semantic/design/Checkers.md#11-설정
    """
    if name in DOC_KINDS:
        return DOC_KINDS[name]
    if _ARCHIVE_RE.fullmatch(name):
        return "episodic"
    return "semantic"


@dataclass(frozen=True)
class Role:
    """One worker role of a team: what it writes and may read besides the shared files.

    @doc: knowledge/semantic/design/Checkers.md#19-팀-설정
    @doc: knowledge/semantic/design/Checkers.md#24-작업자-칸과-팀-스펙-동기화
    """

    name: str
    description: str = ""
    paths: tuple[str, ...] = ()
    read: tuple[str, ...] = ()
    model: str = ""
    slot: str = ""


@dataclass(frozen=True)
class TeamConfig:
    """The team table of the settings; off and without roles by default.

    @doc: knowledge/semantic/design/Checkers.md#19-팀-설정
    @doc: knowledge/semantic/design/Checkers.md#24-작업자-칸과-팀-스펙-동기화
    """

    enabled: bool = False
    lead_paths: tuple[str, ...] = ()
    shared_read: tuple[str, ...] = ()
    evaluator_model: str = ""
    slots: int = 4
    roles: tuple[Role, ...] = ()
    isolation: str = "none"


def slot_names(team: TeamConfig) -> tuple[str, ...]:
    """Return the names of the worker slots, worker-1 to worker-<slots>.

    @doc: knowledge/semantic/design/Checkers.md#24-작업자-칸과-팀-스펙-동기화
    """
    return tuple(f"worker-{number}" for number in range(1, team.slots + 1))


def role_of(team: TeamConfig, agent_type: str) -> Role | None:
    """Return the role given to a worker slot, or None.

    @doc: knowledge/semantic/design/Checkers.md#24-작업자-칸과-팀-스펙-동기화
    """
    if not agent_type:
        return None
    return next((role for role in team.roles if role.slot == agent_type), None)


@dataclass(frozen=True)
class Config:
    """Settings of one project, with defaults for every key.

    @doc: knowledge/semantic/design/Checkers.md#11-설정
    @doc: knowledge/semantic/design/Learning.md#122-이어-붙인-곳
    @doc: knowledge/semantic/design/Language.md#21-설정-키
    """

    version: str = ""
    source: str = ""
    command: str = ""
    agents: tuple[str, ...] = ("claude",)
    language: str = lang.DEFAULT
    knowledge: str = "knowledge"
    entry: str = "AGENTS.md"
    code_roots: tuple[str, ...] = ("src", "tests")
    reference: str = "reference"
    legacy: str = "legacy"
    private: str = "private"
    data: str = "localdata"
    check_commands: tuple[str, ...] = ()
    commit_baseline: str = ""
    reuse_passed: bool = True
    pr_unit: str = "task"
    questions: str = "now"
    host_branches: tuple[str, ...] = ("claude/*",)
    upgrade_pr: bool = True
    stop_limit: int = 3
    orca: bool = False
    template: tuple[tuple[str, str], ...] = ()
    rule_check_paths: tuple[str, ...] = ()
    feedback: str = "off"
    team: TeamConfig = TeamConfig()

    @property
    def template_values(self) -> dict[str, str]:
        return dict(self.template)


@dataclass(frozen=True)
class Project:
    """A project to check: its root and settings, and the paths they define.

    @doc: knowledge/semantic/design/Checkers.md#11-설정
    """

    root: Path
    config: Config

    @property
    def knowledge_dir(self) -> Path:
        """The knowledge store folder.

        @doc: knowledge/semantic/design/Checkers.md#11-설정
        """
        return self.root / self.config.knowledge

    def doc_path(self, name: str) -> Path:
        """Return the path of a document by name, inside the folder of its memory kind.

        @doc: knowledge/semantic/design/Checkers.md#11-설정
        """
        if name == INDEX_NAME:
            return self.knowledge_dir / name
        return self.knowledge_dir / doc_kind(name) / name

    @property
    def entry_doc(self) -> Path:
        return self.root / self.config.entry

    @property
    def index_doc(self) -> Path:
        return self.knowledge_dir / INDEX_NAME

    @property
    def code_roots(self) -> list[Path]:
        return [self.root / code_root for code_root in self.config.code_roots]

    @property
    def reference_dir(self) -> Path:
        return self.root / self.config.reference

    @property
    def legacy_dir(self) -> Path:
        return self.root / self.config.legacy

    @property
    def entry_docs(self) -> tuple[Path, ...]:
        """The entry documents: the configured one (AGENTS.md); CLAUDE.md only imports it.

        @doc: knowledge/semantic/design/Checkers.md#11-설정
        """
        return (self.entry_doc,)

    @property
    def private_dir(self) -> Path:
        return self.root / self.config.private

    @property
    def data_dir(self) -> Path | None:
        """The data folder, where the program keeps the data it makes; kept out of git but not material. None when it is off.

        @doc: knowledge/semantic/design/Checkers.md#11-설정
        """
        name = self.config.data.strip("/")
        return self.root / name if name else None

    def in_materials(self, path: Path) -> bool:
        """Whether a path lies in the reference, legacy or private folder.

        @doc: knowledge/semantic/design/Checkers.md#11-설정
        """
        path = path.resolve()
        folders = (self.reference_dir, self.legacy_dir, self.private_dir)
        return any(path.is_relative_to(folder.resolve()) for folder in folders)

    def in_private(self, path: Path) -> bool:
        """Whether a path is the private folder or lies in it.

        @doc: knowledge/semantic/design/Checkers.md#11-설정
        """
        return path.resolve().is_relative_to(self.private_dir.resolve())


class ConfigError(Exception):
    """A settings file that cannot be read or holds wrong keys or values.

    @doc: knowledge/semantic/design/Checkers.md#11-설정
    """

    def __init__(self, message: str, line: int = 1) -> None:
        super().__init__(message)
        self.line = line


def settings_keys() -> tuple[str, ...]:
    """Return every key the settings file may hold, as dotted names, in the order the reader knows them.

    The keys come from the same tables load_config reads with, so a key it starts to read is listed here too.
    The free tables are left out: the keys of `[template]` and the fields of each role under `team.roles`.

    @doc: knowledge/semantic/design/Checkers.md#11-설정
    @doc: knowledge/semantic/design/Guide.md#7-빠진-도움말-검사
    """
    keys = [f"{table}.{key}" for table, key in (*_KEYS, *_POSITIVE_KEYS)]
    keys += [f"team.{key}" for key in (*_TEAM_OWN_KEYS, *_TEAM_KEYS)]
    keys += [f"integrations.{name}.{key}" for name, names in _INTEGRATION_KEYS.items() for key in names]
    return tuple(keys)


def load_config(root: Path) -> Config:
    """Read the settings file of a project, or return the defaults when there is none.

    The language of a settings file that was read becomes the current language.

    @doc: knowledge/semantic/design/Checkers.md#11-설정
    @doc: knowledge/semantic/design/Language.md#23-지금-언어
    """
    path = root / CONFIG_FILE
    if not path.is_file():
        return Config()
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as error:
        match = _TOML_LINE_RE.search(str(error))
        raise ConfigError(t("TOML 형식 오류: {error}", error=error), int(match.group(1)) if match else 1) from error
    values: dict[str, object] = {}
    for table, entries in data.items():
        if not isinstance(entries, dict):
            raise ConfigError(t("모르는 키: {table}", table=table))
        if table == "team":
            values["team"] = _load_team(entries)
            continue
        if table == "integrations":
            values["orca"] = _load_integrations(entries)
            continue
        if table == "template":
            values["template"] = tuple((key, _checked(f"template.{key}", value, False)) for key, value in entries.items())
            continue
        for key, value in entries.items():
            if (table, key) == ("paths", "docs"):
                raise ConfigError(t("paths.docs는 paths.knowledge로 바뀜: upgrade로 지식 저장소로 옮긴다"))
            if (table, key) in _POSITIVE_KEYS:
                values[_POSITIVE_KEYS[(table, key)]] = _positive(f"{table}.{key}", value)
                continue
            if (table, key) not in _KEYS:
                raise ConfigError(t("모르는 키: {table}.{key}", table=table, key=key))
            name, is_list = _KEYS[(table, key)]
            values[name] = _checked(f"{table}.{key}", value, is_list)
    unknown = [agent for agent in values.get("agents", ()) if agent not in AGENTS]
    if unknown:
        raise ConfigError(t("모르는 에이전트: {unknown} ({agents} 중에서 고른다)", unknown=', '.join(unknown), agents=', '.join(AGENTS)))
    language = values.get("language", lang.DEFAULT)
    if language not in lang.LANGUAGES:
        raise ConfigError(t("모르는 언어: {language} ({languages} 중에서 고른다)", language=language, languages=', '.join(lang.LANGUAGES)))
    pr_unit = values.get("pr_unit", "task")
    if pr_unit not in PR_UNITS:
        raise ConfigError(t("모르는 PR 단위: {pr_unit} ({pr_units} 중에서 고른다)", pr_unit=pr_unit, pr_units=', '.join(PR_UNITS)))
    questions = values.get("questions", "now")
    if questions not in QUESTION_MODES:
        raise ConfigError(t("모르는 질문 시점: {questions} ({question_modes} 중에서 고른다)", questions=questions, question_modes=', '.join(QUESTION_MODES)))
    feedback = values.get("feedback", "off")
    if feedback not in FEEDBACK_MODES:
        raise ConfigError(t("모르는 개선 보고 모드: {feedback} ({feedback_modes} 중에서 고른다)", feedback=feedback, feedback_modes=', '.join(FEEDBACK_MODES)))
    team = values.get("team")
    if isinstance(team, TeamConfig) and team.enabled and "claude" not in values.get("agents", ("claude",)):
        raise ConfigError(t("팀은 Claude Code에서만 쓴다: projinit.agents에 claude가 있어야 함"))
    lang.use(language)
    return Config(**values)


# Keys of the team table that _load_team reads itself; the rest of the table is _TEAM_KEYS.
_TEAM_OWN_KEYS = ("enabled", "roles", "slots", "isolation")
_TEAM_KEYS = {"lead_paths": True, "shared_read": True, "evaluator_model": False}
# Integration -> its keys, all booleans.
_INTEGRATION_KEYS = {"orca": ("enabled",)}
_ROLE_KEYS = {"description": False, "paths": True, "read": True, "model": False, "slot": False}
_SLOT_RE = re.compile(r"worker-[0-9]+")
_ROLE_NAME_RE = re.compile(r"[a-z0-9][a-z0-9-]*")


def _positive(key: str, value: object) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        raise ConfigError(t("{key}는 1 이상의 정수여야 함", key=key))
    return value


def _load_integrations(entries: dict) -> bool:
    unknown = sorted(set(entries) - set(_INTEGRATION_KEYS))
    if unknown:
        raise ConfigError(t("모르는 키: integrations.{unknown}", unknown=unknown[0]))
    orca = entries.get("orca", {})
    if not isinstance(orca, dict):
        raise ConfigError(t("integrations.orca는 표여야 함"))
    unknown = sorted(set(orca) - set(_INTEGRATION_KEYS["orca"]))
    if unknown:
        raise ConfigError(t("모르는 키: integrations.orca.{unknown}", unknown=unknown[0]))
    enabled = orca.get("enabled", False)
    if not isinstance(enabled, bool):
        raise ConfigError(t("integrations.orca.enabled는 true나 false여야 함"))
    return enabled


def _load_team(entries: dict) -> TeamConfig:
    values: dict[str, object] = {}
    roles: list[Role] = []
    for key, value in entries.items():
        if key not in _TEAM_OWN_KEYS and key not in _TEAM_KEYS:
            raise ConfigError(t("모르는 키: team.{key}", key=key))
        if key == "enabled":
            if not isinstance(value, bool):
                raise ConfigError(t("team.enabled는 true나 false여야 함"))
            values["enabled"] = value
        elif key == "roles":
            if not isinstance(value, dict):
                raise ConfigError(t("team.roles는 역할 표여야 함"))
            roles = [_load_role(name, fields) for name, fields in value.items()]
        elif key == "slots":
            values["slots"] = _positive("team.slots", value)
        elif key == "isolation":
            if value not in TEAM_ISOLATIONS:
                raise ConfigError(t("모르는 팀 격리 방식: {value} ({team_isolations} 중에서 고른다)", value=value, team_isolations=', '.join(TEAM_ISOLATIONS)))
            values["isolation"] = value
        else:
            values[key] = _checked(f"team.{key}", value, _TEAM_KEYS[key])
    team = TeamConfig(**values)
    return replace(team, roles=_assign_slots(team, roles))


def _assign_slots(team: TeamConfig, roles: list[Role]) -> tuple[Role, ...]:
    names = slot_names(team)
    used: set[str] = set()
    for role in roles:
        if not role.slot:
            continue
        if role.slot not in names:
            raise ConfigError(t("역할 {name}의 slot {slot}은 작업자 칸({first} ~ {last})이 아님", name=role.name, slot=role.slot, first=names[0], last=names[-1]))
        if role.slot in used:
            raise ConfigError(t("작업자 칸 {slot}을 두 역할이 씀", slot=role.slot))
        used.add(role.slot)
    free = [name for name in names if name not in used]
    if sum(1 for role in roles if not role.slot) > len(free):
        raise ConfigError(t("역할 {count}개가 작업자 칸 {slots}개보다 많음. team.slots를 늘린다", count=len(roles), slots=len(names)))
    assigned = []
    for role in roles:
        if not role.slot:
            role = replace(role, slot=free.pop(0))
        assigned.append(role)
    return tuple(assigned)


def _load_role(name: str, fields: object) -> Role:
    if not _ROLE_NAME_RE.fullmatch(name):
        raise ConfigError(t("역할 이름 형식 오류: {name} (영문 소문자·숫자·-)", name=name))
    if name == "evaluator":
        raise ConfigError(t("evaluator는 평가자의 고정 이름이라 역할 이름으로 쓸 수 없음"))
    if _SLOT_RE.fullmatch(name):
        raise ConfigError(t("{name}은 작업자 칸의 이름이라 역할 이름으로 쓸 수 없음", name=name))
    if not isinstance(fields, dict):
        raise ConfigError(t("team.roles.{name}는 표여야 함", name=name))
    values: dict[str, object] = {}
    for key, value in fields.items():
        if key not in _ROLE_KEYS:
            raise ConfigError(t("모르는 키: team.roles.{name}.{key}", name=name, key=key))
        values[key] = _checked(f"team.roles.{name}.{key}", value, _ROLE_KEYS[key])
    if not values.get("paths"):
        raise ConfigError(t("역할 {name}의 paths가 비었음", name=name))
    return Role(name, **values)


def _checked(key: str, value: object, is_list: bool | None) -> object:
    if is_list is None:
        if not isinstance(value, bool):
            raise ConfigError(t("{key}는 true나 false여야 함", key=key))
        return value
    if is_list:
        if not isinstance(value, list) or not all(isinstance(item, str) for item in value):
            raise ConfigError(t("{key}는 문자열 목록이어야 함", key=key))
        return tuple(value)
    if not isinstance(value, str):
        raise ConfigError(t("{key}는 문자열이어야 함", key=key))
    return value


def load_project(root: Path) -> Project:
    """Return the project at a root with its settings.

    @doc: knowledge/semantic/design/Checkers.md#11-설정
    """
    root = root.resolve()
    return Project(root, load_config(root))


def report_config_error(error: ConfigError) -> int:
    """Print a settings error as a problem line and return the exit code.

    @doc: knowledge/semantic/design/Checkers.md#11-설정
    """
    print(t("{config}:{line}: 설정 오류: {error}", config=CONFIG_FILE, line=error.line, error=error))
    return 1
