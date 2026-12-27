"""Tests of the record commands (records.py).

@doc: knowledge/semantic/design/Checkers.md#25-기록-명령
"""

import io
import json
import shutil
import subprocess
import tempfile
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

from projinit import records
from projinit.check_tasks import main as check_main
from projinit.config import load_project
from projinit.check_tasks import collect_problems
from projinit.tasks import load_tasks
from projinit.records import Change, RecordError, append_to_section, apply_change, archive_milestone, command_main, main
from tests.support import RepoTestCase

_ROADMAP = """# 로드맵

## M0 기반

- [x] M0-T1 첫 작업
- [~] M0-T2 둘째 작업

## M1 다음

- [ ] M1-T1 할 일
- [ ] M1-T2 다른 일
"""
_ISSUE = """# 이슈

- [x] I1 사용자 지시
  - 연결 작업: M0-T1
- [~] I2 둘째 작업에 딸린 문제
  - 연결 작업: M0-T2
"""
_ONGOING = """# 진행 중

이 문서는 진행 중인 작업을 적는다.

## M0-T2 둘째 작업

- 시작일: 2026-10-31
- 관련 이슈: I2

### 계획
- 둘째 일을 한다.

### 진행 기록
- 2026-10-31: 시작했다.

### 결정 사항
- 아직 없음
"""
_DONE = """# 완료

이 문서는 끝난 작업의 상세 기록이다. 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.


## M0-T1 첫 작업

- 시작일: 2026-10-30
- 완료일: 2026-10-30

### 계획
- 첫 일을 한다.

### 진행 기록
- 2026-10-30: 했다.

### 결정 사항
- 없음

### 변경 파일
- `a.py`

### 결과
- 됨.

### 검증
- 통과
"""
_EVENTS = """# 사건 기록 M0 기반

이 문서는 사건을 적는다.

- E1 사용자 결정: 방식 A로 한다
  - 날짜: 2026-10-31
  - 작업: M0-T2
  - 주체: 사용자 → 리드
"""


class _RecordsBase(RepoTestCase):

    def setUp(self) -> None:
        super().setUp()
        self.write("knowledge/prospective/Roadmap.md", _ROADMAP)
        self.write("knowledge/prospective/Issue.md", _ISSUE)
        self.write("knowledge/episodic/Ongoing.md", _ONGOING)
        self.write("knowledge/episodic/Done.md", _DONE)
        self.write("knowledge/episodic/Events-M0.md", _EVENTS)

    def run_task(self, *args: str) -> tuple[int, str]:
        output = io.StringIO()
        with redirect_stdout(output):
            code = main([*args, "--root", str(self.root), "--date", "2026-11-01"])
        return code, output.getvalue()

    def read(self, relative: str) -> str:
        return (self.root / relative).read_text(encoding="utf-8")

    def assert_checks_pass(self) -> None:
        output = io.StringIO()
        with redirect_stdout(output):
            code = check_main(["--root", str(self.root)])
        self.assertEqual(code, 0, output.getvalue())


class RecordsTest(_RecordsBase):
    """@doc: knowledge/semantic/design/Checkers.md#25-기록-명령"""

    def test_start_marks_in_progress_and_adds_record(self) -> None:
        code, output = self.run_task("start", "M1-T1", "--basis", "없음", "--plan", "하나를 한다.", "--plan", "둘을 한다.")
        self.assertEqual(code, 0, output)
        self.assertIn("- [~] M1-T1 할 일", self.read("knowledge/prospective/Roadmap.md"))
        ongoing = self.read("knowledge/episodic/Ongoing.md")
        self.assertIn("## M1-T1 할 일\n\n- 시작일: 2026-11-01\n- 근거 문서: 없음\n- 참고 자료: 없음\n- 관련 이슈: 없음\n", ongoing)
        self.assertIn("### 계획\n- 하나를 한다.\n- 둘을 한다.\n\n### 진행 기록\n- 2026-11-01: 작업을 시작했다.\n", ongoing)
        self.assertTrue(ongoing.index("## M0-T2") < ongoing.index("## M1-T1"))
        self.assert_checks_pass()

    def test_start_also_starts_the_linked_issues_waiting(self) -> None:
        self.write("knowledge/prospective/Issue.md", _ISSUE + "- [ ] I3 할 일에 딸린 문제\n  - 연결 작업: M1-T1\n- [ ] I4 다른 일에 딸린 문제\n  - 연결 작업: M1-T2\n")
        code, output = self.run_task("start", "M1-T1")
        self.assertEqual(code, 0, output)
        self.assertEqual(output.strip(), "M1-T1: knowledge/prospective/Roadmap.md, knowledge/episodic/Ongoing.md, knowledge/prospective/Issue.md")
        issues = self.read("knowledge/prospective/Issue.md")
        self.assertIn("- [~] I3 할 일에 딸린 문제\n", issues)
        self.assertIn("- [ ] I4 다른 일에 딸린 문제\n", issues)
        self.assert_checks_pass()

    def test_start_refuses_work_not_waiting(self) -> None:
        code, output = self.run_task("start", "M0-T2")
        self.assertEqual(code, 1)
        self.assertIn("M0-T2: 상태가 [ ]가 아니라 시작할 수 없음([~])", output)
        self.assertEqual(self.read("knowledge/episodic/Ongoing.md"), _ONGOING)

    def test_start_on_empty_ongoing_replaces_none(self) -> None:
        self.write("knowledge/prospective/Roadmap.md", "# 로드맵\n\n## M0 기반\n\n- [ ] M0-T1 첫 작업\n")
        self.write("knowledge/prospective/Issue.md", "# 이슈\n")
        self.write("knowledge/episodic/Ongoing.md", "# 진행 중\n\n이 문서는 진행 중인 작업을 적는다.\n\n없음\n")
        self.write("knowledge/episodic/Done.md", "# 완료\n\n이 문서는 끝난 작업의 상세 기록이다.\n")
        (self.root / "knowledge/episodic/Events-M0.md").unlink()
        code, output = self.run_task("start", "M0-T1")
        self.assertEqual(code, 0, output)
        ongoing = self.read("knowledge/episodic/Ongoing.md")
        self.assertNotIn("\n없음\n", ongoing)
        self.assertIn("### 계획\n- 아직 없음\n", ongoing)

    def test_log_and_decide_append_and_drop_placeholder(self) -> None:
        self.assertEqual(self.run_task("log", "M0-T2", "절반을 했다.")[0], 0)
        code, output = self.run_task("decide", "M0-T2", "방식 A로 한다.", "--event", "E1")
        self.assertEqual(code, 0, output)
        ongoing = self.read("knowledge/episodic/Ongoing.md")
        self.assertIn("- 2026-10-31: 시작했다.\n- 2026-11-01: 절반을 했다.\n", ongoing)
        self.assertIn("### 결정 사항\n- 방식 A로 한다. (사용자 결정, E1)\n", ongoing)
        self.assertNotIn("아직 없음", ongoing)
        self.assert_checks_pass()

    def test_decide_refuses_unknown_event(self) -> None:
        code, output = self.run_task("decide", "M0-T2", "방식 B로 한다.", "--event", "E9")
        self.assertEqual(code, 1)
        self.assertIn("사건 기록에 없는 사건 E9", output)

    def test_files_creates_section_in_record_order(self) -> None:
        code, output = self.run_task("files", "M0-T2", "src/a.py", "src/b.py")
        self.assertEqual(code, 0, output)
        ongoing = self.read("knowledge/episodic/Ongoing.md")
        self.assertTrue(ongoing.rstrip().endswith("### 변경 파일\n- `src/a.py`, `src/b.py`"))

    def test_done_moves_record_marks_done_and_archives_closed_milestone(self) -> None:
        self.run_task("decide", "M0-T2", "방식 A로 한다.", "--event", "E1")
        code, output = self.run_task("done", "M0-T2", "--result", "둘째 일이 된다.", "--facts", "올릴 결정이 없다.", "--canon", "고칠 정본이 없다.", "--verify", "통과")
        self.assertEqual(code, 0, output)
        self.assertIn("M0이 닫혀 완료 기록을 Done-M0.md로 보관했다", output)
        self.assertIn("- [x] M0-T2 둘째 작업", self.read("knowledge/prospective/Roadmap.md"))
        self.assertIn("- [x] I2 둘째 작업에 딸린 문제", self.read("knowledge/prospective/Issue.md"))
        self.assertTrue(self.read("knowledge/episodic/Ongoing.md").rstrip().endswith("없음"))
        archive = self.read("knowledge/episodic/Done-M0.md")
        self.assertTrue(archive.startswith("# 완료 보관 M0 기반\n"))
        self.assertTrue(archive.index("## M0-T2") < archive.index("## M0-T1"))
        record = archive[archive.index("## M0-T2") : archive.index("## M0-T1")]
        self.assertIn("- 시작일: 2026-10-31\n- 완료일: 2026-11-01\n", record)
        self.assertIn("- 2026-11-01: 완료 절차의 `facts` 절차: 올릴 결정이 없다.", record)
        self.assertIn("### 변경 파일\n- 없음\n\n### 결과\n- 둘째 일이 된다.\n\n### 검증\n- 통과", record)
        done = self.read("knowledge/episodic/Done.md")
        self.assertNotIn("## M0-T", done)
        self.assertIn("보관 문서: [M0 기반](Done-M0.md). 전체 문서 목록은", done)
        self.assert_checks_pass()

    def test_done_lists_the_document_sections_to_re_read(self) -> None:
        class _Suspect:
            def describe(self, root):
                return "knowledge/semantic/D.md#1-절 ↔ src/a.py#run: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다"

        with mock.patch("projinit.trace.suspects", return_value=[_Suspect()]):
            code, output = self.run_task("done", "M0-T2", "--result", "됨.", "--facts", "없음.", "--canon", "고칠 정본이 없다.", "--verify", "통과")
        self.assertEqual(code, 0, output)
        self.assertIn("한쪽만 바뀐 포인터가 있다", output)
        archive = self.read("knowledge/episodic/Done-M0.md")
        self.assertIn("### 결과\n- 됨.\n- 다시 볼 문서 절: knowledge/semantic/D.md#1-절 ↔ src/a.py#run: 심볼이 바뀌었다.", archive)

    def test_archive_appends_to_existing_archive_list(self) -> None:
        header = "# 완료\n\n이 문서는 기록이다. 보관 문서: [M0 기반](Done-M0.md). 전체 문서 목록은 인덱스에 있다.\n\n\n"
        record = "## M1-T1 할 일\n\n- 시작일: 2026-11-01\n- 완료일: 2026-11-01\n\n### 계획\n- 한다.\n"
        issue = "## I5 문제\n\n- 시작일: 2026-11-01\n- 완료일: 2026-11-01\n\n### 계획\n- 고친다.\n"
        other = "## M2-T1 다른 일\n\n- 시작일: 2026-11-01\n- 완료일: 2026-11-01\n\n### 계획\n- 한다.\n"
        done, archive = archive_milestone(header + record + "\n\n" + issue + "\n\n" + other, _ROADMAP, 1)
        self.assertIn("보관 문서: [M0 기반](Done-M0.md), [M1 다음](Done-M1.md). 전체 문서 목록은", done)
        self.assertIn("## M2-T1", done)
        self.assertNotIn("## M1-T1", done)
        self.assertTrue(archive.startswith("# 완료 보관 M1 다음\n"))
        self.assertIn("## M1-T1", archive)
        self.assertIn("## I5", archive)

    def test_done_writes_the_canon_line_and_refuses_without_it(self) -> None:
        code, output = self.run_task("done", "M0-T2", "--result", "됨.", "--facts", "없음.", "--canon", " ", "--verify", "통과")
        self.assertEqual(code, 1)
        self.assertIn("--canon이 비어 있음", output)
        code, output = self.run_task("done", "M0-T2", "--result", "됨.", "--facts", "없음.", "--canon", "설계 3절을 고쳤다.", "--verify", "통과")
        self.assertEqual(code, 0, output)
        self.assertIn("- 2026-11-01: 완료 절차의 정본 병합: 설계 3절을 고쳤다.", self.read("knowledge/episodic/Done-M0.md"))

    def test_done_refuses_without_facts_and_when_not_in_progress(self) -> None:
        code, output = self.run_task("done", "M0-T2", "--result", "됨.", "--facts", " ", "--canon", "고칠 정본이 없다.", "--verify", "통과")
        self.assertEqual(code, 1)
        self.assertIn("--facts가 비어 있음", output)
        code, output = self.run_task("done", "M1-T1", "--result", "됨.", "--facts", "없음.", "--canon", "고칠 정본이 없다.", "--verify", "통과")
        self.assertEqual(code, 1)
        self.assertIn("상태가 [~]가 아니라 완료할 수 없음([ ])", output)

    def add_fields(self, work_id: str, *lines: str) -> None:
        text = self.read("knowledge/prospective/Roadmap.md")
        head, tail = text.split(f" {work_id} ", 1)
        title, rest = tail.split("\n", 1)
        self.write("knowledge/prospective/Roadmap.md", f"{head} {work_id} {title}\n" + "".join(f"  - {line}\n" for line in lines) + rest)

    def finish(self, *extra: str) -> tuple[int, str]:
        return self.run_task("done", "M0-T2", "--result", "됨.", "--facts", "없음.", "--canon", "없음.", *extra)

    def test_start_refuses_unfinished_dependencies(self) -> None:
        self.add_fields("M1-T1", "의존: M0-T1, M0-T2, M1-T2")
        before = self.read("knowledge/episodic/Ongoing.md")
        code, output = self.run_task("start", "M1-T1")
        self.assertEqual(code, 1)
        self.assertIn("의존 작업이 끝나지 않아 시작할 수 없음: M0-T2([~]), M1-T2([ ])", output)
        self.assertEqual(self.read("knowledge/episodic/Ongoing.md"), before)

    def test_start_with_finished_dependencies_keeps_the_fields(self) -> None:
        self.add_fields("M1-T1", "의존: M0-T1", "쓰기 범위: `src/**`")
        code, output = self.run_task("start", "M1-T1")
        self.assertEqual(code, 0, output)
        self.assertIn("- [~] M1-T1 할 일\n  - 의존: M0-T1\n  - 쓰기 범위: `src/**`\n", self.read("knowledge/prospective/Roadmap.md"))

    def test_done_runs_criteria_even_with_verify_and_records_them(self) -> None:
        self.add_fields("M0-T2", "완료 조건: `touch ran`, ``echo `echo M9-T9` ``")
        code, output = self.finish("--verify", "통과")
        self.assertEqual(code, 0, output)
        self.assertTrue((self.root / "ran").exists())
        self.assertIn("### 검증\n- 통과\n- 완료 조건 `touch ran` 통과.\n- 완료 조건 `` echo `echo M9-T9` `` 통과.", self.read("knowledge/episodic/Done-M0.md"))

    def test_done_writes_nothing_when_a_criterion_fails(self) -> None:
        self.add_fields("M0-T2", "완료 조건: `true`, `echo 깨짐; exit 1`")
        names = ["prospective/Roadmap.md", "prospective/Issue.md", "episodic/Ongoing.md", "episodic/Done.md"]
        before = [self.read(f"knowledge/{name}") for name in names]
        code, output = self.finish("--verify", "통과")
        self.assertEqual(code, 1)
        self.assertIn("M0-T2: 완료 조건 실패(종료 코드 1): echo 깨짐; exit 1\n깨짐", output)
        self.assertEqual([self.read(f"knowledge/{name}") for name in names], before)
        self.assertFalse((self.root / "knowledge/episodic/Done-M0.md").exists())

    def test_done_runs_criteria_only_after_the_checks(self) -> None:
        self.add_fields("M0-T2", "완료 조건: `touch ran`")
        with mock.patch("projinit.records._run_check", return_value=subprocess.CompletedProcess([], 1, "망가짐", "")):
            self.assertEqual(self.finish()[0], 1)
        self.add_fields("M1-T1", "의존: M9-T9")
        code, output = self.finish("--verify", "통과")
        self.assertEqual(code, 1)
        self.assertIn("없는 의존 작업: M9-T9", output)
        self.assertFalse((self.root / "ran").exists())

    def test_done_keeps_what_a_criterion_wrote_to_the_record(self) -> None:
        self.add_fields("M0-T2", "완료 조건: `sed -i.bak 's/^- 2026-10-31: 시작했다.$/&\\n- 2026-11-01: 조건이 적었다./' knowledge/episodic/Ongoing.md`")
        code, output = self.finish("--verify", "통과")
        self.assertEqual(code, 0, output)
        self.assertIn("조건이 적었다.", self.read("knowledge/episodic/Done-M0.md"))

    def test_cancel_marks_cancelled_and_records_reason(self) -> None:
        code, output = self.run_task("cancel", "M1-T2", "--reason", "필요 없어졌다.")
        self.assertEqual(code, 0, output)
        self.assertIn("- [x] M1-T2 다른 일 (취소)", self.read("knowledge/prospective/Roadmap.md"))
        done = self.read("knowledge/episodic/Done.md")
        self.assertIn("### 결과\n- 취소: 필요 없어졌다.", done)
        self.assert_checks_pass()

    def test_json_output(self) -> None:
        code, output = self.run_task("start", "M1-T1", "--json")
        self.assertEqual(code, 0)
        result = json.loads(output)
        self.assertEqual(result["result"]["id"], "M1-T1")
        self.assertEqual(sorted(result["result"]["changed"]), ["knowledge/episodic/Ongoing.md", "knowledge/prospective/Roadmap.md"])
        code, output = self.run_task("start", "M9-T9", "--json")
        self.assertEqual(code, 1)
        self.assertEqual(json.loads(output)["ok"], False)

    def test_refuses_when_documents_already_fail(self) -> None:
        self.write("knowledge/prospective/Roadmap.md", _ROADMAP + "- [?] 이상한 줄\n")
        code, output = self.run_task("start", "M1-T1")
        self.assertEqual(code, 1)
        self.assertIn("태스크 줄 형식 오류", output)
        self.assertNotIn("M1-T1", self.read("knowledge/episodic/Ongoing.md"))

    def test_apply_change_undoes_writes_that_fail_the_check(self) -> None:
        project = load_project(self.root)
        roadmap = self.root / "knowledge/prospective/Roadmap.md"
        with self.assertRaises(RecordError):
            apply_change(project, Change({roadmap: _ROADMAP.replace("- [ ] M1-T1", "- [x] M1-T1")}))
        self.assertEqual(roadmap.read_text(encoding="utf-8"), _ROADMAP)

    def test_append_to_section(self) -> None:
        block = ["## M0-T2 일", "", "- 시작일: 2026-10-31", "", "### 계획", "- 아직 없음", "", "### 결과", "- 됨."]
        self.assertEqual(
            append_to_section(block, "계획", "- 한다."),
            ["## M0-T2 일", "", "- 시작일: 2026-10-31", "", "### 계획", "- 한다.", "", "### 결과", "- 됨."],
        )
        self.assertEqual(
            append_to_section(block, "진행 기록", "- 했다."),
            ["## M0-T2 일", "", "- 시작일: 2026-10-31", "", "### 계획", "- 아직 없음", "", "### 진행 기록", "- 했다.", "", "### 결과", "- 됨."],
        )


class CommandsTest(_RecordsBase):
    """@doc: knowledge/semantic/design/Checkers.md#25-기록-명령"""

    def run_command(self, group: str, *args: str) -> tuple[int, str]:
        output = io.StringIO()
        with redirect_stdout(output):
            code = command_main(group, [*args, "--root", str(self.root), "--date", "2026-11-01"])
        return code, output.getvalue()

    def test_issue_add_light_and_done(self) -> None:
        code, output = self.run_command("issue", "add", "오타 고치기", "--light", "README의 오타를 고쳤다")
        self.assertEqual(code, 0, output)
        self.assertTrue(output.startswith("I3: "))
        code, output = self.run_command("issue", "done", "I3")
        self.assertEqual(code, 0, output)
        issue = self.read("knowledge/prospective/Issue.md")
        self.assertTrue(issue.endswith("- [x] I3 오타 고치기\n  - 등록일: 2026-11-01\n  - 경량: README의 오타를 고쳤다\n  - 완료일: 2026-11-01\n"))
        self.assert_checks_pass()

    def test_first_issue_replaces_the_empty_list_line(self) -> None:
        template = (Path(records.__file__).parent / "templates/ko/knowledge/prospective/Issue.md").read_text(encoding="utf-8")
        self.assertTrue(template.endswith("\n등록된 이슈 없음.\n"))
        self.write("knowledge/episodic/Ongoing.md", _ONGOING.replace("- 관련 이슈: I2\n", "- 관련 이슈: 없음\n"))
        self.write("knowledge/prospective/Issue.md", template)
        code, output = self.run_command("issue", "add", "첫 문제")
        self.assertEqual(code, 0, output)
        first = template.removesuffix("등록된 이슈 없음.\n") + "- [ ] I1 첫 문제\n  - 등록일: 2026-11-01\n"
        self.assertEqual(self.read("knowledge/prospective/Issue.md"), first)
        code, output = self.run_command("issue", "add", "둘째 문제")
        self.assertEqual(code, 0, output)
        self.assertEqual(self.read("knowledge/prospective/Issue.md"), first + "- [ ] I2 둘째 문제\n  - 등록일: 2026-11-01\n")

    def test_issue_add_keeps_other_text(self) -> None:
        added = "- [ ] I{} 문제\n  - 등록일: 2026-11-01\n"
        own = "# 이슈\n\n아직 등록된 이슈 없음.\n\n```\n등록된 이슈 없음.\n```\n\n"
        listed = _ISSUE.replace("# 이슈\n", "# 이슈\n\n등록된 이슈 없음.\n")
        self.write("knowledge/episodic/Ongoing.md", _ONGOING.replace("- 관련 이슈: I2\n", "- 관련 이슈: 없음\n"))
        for before, number in ((own, 1), (listed, 3)):
            with self.subTest(number=number):
                self.write("knowledge/prospective/Issue.md", before)
                code, output = self.run_command("issue", "add", "문제")
                self.assertEqual(code, 0, output)
                self.assertEqual(self.read("knowledge/prospective/Issue.md"), before + added.format(number))

    def test_issue_add_linked_follows_task_status(self) -> None:
        code, output = self.run_command("issue", "add", "둘째 일 중에 받은 지시", "--link", "M0-T2", "--hotfix")
        self.assertEqual(code, 0, output)
        self.assertIn("- [~] H1 둘째 일 중에 받은 지시\n  - 등록일: 2026-11-01\n  - 연결 작업: M0-T2\n", self.read("knowledge/prospective/Issue.md"))
        self.assertEqual(self.run_command("issue", "done", "I2")[0], 1)

    def test_event_add_numbers_and_defaults(self) -> None:
        code, output = self.run_command("event", "add", "사용자 요청", "둘째 일을 넓힌다", "--task", "M0-T2")
        self.assertEqual(code, 0, output)
        self.assertTrue(output.startswith("E2: "))
        events = self.read("knowledge/episodic/Events-M0.md")
        self.assertTrue(events.endswith("- E2 사용자 요청: 둘째 일을 넓힌다\n  - 날짜: 2026-11-01\n  - 작업: M0-T2\n  - 주체: 사용자 → 리드\n"))
        code, output = self.run_command("event", "add", "반려", "검사 결과가 없다", "--task", "M0-T2", "--by", "리드", "--to", "worker-1")
        self.assertEqual(code, 1)
        self.assertIn("반려에는 --criterion", output)
        code, output = self.run_command("event", "add", "반려", "검사 결과가 없다", "--task", "M0-T2", "--by", "리드", "--to", "worker-1", "--criterion", "근거 없음", "--fix", "검사 출력을 붙인다")
        self.assertEqual(code, 0, output)
        self.assert_checks_pass()

    def test_event_add_creates_record_of_new_milestone_and_links_index(self) -> None:
        self.write("knowledge/index.md", "# 문서 인덱스\n\n| 문서 | 설명 |\n| --- | --- |\n| [사건 기록 M0](episodic/Events-M0.md) | M0 진행 중의 사건 |\n| [로드맵](prospective/Roadmap.md) | 할 일 |\n")
        self.run_task("start", "M1-T1")
        code, output = self.run_command("event", "add", "사용자 결정", "다음 일을 시작한다", "--task", "M1-T1")
        self.assertEqual(code, 0, output)
        events = self.read("knowledge/episodic/Events-M1.md")
        self.assertTrue(events.startswith("# 사건 기록 M1 다음\n\n이 문서는 마일스톤 M1이"))
        self.assertIn("[문서 인덱스](../index.md)", events)
        self.assertIn("- E2 사용자 결정: 다음 일을 시작한다\n", events)
        self.assertIn("| [사건 기록 M0](episodic/Events-M0.md) | M0 진행 중의 사건 |\n| [사건 기록 M1](episodic/Events-M1.md) | M1 다음 진행 중의 사건 |\n", self.read("knowledge/index.md"))

    def test_event_for_a_new_milestone_before_its_first_task_starts(self) -> None:
        code, output = self.run_command("event", "add", "사용자 요청", "다음 일을 한다", "--task", "M1-T1")
        self.assertEqual(code, 0, output)
        self.assertIn("- E2 사용자 요청: 다음 일을 한다\n", self.read("knowledge/episodic/Events-M1.md"))
        self.assertNotIn("E2", self.read("knowledge/episodic/Events-M0.md"))
        self.assert_checks_pass()
        code, output = self.run_task("start", "M1-T1")
        self.assertEqual(code, 0, output)
        self.assert_checks_pass()

    def test_event_of_an_issue_or_an_earlier_task_goes_to_the_milestone_in_progress(self) -> None:
        self.assertEqual(self.run_task("start", "M1-T1")[0], 0)
        for task in ("I2", "M0-T1"):
            code, output = self.run_command("event", "add", "사용자 요청", f"{task}에 대해", "--task", task)
            self.assertEqual(code, 0, output)
            self.assertIn(f"  - 작업: {task}\n", self.read("knowledge/episodic/Events-M1.md"))
        self.assertNotIn("I2에 대해", self.read("knowledge/episodic/Events-M0.md"))
        self.assert_checks_pass()

    def test_fact_add_and_replace(self) -> None:
        code, output = self.run_command("fact", "add", "결정", "방식 A로 한다", "--basis", "E1", "M0-T2")
        self.assertEqual(code, 0, output)
        self.assertTrue(output.startswith("S1: "))
        facts = self.read("knowledge/semantic/Facts.md")
        self.assertTrue(facts.startswith("# 사실·결정 목록\n"))
        self.assertIn("- S1 결정: 방식 A로 한다\n  - 등록일: 2026-11-01\n  - 근거: E1, M0-T2\n  - 상태: 유효\n", facts)
        self.assertEqual(self.run_command("fact", "add", "선호", "짧게 쓴다", "--basis", "M0-T2")[0], 1)
        code, output = self.run_command("fact", "replace", "S1", "결정", "방식 B로 한다", "--basis", "E1")
        self.assertEqual(code, 0, output)
        facts = self.read("knowledge/semantic/Facts.md")
        self.assertIn("  - 상태: 대체됨, S2\n- S2 결정: 방식 B로 한다\n", facts)
        self.assert_checks_pass()

    def test_run_start_stop_resume_end(self) -> None:
        self.assertEqual(self.run_command("run", "start", "M0-T2", "M1")[0], 0)
        log = self.read("knowledge/episodic/AutonomousRunLog.md")
        self.assertIn("## 지금 실행\n\n- 범위: M0-T2 ~ M1\n- 시작일: 2026-11-01\n- 상태: 진행\n", log)
        self.assertEqual(self.run_command("run", "start", "M0-T2", "M1")[0], 1)
        self.assertEqual(self.run_command("run", "stop", "--reason", "물을 것이 생겼다")[0], 0)
        self.assertIn("- 상태: 멈춤\n- 멈춘 이유: 물을 것이 생겼다\n", self.read("knowledge/episodic/AutonomousRunLog.md"))
        self.assertEqual(self.run_command("run", "resume")[0], 0)
        self.assertNotIn("멈춘 이유", self.read("knowledge/episodic/AutonomousRunLog.md"))
        code, output = self.run_command("run", "end", "--note", "멈추지 않았다.")
        self.assertEqual(code, 0, output)
        log = self.read("knowledge/episodic/AutonomousRunLog.md")
        self.assertIn("## 지금 실행\n\n없음\n", log)
        self.assertTrue(log.endswith("## 지난 실행\n\n- 2026-11-01 ~ 2026-11-01, M0-T2 ~ M1: 마침. 멈추지 않았다.\n"))
        self.assert_checks_pass()


class PlaceholderPreservationTest(_RecordsBase):
    """@doc: knowledge/semantic/design/Checkers.md#25-기록-명령"""

    def setUp(self) -> None:
        super().setUp()
        for args in (("init", "-q"), ("add", "-A"), ("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "base")):
            subprocess.run(["git", "-C", str(self.root), *args], check=True, capture_output=True)

    def test_committed_placeholder_can_be_replaced(self) -> None:
        self.write("knowledge/episodic/Ongoing.md", _ONGOING.replace("- 아직 없음", "- 방식 A로 한다."))
        self.assert_checks_pass()

    def test_files_from_git_lists_changes_since_record(self) -> None:
        self.write("src/new.py", "x = 1\n")
        code, output = self.run_task("files", "M0-T2", "--from-git")
        self.assertEqual(code, 0, output)
        self.assertIn("### 변경 파일\n- `src/new.py`", self.read("knowledge/episodic/Ongoing.md"))


class FragmentRecordsTest(_RecordsBase):
    """@doc: knowledge/semantic/design/Records.md#9-기록-조각-m17-t5"""

    def setUp(self) -> None:
        super().setUp()
        self.write("projinit.toml", "[integrations.orca]\nenabled = true\n")
        self.write("knowledge/prospective/Issue.md", _ISSUE + "- [ ] I3 할 일에 딸린 문제\n  - 연결 작업: M1-T1\n")
        self.git(self.root, "init", "-q")
        self.commit(self.root, "base")
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        self.linked = Path(holder.name).resolve() / "wt"
        self.git(self.root, "worktree", "add", "-q", str(self.linked))

    def git(self, root: Path, *args: str) -> None:
        identity = ("-c", "user.name=t", "-c", "user.email=t@t", "-c", "core.hooksPath=/dev/null")
        subprocess.run(["git", "-C", str(root), *identity, *args], check=True, capture_output=True)

    def commit(self, root: Path, message: str) -> None:
        self.git(root, "add", "-A")
        self.git(root, "commit", "-q", "-m", message)

    def run_at(self, root: Path, *args: str) -> tuple[int, str]:
        output = io.StringIO()
        with redirect_stdout(output):
            code = main([*args, "--root", str(root), "--date", "2026-11-01"])
        return code, output.getvalue()

    def problems(self, root: Path) -> list[str]:
        return [problem.message for problem in collect_problems(load_project(root))]

    def fragment(self, work_id: str, root: Path | None = None) -> Path:
        return (root or self.linked) / "knowledge/episodic/tasks" / f"{work_id}.md"

    def bring_fragments(self) -> None:
        """Stand in for merging the worktree branch: copy its fragments into the main working tree."""
        shutil.copytree(self.linked / "knowledge/episodic/tasks", self.root / "knowledge/episodic/tasks", dirs_exist_ok=True)

    def test_commands_write_only_the_fragment(self) -> None:
        shared = ["prospective/Roadmap.md", "prospective/Issue.md", "episodic/Ongoing.md", "episodic/Done.md"]
        before = [(self.linked / "knowledge" / name).read_text(encoding="utf-8") for name in shared]
        for args in (
            ("start", "M1-T1", "--plan", "한다."),
            ("log", "M1-T1", "반쯤 했다."),
            ("decide", "M1-T1", "방식 A로 한다.", "--event", "E1"),
            ("files", "M1-T1", "src/a.py"),
        ):
            code, output = self.run_at(self.linked, *args)
            self.assertEqual(code, 0, output)
        self.assertEqual(output.strip(), "M1-T1: knowledge/episodic/tasks/M1-T1.md")
        self.assertEqual([(self.linked / "knowledge" / name).read_text(encoding="utf-8") for name in shared], before)
        text = self.fragment("M1-T1").read_text(encoding="utf-8")
        self.assertIn("## M1-T1 할 일\n\n- 상태: 진행\n- 시작일: 2026-11-01\n", text)
        self.assertIn("- 2026-11-01: 반쯤 했다.\n\n### 결정 사항\n- 방식 A로 한다. (사용자 결정, E1)\n\n### 변경 파일\n- `src/a.py`", text)
        self.assertEqual(self.problems(self.linked), [])
        statuses = {view.item.id: view.item.status for view in load_tasks(load_project(self.linked))}
        self.assertEqual((statuses["M1-T1"], statuses["I3"]), ("~", "~"))
        code, output = self.run_at(self.linked, "done", "M1-T1", "--result", "됨.", "--facts", "없음.", "--canon", "없음.", "--verify", "통과")
        self.assertEqual(code, 0, output)
        self.assertEqual([(self.linked / "knowledge" / name).read_text(encoding="utf-8") for name in shared], before)
        text = self.fragment("M1-T1").read_text(encoding="utf-8")
        self.assertIn("- 상태: 완료\n- 시작일: 2026-11-01\n- 완료일: 2026-11-01\n", text)
        self.assertIn("### 결과\n- 됨.\n\n### 검증\n- 통과", text)
        self.assertEqual(self.problems(self.linked), [])
        self.assertIn("기록 조각", self.run_at(self.linked, "show")[1] + self.run_at(self.linked, "show", "M1-T1")[1])

    def run_event(self, root: Path, *args: str) -> tuple[int, str]:
        output = io.StringIO()
        with redirect_stdout(output):
            code = command_main("event", ["add", *args, "--root", str(root), "--date", "2026-11-01"])
        return code, output.getvalue()

    def test_event_in_a_worktree_with_only_a_fragment_goes_to_its_milestone(self) -> None:
        self.assertEqual(self.run_at(self.linked, "start", "M1-T1", "--plan", "한다.")[0], 0)
        code, output = self.run_event(self.linked, "사용자 요청", "새 일을 넓힌다", "--task", "M1-T1")
        self.assertEqual(code, 0, output)
        # The linked issue follows the fragment, so its event also goes to M1.
        code, output = self.run_event(self.linked, "사용자 요청", "딸린 문제를 본다", "--task", "I3")
        self.assertEqual(code, 0, output)
        events = (self.linked / "knowledge/episodic/Events-M1.md").read_text(encoding="utf-8")
        self.assertIn("- E2 사용자 요청: 새 일을 넓힌다\n", events)
        self.assertIn("- E3 사용자 요청: 딸린 문제를 본다\n", events)
        self.assertNotIn("E2", (self.linked / "knowledge/episodic/Events-M0.md").read_text(encoding="utf-8"))
        self.assertEqual(self.problems(self.linked), [])

    def test_fold_points_event_links_at_the_folded_records(self) -> None:
        from projinit.check_docs import check_links

        self.assertEqual(self.run_at(self.linked, "start", "M1-T1", "--plan", "한다.")[0], 0)
        self.assertEqual(self.run_at(self.linked, "start", "M1-T2", "--plan", "한다.")[0], 0)
        for args in (
            ("사용자 요청", "일을 넓힌다", "--task", "M1-T1", "--basis", "[기록](tasks/M1-T1.md)"),
            ("사용자 결정", "방식 A", "--task", "M1-T1", "--basis", "[계획](tasks/M1-T1.md#계획), [다른 일](tasks/M1-T2.md \"선택\")"),
        ):
            code, output = self.run_event(self.linked, *args)
            self.assertEqual(code, 0, output)
        def event_link_problems(root: Path) -> list[str]:
            # The fixture has no index or rule documents, so only the links of the events are looked at.
            events = root / "knowledge/episodic/Events-M1.md"
            found = [problem.message for problem in check_links(load_project(root)) if problem.path == events]
            return [message for message in found if "index.md" not in message and "procedural/" not in message]

        self.assertEqual(event_link_problems(self.linked), [])
        code, output = self.run_at(self.linked, "done", "M1-T1", "--result", "됨.", "--facts", "없음.", "--canon", "없음.", "--verify", "통과")
        self.assertEqual(code, 0, output)
        self.bring_fragments()
        shutil.copy(self.linked / "knowledge/episodic/Events-M1.md", self.root / "knowledge/episodic/Events-M1.md")
        self.commit(self.root, "merge")
        code, output = self.run_at(self.root, "fold")
        self.assertEqual(code, 0, output)
        self.assertFalse((self.root / "knowledge/episodic/tasks").exists() and any((self.root / "knowledge/episodic/tasks").iterdir()))
        events = self.read("knowledge/episodic/Events-M1.md")
        self.assertIn("  - 근거: [기록](Done.md#m1-t1-할-일)\n", events)
        self.assertIn("  - 근거: [계획](Done.md#m1-t1-할-일), [다른 일](Ongoing.md#m1-t2-다른-일 \"선택\")\n", events)
        self.assertEqual(event_link_problems(self.root), [])
        self.assertEqual(self.problems(self.root), [])

    def test_refusals_keep_records_apart(self) -> None:
        code, output = self.run_at(self.linked, "log", "M0-T2", "글.")
        self.assertEqual(code, 1)
        self.assertIn("주 작업 트리에서 시작한 작업은 주 작업 트리에서 기록한다", output)
        self.assertEqual(self.run_at(self.linked, "fold")[0], 1)
        self.assertEqual(self.run_at(self.linked, "start", "M1-T1")[0], 0)
        self.assertIn("기록 조각이 이미 있음", self.run_at(self.linked, "start", "M1-T1")[1])
        self.bring_fragments()
        code, output = self.run_at(self.root, "log", "M1-T1", "글.")
        self.assertEqual(code, 1)
        self.assertIn("먼저 task fold로 합친다", output)
        self.assertIn("기록 조각이 없는 작업: M1-T2", self.run_at(self.root, "fold", "M1-T2")[1])

    def test_checker_reports_fragments_out_of_place(self) -> None:
        self.assertEqual(self.run_at(self.linked, "start", "M1-T1")[0], 0)
        self.bring_fragments()
        roadmap = self.root / "knowledge/prospective/Roadmap.md"
        roadmap.write_text(roadmap.read_text(encoding="utf-8").replace("- [ ] M1-T1", "- [~] M1-T1"), encoding="utf-8")
        ongoing = self.root / "knowledge/episodic/Ongoing.md"
        ongoing.write_text(ongoing.read_text(encoding="utf-8") + "\n## M1-T1 할 일\n\n- 시작일: 2026-11-01\n\n### 계획\n- 한다.\n", encoding="utf-8")
        problems = self.problems(self.root)
        self.assertIn("M1-T1: 기록 조각과 진행 중·완료 기록에 함께 있음", problems)
        self.assertTrue(any("기록 조각이 있는데 로드맵·이슈 줄이 [ ]가 아님([~])" in problem for problem in problems))

    def test_fold_moves_fragments_marks_lines_and_archives(self) -> None:
        for args in (
            ("start", "M1-T1"),
            ("done", "M1-T1", "--result", "됨.", "--facts", "없음.", "--canon", "없음.", "--verify", "통과"),
            ("cancel", "M1-T2", "--reason", "필요 없어졌다."),
        ):
            code, output = self.run_at(self.linked, *args)
            self.assertEqual(code, 0, output)
        self.bring_fragments()
        self.commit(self.root, "merge")
        code, output = self.run_at(self.root, "fold")
        self.assertEqual(code, 0, output)
        self.assertIn("M1이 닫혀 완료 기록을 Done-M1.md로 보관했다", output)
        roadmap = self.read("knowledge/prospective/Roadmap.md")
        self.assertIn("- [x] M1-T1 할 일\n- [x] M1-T2 다른 일 (취소)\n", roadmap)
        self.assertIn("- [x] I3 할 일에 딸린 문제", self.read("knowledge/prospective/Issue.md"))
        archive = self.read("knowledge/episodic/Done-M1.md")
        self.assertIn("## M1-T1 할 일\n\n- 시작일: 2026-11-01\n- 완료일: 2026-11-01\n", archive)
        self.assertIn("- 취소: 필요 없어졌다.", archive)
        self.assertFalse((self.root / "knowledge/episodic/tasks/M1-T1.md").exists())
        self.assertEqual(self.problems(self.root), [])

    def test_fold_of_work_in_progress_starts_it_and_its_issue(self) -> None:
        self.assertEqual(self.run_at(self.linked, "start", "M1-T1", "--plan", "한다.")[0], 0)
        self.bring_fragments()
        self.commit(self.root, "merge")
        code, output = self.run_at(self.root, "fold", "M1-T1")
        self.assertEqual(code, 0, output)
        self.assertIn("- [~] M1-T1 할 일", self.read("knowledge/prospective/Roadmap.md"))
        self.assertIn("- [~] I3 할 일에 딸린 문제", self.read("knowledge/prospective/Issue.md"))
        ongoing = self.read("knowledge/episodic/Ongoing.md")
        self.assertTrue(ongoing.index("## M0-T2") < ongoing.index("## M1-T1 할 일\n\n- 시작일: 2026-11-01"))
        self.assertEqual(self.problems(self.root), [])
        self.assertEqual(self.run_at(self.root, "log", "M1-T1", "이어서 한다.")[0], 0)

    def test_removing_a_committed_fragment_without_folding_is_caught(self) -> None:
        self.assertEqual(self.run_at(self.linked, "start", "M1-T1", "--plan", "한다.")[0], 0)
        self.bring_fragments()
        self.commit(self.root, "merge")
        self.fragment("M1-T1", self.root).unlink()
        self.assertIn("M1-T1: 기록 조각이 진행 중·완료 기록에 합쳐지지 않고 사라짐", self.problems(self.root))

    def test_main_working_tree_keeps_writing_the_shared_records(self) -> None:
        code, output = self.run_at(self.root, "start", "M1-T2")
        self.assertEqual(code, 0, output)
        self.assertIn("- [~] M1-T2 다른 일", self.read("knowledge/prospective/Roadmap.md"))
        self.assertFalse((self.root / "knowledge/episodic/tasks").exists())

