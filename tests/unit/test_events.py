"""Tests for event records.

@doc: knowledge/semantic/design/Checkers.md#61-사건-기록-검사
"""

from tests.support import RepoTestCase
from projinit import lang
from projinit.check_tasks import Record, WorkItem, check_decision_events, current_milestones
from projinit.events import check_event_placement, event_milestone, check_event_preservation, check_events, parse_events

_GOOD = """# 사건 기록 M1

- E1 사용자 결정: 화면을 둘로 나눈다
  - 날짜: 2026-11-01
  - 작업: M1-T1
  - 주체: 사용자 → 리드
- E2 반려: 보고에 검사 결과가 없다
  - 날짜: 2026-11-02
  - 작업: M1-T1
  - 주체: 리드 → alpha
  - 반려 기준: 근거 없음
  - 고칠 점: 검사 출력을 붙인다
"""


class EventsTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Checkers.md#61-사건-기록-검사"""

    def parse(self, name: str, text: str) -> dict:
        path = self.write(f"knowledge/episodic/{name}", text)
        events, problems = parse_events(path)
        self.assertEqual(problems, [])
        return {path: events}

    def messages(self, problems: list) -> list[str]:
        return [problem.message for problem in problems]

    def test_good_record_passes(self) -> None:
        files = self.parse("Events-M1.md", _GOOD)
        events = next(iter(files.values()))
        self.assertEqual([(event.id, event.kind) for event in events], [("E1", "사용자 결정"), ("E2", "반려")])
        self.assertEqual(events[1].fields["반려 기준"], "근거 없음")
        self.assertEqual(check_events(files, {"M1-T1"}, {1}), [])

    def test_reports_malformed_event_line(self) -> None:
        path = self.write("knowledge/episodic/Events-M1.md", "- E1 요약만\n")
        self.assertEqual(self.messages(parse_events(path)[1]), ["사건 줄 형식 오류: '- E<n> <종류>: <요약>'이어야 함"])

    def test_reports_bad_fields(self) -> None:
        files = self.parse(
            "Events-M1.md",
            "- E1 잡담: 아무 말\n  - 날짜: 어제\n  - 작업: M9-T9\n  - 주체: 사용자\n- E2 반려: 이유 없음\n  - 날짜: 2026-11-02\n  - 작업: M1-T1\n  - 주체: 리드 → a\n  - 반려 기준: 싫음\n",
        )
        self.assertEqual(
            self.messages(check_events(files, {"M1-T1"}, {1})),
            [
                "E1: 모르는 사건 종류: 잡담 (사용자 요청, 사용자 결정, 맡김, 보고, 수락, 반려, 사용자에게 올림, 사용자에게 알림 중 하나)",
                "E1: 날짜 형식 오류: 어제",
                "E1: 로드맵·이슈에 없는 작업: M9-T9",
                "E1: 주체 형식 오류: '<누가> → <누구에게>'여야 함",
                "E2: 모르는 반려 기준: 싫음 (완료 조건 미달, 결함, 요청 밖, 결정 충돌, 근거 없음 중 하나)",
                "E2: 반려에 '고칠 점' 필드 없음",
            ],
        )

    def test_accepts_new_and_legacy_reject_criteria(self) -> None:
        for language in ("ko", "en"):
            with self.subTest(language=language), lang.using(language):
                table = lang.words()
                lines = []
                for number, criterion in enumerate(table.reject_criteria + table.legacy_reject_criteria, start=1):
                    lines.append(
                        f"- E{number} {table.kind_rejected}: case {number}\n"
                        f"  - {table.field_date}: 2026-11-02\n"
                        f"  - {table.field_task}: M1-T1\n"
                        f"  - {table.field_parties}: {table.actor_lead} → alpha\n"
                        f"  - {table.field_reject_reason}: {criterion}\n"
                        f"  - {table.field_to_fix}: fix {number}\n"
                    )
                files = self.parse("Events-M1.md", "".join(lines))
                self.assertEqual(check_events(files, {"M1-T1"}, {1}), [])

    def test_reports_missing_required_fields(self) -> None:
        files = self.parse("Events-M1.md", "- E1 보고: 끝냈다\n")
        self.assertEqual(
            self.messages(check_events(files, set(), {1})),
            ["E1: '날짜' 필드 없음", "E1: '작업' 필드 없음", "E1: '주체' 필드 없음"],
        )

    def test_numbers_run_across_documents(self) -> None:
        event = "  - 날짜: 2026-11-01\n  - 작업: M1-T1\n  - 주체: 사용자 → 리드\n"
        files = self.parse("Events-M1.md", f"- E1 보고: a\n{event}- E4 보고: b\n{event}")
        files |= self.parse("Events-M2.md", f"- E3 보고: c\n{event}- E1 보고: d\n{event}")
        self.assertEqual(
            self.messages(check_events(files, {"M1-T1"}, {1, 2})),
            ["E1: 사건 번호가 두 번 쓰임", "E1: 문서 안에서 사건 번호가 늘어나는 차례가 아님", "빠진 사건 번호: E2"],
        )

    def test_reports_bad_document_names(self) -> None:
        files = self.parse("Events-M7.md", "") | self.parse("Events-x.md", "")
        self.assertEqual(
            self.messages(check_events(files, set(), {1})),
            ["로드맵에 없는 마일스톤 M7의 사건 기록", "사건 기록 이름은 'Events-M<n>.md'여야 함"],
        )

    def test_new_events_go_to_a_milestone_in_progress(self) -> None:
        files = self.parse("Events-M1.md", _GOOD)
        self.assertEqual(check_event_placement(files, {"E1"}, {1}), [])
        self.assertEqual(check_event_placement(files, set(), set()), [])
        self.assertEqual(
            self.messages(check_event_placement(files, {"E1"}, {2, 3})),
            ["E2: 새 사건은 진행 중인 마일스톤의 사건 기록(Events-M2.md 또는 Events-M3.md)에 적어야 함"],
        )

    def test_event_milestone(self) -> None:
        self.assertEqual(event_milestone("M3-T1", {1, 2}), 3)
        self.assertEqual(event_milestone("M2-T4", {1, 2}), 2)
        self.assertEqual(event_milestone("M1-T1", {2}), 2)
        self.assertEqual(event_milestone("I5", {1, 2}), 2)
        self.assertEqual(event_milestone("M4-T1", set()), 4)
        self.assertIsNone(event_milestone("I5", set()))
        self.assertIsNone(event_milestone("", set()))

    def test_a_new_event_of_a_later_milestone_task_may_go_to_its_record(self) -> None:
        event = "- E2 사용자 요청: 다음 일\n  - 날짜: 2026-11-01\n  - 작업: {task}\n  - 주체: 사용자 → 리드\n"
        files = self.parse("Events-M3.md", event.format(task="M3-T1"))
        self.assertEqual(check_event_placement(files, set(), {2}), [])
        files = self.parse("Events-M3.md", event.format(task="I4"))
        self.assertEqual(len(check_event_placement(files, set(), {2})), 1)
        files = self.parse("Events-M1.md", event.format(task="M1-T1"))
        self.assertEqual(len(check_event_placement(files, set(), {2})), 1)

    def test_events_of_the_last_commit_are_kept(self) -> None:
        changed = _GOOD.replace("화면을 둘로 나눈다", "화면을 셋으로 나눈다").replace("- E2 반려", "- E3 반려")
        files = self.parse("Events-M1.md", changed)
        path = next(iter(files))
        self.assertEqual(
            self.messages(check_event_preservation(files, {path: _GOOD})),
            ["E1: 사건에서 지워지거나 바뀐 줄 1개, 예: - E1 사용자 결정: 화면을 둘로 나눈다", "E2: 마지막 커밋에 있던 사건이 이 문서에서 사라짐"],
        )

    def test_link_targets_may_change(self) -> None:
        old = _GOOD.replace("  - 주체: 사용자 → 리드\n", "  - 주체: 사용자 → 리드\n  - 근거: [I1](../Issue.md)\n", 1)
        files = self.parse("Events-M1.md", old.replace("../Issue.md", "../prospective/Issue.md"))
        self.assertEqual(check_event_preservation(files, {next(iter(files)): old}), [])


class EventTaskChecksTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Checkers.md#6-작업-관리-검사기"""

    def test_current_milestones(self) -> None:
        path = self.root / "Roadmap.md"
        tasks = [WorkItem("M1-T1", "x", path, 1), WorkItem("M2-T1", "~", path, 2), WorkItem("M3-T1", "~", path, 3)]
        self.assertEqual(current_milestones(tasks, []), {2, 3})
        done = [WorkItem("M1-T1", "x", path, 1), WorkItem("M2-T1", "x", path, 2), WorkItem("I3", "x", path, 3)]
        records = [
            Record("I3", path, 1, {"시작일": "2026-11-09"}),
            Record("M1-T1", path, 2, {"시작일": "2026-11-05"}),
            Record("M2-T1", path, 3, {"시작일": "2026-11-01"}),
        ]
        self.assertEqual(current_milestones(done, records), {1})
        records.append(Record("M2-T2", path, 4, {"시작일": "2026-11-05"}))
        self.assertEqual(current_milestones(done, records), {1, 2})
        self.assertEqual(current_milestones(done, []), set())

    def test_new_user_decisions_name_an_event(self) -> None:
        path = self.root / "Ongoing.md"
        old = Record("M1-T1", path, 1, lines=[("결정 사항", "- 예전 결정(사용자 결정).")])
        new = Record(
            "M1-T1",
            path,
            1,
            lines=[
                ("결정 사항", "- 예전 결정(사용자 결정)."),
                ("결정 사항", "- 둘로 나눈다(사용자 결정, E1)."),
                ("결정 사항", "- 셋으로 나눈다(사용자 결정)."),
                ("결정 사항", "- 넷으로 나눈다(사용자 결정, E9)."),
                ("진행 기록", "- 사용자 결정을 받았다."),
            ],
        )
        self.assertEqual(
            [problem.message for problem in check_decision_events([new], [old], {"E1"})],
            ["M1-T1: 사용자 결정에 사건 ID(E<n>)가 없음: - 셋으로 나눈다(사용자 결정).", "M1-T1: 없는 사건 ID: E9"],
        )
