"""Print the session start context: the work in progress and the materials the agent should know about.

@doc: knowledge/semantic/design/Checkers.md#16-세션-시작-안내
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

from projinit.agents import get_adapter
from projinit.check_hooks import HOOKS_PATH
from projinit.check_materials import REFERENCE_DOC, material_files, unlisted_files
from projinit.config import AGENTS, Project, load_project
from projinit.doclib import display_path, iter_prose_lines
from projinit.handoff import handoff_context
from projinit.lang import t, words

_MATERIAL_RULE = "MaterialRule.md"

# @doc: knowledge/semantic/design/Checkers.md#16-세션-시작-안내
MAX_ITEMS = 100


def reference_context(project: Project) -> str:
    """Return the context text about the reference folder, or an empty string when it has no files.

    @doc: knowledge/semantic/design/Checkers.md#16-세션-시작-안내
    """
    files = material_files(project.reference_dir)
    if not files:
        return ""
    rule = display_path(project.doc_path(_MATERIAL_RULE), project.root)
    folder = project.config.reference.strip("/")
    list_doc = project.doc_path(REFERENCE_DOC)
    list_name = display_path(list_doc, project.root)
    lines = [
        t("참고 자료: {folder}/에 자료 {count}개가 있다. 작업을 시작할 때 이 중 관련 자료를 찾아 읽고 진행 중 기록의 {field} 줄에 적는다({rule}의 3.4 쓰는 방법).", field=words().field_references, folder=folder, count=len(files), rule=rule)
    ]
    if list_doc.is_file():
        items = [line for _, line in iter_prose_lines(list_doc.read_text(encoding="utf-8")) if line.startswith("- ")]
        lines.append(t("목록 문서 {list_name}의 항목:", list_name=list_name))
        lines += _capped(items)
    else:
        lines.append(t("목록 문서 {list_name} 없음.", list_name=list_name))
    unlisted = unlisted_files(project.reference_dir, list_doc)
    if unlisted:
        lines.append(t("목록에 없는 자료:"))
        lines += _capped([f"- {display_path(path, project.root)}" for path in unlisted])
    return "\n".join(lines)


def _capped(items: list[str]) -> list[str]:
    if len(items) <= MAX_ITEMS:
        return items
    return items[:MAX_ITEMS] + [t("- … 외 {count}개", count=len(items) - MAX_ITEMS)]


def private_context(project: Project) -> str:
    """Return the context text about the private folder, or an empty string when it has no files.

    @doc: knowledge/semantic/design/Checkers.md#16-세션-시작-안내
    """
    files = material_files(project.private_dir)
    if not files:
        return ""
    rule = display_path(project.doc_path(_MATERIAL_RULE), project.root)
    folder = project.config.private.strip("/")
    lines = [
        t("로컬 자료: {folder}/에 자료 {count}개가 있다. 커밋하지 않는 로컬 자료다. 읽어도 되지만 읽은 내용은 모델로 전송된다. 이 컴퓨터에만 있다. 커밋하지 않고 문서에서 링크하지 않으며, 문서에는 공개해도 되는 결정만 옮긴다({rule}의 5 로컬 자료 폴더).", folder=folder, count=len(files), rule=rule)
    ]
    return "\n".join(lines + _capped([f"- {display_path(path, project.root)}" for path in files]))


def ensure_hooks_path(root: Path) -> str:
    """Point an unset core.hooksPath at .githooks and say so, or return an empty string.

    @doc: knowledge/semantic/design/Checkers.md#16-세션-시작-안내
    """
    try:
        current = subprocess.run(["git", "-C", str(root), "config", "--get", "core.hooksPath"], capture_output=True, encoding="utf-8")
        if current.returncode not in (0, 1) or current.stdout.strip() or not (root / HOOKS_PATH).is_dir():
            return ""
        top = subprocess.run(["git", "-C", str(root), "rev-parse", "--show-toplevel"], capture_output=True, encoding="utf-8")
        if top.returncode != 0 or Path(top.stdout.strip()).resolve() != root.resolve():
            return ""
        done = subprocess.run(["git", "-C", str(root), "config", "core.hooksPath", HOOKS_PATH], capture_output=True)
    except OSError:
        return ""
    if done.returncode != 0:
        return ""
    return t("git hook: core.hooksPath가 비어 있어 {hooks_path}로 설정했다. 저장소를 새로 클론하면 이 설정이 없어 커밋 검사가 돌지 않기 때문이다.", hooks_path=HOOKS_PATH)


def main(argv: list[str] | None = None) -> int:
    """Print the session context and return 0 even when something goes wrong.

    @doc: knowledge/semantic/design/Checkers.md#16-세션-시작-안내
    @doc: knowledge/semantic/design/LongRun.md#92-세션-시작-안내에-넣기
    """
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--agent", choices=AGENTS, default="claude", help=t("출력 형식을 맞출 에이전트"))
    args = parser.parse_args(argv)
    root = args.root.resolve()
    parts = [ensure_hooks_path(root)]
    for build in (handoff_context, reference_context, private_context):
        try:
            parts.append(build(load_project(root)))
        except Exception:  # noqa: BLE001 - the session must start even when a part cannot be built
            continue
    text = "\n\n".join(part for part in parts if part)
    if get_adapter(args.agent).json_only_protocol:
        print(antigravity_context(text))
    elif text:
        print(text)
    return 0


def antigravity_context(text: str) -> str:
    """Return the session context as Antigravity's SessionStart output: a system message step, or {} when empty.

    @doc: knowledge/semantic/design/Agents.md#86-antigravity-m23
    """
    if not text:
        return "{}"
    return json.dumps({"injectSteps": [{"systemMessage": {"systemMessage": text}}]}, ensure_ascii=False)


if __name__ == "__main__":
    sys.exit(main())
