"""Tests of rule item IDs, rule usage and rule candidates (rule_ids.py, rules.py).

@doc: knowledge/semantic/design/Learning.md#11-테스트-m19-t2
"""

import io
import json
from contextlib import redirect_stdout

from projinit.check_tasks import collect_problems
from projinit.config import load_project
from projinit.events import check_events, parse_events
from projinit.records import command_main
from projinit.rule_ids import rule_problem, rule_sections
from projinit.rules import add_candidates, main, rule_candidates, rule_usage
from projinit.signals import Signal
from tests.support import RepoTestCase

_TASK_RULE = """# 작업 관리 규칙

## 4. 작업 흐름

### 4.10 결정 미루기

미룬다.

### 4.14 사건 기록

적는다.

```markdown
## 9. 예시 안의 제목
```

## 6. 문서 형식

형식.
"""
_COMMIT_RULE = "# 커밋 규칙\n\n## 1. 목적\n\n목적.\n\n## 3. 메시지 형식\n\n형식.\n"
_ROADMAP = """# 로드맵

## M0 하나

- [x] M0-T1 첫

## M1 둘

- [x] M1-T1 둘째

## M2 셋

- [x] M2-T1 셋째
- [~] M2-T2 넷째
"""
_DONE = """# 완료

이 문서는 끝난 작업의 상세 기록이다.

{records}"""
_RECORD = """## {id} {title}

- 시작일: {start}
- 완료일: {start}

### 계획
- 한다.

### 진행 기록
- {start}: 했다.

### 결정 사항
- {decision}

### 변경 파일
- `a.py`

### 결과
- 됨.

### 검증
- 통과

"""
_ONGOING = """# 진행 중

이 문서는 진행 중인 작업을 적는다.

## M2-T2 넷째

- 시작일: 2026-12-20

### 계획
- 한다.

### 진행 기록
- 2026-12-20: 시작했다.

### 결정 사항
- 아직 없음
"""
_EVENTS = """# 사건 기록 M2 셋

이 문서는 사건을 적는다.

- E1 사용자 결정: 미루지 않고 바로 묻는다
  - 날짜: 2026-12-20
  - 작업: M2-T2
  - 주체: 사용자 → 리드
  - 규칙: TaskRule#4.10
- E2 수락: 규칙대로 했다
  - 날짜: 2026-12-20
  - 작업: M2-T2
  - 주체: 리드 → core
  - 근거: [사건 기록](../procedural/TaskRule.md#414-사건-기록)
- E3 반려: 검사가 실패한다
  - 날짜: 2026-12-20
  - 작업: M2-T2
  - 주체: 리드 → core
  - 반려 기준: 완료 조건 미달
  - 고칠 점: 고친다
- E4 반려: 또 실패한다
  - 날짜: 2026-12-21
  - 작업: M2-T2
  - 주체: 리드 → core
  - 반려 기준: 완료 조건 미달
  - 고칠 점: 다시 고친다
"""


def _signal(kind: str, key: str, day: str = "2026-12-21") -> Signal:
    return Signal(f"{day}T00:00:00+00:00", kind, key, key, "0.12.0")


class _RulesBase(RepoTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.write("projinit.toml", "")
        self.write("knowledge/procedural/TaskRule.md", _TASK_RULE)
        self.write("knowledge/procedural/CommitRule.md", _COMMIT_RULE)
        self.write("knowledge/prospective/Roadmap.md", _ROADMAP)
        self.write("knowledge/prospective/Issue.md", "# 이슈\n")
        decision = "[결정 미루기](../procedural/TaskRule.md#410-결정-미루기)대로 했다"
        self.write("knowledge/episodic/Done.md", _DONE.format(records=_RECORD.format(id="M2-T1", title="셋째", start="2026-12-15", decision="없음")))
        self.write("knowledge/episodic/Done-M1.md", _DONE.format(records=_RECORD.format(id="M1-T1", title="둘째", start="2026-12-10", decision=decision)))
        self.write("knowledge/episodic/Done-M0.md", _DONE.format(records=_RECORD.format(id="M0-T1", title="첫", start="2026-12-01", decision=decision)))
        self.write("knowledge/episodic/Ongoing.md", _ONGOING)
        self.write("knowledge/episodic/Events-M2.md", _EVENTS)

    def project(self):
        return load_project(self.root)

    def run_main(self, *args: str) -> tuple[int, str]:
        output = io.StringIO()
        with redirect_stdout(output):
            code = main([*args, "--root", str(self.root)])
        return code, output.getvalue()


class RuleIdTest(_RulesBase):
    """@doc: knowledge/semantic/design/Learning.md#103-규칙-항목-id"""

    def test_sections_are_numbered_headings_outside_code(self) -> None:
        sections = rule_sections(self.project())
        self.assertEqual(sorted(sections), ["CommitRule#1", "CommitRule#3", "TaskRule#4", "TaskRule#4.10", "TaskRule#4.14", "TaskRule#6"])
        self.assertEqual(sections["TaskRule#4.10"].anchor, "410-결정-미루기")
        self.assertEqual(sections["TaskRule#4.10"].title, "결정 미루기")
        self.assertFalse(sections["TaskRule#4"].leaf)
        self.assertTrue(sections["TaskRule#6"].leaf)

    def test_problems_of_rule_ids(self) -> None:
        sections = rule_sections(self.project())
        self.assertIsNone(rule_problem("TaskRule#4.10", sections))
        self.assertIn("규칙 형식 오류", rule_problem("TaskRule 4.10", sections))
        self.assertIn("없는 규칙 문서", rule_problem("NoRule#1", sections))
        self.assertIn("없는 규칙 절", rule_problem("TaskRule#4.99", sections))

    def test_event_add_rule_writes_the_field(self) -> None:
        output = io.StringIO()
        with redirect_stdout(output):
            code = command_main("event", ["add", "사용자 결정", "규칙과 다르게 정한다", "--task", "M2-T2", "--rule", "TaskRule#4.10", "--root", str(self.root), "--date", "2026-12-22"])
        self.assertEqual(code, 0, output.getvalue())
        self.assertTrue(self.root.joinpath("knowledge/episodic/Events-M2.md").read_text(encoding="utf-8").endswith("  - 주체: 사용자 → 리드\n  - 규칙: TaskRule#4.10\n"))
        self.assertEqual(collect_problems(self.project()), [])

    def test_event_add_refuses_an_unknown_rule(self) -> None:
        output = io.StringIO()
        with redirect_stdout(output):
            code = command_main("event", ["add", "사용자 결정", "다르게 정한다", "--task", "M2-T2", "--rule", "TaskRule#9", "--root", str(self.root)])
        self.assertEqual(code, 1)
        self.assertIn("없는 규칙 절: TaskRule#9", output.getvalue())
        self.assertEqual(self.root.joinpath("knowledge/episodic/Events-M2.md").read_text(encoding="utf-8"), _EVENTS)

    def test_event_check_reads_the_rule_field(self) -> None:
        path = self.write("knowledge/episodic/Events-M2.md", _EVENTS.replace("TaskRule#4.10", "TaskRule-4.10"))
        events = {path: parse_events(path)[0]}
        found = [problem.message for problem in check_events(events, {"M2-T2"}, {2}, None, rule_sections(self.project()))]
        self.assertEqual(found, ["E1: 규칙 형식 오류: '<규칙 문서 이름>#<절 번호>'여야 함 (예: TaskRule#4.10): TaskRule-4.10"])
        self.write("knowledge/episodic/Events-M2.md", _EVENTS.replace("TaskRule#4.10", "TaskRule#5"))
        self.assertTrue(any("없는 규칙 절: TaskRule#5" in problem.message for problem in collect_problems(self.project())))


class UsageTest(_RulesBase):
    """@doc: knowledge/semantic/design/Learning.md#104-쓰임과-후보"""

    def test_counts_help_blocks_and_bypasses(self) -> None:
        usage, since = rule_usage(self.project(), [_signal("check-fail", "check_commits: 제목 형식"), _signal("check-fail", "custom: x")])
        self.assertEqual(since, "2026-12-01")
        by_id = {entry.id: entry for entry in usage}
        self.assertEqual((by_id["TaskRule#4.10"].helped, by_id["TaskRule#4.10"].bypassed), (2, 1))
        self.assertEqual(by_id["TaskRule#4.10"].events, ["E1"])
        self.assertEqual((by_id["TaskRule#4.14"].helped, by_id["TaskRule#4.14"].blocked), (1, 2))
        self.assertEqual(by_id["CommitRule#3"].blocked, 1)
        self.assertTrue(by_id["CommitRule#1"].unused)
        self.assertFalse(by_id["TaskRule#4"].unused)
        self.assertFalse(by_id["CommitRule#3"].unused)

    def test_sections_kept_by_a_checker_are_not_unused(self) -> None:
        self.write("knowledge/procedural/TaskRule.md", _TASK_RULE.replace("## 6. 문서 형식\n", "## 6. 문서 형식\n\n### 6.1 로드맵\n\n로드맵.\n"))
        usage, _ = rule_usage(self.project(), [])
        by_id = {entry.id: entry for entry in usage}
        self.assertEqual((by_id["CommitRule#3"].checkers, by_id["CommitRule#3"].unused), (["check_commits"], False))
        self.assertEqual((by_id["TaskRule#6.1"].checkers, by_id["TaskRule#6.1"].unused), (["check_tasks"], False))
        self.assertEqual((by_id["CommitRule#1"].checkers, by_id["CommitRule#1"].unused), ([], True))
        targets = [item.target for item in rule_candidates(self.project(), []) if item.kind == "지우기"]
        self.assertNotIn("CommitRule#3", targets)
        self.assertNotIn("TaskRule#6.1", targets)
        self.assertIn("CommitRule#1", targets)
        output = self.run_main("usage")[1]
        self.assertIn("CommitRule#3 메시지 형식: 도운 일 0, 막은 일 0, 우회 0 (검사기: check_commits)", output)
        self.assertIn("TaskRule#6.1 로드맵: 도운 일 0, 막은 일 0, 우회 0 (검사기: check_tasks)", output)

    def test_no_delete_candidates_before_three_milestones(self) -> None:
        self.write("knowledge/prospective/Roadmap.md", _ROADMAP.replace("- [x] M0-T1", "- [ ] M0-T1"))
        usage, since = rule_usage(self.project(), [])
        self.assertIsNone(since)
        self.assertFalse(any(entry.unused for entry in usage))

    def test_usage_command(self) -> None:
        code, output = self.run_main("usage")
        self.assertEqual(code, 0)
        self.assertIn("TaskRule#4.10 결정 미루기: 도운 일 2, 막은 일 0, 우회 1", output)
        self.assertIn("CommitRule#1 목적: 도운 일 0, 막은 일 0, 우회 0 (지울 후보)", output)
        code, output = self.run_main("usage", "--json")
        data = json.loads(output)
        self.assertEqual(data["since"], "2026-12-01")
        self.assertIn("TaskRule#6", [entry["id"] for entry in data["rules"]])


class CandidateTest(_RulesBase):
    """@doc: knowledge/semantic/design/Learning.md#104-쓰임과-후보"""

    def signals(self) -> list[Signal]:
        return [_signal("check-fail", "check_commits: 커밋 제목 형식 <값>")] * 4 + [_signal("stop-limit", "stop-limit")] * 2

    def test_picks_from_signals_rejections_bypasses_and_unused(self) -> None:
        found = [(item.kind, item.target, item.basis) for item in rule_candidates(self.project(), self.signals())]
        self.assertEqual(
            found,
            [
                ("고치기", "CommitRule#3", "check-fail `check_commits: 커밋 제목 형식 <값>` 4번"),
                ("고치기", "", "반려 M2-T2 완료 조건 미달 2번, E3, E4"),
                ("고치기", "TaskRule#4.10", "우회 TaskRule#4.10 1번, E1"),
                ("지우기", "CommitRule#1", "쓰임 없음 CommitRule#1 최근 세 마일스톤"),
            ],
        )

    def test_unknown_checker_asks_for_a_new_rule(self) -> None:
        item = rule_candidates(self.project(), [_signal("check-fail", "custom: 무엇")] * 3)[0]
        self.assertEqual((item.kind, item.target, item.other_choice), ("더하기", "", "규칙을 더한다"))

    def test_add_writes_review_items_once(self) -> None:
        project = self.project()
        change = add_candidates(project, rule_candidates(project, self.signals()), "2026-12-22")
        self.assertEqual(change.id, "R1, R2, R3")
        text = next(iter(change.files.values()))
        self.assertTrue(text.startswith("# 검토 대기 목록\n\n이 문서는 사용자 검토를 미룬 결정을 적는다."))
        self.assertIn(
            "- [ ] R1 규칙 후보: CommitRule#3 `커밋 제목 형식 <값>`\n"
            "  - 작업: M2-T2\n"
            "  - 등록일: 2026-12-22\n"
            "  - 잠정 결정: 지금 규칙을 그대로 둔다\n"
            "  - 다른 선택지: CommitRule#3 절을 고친다\n"
            "  - 미룬 이유: 규칙 변경은 사람이 승인해야 한다\n"
            "  - 근거: check-fail `check_commits: 커밋 제목 형식 <값>` 4번\n",
            text,
        )
        self.assertNotIn("지운다", text)
        self.assertNotIn("쓰임 없음", text)
        self.assertIn("  - 다른 선택지: 관련 규칙을 고친다\n", text)
        self.write("knowledge/prospective/ReviewQueue.md", text)
        self.assertEqual(collect_problems(self.project()), [])
        more = self.signals() + [_signal("check-fail", "check_commits: 커밋 제목 형식 <값>")]
        self.assertEqual(add_candidates(self.project(), rule_candidates(self.project(), more), "2026-12-23").files, {})

    def test_add_uses_the_last_finished_work_without_ongoing(self) -> None:
        self.write("knowledge/episodic/Ongoing.md", "# 진행 중\n\n이 문서는 진행 중인 작업을 적는다.\n\n없음\n")
        change = add_candidates(self.project(), rule_candidates(self.project(), []), "2026-12-22")
        self.assertIn("  - 작업: M2-T1\n", next(iter(change.files.values())))

    def test_candidates_command_lists_and_adds(self) -> None:
        self.write("knowledge/prospective/Roadmap.md", _ROADMAP.replace("## M0 하나\n\n- [x] M0-T1 첫\n\n", "").replace("M1", "M0").replace("M2", "M1"))
        (self.root / "knowledge/episodic/Done-M0.md").unlink()
        self.write("knowledge/episodic/Done-M0.md", _DONE.format(records=_RECORD.format(id="M0-T1", title="둘째", start="2026-12-10", decision="없음")))
        self.write("knowledge/episodic/Done.md", _DONE.format(records=_RECORD.format(id="M1-T1", title="셋째", start="2026-12-15", decision="없음")))
        (self.root / "knowledge/episodic/Done-M1.md").unlink()
        (self.root / "knowledge/episodic/Events-M2.md").rename(self.root / "knowledge/episodic/Events-M1.md")
        self.write("knowledge/episodic/Events-M1.md", _EVENTS.replace("M2", "M1"))
        self.write("knowledge/episodic/Ongoing.md", _ONGOING.replace("M2-T2", "M1-T2"))
        code, output = self.run_main("candidates")
        self.assertEqual(code, 0)
        self.assertIn("고치기: 규칙 후보: TaskRule#4.10 결정 미루기 (근거: 우회 TaskRule#4.10 1번, E1)", output)
        self.assertEqual(len(json.loads(self.run_main("candidates", "--json")[1])), 2)
        code, output = self.run_main("candidates", "--add")
        self.assertEqual(code, 0, output)
        self.assertTrue(output.startswith("R1, R2: "))
        self.assertIn("새로 올릴 규칙 후보 없음", self.run_main("candidates", "--add")[1])

    def test_delete_candidates_are_only_shown(self) -> None:
        deletes = [item for item in rule_candidates(self.project(), []) if item.kind == "지우기"]
        self.assertTrue(deletes)
        self.assertFalse(any(item.addable for item in deletes))
        self.assertEqual(add_candidates(self.project(), deletes, "2026-12-22").files, {})
        code, output = self.run_main("candidates")
        self.assertEqual(code, 0)
        self.assertIn("지우기: 규칙 후보: CommitRule#1 목적 (근거: 쓰임 없음 CommitRule#1 최근 세 마일스톤) (올리지 않음", output)
        self.assertNotIn("올리지 않음", next(line for line in output.splitlines() if line.startswith("고치기:")))
        listed = json.loads(self.run_main("candidates", "--json")[1])
        self.assertEqual({item["kind"] for item in listed if not item["addable"]}, {"지우기"})
        code, output = self.run_main("candidates", "--add")
        self.assertEqual(code, 0, output)
        queue = self.root.joinpath("knowledge/prospective/ReviewQueue.md").read_text(encoding="utf-8")
        self.assertIn("규칙 후보: TaskRule#4.10", queue)
        self.assertNotIn("쓰임 없음", queue)
