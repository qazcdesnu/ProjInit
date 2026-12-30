"""Tests of the rule change gate (check_rules.py) and where it is wired in.

@doc: knowledge/semantic/design/Learning.md#13-테스트-m19-t3
"""

import contextlib
import io
import os
import subprocess
from pathlib import Path
from unittest import mock

from projinit import cli, init
from projinit.check_rules import COMMIT_GROWTH, base_total, is_check_config, is_rule_doc, main, protected_sections, staged_change
from projinit.config import load_project
from projinit.run_checks import run_staged
from projinit.signals import note_upgrade, read_signals, upgrade_commit_blobs
from tests.support import RepoTestCase

_RULE = "knowledge/procedural/TaskRule.md"
_OTHER = "knowledge/procedural/CommitRule.md"
_REVIEW = "knowledge/prospective/ReviewQueue.md"
_TEXT = """# 작업 관리 규칙

## 1. 시작

- `projinit task start`로 시작한다. 설정은 `projinit.toml`에 있다.
- 자세한 것은 [커밋 규칙](CommitRule.md#1-형식)을 본다.

## 2. 보호된 것
<!-- projinit: 보호 -->

- 이 절은 사람이 승인해야 바뀐다.

### 2.1 하위

- 하위 절도 보호된다.

## 3. 끝

- 끝.
"""
_COMMIT_RULE = "# 커밋 규칙\n\n## 1. 형식\n\n- 제목 형식.\n"


class _GateCase(RepoTestCase):
    def setUp(self) -> None:
        super().setUp()
        clean = {key: value for key, value in os.environ.items() if key not in ("GIT_INDEX_FILE", "GIT_DIR", "GIT_WORK_TREE")}
        patcher = mock.patch.dict(os.environ, clean, clear=True)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.git("init", "-q")
        self.git("config", "user.email", "t@example.com")
        self.git("config", "user.name", "t")
        self.write("projinit.toml", '[projinit]\nversion = "1.0.0"\n')
        self.write("AGENTS.md", "# AGENTS.md\n")
        self.write(_RULE, _TEXT)
        self.write(_OTHER, _COMMIT_RULE)
        self.write(".githooks/pre-commit", "#!/bin/sh\n")
        self.write("src/check_x.py", "")
        self.commit("시작")

    def git(self, *args: str) -> str:
        return subprocess.run(["git", "-C", str(self.root), *args], check=True, capture_output=True, encoding="utf-8").stdout

    def commit(self, message: str) -> None:
        # Only commit in the throwaway repository itself, never in an enclosing one.
        self.assertEqual(Path(self.git("rev-parse", "--show-toplevel").strip()).resolve(), self.root)
        self.git("add", "-A")
        self.git("commit", "-q", "--no-verify", "--allow-empty", "-m", message)

    def gate(self, message: str | None = None) -> tuple[int, str]:
        self.git("add", "-A")
        args = ["--root", str(self.root)]
        if message is not None:
            path = self.write(".git/COMMIT_EDITMSG", message)
            args += ["--message-file", str(path)]
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = main(args)
        return code, out.getvalue()

    def edit(self, relative: str, old: str, new: str) -> None:
        path = self.root / relative
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text)
        path.write_text(text.replace(old, new), encoding="utf-8", newline="\n")


class PathsTest(_GateCase):
    """@doc: knowledge/semantic/design/Learning.md#121-관문-검사기"""

    def test_rule_documents_and_check_settings(self) -> None:
        project = load_project(self.root)
        for relative in (_RULE, "AGENTS.md", "CLAUDE.md", ".claude/skills/start/SKILL.md", ".agents/skills/a/SKILL.md", ".claude/commands/x.md"):
            self.assertTrue(is_rule_doc(project, relative), relative)
        for relative in ("knowledge/semantic/Facts.md", "README.md", "src/check_x.py"):
            self.assertFalse(is_rule_doc(project, relative), relative)
        for relative in (".githooks/pre-commit", ".github/workflows/verify.yml", ".claude/settings.json", ".codex/hooks.json"):
            self.assertTrue(is_check_config(project, relative), relative)
        self.assertFalse(is_check_config(project, "src/check_x.py"))
        self.write("projinit.toml", '[rules]\ncheck_paths = ["src/check*.py"]\n')
        self.assertTrue(is_check_config(load_project(self.root), "src/check_x.py"))


class QuietTest(_GateCase):
    """@doc: knowledge/semantic/design/Learning.md#121-관문-검사기"""

    def test_commit_without_rule_documents_does_nothing(self) -> None:
        self.write(".githooks/pre-commit", "#!/bin/sh\nexit 0\n")
        self.write("README.md", "x" * (COMMIT_GROWTH * 2))
        self.assertEqual(self.gate(), (0, "check_rules: 통과 (규칙 문서 변경 없음)\n"))
        self.assertEqual(self.gate("M1-T1: 고침\n")[0], 0)

    def test_first_commit_is_skipped(self) -> None:
        self.git("update-ref", "-d", "HEAD")
        self.write(_RULE, "x" * (COMMIT_GROWTH * 2))
        self.git("add", "-A")
        self.assertIsNone(staged_change(load_project(self.root)))
        self.assertEqual(self.gate()[0], 0)

    def test_merge_is_skipped(self) -> None:
        self.write(_RULE, "x" * (COMMIT_GROWTH * 2))
        self.git("add", "-A")
        head = self.git("rev-parse", "HEAD").strip()
        (self.root / ".git/MERGE_HEAD").write_text(f"{head}\n", encoding="utf-8")
        self.assertIsNone(staged_change(load_project(self.root)))
        self.assertEqual(self.gate()[0], 0)


class SizeTest(_GateCase):
    """@doc: knowledge/semantic/design/Learning.md#121-관문-검사기"""

    def test_growth_per_commit(self) -> None:
        self.edit(_RULE, "- 끝.\n", "- 끝.\n" + "가" * 1000)
        self.assertEqual(self.gate()[0], 0)
        self.edit(_RULE, "- 끝.\n", "- 끝.\n" + "x" * (COMMIT_GROWTH - 2999))
        code, out = self.gate()
        self.assertEqual(code, 1)
        self.assertIn(f"{_RULE}:1: 규칙 문서를 한 커밋에 {COMMIT_GROWTH + 1}바이트 늘림: {COMMIT_GROWTH}바이트까지", out)

    def test_growth_counts_every_rule_document(self) -> None:
        self.write(_OTHER, _COMMIT_RULE + "x" * 2500)
        self.write(".claude/skills/a/SKILL.md", "y" * 2500)
        code, out = self.gate()
        self.assertEqual(code, 1)
        self.assertIn("5000바이트 늘림", out)

    def test_ratio_over_the_base_copies(self) -> None:
        size = len(_TEXT.encode()) + len(_COMMIT_RULE.encode()) + len("# AGENTS.md\n")
        self.write(f".projinit/base/{_RULE}", "b" * int(size / 1.5))
        self.commit("기준본")
        self.edit(_RULE, "- 끝.\n", "- 끝. 더\n")
        code, out = self.gate()
        self.assertEqual(code, 1)
        self.assertIn("의 1.5배를 넘는데 더 늘림", out)
        self.edit(_RULE, "- 끝. 더\n", "")
        self.assertEqual(self.gate()[0], 0)

    def test_without_base_only_the_commit_limit(self) -> None:
        self.edit(_RULE, "- 끝.\n", "- 끝.\n" + "x" * 3000)
        self.assertEqual(self.gate()[0], 0)


class PreservationTest(_GateCase):
    """@doc: knowledge/semantic/design/Learning.md#121-관문-검사기"""

    def assert_lost(self, old: str, new: str, expected: str) -> None:
        self.edit(_RULE, old, new)
        self.assertEqual(self.gate()[0], 0)
        code, out = self.gate("M1-T1: 고침\n")
        self.assertEqual(code, 1)
        self.assertIn(expected, out)
        self.assertIn("규칙 후보: R<n>", out)

    def test_command_lost(self) -> None:
        self.assert_lost("`projinit task start`로", "명령으로", f"{_RULE}:5: 규칙 문서에서 사라진 명령: 'projinit task start'")

    def test_file_path_lost(self) -> None:
        self.assert_lost("설정은 `projinit.toml`에 있다.", "", "사라진 파일 경로: 'projinit.toml'")

    def test_link_lost(self) -> None:
        self.assert_lost("[커밋 규칙](CommitRule.md#1-형식)", "커밋 규칙", f"사라진 문서 링크: '{_OTHER}#1-형식'")

    def test_section_number_lost(self) -> None:
        self.assert_lost("## 3. 끝", "## 끝", f"{_RULE}:17: 규칙 문서에서 사라진 절 번호: '{_RULE}#3'")

    def test_deleted_document_loses_its_sections(self) -> None:
        (self.root / _OTHER).unlink()
        self.edit(_RULE, "[커밋 규칙](CommitRule.md#1-형식)", "커밋 규칙")
        code, out = self.gate("M1-T1: 지움\n")
        self.assertEqual(code, 1)
        self.assertIn(f"사라진 절 번호: '{_OTHER}#1'", out)

    def test_moving_to_another_rule_document_passes(self) -> None:
        self.edit(_RULE, "`projinit task start`로", "명령으로")
        self.write(_OTHER, _COMMIT_RULE + "- `projinit task start`를 쓴다.\n")
        self.assertEqual(self.gate("M1-T1: 옮김\n")[0], 0)

    def test_kept_in_an_unchanged_rule_document_passes(self) -> None:
        self.write(_OTHER, _COMMIT_RULE + "- `projinit task start`를 쓴다.\n")
        self.commit("더함")
        self.edit(_RULE, "`projinit task start`로", "명령으로")
        self.assertEqual(self.gate("M1-T1: 고침\n")[0], 0)

    def test_rewording_passes(self) -> None:
        self.edit(_RULE, "- 끝.", "- 이 문서의 끝이다.")
        self.assertEqual(self.gate("M1-T1: 고침\n"), (0, "check_rules: 통과 (규칙 문서 1개 바뀜)\n"))


class ProtectionTest(_GateCase):
    """@doc: knowledge/semantic/design/Learning.md#121-관문-검사기"""

    def test_protected_sections_hold_their_subsections(self) -> None:
        sections = protected_sections(_TEXT)
        self.assertEqual(list(sections), ["## 2. 보호된 것"])
        self.assertIn("하위 절도 보호된다", sections["## 2. 보호된 것"][1])
        self.assertNotIn("끝", sections["## 2. 보호된 것"][1])

    def test_changed_protected_section_is_blocked(self) -> None:
        self.edit(_RULE, "하위 절도 보호된다.", "하위 절은 이제 다르다.")
        code, out = self.gate("M1-T1: 고침\n")
        self.assertEqual(code, 1)
        self.assertIn(f"{_RULE}:8: 보호된 절이 바뀜: '2. 보호된 것'", out)

    def test_removing_the_mark_is_a_change(self) -> None:
        self.edit(_RULE, "<!-- projinit: 보호 -->\n", "")
        self.assertIn("보호된 절이 바뀜", self.gate("M1-T1: 고침\n")[1])

    def test_adding_a_mark_and_changing_other_sections_pass(self) -> None:
        self.edit(_RULE, "## 3. 끝\n", "## 3. 끝\n<!-- projinit: 보호 -->\n")
        self.edit(_RULE, "## 1. 시작\n", "## 1. 시작\n\n새 줄.\n")
        self.assertEqual(self.gate("M1-T1: 고침\n")[0], 0)


class ApprovalTest(_GateCase):
    """@doc: knowledge/semantic/design/Learning.md#121-관문-검사기"""

    def setUp(self) -> None:
        super().setUp()
        self.write(
            _REVIEW,
            "# 검토 대기 목록\n\n"
            "- [x] R1 규칙 후보: TaskRule#2 고치기\n  - 작업: M1-T1\n  - 검토: 2026-12-20 변경, I3\n"
            "- [x] R2 규칙 후보: TaskRule#3 고치기\n  - 작업: M1-T1\n  - 검토: 2026-12-20 승인\n"
            "- [ ] R3 규칙 후보: TaskRule#1 고치기\n  - 작업: M1-T1\n"
            "- [x] R4 결정\n  - 작업: M1-T1\n  - 검토: 2026-12-20 결정\n",
        )
        self.commit("검토")
        self.edit(_RULE, "하위 절도 보호된다.", "하위 절은 이제 다르다.")
        self.edit(_RULE, "## 3. 끝", "## 끝")

    def test_decided_candidate_lets_the_change_through(self) -> None:
        self.assertEqual(self.gate("I3: 규칙 고침\n\n규칙 후보: R1\n")[0], 0)
        self.assertEqual(self.gate("I3: 규칙 고침\n\n규칙 후보: R4\n")[0], 0)

    def test_undecided_or_unknown_candidates_do_not(self) -> None:
        for candidate, expected in (
            ("R2", "규칙 후보 R2가 사용자가 결정한 검토 항목이 아님"),
            ("R3", "규칙 후보 R3가 사용자가 결정한 검토 항목이 아님"),
            ("R9", "규칙 후보 R9가 검토 대기 목록에 없음"),
        ):
            code, out = self.gate(f"I3: 규칙 고침\n\n규칙 후보: {candidate}\n")
            self.assertEqual(code, 1, candidate)
            self.assertIn(expected, out)
            self.assertIn("보호된 절이 바뀜", out)

    def test_comment_lines_do_not_count(self) -> None:
        self.assertEqual(self.gate("I3: 규칙 고침\n# 규칙 후보: R1\n")[0], 1)

    def test_staged_decision_counts(self) -> None:
        self.edit(_REVIEW, "- [ ] R3 규칙 후보: TaskRule#1 고치기\n  - 작업: M1-T1\n", "- [x] R3 규칙 후보: TaskRule#1 고치기\n  - 작업: M1-T1\n  - 검토: 2026-12-22 결정\n")
        self.assertEqual(self.gate("I3: 규칙 고침\n\n규칙 후보: R3\n")[0], 0)

    def test_reused_candidate_after_completed_commit_is_rejected(self) -> None:
        self.commit("I3: 규칙 고침\n\n규칙 후보: R1")
        self.edit(_RULE, "## 1. 시작", "## 시작")
        code, out = self.gate("I3: 다시 고침\n\n규칙 후보: R1\n")
        self.assertEqual(code, 1)
        self.assertIn("규칙 후보 R1는 이미 지난 커밋에서 썼음", out)

    def test_in_progress_commit_does_not_consume_candidate(self) -> None:
        self.commit("I3(진행 중): 일부 고침\n\n규칙 후보: R1")
        self.edit(_RULE, "## 1. 시작", "## 시작")
        self.assertEqual(self.gate("I3: 마무리\n\n규칙 후보: R1\n")[0], 0)

    def test_changed_candidate_requires_its_work_id_in_subject(self) -> None:
        for subject in ("I4: 다른 이슈", "I30: 비슷한 번호"):
            code, out = self.gate(f"{subject}\n\n규칙 후보: R1\n")
            self.assertEqual(code, 1, subject)
            self.assertIn("규칙 후보 R1는 I3에서 고치기로 정한 항목이라 커밋 제목에 I3가 있어야 함", out)
        self.assertEqual(self.gate("M1-T1, I3: 함께 고침\n\n규칙 후보: R1\n")[0], 0)


class SeparationTest(_GateCase):
    """@doc: knowledge/semantic/design/Learning.md#121-관문-검사기"""

    def test_rule_documents_with_a_git_hook(self) -> None:
        self.edit(_RULE, "- 끝.", "- 끝이다.")
        self.write(".githooks/pre-commit", "#!/bin/sh\nexit 0\n")
        code, out = self.gate()
        self.assertEqual(code, 1)
        self.assertIn(".githooks/pre-commit:1: 규칙 문서와 검사 설정을 한 커밋에서 함께 바꿈: 따로 커밋한다", out)

    def test_check_table_of_the_settings(self) -> None:
        self.edit(_RULE, "- 끝.", "- 끝이다.")
        self.write("projinit.toml", '[projinit]\nversion = "1.0.1"\n')
        self.assertEqual(self.gate()[0], 0)
        self.write("projinit.toml", '[projinit]\nversion = "1.0.1"\n\n[check]\ncommands = []\n')
        code, out = self.gate()
        self.assertEqual(code, 1)
        self.assertIn("projinit.toml:1: 규칙 문서와 검사 설정을", out)

    def test_configured_check_paths(self) -> None:
        self.write("projinit.toml", '[projinit]\nversion = "1.0.0"\n\n[rules]\ncheck_paths = ["src/check*.py"]\n')
        self.commit("설정")
        self.edit(_RULE, "- 끝.", "- 끝이다.")
        self.write("src/check_x.py", "x = 1\n")
        code, out = self.gate()
        self.assertEqual(code, 1)
        self.assertIn("src/check_x.py:1:", out)

    def test_check_settings_alone_pass(self) -> None:
        self.write(".githooks/pre-commit", "#!/bin/sh\nexit 0\n")
        self.assertEqual(self.gate()[0], 0)


class UpgradeTest(_GateCase):
    """@doc: knowledge/semantic/design/Learning.md#122-이어-붙인-곳"""

    def test_upgrade_commit_skips_exactly_what_it_wrote(self) -> None:
        self.write(_RULE, "# 작업 관리 규칙\n\n" + "x" * (COMMIT_GROWTH * 2))
        self.write(".githooks/pre-commit", "#!/bin/sh\nexit 0\n")
        (self.root / _OTHER).unlink()
        note_upgrade(self.root, [_RULE, ".githooks/pre-commit", _OTHER])
        self.assertEqual(self.gate(), (0, "check_rules: 통과 (규칙 문서 변경 없음)\n"))
        self.assertEqual(self.gate("M1-T1: 갱신\n")[0], 0)
        self.edit(_RULE, "# 작업 관리 규칙\n\n", "# 작업 관리 규칙\n\n손으로 더 고침\n")
        code, out = self.gate()
        self.assertEqual(code, 1)
        self.assertIn("바이트 늘림", out)
        self.edit(_RULE, "손으로 더 고침\n", "")
        self.assertEqual(self.gate()[0], 0)
        self.write(_OTHER, _COMMIT_RULE.replace("## 1. 형식", "## 형식"))
        self.assertEqual(self.gate("M1-T1: 갱신\n")[0], 1)

    def test_discarded_upgrade_content_goes_through_the_gate(self) -> None:
        self.write(_RULE, _TEXT.replace("## 3. 끝", "## 끝"))
        note_upgrade(self.root, [_RULE])
        self.assertEqual(self.gate("M1-T1: 갱신\n")[0], 0)
        self.write(_RULE, _TEXT.replace("## 3. 끝", "## 끝") + "- 다른 내용\n")
        self.assertEqual(self.gate("M1-T1: 갱신\n")[0], 1)

    def test_after_the_upgrade_commit_nothing_is_left_out(self) -> None:
        self.write(_RULE, _TEXT.replace("## 3. 끝", "## 끝"))
        note_upgrade(self.root, [_RULE])
        self.commit("M1-T1: 갱신")
        self.edit(_RULE, "## 1. 시작", "## 시작")
        self.assertEqual(self.gate("M1-T1: 고침\n")[0], 1)

    def test_records_on_the_same_head_are_merged(self) -> None:
        self.write(_RULE, _TEXT.replace("## 3. 끝", "## 끝"))
        note_upgrade(self.root, [_RULE])
        self.write(".githooks/pre-commit", "#!/bin/sh\nexit 0\n")
        note_upgrade(self.root, [".githooks/pre-commit"])
        self.assertEqual(set(upgrade_commit_blobs(self.root)), {_RULE, ".githooks/pre-commit"})
        self.assertEqual(self.gate()[0], 0)
        self.assertEqual(self.gate("M1-T1: 갱신\n")[0], 0)

    def test_refresh_commands_record_and_previews_do_not(self) -> None:
        self.write("projinit.toml", '[projinit]\ncommand = "uv run projinit"\n\n[template]\nrepository = "o/r"\n')
        self.commit("설정")
        record = self.root / ".git/projinit/upgrade.json"
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = init.main(["--root", str(self.root), "--refresh-common", "--dry-run"])
        self.assertEqual(code, 0, out.getvalue())
        self.assertFalse(record.exists())
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(init.main(["--root", str(self.root), "--refresh-common"]), 0)
        written = upgrade_commit_blobs(self.root)
        self.assertIn("AGENTS.md", written)
        self.assertIn(_RULE, written)
        self.assertEqual(self.gate(), (0, "check_rules: 통과 (규칙 문서 변경 없음)\n"))


class BaseTest(_GateCase):
    """@doc: knowledge/semantic/design/Learning.md#121-관문-검사기"""

    def test_only_common_rule_documents_count(self) -> None:
        self.write(f".projinit/base/{_RULE}", "b" * 100)
        self.write(".projinit/base/knowledge/procedural/Extra.md", "b" * 100000)
        self.write(".projinit/base/README.md", "b" * 100000)
        self.assertEqual(base_total(load_project(self.root)), 100)


class MergeSnapshotTest(_GateCase):
    """@doc: knowledge/semantic/design/Learning.md#122-이어-붙인-곳"""

    def test_merge_is_seen_from_the_staged_snapshot(self) -> None:
        self.write(_RULE, "x" * (COMMIT_GROWTH * 2))
        self.git("add", "-A")
        project = load_project(self.root)
        results = {result.name: result for result in run_staged(project) or []}
        self.assertEqual(results["check_rules"].returncode, 1)
        head = self.git("rev-parse", "HEAD").strip()
        (self.root / ".git/MERGE_HEAD").write_text(f"{head}\n", encoding="utf-8")
        results = {result.name: result for result in run_staged(project) or []}
        self.assertEqual(results["check_rules"].returncode, 0, results["check_rules"].output)


class SignalTest(_GateCase):
    """@doc: knowledge/semantic/design/Learning.md#121-관문-검사기"""

    def test_commit_msg_records_check_fail(self) -> None:
        self.edit(_RULE, "## 3. 끝", "## 끝")
        self.assertEqual(self.gate("M1-T1: 고침\n")[0], 1)
        keys = [(signal.kind, signal.key) for signal in read_signals(self.root)]
        self.assertEqual(keys, [("check-fail", "check_rules: 규칙 문서에서 사라진 절 번호: <값>")])

    def test_pre_commit_stage_leaves_signals_to_run_checks(self) -> None:
        self.edit(_RULE, "- 끝.", "- 끝.\n" + "x" * (COMMIT_GROWTH + 10))
        self.assertEqual(self.gate()[0], 1)
        self.assertEqual(read_signals(self.root), [])

    def test_commit_msg_command_runs_the_gate(self) -> None:
        self.edit(_RULE, "## 3. 끝", "## 끝")
        self.git("add", "-A")
        message = self.write(".git/COMMIT_EDITMSG", "M1-T1: 고침\n")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = cli.main(["commit-msg", str(message), "--root", str(self.root)])
        self.assertEqual(code, 1)
        self.assertIn("check_commits:", out.getvalue())
        self.assertIn("규칙 문서에서 사라진 절 번호", out.getvalue())
