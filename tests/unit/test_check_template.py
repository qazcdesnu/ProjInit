"""Tests for the template and version checks.

@doc: knowledge/semantic/design/Checkers.md#5-테스트
"""

import io
from contextlib import redirect_stdout
from pathlib import Path

from tests.support import RepoTestCase
from projinit.check_template import check_common_files, check_skills, check_version, main, user_modified
from projinit.config import load_project
from projinit.init import init_project, package_version, refresh_common


class CheckTemplateTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Checkers.md#5-테스트"""

    def setUp(self) -> None:
        super().setUp()
        init_project(self.root, "git@github.com:me/demo.git")

    def messages(self) -> list[tuple[str, str]]:
        project = load_project(self.root)
        problems = check_common_files(project) + check_version(project, package_version())
        return [(Path(problem.path).relative_to(self.root).as_posix(), problem.message) for problem in problems]

    def test_freshly_initialized_folder_passes(self) -> None:
        self.assertEqual(self.messages(), [])

    def test_reports_edited_fixed_and_missing_common_files(self) -> None:
        self.write("knowledge/procedural/CodeRule.md", "손으로 고침\n")
        self.write(".github/workflows/verify.yml", "손으로 고침\n")
        (self.root / ".githooks/commit-msg").unlink()
        self.assertEqual(
            self.messages(),
            [
                (".githooks/commit-msg", "공통 파일 없음"),
                (".github/workflows/verify.yml", "고정 파일은 템플릿과 같아야 함 (init --refresh-common으로 다시 만든다)"),
            ],
        )
        self.assertEqual(user_modified(load_project(self.root)), ["knowledge/procedural/CodeRule.md"])

    def test_edited_file_needs_a_base_that_matches_the_template(self) -> None:
        self.write("knowledge/procedural/CodeRule.md", "손으로 고침\n")
        self.write(".projinit/base/knowledge/procedural/CodeRule.md", "옛 템플릿\n")
        self.assertEqual(self.messages(), [("knowledge/procedural/CodeRule.md", "기준본이 지금 템플릿과 다름 (upgrade나 init --refresh-common으로 다시 만든다)")])
        (self.root / ".projinit/base/knowledge/procedural/CodeRule.md").unlink()
        self.assertEqual(self.messages(), [("knowledge/procedural/CodeRule.md", "템플릿과 다름 (init --refresh-common으로 다시 만든다)")])

    def test_reports_conflict_markers_and_questions(self) -> None:
        self.write("knowledge/procedural/CodeRule.md", "<<<<<<< 프로젝트\n가\n=======\n나\n>>>>>>> 새 템플릿\n")
        self.write(".projinit/questions.md", "# 갱신 질문\n\n- `knowledge/procedural/CodeRule.md`: 충돌. 고를 것: 유지\n")
        self.assertEqual(
            self.messages(),
            [
                ("knowledge/procedural/CodeRule.md", "충돌 표시가 남아 있음 (.projinit/questions.md의 질문대로 사용자에게 묻고 정리한다)"),
                (".projinit/questions.md", "갱신 질문이 남아 있음: knowledge/procedural/CodeRule.md (충돌)"),
            ],
        )

    def test_reports_missing_template_values(self) -> None:
        config = self.root / "projinit.toml"
        config.write_text(config.read_text(encoding="utf-8").replace('repository = "git@github.com:me/demo.git"\n', ""), encoding="utf-8")
        self.assertIn(("projinit.toml", "knowledge/procedural/PullRequestRule.md: 값이 없는 빈 자리: repository"), self.messages())

    def test_version_mismatch_unless_a_command_is_set(self) -> None:
        config = self.root / "projinit.toml"
        config.write_text(config.read_text(encoding="utf-8").replace(f'version = "{package_version()}"', 'version = "9.9.9"'), encoding="utf-8")
        project = load_project(self.root)
        self.assertEqual(
            [problem.message for problem in check_version(project, package_version())],
            [f"설정의 버전 9.9.9과 실행 중인 검사기 버전 {package_version()}이 다름"],
        )
        config.write_text(config.read_text(encoding="utf-8").replace("[projinit]\n", '[projinit]\ncommand = "uv run projinit"\n'), encoding="utf-8")
        self.assertEqual(check_version(load_project(self.root), package_version()), [])

    def skill_messages(self) -> list[tuple[str, str]]:
        return [(Path(problem.path).relative_to(self.root).as_posix(), problem.message) for problem in check_skills(load_project(self.root))]

    def test_project_skills_need_name_and_description(self) -> None:
        self.assertEqual(self.skill_messages(), [])
        self.write(".claude/skills/deploy/SKILL.md", "---\nname: ship\n---\n\n단계.\n")
        self.write(".claude/skills/plain/SKILL.md", "단계만 있다.\n")
        (self.root / ".claude/skills/empty").mkdir()
        self.assertEqual(
            self.skill_messages(),
            [
                (".claude/skills/deploy/SKILL.md", "frontmatter의 name이 폴더 이름 deploy과 다름"),
                (".claude/skills/deploy/SKILL.md", "frontmatter에 description 없음"),
                (".claude/skills/empty", "skill 폴더에 SKILL.md 없음"),
                (".claude/skills/plain/SKILL.md", "skill은 '---' 줄로 둘러싼 frontmatter로 시작해야 함"),
            ],
        )

    def add_codex(self) -> None:
        config = self.root / "projinit.toml"
        config.write_text(config.read_text(encoding="utf-8").replace('agents = ["claude"]', 'agents = ["claude", "codex"]'), encoding="utf-8")
        refresh_common(load_project(self.root))

    def test_project_skills_may_live_in_one_folder_but_must_match_in_both(self) -> None:
        self.add_codex()
        self.write(".claude/skills/deploy/SKILL.md", "---\nname: deploy\ndescription: 배포. /deploy로 부른다.\n---\n\n단계.\n")
        self.assertEqual(self.skill_messages(), [])
        self.write(".agents/skills/release/SKILL.md", "---\nname: release\ndescription: 릴리스.\n---\n\n단계.\n")
        self.assertEqual(self.skill_messages(), [])
        self.write(".agents/skills/deploy/SKILL.md", "---\nname: deploy\ndescription: 배포. $deploy로 부른다.\n---\n\n다른 단계.\n")
        self.assertEqual(self.skill_messages(), [(".agents/skills/deploy/SKILL.md", "본문이 Claude Code skill과 다름: .claude/skills/deploy/SKILL.md")])
        self.write(".agents/skills/deploy/SKILL.md", "---\nname: deploy\ndescription: 배포. $deploy로 부른다.\n---\n\n단계.\n")
        self.assertEqual(self.skill_messages(), [])

    def test_common_skills_must_be_in_both_folders(self) -> None:
        self.add_codex()
        for folder in (".claude/skills", ".agents/skills"):
            path = self.root / folder / "recall/SKILL.md"
            text = path.read_text(encoding="utf-8")
            path.unlink()
            path.parent.rmdir()
            with self.subTest(missing=folder), redirect_stdout(io.StringIO()) as output:
                self.assertEqual(main(["--root", str(self.root)]), 1)
                self.assertIn("공통 파일 없음", output.getvalue())
                self.assertIn(f"{folder}/recall/SKILL.md", output.getvalue())
            self.write(f"{folder}/recall/SKILL.md", text)
        with redirect_stdout(io.StringIO()):
            self.assertEqual(main(["--root", str(self.root)]), 0)

    def test_team_skills_are_the_same_for_every_agent(self) -> None:
        config = self.root / "projinit.toml"
        text = config.read_text(encoding="utf-8").replace('agents = ["claude"]', 'agents = ["claude", "codex"]')
        config.write_text(text.rstrip("\n") + "\n\n[team]\nenabled = true\n", encoding="utf-8")
        refresh_common(load_project(self.root))
        self.assertTrue((self.root / ".claude/skills/team-assign/SKILL.md").is_file())
        shared = self.root / ".agents/skills/team-assign/SKILL.md"
        self.assertTrue(shared.is_file())
        self.assertEqual(self.skill_messages(), [])
        self.assertEqual(self.messages(), [])
        shared.write_text(shared.read_text(encoding="utf-8") + "\n더함\n", encoding="utf-8")
        self.assertEqual(len(self.skill_messages()), 1)
