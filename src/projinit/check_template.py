"""Verify that the common files match the templates of the configured ProjInit version.

@doc: knowledge/semantic/design/Checkers.md#14-템플릿-일치-검사기
"""

import argparse
import re
import sys
from pathlib import Path

from projinit import lang
from projinit.agents import ADAPTERS, skill_dirs
from projinit.config import CONFIG_FILE, ConfigError, Project, load_project, report_config_error
from projinit.doclib import Problem, problem_count
from projinit.init import package_version
from projinit.managed import QUESTIONS_DOC, has_conflict_markers, is_fixed, read_base, read_questions
from projinit.template import AGENTS_DIR, CLAUDE_ONLY_SKILLS, TemplateError, common_files, render_common, render_values, team_agent_files, template_dir
from projinit.lang import t

_SKILL_NAME_RE = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")


def check_common_files(project: Project) -> list[Problem]:
    """Report common files that are missing, conflicted or differ from their filled templates without a matching base, and open questions.

    @doc: knowledge/semantic/design/Checkers.md#14-템플릿-일치-검사기
    @doc: knowledge/semantic/design/Language.md#24-언어를-바꾸려-할-때
    """
    language = project.config.language
    if not template_dir(language).is_dir():
        return [Problem(project.root / CONFIG_FILE, 1, t('language = "{language}"의 템플릿이 이 버전에 없음. 만든 뒤에 언어를 바꾸는 것은 지원하지 않는다: language를 처음 값으로 되돌린다', language=language))]
    values = render_values(project.config)
    problems = []
    with lang.using(language):
        problems += _check_files(project, values)
    for number, question in read_questions(project.root):
        problems.append(Problem(project.root / QUESTIONS_DOC, number, t("갱신 질문이 남아 있음: {path} ({kind})", path=question.path, kind=question.kind)))
    return problems




def _written_in(project: Project, relative: str, values: dict[str, str], text: str, base: str | None) -> str | None:
    """Return the other language whose template made a file or its base copy, or None."""
    for other in lang.LANGUAGES:
        if other == project.config.language or not template_dir(other).is_dir():
            continue
        try:
            with lang.using(other):
                rendered = render_common(relative, project.config, values)
        except (TemplateError, OSError):
            continue
        if rendered in (text, base):
            return other
    return None


def _check_files(project: Project, values: dict[str, str]) -> list[Problem]:
    problems = []
    for relative in common_files(project.config):
        path = project.root / relative
        try:
            expected = render_common(relative, project.config, values)
        except TemplateError as error:
            problems.append(Problem(project.root / CONFIG_FILE, 1, str(error)))
            continue
        if not path.is_file():
            problems.append(Problem(path, 1, t("공통 파일 없음")))
            continue
        text = path.read_text(encoding="utf-8")
        if text == expected:
            continue
        base = read_base(project.root, relative)
        other = _written_in(project, relative, values, text, base)
        if other is not None:
            # One line tells the cause; every rule document would differ the same way.
            return [Problem(project.root / CONFIG_FILE, 1, t('language가 "{language}"인데 {relative}는 "{other}" 템플릿에서 나옴. 만든 뒤에 언어를 바꾸는 것은 지원하지 않는다: language를 처음 값으로 되돌린다', language=project.config.language, relative=relative, other=other))]
        if has_conflict_markers(text):
            problems.append(Problem(path, 1, t("충돌 표시가 남아 있음 (.projinit/questions.md의 질문대로 사용자에게 묻고 정리한다)")))
        elif is_fixed(relative):
            problems.append(Problem(path, 1, t("고정 파일은 템플릿과 같아야 함 (init --refresh-common으로 다시 만든다)")))
        elif base is None:
            problems.append(Problem(path, 1, t("템플릿과 다름 (init --refresh-common으로 다시 만든다)")))
        elif base != expected:
            problems.append(Problem(path, 1, t("기준본이 지금 템플릿과 다름 (upgrade나 init --refresh-common으로 다시 만든다)")))
    return problems


def user_modified(project: Project) -> list[str]:
    """Return the editable managed files that the user changed.

    @doc: knowledge/semantic/design/Checkers.md#14-템플릿-일치-검사기
    """
    values = render_values(project.config)
    changed = []
    for relative in common_files(project.config):
        path = project.root / relative
        if is_fixed(relative) or not path.is_file():
            continue
        try:
            expected = render_common(relative, project.config, values)
        except TemplateError:
            continue
        if path.read_text(encoding="utf-8") != expected and read_base(project.root, relative) == expected:
            changed.append(relative)
    return changed


def check_team_agents(project: Project) -> list[Problem]:
    """Report role definitions that are missing, differ from the settings, or belong to no configured role.

    @doc: knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제
    """
    problems = []
    expected = team_agent_files(project)
    for relative, text in expected.items():
        path = project.root / relative
        if not path.is_file():
            problems.append(Problem(path, 1, t("역할 정의 없음 (projinit team이나 init --refresh-common으로 만든다)")))
        elif path.read_text(encoding="utf-8") != text:
            problems.append(Problem(path, 1, t("설정에서 만든 역할 정의와 다름 (init --refresh-common으로 다시 만든다)")))
    agents_dir = project.root / AGENTS_DIR
    for path in sorted(agents_dir.glob("*.md")) if agents_dir.is_dir() else []:
        if path.relative_to(project.root).as_posix() not in expected and lang.words().agent_mark in path.read_text(encoding="utf-8"):
            problems.append(Problem(path, 1, t("설정에 없는 역할의 역할 정의 (init --refresh-common이 지운다)")))
    return problems


def check_version(project: Project, running: str) -> list[Problem]:
    """Report a configured version that differs from the running checker's version.

    @doc: knowledge/semantic/design/Checkers.md#14-템플릿-일치-검사기
    """
    config = project.config
    if config.command or config.version == running:
        return []
    return [Problem(project.root / CONFIG_FILE, 1, t("설정의 버전 {version}과 실행 중인 검사기 버전 {running}이 다름", version=config.version, running=running))]



def check_skills(project: Project) -> list[Problem]:
    """Report malformed procedure skills and Claude Code skills without a matching Codex skill.

    @doc: knowledge/semantic/design/Checkers.md#14-템플릿-일치-검사기
    @doc: knowledge/semantic/design/Checkers.md#23-팀-켜고-끄기
    """
    problems = []
    bodies: dict[str, dict[str, tuple[Path, str]]] = {}
    for folder in skill_dirs():
        bodies[folder] = {}
        base = project.root / folder
        if not base.is_dir():
            continue
        for directory in sorted(path for path in base.iterdir() if path.is_dir()):
            path = directory / "SKILL.md"
            if not path.is_file():
                problems.append(Problem(directory, 1, t("skill 폴더에 SKILL.md 없음")))
                continue
            fields, body = _split_front_matter(path.read_text(encoding="utf-8"))
            if fields is None:
                problems.append(Problem(path, 1, t("skill은 '---' 줄로 둘러싼 frontmatter로 시작해야 함")))
                continue
            if fields.get("name") != directory.name:
                problems.append(Problem(path, 1, t("frontmatter의 name이 폴더 이름 {name}과 다름", name=directory.name)))
            elif not _SKILL_NAME_RE.fullmatch(directory.name) or len(directory.name) > 64:
                problems.append(Problem(path, 1, t("skill 이름은 영문 소문자·숫자를 '-'로 이은 64자 이하여야 함 (Agent Skills 표준)")))
            if not fields.get("description"):
                problems.append(Problem(path, 1, t("frontmatter에 description 없음")))
            elif len(fields["description"]) > 1024:
                problems.append(Problem(path, 1, t("description은 1024자 이하여야 함 (Agent Skills 표준)")))
            bodies[folder][directory.name] = (path, body)
    agents = project.config.agents
    claude_dir = ADAPTERS["claude"].skill_dir
    shared_dir = next((adapter.skill_dir for adapter in ADAPTERS.values() if adapter.uses_shared_skills), "")
    # Codex and Antigravity share .agents/skills, so either one pairs it with the Claude Code skills.
    if "claude" in agents and shared_dir and any(ADAPTERS[agent].uses_shared_skills for agent in agents if agent in ADAPTERS):
        team_skills = set(CLAUDE_ONLY_SKILLS)
        for name, (path, body) in bodies[claude_dir].items():
            if name in team_skills:
                continue
            twin = bodies[shared_dir].get(name)
            if twin is None:
                problems.append(Problem(path, 1, t("같은 이름의 Codex skill 없음: {skill_dirs}/{name}/SKILL.md", skill_dirs=shared_dir, name=name)))
            elif twin[1] != body:
                problems.append(Problem(twin[0], 1, t("본문이 Claude Code skill과 다름: {skill_dirs}/{name}/SKILL.md", skill_dirs=claude_dir, name=name)))
    return problems


def _split_front_matter(text: str) -> tuple[dict[str, str] | None, str]:
    """Return the front matter fields and the body after it, or None when there is no front matter."""
    if not text.startswith("---\n"):
        return None, text
    head, separator, body = text[4:].partition("\n---\n")
    if not separator:
        return None, text
    fields = {}
    for line in head.splitlines():
        key, colon, value = line.partition(":")
        if colon and not line.startswith((" ", "\t")):
            fields[key.strip()] = value.strip()
    return fields, body

def main(argv: list[str] | None = None) -> int:
    """Run the template and version checks and print problems; return the exit code.

    @doc: knowledge/semantic/design/Checkers.md#14-템플릿-일치-검사기
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=Path("."))
    root = parser.parse_args(argv).root.resolve()
    try:
        project = load_project(root)
    except ConfigError as error:
        return report_config_error(error)
    running = package_version()
    problems = check_common_files(project) + check_skills(project) + check_team_agents(project) + check_version(project, running)
    for problem in problems:
        print(problem.format(root))
    if problems:
        print(problem_count("check_template", len(problems)))
        return 1
    modified = len(user_modified(project))
    extra = t(", 사용자 수정 {modified}개", modified=modified) if modified else ""
    print(t("check_template: 통과 (공통 파일 {count}개{extra}, 버전 {version})", count=len(common_files(project.config)), extra=extra, version=project.config.version or running))
    return 0


if __name__ == "__main__":
    sys.exit(main())
