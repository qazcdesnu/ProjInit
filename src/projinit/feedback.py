"""The projinit feedback command: improvement reports to ProjInit, drafted locally and sent only with the user's approval.

@doc: knowledge/semantic/design/Learning.md#6-동의형-개선-보고
@doc: knowledge/semantic/design/Learning.md#14-구현-m19-t4
"""

import argparse
import json
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass, field, replace
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import quote, urlencode, urlsplit

from projinit.config import CONFIG_FILE, FEEDBACK_MODES, ConfigError, Project, load_project, report_config_error
from projinit import lang
from projinit.lang import fill, t, words
from projinit.signals import KEEP_DAYS, REPEAT, local_folder, read_signals

# @doc: knowledge/semantic/design/Learning.md#141-설정과-명령
FEEDBACK_REPO = "qazcdesnu/ProjInit"
# @doc: knowledge/semantic/design/Learning.md#142-초안-거리
FEEDBACK_KINDS = ("check-fail", "upgrade-fix", "stop-limit")
# @doc: knowledge/semantic/design/Learning.md#143-초안-파일
FIELDS = ("version", "symptom", "reproduce", "expected", "proposal", "evidence")
# @doc: knowledge/semantic/design/Learning.md#143-초안-파일
REQUIRED_FIELDS = ("version", "symptom")

_TITLE = "title"
_FOLDER = "feedback"
_NAME_RE = re.compile(r"F(\d+)\.md")
_ID_RE = re.compile(r"F(\d+)")
_FIELD_MARK_RE = re.compile(r"^<!-- field: ([a-z]+) -->$")
_EMPTY = "_No response_"
# The issue form of each language in the ProjInit repository; the field ids are the same in both.
_ISSUE_FORMS = {"ko": "feedback.yml", "en": "feedback-en.yml"}
_EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_KEY_PREFIXES = (
    "ghp_", "gho_", "ghu_", "ghs_", "ghr_", "github_pat_", "glpat-", "sk-", "sk_live_", "sk_test_", "rk_live_",
    "xoxa-", "xoxb-", "xoxp-", "xoxs-", "xapp-",
)
_KEY_RE = re.compile(
    rf"(?<![A-Za-z0-9])(?:(?:{'|'.join(re.escape(prefix) for prefix in _KEY_PREFIXES)})[A-Za-z0-9_-]+"
    r"|AKIA[A-Z0-9]{8,}|AIza[A-Za-z0-9_-]{10,})"
    r"|(?<![0-9A-Fa-f])[0-9A-Fa-f]{33,}(?![0-9A-Fa-f])"
)
_BASE64_RE = re.compile(r"(?<![A-Za-z0-9+/=_-])[A-Za-z0-9+/_-]{33,}={0,2}(?![A-Za-z0-9+/=_-])")
_ABSOLUTE_RE = re.compile(
    r"(?:(?<![\w.~-])(?:/Users/|/home/|/root/|/private/|/var/|/tmp/|/Volumes/|/opt/|/mnt/|/srv/|/data/|~/)"
    r"|(?<![A-Za-z])[A-Za-z]:[\\/]|\$\{?HOME\b\}?|%USERPROFILE%|(?<!\\)\\\\[^\\\s]+\\)\S*",
    re.IGNORECASE,
)
_UNSAFE_LINE_RE = re.compile(r"^(?:\\|<!-- field:)")
_PLACEHOLDER_RE = re.compile(r"<[^>]*>")
_WORD_RE = re.compile(r"[\w#.-]{2,}")
_SEARCH_WORDS = 5
_COMMON_RULES = "knowledge/procedural/"


@dataclass(frozen=True)
class FeedbackCandidate:
    """A signal or event that points at ProjInit itself and may become an improvement report.

    @doc: knowledge/semantic/design/Learning.md#142-초안-거리
    """

    kind: str
    key: str
    count: int
    detail: str


@dataclass(frozen=True)
class Draft:
    """One improvement report draft in the clone's git folder.

    @doc: knowledge/semantic/design/Learning.md#143-초안-파일
    """

    id: str
    path: Path
    state: str
    kind: str
    key: str
    count: int
    fields: dict[str, str] = field(default_factory=dict)

    @property
    def open(self) -> bool:
        return self.state in (words().feedback_draft, words().feedback_link)

    @property
    def title(self) -> str:
        return words().feedback_title_prefix + _bare_title(self.fields.get(_TITLE, ""))


def _bare_title(text: str) -> str:
    # An agent may write the prefix into the title field itself; it must not end up twice in the issue title.
    text = text.strip()
    prefix = words().feedback_title_prefix.strip()
    while text.startswith(prefix):
        text = text.removeprefix(prefix).strip()
    return text


class FeedbackError(Exception):
    """A feedback command that cannot go on.

    @doc: knowledge/semantic/design/Learning.md#141-설정과-명령
    """


def run_command(args: list[str], stdin: str = "") -> subprocess.CompletedProcess[str]:
    """Run an outside command (gh, git); the one place tests swap to keep gh and the network out.

    @doc: knowledge/semantic/design/Learning.md#146-보내기
    """
    return subprocess.run(args, input=stdin, capture_output=True, encoding="utf-8", errors="replace")


def set_feedback_mode(root: Path, mode: str) -> None:
    """Write [feedback] mode into the settings file, keeping every other line.

    @doc: knowledge/semantic/design/Learning.md#141-설정과-명령
    """
    from projinit.workflow import set_table_value

    if mode not in FEEDBACK_MODES:
        raise FeedbackError(t("모르는 개선 보고 모드: {mode} ({modes} 중에서 고른다)", mode=mode, modes=", ".join(FEEDBACK_MODES)))
    path = root / CONFIG_FILE
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    path.write_text(set_table_value(text, "feedback", "mode", mode), encoding="utf-8", newline="\n")


def _common_rule_docs() -> set[str]:
    from projinit.template import COMMON_FILES

    return {Path(relative).stem for relative in COMMON_FILES if relative.startswith(_COMMON_RULES)}


def feedback_candidates(project: Project, now: datetime | None = None) -> list[FeedbackCandidate]:
    """Return the repeated ProjInit signals and the events whose rule field names a common rule.

    @doc: knowledge/semantic/design/Learning.md#142-초안-거리
    """
    moment = (now or datetime.now(timezone.utc)).astimezone(timezone.utc)
    oldest = (moment - timedelta(days=KEEP_DAYS)).isoformat(timespec="seconds")
    found: dict[tuple[str, str], list[str]] = {}
    for signal in sorted(read_signals(project.root), key=lambda signal: signal.time):
        if signal.kind in FEEDBACK_KINDS and signal.time >= oldest:
            found.setdefault((signal.kind, signal.key), []).append(signal.detail)
    candidates = [
        FeedbackCandidate(kind, key, len(details), details[0])
        for (kind, key), details in sorted(found.items())
        if len(details) >= REPEAT
    ]
    return candidates + _rule_candidates(project)


def _rule_candidates(project: Project) -> list[FeedbackCandidate]:
    from projinit.events import find_event_files, parse_events

    common = _common_rule_docs()
    found: dict[str, list[str]] = {}
    for path in find_event_files(project):
        for event in parse_events(path)[0]:
            rule = event.fields.get(words().field_rule, "").strip()
            if rule.partition("#")[0] in common:
                first = event.lines[0].strip() if event.lines else event.id
                found.setdefault(rule, []).append(first.removeprefix("- "))
    return [FeedbackCandidate(words().kind_rule, rule, len(lines), lines[0]) for rule, lines in sorted(found.items())]


def _drafts_folder(root: Path) -> Path:
    folder = local_folder(root)
    if folder is None:
        raise FeedbackError(t("git 저장소가 아니라 초안을 둘 곳이 없다"))
    return folder / _FOLDER


def read_draft(path: Path) -> Draft:
    """Read a draft file.

    @doc: knowledge/semantic/design/Learning.md#143-초안-파일
    """
    meta: dict[str, str] = {}
    fields: dict[str, list[str]] = {}
    current: str | None = None
    table = words()
    names = (table.field_state, table.field_kind, table.field_key, table.field_count)
    meta_re = re.compile(rf"^- ({'|'.join(re.escape(name) for name in names)}): (.*)$")
    for line in path.read_text(encoding="utf-8").splitlines():
        mark = _FIELD_MARK_RE.match(line)
        if mark:
            current = mark.group(1)
            fields[current] = []
        elif current is not None:
            # write_draft put a backslash before lines that could pass for a mark line.
            fields[current].append(line[1:] if line.startswith("\\") else line)
        elif match := meta_re.match(line):
            meta[match.group(1)] = match.group(2).strip()
    count = meta.get(table.field_count, "0")
    return Draft(
        path.stem,
        path,
        meta.get(table.field_state, table.feedback_draft),
        meta.get(table.field_kind, ""),
        meta.get(table.field_key, ""),
        int(count) if count.isdigit() else 0,
        {name: "\n".join(lines).strip() for name, lines in fields.items()},
    )


def write_draft(draft: Draft) -> None:
    """Write a draft file: the local header, then every field after its mark line.

    @doc: knowledge/semantic/design/Learning.md#143-초안-파일
    """
    table = words()
    lines = [
        table.feedback_draft_title.format(id=draft.id),
        "",
        table.feedback_draft_intro,
        "",
        f"- {table.field_state}: {draft.state}",
        f"- {table.field_kind}: {draft.kind}",
        f"- {table.field_key}: {draft.key}",
        f"- {table.field_count}: {draft.count}",
    ]
    for name in (_TITLE, *FIELDS):
        text = draft.fields.get(name, "").strip()
        lines += ["", f"<!-- field: {name} -->", *(f"\\{line}" if _UNSAFE_LINE_RE.match(line) else line for line in text.splitlines())]
    draft.path.parent.mkdir(parents=True, exist_ok=True)
    draft.path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8", newline="\n")


def list_drafts(root: Path) -> list[Draft]:
    """Return the drafts of the clone in number order.

    @doc: knowledge/semantic/design/Learning.md#143-초안-파일
    """
    folder = _drafts_folder(root)
    if not folder.is_dir():
        return []
    paths = [path for path in folder.iterdir() if _NAME_RE.fullmatch(path.name)]
    return [read_draft(path) for path in sorted(paths, key=lambda path: int(path.stem[1:]))]


def _package_version() -> str:
    from projinit.init import package_version

    try:
        return package_version()
    except Exception:
        return ""


def make_draft(project: Project, candidate: FeedbackCandidate) -> tuple[Draft, bool]:
    """Write the skeleton of a draft for a candidate, or return the live draft it already has; say whether it is new.

    @doc: knowledge/semantic/design/Learning.md#143-초안-파일
    """
    drafts = list_drafts(project.root)
    for draft in drafts:
        if (draft.kind, draft.key) == (candidate.kind, candidate.key) and draft.state != words().feedback_discarded:
            return draft, False
    number = max((int(draft.id[1:]) for draft in drafts), default=0) + 1
    evidence = fill(words().feedback_evidence_text, kind=candidate.kind, key=candidate.key, count=candidate.count, detail=candidate.detail)
    draft = Draft(
        f"F{number}",
        _drafts_folder(project.root) / f"F{number}.md",
        words().feedback_draft,
        candidate.kind,
        candidate.key,
        candidate.count,
        {_TITLE: candidate.key, "version": _package_version(), "evidence": evidence},
    )
    write_draft(draft)
    return draft, True


def feedback_notice(project: Project, reached: list[tuple[str, str, int]]) -> str:
    """Draft a report for each ProjInit signal that just reached REPEAT; in now mode, return what to do next.

    @doc: knowledge/semantic/design/Learning.md#144-되풀이-신호에서-초안-만들기
    """
    try:
        mode = project.config.feedback
        wanted = {(kind, key) for kind, key, _ in reached if kind in FEEDBACK_KINDS}
        if mode == "off" or not wanted:
            return ""
        made = []
        for candidate in feedback_candidates(project):
            if (candidate.kind, candidate.key) in wanted:
                draft, created = make_draft(project, candidate)
                if created:
                    made.append(draft.id)
    except Exception:  # Drafting is a side channel; it must never change a check or hook result.
        return ""
    if mode != "now" or not made:
        return ""
    ids = ", ".join(made)
    table = words()
    return (
        t(
            "ProjInit 개선 보고 초안 {ids}을(를) 만들었습니다. `projinit feedback show <번호>`로 읽고, {symptom}·{reproduce}·{expected}·{proposal}을 `projinit feedback edit <번호> --field <칸>`(표준 입력)으로 채운 뒤 `projinit feedback check <번호>`를 통과시키세요. 보낼 글 전체를 사용자에게 그대로 보여 승인받았을 때만 `projinit feedback send <번호>`로 보내고, 원하지 않으면 `projinit feedback discard <번호>`로 버리세요.",
            ids=ids,
            symptom=table.feedback_symptom,
            reproduce=table.feedback_reproduce,
            expected=table.feedback_expected,
            proposal=table.feedback_proposal,
        )
    )


def _git_identity(root: Path) -> list[str]:
    values = []
    for key in ("user.name", "user.email"):
        done = run_command(["git", "-C", str(root), "config", "--get", key])
        value = done.stdout.strip() if done.returncode == 0 else ""
        if value:
            values.append(value)
    return values


def _project_names(root: Path) -> list[str]:
    names = [root.name]
    done = run_command(["git", "-C", str(root), "remote", "-v"])
    for line in done.stdout.splitlines() if done.returncode == 0 else []:
        parts = line.split()
        if len(parts) >= 2:
            names += remote_names(parts[1])
    exempt = {part.lower() for part in FEEDBACK_REPO.split("/")}
    return list(dict.fromkeys(name for name in names if len(name) >= 2 and name.lower() not in exempt))


def remote_names(url: str) -> list[str]:
    """Return every path step after the host of a remote address (owner, subgroups, repository); a local path gives its last folder.

    @doc: knowledge/semantic/design/Learning.md#145-거르기-검사
    """
    url = url.strip().rstrip("/")
    if "://" in url:
        path = urlsplit(url).path
    elif re.match(r"^[^/\\]+@?[^/\\]*:", url) and not re.match(r"^[A-Za-z]:[\\/]", url):
        path = url.split(":", 1)[1]
    else:
        path = re.split(r"[\\/]", url)[-1]
    steps = [step for step in re.split(r"[\\/]", path) if step]
    if steps:
        steps[-1] = steps[-1].removesuffix(".git")
    return [step for step in steps if step and not step.isdigit()]


def _mentions(value: str, line: str) -> bool:
    # Korean particles follow names directly, so only Latin letters, digits, _ and - count as part of a name.
    return re.search(rf"(?<![A-Za-z0-9_-]){re.escape(value)}(?![A-Za-z0-9_-])", line, re.IGNORECASE) is not None


def _texts(draft: Draft) -> list[tuple[str, str]]:
    return [(_TITLE, draft.fields.get(_TITLE, ""))] + [(name, draft.fields.get(name, "")) for name in FIELDS]


def find_problems(project: Project, draft: Draft) -> list[tuple[str, int, str, str]]:
    """Find what must not leave the project in the text to send: (field, line, kind, value).

    @doc: knowledge/semantic/design/Learning.md#145-거르기-검사
    """
    identity = _git_identity(project.root)
    names = _project_names(project.root)
    private = re.compile(rf"(?<![\w.-]){re.escape(project.config.private.strip('/'))}/\S*")
    problems: list[tuple[str, int, str, str]] = []
    for name, text in _texts(draft):
        if name in REQUIRED_FIELDS and not text.strip():
            problems.append((name, 1, t("필수 칸이 비었음"), name))
        for number, line in enumerate(text.splitlines(), start=1):
            found = [(t("이메일"), match.group(0)) for match in _EMAIL_RE.finditer(line)]
            found += [(t("git 설정의 이름·이메일"), value) for value in identity if _mentions(value, line)]
            found += [(t("키 모양 문자열"), match.group(0)) for match in _KEY_RE.finditer(line)]
            found += [(t("키 모양 문자열"), match.group(0)) for match in _BASE64_RE.finditer(line) if _looks_random(match.group(0))]
            found += [(t("절대 경로"), match.group(0)) for match in _ABSOLUTE_RE.finditer(line)]
            found += [(t("private/ 경로"), match.group(0)) for match in private.finditer(line)]
            found += [
                (t("프로젝트 이름"), value)
                for value in names
                if _mentions(value, line)
            ]
            problems += [(name, number, kind, value) for kind, value in dict.fromkeys(found)]
    return problems


def _looks_random(text: str) -> bool:
    # Long folder paths are letters and slashes too; a key mixes digits with both cases.
    return any(char.isdigit() for char in text) and any(char.isupper() for char in text) and any(char.islower() for char in text)


def issue_body(draft: Draft) -> str:
    """Return the issue body: a heading per form field, as the issue form would write it.

    @doc: knowledge/semantic/design/Learning.md#146-보내기
    """
    sections = [f"### {label}\n\n{draft.fields.get(name, '').strip() or _EMPTY}" for name, label in words().feedback_fields.items()]
    return "\n\n".join(sections) + "\n"


def issue_link(draft: Draft) -> str:
    """Return the link that opens the issue form with every field filled.

    @doc: knowledge/semantic/design/Learning.md#146-보내기
    @doc: knowledge/semantic/design/Language.md#98-메시지-표
    """
    values = {"template": _ISSUE_FORMS[lang.current()], "title": draft.title}
    values.update({name: text for name in FIELDS if (text := draft.fields.get(name, "").strip())})
    return f"https://github.com/{FEEDBACK_REPO}/issues/new?{urlencode(values, quote_via=quote)}"


def _search_words(draft: Draft) -> str:
    title = _PLACEHOLDER_RE.sub(" ", _bare_title(draft.fields.get(_TITLE, "")))
    return " ".join(_WORD_RE.findall(title)[:_SEARCH_WORDS])


def _set_state(draft: Draft, state: str) -> Draft:
    updated = replace(draft, state=state)
    write_draft(updated)
    return updated


def send_draft(project: Project, draft: Draft, comment: int | None = None, new: bool = False) -> tuple[int, list[str]]:
    """Check the draft again and send it with gh, or print the filled issue link without gh; return the exit code and lines.

    @doc: knowledge/semantic/design/Learning.md#146-보내기
    """
    problems = find_problems(project, draft)
    if problems:
        return 1, [_problem_line(problem) for problem in problems] + [t("feedback: {id}을(를) 보내지 않았다. 걸린 곳을 고친다", id=draft.id)]
    if shutil.which("gh") is None:
        _set_state(draft, words().feedback_link)
        return 0, [t("gh가 없어 이슈 작성 링크를 만들었다. 열어서 직접 제출한다:"), issue_link(draft)]
    body = issue_body(draft)
    if comment is not None:
        done = run_command(["gh", "issue", "comment", str(comment), "--repo", FEEDBACK_REPO, "--body-file", "-"], body)
    else:
        if not new:
            found = _similar_issues(draft)
            if found:
                lines = [f"#{issue.get('number')} {issue.get('title')} {issue.get('url')}" for issue in found]
                return 1, [
                    t("같은 문제로 보이는 이슈가 있다. 보내지 않았다:"),
                    *lines,
                    t("사용자에게 물어 댓글로 붙이려면 --comment <번호>, 새로 만들려면 --new로 다시 보낸다."),
                ]
        done = run_command(
            ["gh", "issue", "create", "--repo", FEEDBACK_REPO, "--title", draft.title, "--label", "feedback", "--body-file", "-"],
            body,
        )
    if done.returncode != 0:
        return 1, [t("gh 실패: {detail}", detail=(done.stderr or done.stdout).strip()), t("feedback: {id}을(를) 보내지 않았다", id=draft.id)]
    address = (done.stdout.strip().splitlines() or [""])[-1].strip()
    _set_state(draft, f"{words().feedback_sent} {address}".strip())
    return 0, [t("feedback: {id}을(를) 보냈다: {address}", id=draft.id, address=address)]


def _similar_issues(draft: Draft) -> list[dict]:
    words = _search_words(draft)
    if not words:
        return []
    done = run_command(
        ["gh", "issue", "list", "--repo", FEEDBACK_REPO, "--label", "feedback", "--state", "all", "--search", words, "--json", "number,title,url"]
    )
    if done.returncode != 0:
        return []
    try:
        found = json.loads(done.stdout or "[]")
    except ValueError:
        return []
    return [issue for issue in found if isinstance(issue, dict)] if isinstance(found, list) else []


def _problem_line(problem: tuple[str, int, str, str]) -> str:
    name, line, kind, value = problem
    return f"{name}:{line}: {kind}: '{value}'"


def _find_draft(root: Path, draft_id: str) -> Draft:
    if not _ID_RE.fullmatch(draft_id):
        raise FeedbackError(t("초안 번호 형식 오류: F<n>이어야 함: {draft_id}", draft_id=draft_id))
    path = _drafts_folder(root) / f"{draft_id}.md"
    if not path.is_file():
        raise FeedbackError(t("없는 초안: {draft_id}", draft_id=draft_id))
    return read_draft(path)


def _require_open(draft: Draft) -> None:
    if not draft.open:
        raise FeedbackError(t("{id}은(는) 이미 '{state}' 상태라 고치거나 보낼 수 없다", id=draft.id, state=draft.state))


def _require_on(project: Project) -> None:
    if project.config.feedback == "off":
        raise FeedbackError(t("개선 보고가 꺼져 있다([feedback] mode = off). 켜려면 projinit feedback --mode batch 또는 now"))


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="projinit feedback", description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--mode", choices=FEEDBACK_MODES, help=t("개선 보고 모드를 바꾼다"))
    actions = parser.add_subparsers(dest="action")
    actions.add_parser("list", help=t("초안 거리와 초안을 보인다"))
    draft = actions.add_parser("draft", help=t("초안 거리의 뼈대를 만든다"))
    draft.add_argument("--signal", required=True, help=t("신호의 열쇠(사건이면 규칙 ID)"))
    for name, help_text in (("show", t("보낼 글 전체를 보인다")), ("check", t("거르기 검사를 한다")), ("discard", t("초안을 버린다"))):
        actions.add_parser(name, help=help_text).add_argument("draft")
    edit = actions.add_parser("edit", help=t("표준 입력을 한 칸의 글로 쓴다"))
    edit.add_argument("draft")
    edit.add_argument("--field", required=True, choices=(_TITLE, *FIELDS))
    send = actions.add_parser("send", help=t("거르기 검사를 다시 하고 보낸다"))
    send.add_argument("draft")
    choice = send.add_mutually_exclusive_group()
    choice.add_argument("--comment", type=int, help=t("같은 문제의 이슈 번호에 댓글로 붙인다"))
    choice.add_argument("--new", action="store_true", help=t("같은 문제의 이슈가 있어도 새로 만든다"))
    return parser


def _run(project: Project, args: argparse.Namespace) -> tuple[int, list[str]]:
    root = project.root
    if args.action is None:
        if args.mode:
            set_feedback_mode(root, args.mode)
            return 0, [t("feedback: 모드를 {mode}(으)로 바꿨다", mode=args.mode)]
        return 0, [f"mode = {project.config.feedback} ({', '.join(FEEDBACK_MODES)})"]
    if args.action == "list":
        drafted = {(draft.kind, draft.key) for draft in list_drafts(root) if draft.state != words().feedback_discarded}
        lines = [f"mode = {project.config.feedback}"]
        lines += [
            t("초안 거리: {kind} '{key}' {count}번", kind=candidate.kind, key=candidate.key, count=candidate.count)
            for candidate in feedback_candidates(project)
            if (candidate.kind, candidate.key) not in drafted
        ]
        lines += [f"{draft.id} [{draft.state}] {draft.title}" for draft in list_drafts(root)]
        return 0, lines
    if args.action == "draft":
        _require_on(project)
        matching = [candidate for candidate in feedback_candidates(project) if candidate.key == args.signal]
        if not matching:
            raise FeedbackError(t("초안 거리가 아님: {signal} (projinit feedback list로 본다)", signal=args.signal))
        draft, created = make_draft(project, matching[0])
        if created:
            return 0, [t("feedback: {id}을(를) 만들었다", id=draft.id)]
        return 0, [t("feedback: {id}을(를) 이미 만들어 두었다", id=draft.id)]
    draft = _find_draft(root, args.draft)
    if args.action == "show":
        return 0, [t("제목: {title}", title=draft.title), "", issue_body(draft).rstrip()]
    if args.action == "check":
        problems = find_problems(project, draft)
        if problems:
            if len(problems) == 1:
                summary = t("feedback: {id} 문제 1건", id=draft.id)
            else:
                summary = t("feedback: {id} 문제 {count}건", id=draft.id, count=len(problems))
            return 1, [_problem_line(problem) for problem in problems] + [summary]
        return 0, [t("feedback: {id} 거르기 검사 통과", id=draft.id)]
    if args.action == "discard":
        _require_open(draft)
        _set_state(draft, words().feedback_discarded)
        return 0, [t("feedback: {id}을(를) 버렸다", id=draft.id)]
    _require_open(draft)
    if args.action == "edit":
        text = sys.stdin.read()
        write_draft(replace(draft, fields={**draft.fields, args.field: text.strip()}))
        return 0, [t("feedback: {id}의 {field} 칸을 썼다", id=draft.id, field=args.field)]
    _require_on(project)
    return send_draft(project, draft, args.comment, args.new)


def main(argv: list[str] | None = None) -> int:
    """Run a feedback subcommand and print its result; return the exit code.

    @doc: knowledge/semantic/design/Learning.md#141-설정과-명령
    """
    args = _parser().parse_args(argv)
    try:
        project = load_project(args.root)
    except ConfigError as error:
        return report_config_error(error)
    try:
        code, lines = _run(project, args)
    except FeedbackError as error:
        print(f"feedback: {error}")
        return 1
    for line in lines:
        print(line)
    return code


if __name__ == "__main__":
    sys.exit(main())
