"""Read replay scenarios and refuse the ones that do not follow the format.

@doc: knowledge/semantic/design/Replay.md#2-시나리오-형식
"""

import tomllib
from dataclasses import dataclass, field, replace
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCENARIOS_DIR = HERE / "scenarios"
BASES_DIR = HERE / "bases"
AGENTS = ("claude", "codex", "antigravity")
DEFAULT_VARIANT = "base"
LANGUAGES = ("ko", "en")

_REQUIRED = {"title": str, "source": list, "agents": list, "prompt": str, "timeout": int, "budget": (int, float), "check": list}
_OPTIONAL = {"project": dict, "project_check": bool, "variants": dict, "as_agent": str, "read_only": bool}
_PROJECT = {"base": str, "team": bool, "setup": list, "extra_setup": list, "start_from": str, "work": list, "language": str}
_CHECK = {"name": str, "run": str}


class ScenarioError(Exception):
    """A scenario that does not follow the format.

    @doc: knowledge/semantic/design/Replay.md#2-시나리오-형식
    """


@dataclass(frozen=True)
class Check:
    """One shell command that judges the finished project.

    @doc: knowledge/semantic/design/Replay.md#2-시나리오-형식
    """

    name: str
    run: str


@dataclass(frozen=True)
class ProjectOptions:
    """How the project of a scenario is made.

    @doc: knowledge/semantic/design/Replay.md#2-시나리오-형식
    """

    base: str | None = None
    team: bool = False
    setup: tuple[str, ...] = ()
    extra_setup: tuple[str, ...] = ()
    start_from: str | None = None
    work: tuple[str, ...] = ()
    language: str = "ko"


@dataclass(frozen=True)
class Scenario:
    """One task for an agent with the checks that judge it.

    @doc: knowledge/semantic/design/Replay.md#2-시나리오-형식
    """

    folder: Path
    title: str
    source: tuple[str, ...]
    agents: tuple[str, ...]
    prompt: str
    timeout: int
    budget: float
    checks: tuple[Check, ...]
    project_check: bool = True
    project: ProjectOptions = ProjectOptions()
    variants: dict[str, ProjectOptions] = field(default_factory=dict)
    as_agent: str | None = None
    budgets: dict[str, float] = field(default_factory=dict)
    read_only: bool = False

    @property
    def name(self) -> str:
        return self.folder.name

    def options(self) -> dict[str, ProjectOptions]:
        """Return the project options of every variant that runs, by variant name."""
        return self.variants or {DEFAULT_VARIANT: self.project}

    def budget_of(self, variant: str) -> float:
        """Return the budget of one variant: its own, or the one of the scenario."""
        return self.budgets.get(variant, self.budget)

    def scripts(self, kind: str) -> list[Path]:
        """Return `<kind>.sh` and `<kind>-<name>.sh` of this scenario."""
        return sorted([*self.folder.glob(f"{kind}.sh"), *self.folder.glob(f"{kind}-*.sh")])


def _fields(where: str, table: object, required: dict, optional: dict) -> dict:
    if not isinstance(table, dict):
        raise ScenarioError(f"{where}: 표가 아님")
    unknown = sorted(set(table) - set(required) - set(optional))
    if unknown:
        raise ScenarioError(f"{where}: 모르는 키: {', '.join(unknown)}")
    missing = [key for key in required if key not in table]
    if missing:
        raise ScenarioError(f"{where}: 빠진 필드: {', '.join(missing)}")
    for key, value in table.items():
        wanted = {**required, **optional}[key]
        # bool is an int in Python, but `timeout = true` is a mistake.
        if not isinstance(value, wanted) or (isinstance(value, bool) and wanted is not bool):
            raise ScenarioError(f"{where}: 타입이 틀림: {key}")
        if isinstance(value, str) and not value.strip():
            raise ScenarioError(f"{where}: 비어 있음: {key}")
    return table


def _strings(where: str, key: str, values: list) -> tuple[str, ...]:
    if not all(isinstance(value, str) and value.strip() for value in values):
        raise ScenarioError(f"{where}: 문자열 목록이 아님: {key}")
    return tuple(values)


def _options(where: str, table: object, start: ProjectOptions) -> ProjectOptions:
    changes = dict(_fields(where, table, {}, _PROJECT))
    for key in ("setup", "extra_setup", "work"):
        if key in changes:
            changes[key] = _strings(where, key, changes[key])
    if "language" in changes and changes["language"] not in LANGUAGES:
        raise ScenarioError(f"{where}: language는 {', '.join(LANGUAGES)} 가운데서 고른다")
    if "base" in changes and not (BASES_DIR / changes["base"]).is_dir():
        raise ScenarioError(f"{where}: 없는 시작 상태: {changes['base']}")
    if "start_from" in changes and not (SCENARIOS_DIR / changes["start_from"] / "scenario.toml").is_file():
        raise ScenarioError(f"{where}: 없는 시나리오에서 시작함: {changes['start_from']}")
    options = replace(start, **changes)
    if options.base and options.start_from:
        raise ScenarioError(f"{where}: base와 start_from은 함께 쓰지 않는다")
    return options


def load_start(options: ProjectOptions) -> Scenario | None:
    """Return the scenario whose start state the options build on, or None.

    @doc: knowledge/semantic/design/Replay.md#2-시나리오-형식
    """
    if options.start_from is None:
        return None
    start = load_scenario(SCENARIOS_DIR / options.start_from)
    if start.project.start_from:
        raise ScenarioError(f"{options.start_from}: 다른 시나리오에서 시작하는 시나리오라 시작 상태로 쓸 수 없음")
    return start


def load_scenario(folder: Path) -> Scenario:
    """Read one scenario folder, or raise ScenarioError.

    @doc: knowledge/semantic/design/Replay.md#2-시나리오-형식
    """
    where = folder.name
    try:
        raw = tomllib.loads((folder / "scenario.toml").read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, tomllib.TOMLDecodeError) as error:
        raise ScenarioError(f"{where}: scenario.toml을 읽을 수 없음: {error}") from error
    table = _fields(where, raw, _REQUIRED, _OPTIONAL)
    checks = tuple(Check(**_fields(f"{where} check", item, _CHECK, {})) for item in table["check"])
    names = [check.name for check in checks]
    if not checks or len(set(names)) != len(names):
        raise ScenarioError(f"{where}: 검사가 없거나 이름이 겹침")
    agents = _strings(where, "agents", table["agents"])
    if not agents or set(agents) - set(AGENTS) or len(set(agents)) != len(agents):
        raise ScenarioError(f"{where}: agents는 {', '.join(AGENTS)} 가운데서 고른다")
    if "as_agent" in table and agents != ("claude",):
        raise ScenarioError(f"{where}: as_agent가 있으면 agents는 claude뿐이어야 함")
    if table["timeout"] <= 0 or table["budget"] <= 0:
        raise ScenarioError(f"{where}: timeout과 budget은 0보다 커야 함")
    if not (folder / "solution.sh").is_file():
        raise ScenarioError(f"{where}: solution.sh 없음")
    project = _options(f"{where} project", table.get("project", {}), ProjectOptions())
    variants, budgets = {}, {}
    for name, variant in table.get("variants", {}).items():
        inner = _fields(f"{where} variants.{name}", variant, {"project": dict}, {"budget": (int, float)})
        if inner.get("budget", 1) <= 0:
            raise ScenarioError(f"{where} variants.{name}: budget은 0보다 커야 함")
        if "budget" in inner:
            budgets[name] = float(inner["budget"])
        variants[name] = _options(f"{where} variants.{name}.project", inner["project"], project)
    return Scenario(
        folder=folder,
        title=table["title"],
        source=_strings(where, "source", table["source"]),
        agents=agents,
        prompt=table["prompt"],
        timeout=table["timeout"],
        budget=float(table["budget"]),
        checks=checks,
        project_check=table.get("project_check", True),
        project=project,
        variants=variants,
        as_agent=table.get("as_agent"),
        budgets=budgets,
        read_only=table.get("read_only", False),
    )


def load_scenarios(names: list[str] | None = None, folder: Path = SCENARIOS_DIR) -> list[Scenario]:
    """Read the named scenarios, or all of them when no name is given.

    @doc: knowledge/semantic/design/Replay.md#2-시나리오-형식
    """
    known = sorted(path.name for path in folder.iterdir() if path.is_dir()) if folder.is_dir() else []
    unknown = sorted(set(names or []) - set(known))
    if unknown:
        raise ScenarioError(f"없는 시나리오: {', '.join(unknown)} (있는 것: {', '.join(known)})")
    return [load_scenario(folder / name) for name in known if not names or name in names]
