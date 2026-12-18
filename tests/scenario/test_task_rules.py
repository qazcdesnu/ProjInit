"""Scenarios that break the task rules.

@doc: knowledge/semantic/design/Checkers.md#51-시나리오-테스트
"""

import unittest

from tests.scenario.project import ScenarioCase

_RECORD_BODY = "\n### 계획\n- 없음\n\n### 진행 기록\n- 없음\n\n### 결정 사항\n- 없음\n\n### 변경 파일\n- 없음\n\n### 결과\n- 없음\n"


class TaskRulesTest(ScenarioCase):
    """@doc: knowledge/semantic/design/Checkers.md#51-시나리오-테스트"""

    def test_in_progress_task_without_record(self) -> None:
        self.append("knowledge/prospective/Roadmap.md", "- [~] M0-T3 셋째\n")
        self.assert_caught("check_tasks", "M0-T3: 상태 [~]인데 진행 중 기록 없음")

    def test_issue_number_gap(self) -> None:
        self.append("knowledge/prospective/Issue.md", "- [ ] I4 넷째\n  - 등록일: 2026-11-01\n")
        self.assert_caught("check_tasks", "이슈 번호 차례 오류: I3이어야 함")

    def test_duplicate_issue(self) -> None:
        self.append("knowledge/prospective/Issue.md", "- [ ] I1 또\n  - 등록일: 2026-11-01\n")
        self.assert_caught("check_tasks", "I1")

    def test_record_of_unknown_task(self) -> None:
        self.append("knowledge/episodic/Ongoing.md", "\n## I77 모름\n\n- 시작일: 2026-11-01\n\n### 계획\n- x\n")
        self.assert_caught("check_tasks", "로드맵·이슈에 없는 작업의 기록: I77")

    def test_dependency_on_unknown_work(self) -> None:
        self.append("knowledge/prospective/Roadmap.md", "- [ ] M0-T3 셋째\n  - 의존: M7-T7\n")
        self.assert_caught("check_tasks", "M0-T3: 로드맵·이슈에 없는 의존 작업: M7-T7")

    def test_changed_done_record(self) -> None:
        self.replace("knowledge/episodic/Done.md", "- 처음 상태.", "- 바꾼 상태.")
        self.assert_caught("check_tasks", "M0-T1: 완료 기록에서 지워진 줄")

    def test_removed_done_record(self) -> None:
        text = self.read("knowledge/episodic/Done.md")
        self.write("knowledge/episodic/Done.md", text[: text.index("\n## M0-T1")] + "\n")
        self.assert_caught("check_tasks", "M0-T1")

    def test_done_task_without_record(self) -> None:
        self.append("knowledge/prospective/Roadmap.md", "- [x] M0-T3 셋째\n")
        self.assert_caught("check_tasks", "M0-T3: 상태 [x]인데 완료 기록 없음")

    def test_done_record_without_section(self) -> None:
        self.append("knowledge/prospective/Issue.md", "- [x] I3 셋째\n  - 등록일: 2026-11-01\n")
        self.replace("knowledge/episodic/Done.md", "\n## M0-T1", f"\n## I3 셋째\n\n- 시작일: 2026-11-01\n- 완료일: 2026-11-01\n{_RECORD_BODY}\n## M0-T1")
        self.assert_caught("check_tasks", "I3: '검증' 절 없음")

    def test_light_issue_without_result(self) -> None:
        self.replace("knowledge/prospective/Issue.md", "  - 경량: 오타를 고쳤다.", "  - 경량:")
        self.assert_caught("check_tasks", "경량")

    def test_finished_light_issue_without_date(self) -> None:
        self.replace("knowledge/prospective/Issue.md", "  - 완료일: 2026-11-01\n", "")
        self.assert_caught("check_tasks", "I1: 완료한 경량 이슈에 '완료일' 없음")

    def test_bad_date(self) -> None:
        self.replace("knowledge/episodic/Ongoing.md", "- 시작일: 2026-11-01", "- 시작일: 2026/11/01")
        self.assert_caught("check_tasks", "I2: '시작일' 날짜 형식 오류: 2026/11/01")

    def test_none_line_next_to_a_record(self) -> None:
        self.append("knowledge/episodic/Ongoing.md", "\n없음\n")
        self.assert_caught("check_tasks", "진행 중 기록이 있는데 '없음'이 남아 있음")

    def test_malformed_task_line(self) -> None:
        self.append("knowledge/prospective/Roadmap.md", "- [?] M0-T3 이상한 상태\n")
        self.assert_caught("check_tasks", "태스크 줄 형식 오류")

    def test_milestone_number_gap(self) -> None:
        self.append("knowledge/prospective/Roadmap.md", "\n## M2 셋째\n\n- [ ] M2-T1 x\n")
        self.assert_caught("check_tasks", "마일스톤 번호 차례 오류: M1이어야 함")

    def test_removed_progress_line(self) -> None:
        self.replace("knowledge/episodic/Ongoing.md", "- 2026-11-01: 목업을 만들었다.\n", "")
        self.assert_caught("check_tasks", "I2: 진행 중 기록에서 지워진 줄")

    def test_done_records_out_of_order(self) -> None:
        self.append("knowledge/prospective/Issue.md", "- [x] I3 셋째\n  - 등록일: 2026-11-01\n")
        self.append("knowledge/episodic/Done.md", f"\n## I3 셋째\n\n- 시작일: 2026-11-02\n- 완료일: 2026-11-02\n{_RECORD_BODY}\n### 검증\n- 없음\n")
        self.assert_caught("check_tasks", "완료 기록은 완료일이 늦은 것부터 놓아야 함")

    def test_archive_of_unknown_milestone(self) -> None:
        self.write("knowledge/episodic/Done-M5.md", "# 완료 M5\n\n[i](../index.md)\n")
        self.replace("knowledge/episodic/Done.md", "보관 문서로 옮긴다.", "보관 문서로 옮긴다. [M5](Done-M5.md).")
        self.assert_caught("check_tasks", "M5")

    def test_unknown_id_in_text(self) -> None:
        self.replace("knowledge/episodic/Ongoing.md", "- later를 만든다.", "- later를 만든다. M9-T9와 관련.")
        self.assert_caught("check_tasks", "알 수 없는 작업 ID 참조: M9-T9")

    def test_finished_issue_with_ongoing_record(self) -> None:
        self.replace("knowledge/prospective/Issue.md", "- [~] I2", "- [x] I2")
        self.assert_caught("check_tasks", "I2: 상태 [x]인데 진행 중 기록 있음")

    def test_ongoing_record_without_plan(self) -> None:
        self.replace("knowledge/episodic/Ongoing.md", "### 계획\n- later를 만든다.\n\n", "")
        self.assert_caught("check_tasks", "I2: '계획' 절 없음")


_QUEUE = """# 검토 대기 목록

사용자 검토를 미룬 결정이다. 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.

- [ ] R1 오류 문구
  - 작업: I2
  - 등록일: 2026-11-02
  - 잠정 결정: 짧게
- [ ] R2 결제 대행사
  - 작업: M0-T2
  - 등록일: 2026-11-02
  - 멈춤: 외부 서비스와 비용
"""


class ReviewQueueRulesTest(ScenarioCase):
    """@doc: knowledge/semantic/design/Checkers.md#51-시나리오-테스트"""

    def setUp(self) -> None:
        super().setUp()
        self.write("knowledge/prospective/ReviewQueue.md", _QUEUE)

    def test_valid_queue_passes(self) -> None:
        self.append("knowledge/episodic/Ongoing.md", "- 잠정 결정은 R1에 남겼다.\n")
        self.assert_clean()

    def test_stopped_decision_whose_work_started(self) -> None:
        self.replace("knowledge/prospective/Roadmap.md", "- [ ] M0-T2 다음 작업", "- [~] M0-T2 다음 작업")
        self.append("knowledge/episodic/Ongoing.md", "\n## M0-T2 다음 작업\n\n- 시작일: 2026-11-02\n\n### 계획\n- x\n")
        self.assert_caught("check_tasks", "R2: 멈춘 결정을 검토하기 전에 작업 M0-T2을(를) 시작함")

    def test_reviewed_item_without_result(self) -> None:
        self.replace("knowledge/prospective/ReviewQueue.md", "- [ ] R1 오류 문구", "- [x] R1 오류 문구")
        self.assert_caught("check_tasks", "R1: 검토됨([x])이면")

    def test_stopped_item_is_reviewed_with_a_decision(self) -> None:
        self.replace("knowledge/prospective/ReviewQueue.md", "- [ ] R2 결제 대행사", "- [x] R2 결제 대행사")
        self.replace("knowledge/prospective/ReviewQueue.md", "  - 멈춤: 외부 서비스와 비용\n", "  - 멈춤: 외부 서비스와 비용\n  - 검토: 2026-11-03 승인\n")
        self.assert_caught("check_tasks", "R2: 멈춤 항목의 검토는 '검토: <날짜> 결정'과 고른 안을 적은 결정 필드여야 함")
        self.replace("knowledge/prospective/ReviewQueue.md", "  - 검토: 2026-11-03 승인\n", "  - 결정: 국내 대행사\n  - 검토: 2026-11-03 결정\n")
        self.replace("knowledge/prospective/Roadmap.md", "- [ ] M0-T2 다음 작업", "- [~] M0-T2 다음 작업")
        self.append("knowledge/episodic/Ongoing.md", "\n## M0-T2 다음 작업\n\n- 시작일: 2026-11-03\n\n### 계획\n- R2의 결정대로 한다.\n\n### 진행 기록\n- 없음\n\n### 결정 사항\n- 없음\n")
        self.assert_clean()

    def test_provisional_item_is_not_reviewed_with_a_decision(self) -> None:
        self.replace("knowledge/prospective/ReviewQueue.md", "- [ ] R1 오류 문구", "- [x] R1 오류 문구")
        self.replace("knowledge/prospective/ReviewQueue.md", "  - 잠정 결정: 짧게\n", "  - 잠정 결정: 짧게\n  - 검토: 2026-11-03 결정\n")
        self.assert_caught("check_tasks", "R1: 잠정 결정 항목의 검토는 승인이나 변경이어야 함")

    def test_reviewed_item_changed_to_an_issue(self) -> None:
        self.replace("knowledge/prospective/ReviewQueue.md", "- [ ] R1 오류 문구", "- [x] R1 오류 문구")
        self.replace("knowledge/prospective/ReviewQueue.md", "  - 잠정 결정: 짧게\n", "  - 잠정 결정: 짧게\n  - 검토: 2026-11-03 변경, I2\n")
        self.assert_clean()

    def test_item_with_both_decision_and_stop(self) -> None:
        self.replace("knowledge/prospective/ReviewQueue.md", "  - 잠정 결정: 짧게\n", "  - 잠정 결정: 짧게\n  - 멈춤: 모르겠다\n")
        self.assert_caught("check_tasks", "R1: 잠정 결정과 멈춤 중 하나만 있어야 함")

    def test_item_of_unknown_work(self) -> None:
        self.replace("knowledge/prospective/ReviewQueue.md", "  - 작업: I2\n", "  - 작업: I9\n")
        self.assert_caught("check_tasks", "R1: 로드맵·이슈에 없는 작업: I9")

    def test_number_gap_and_unknown_reference(self) -> None:
        self.append("knowledge/prospective/ReviewQueue.md", "- [ ] R4 건너뜀\n  - 작업: I2\n  - 등록일: 2026-11-02\n  - 잠정 결정: x\n")
        self.append("knowledge/episodic/Ongoing.md", "- R7을 따랐다.\n")
        self.assert_caught("check_tasks", "검토 항목 번호 차례 오류: R3이어야 함")
        self.assert_caught("check_tasks", "알 수 없는 검토 항목 참조: R7")

    def test_removed_item_is_caught(self) -> None:
        self.commit("I2(진행 중): 검토 대기", "--no-verify")
        self.replace("knowledge/prospective/ReviewQueue.md", _QUEUE[_QUEUE.index("- [ ] R2"):], "")
        self.assert_caught("check_tasks", "마지막 커밋에 있던 검토 항목이 사라짐: R2")


_RUN_LOG = """# 자율 실행 기록

전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.

## 지금 실행

- 범위: M0-T2 ~ M0
- 시작일: 2026-11-02
- 상태: 진행

## 지난 실행

- 2026-11-01 ~ 2026-11-01, M0-T1 ~ M0-T1: 마침
"""


class AutonomousRunRulesTest(ScenarioCase):
    """@doc: knowledge/semantic/design/Checkers.md#51-시나리오-테스트"""

    def setUp(self) -> None:
        super().setUp()
        self.write("knowledge/episodic/AutonomousRunLog.md", _RUN_LOG)

    def test_valid_log_passes(self) -> None:
        self.assert_clean()

    def test_stop_hook_keeps_the_run_going(self) -> None:
        code, output = self.projinit("check", "--hook", "stop", stdin="{}")
        self.assertEqual(code, 2, output)
        self.assertIn("끝나지 않은 태스크가 남았습니다: M0-T2", output)
        code, _ = self.projinit("check", "--hook", "stop", stdin='{"stop_hook_active": true}')
        self.assertEqual(code, 0)

    def test_stopped_run_needs_a_reason(self) -> None:
        self.replace("knowledge/episodic/AutonomousRunLog.md", "- 상태: 진행", "- 상태: 멈춤")
        self.assert_caught("check_tasks", "지금 실행: 상태가 멈춤이면 멈춘 이유 필드가 있어야 함")
        self.replace("knowledge/episodic/AutonomousRunLog.md", "- 상태: 멈춤", "- 상태: 멈춤\n- 멈춘 이유: 결제 대행사 결정")
        self.assert_clean()
        code, output = self.projinit("check", "--hook", "stop", stdin="{}")
        self.assertEqual(code, 0, output)

    def test_range_outside_the_roadmap(self) -> None:
        self.replace("knowledge/episodic/AutonomousRunLog.md", "- 범위: M0-T2 ~ M0", "- 범위: M0-T2 ~ M5")
        self.assert_caught("check_tasks", "범위가 로드맵에 없거나 시작이 끝보다 뒤임: M0-T2 ~ M5")

    def test_missing_current_run_section(self) -> None:
        self.replace("knowledge/episodic/AutonomousRunLog.md", "## 지금 실행", "## 실행")
        self.assert_caught("check_tasks", "'## 지금 실행' 절 없음")

    def test_unknown_id_in_past_runs(self) -> None:
        self.replace("knowledge/episodic/AutonomousRunLog.md", "M0-T1 ~ M0-T1: 마침", "M0-T1 ~ M0-T9: 마침")
        self.assert_caught("check_tasks", "알 수 없는 작업 ID 참조: M0-T9")

if __name__ == "__main__":
    unittest.main()


_EVENTS = """# 사건 기록 M0

전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.

- E1 사용자 결정: 오타는 경량 이슈로 고친다
  - 날짜: 2026-11-01
  - 작업: I1
  - 주체: 사용자 → 리드
"""

_EVENT_2 = "- E2 맡김: 나중 기능을 alpha에게 맡긴다\n  - 날짜: 2026-11-02\n  - 작업: I2\n  - 주체: 리드 → alpha\n"


class EventRulesTest(ScenarioCase):
    """@doc: knowledge/semantic/design/Checkers.md#51-시나리오-테스트"""

    def setUp(self) -> None:
        super().setUp()
        self.write("knowledge/episodic/Events-M0.md", _EVENTS)
        self.append("knowledge/index.md", "\n- [사건 기록 M0](episodic/Events-M0.md)\n")

    def test_valid_events_pass(self) -> None:
        self.append("knowledge/episodic/Events-M0.md", _EVENT_2)
        self.assert_clean()

    def test_rejection_without_criterion(self) -> None:
        self.append("knowledge/episodic/Events-M0.md", "- E2 반려: 다시 하라\n  - 날짜: 2026-11-02\n  - 작업: I2\n  - 주체: 리드 → alpha\n")
        self.assert_caught("check_tasks", "E2: 반려에 '반려 기준' 필드 없음")

    def test_changed_event_is_caught(self) -> None:
        self.commit("I2(진행 중): 사건", "--no-verify")
        self.replace("knowledge/episodic/Events-M0.md", "오타는 경량 이슈로", "오타는 일반 작업으로")
        self.assert_caught("check_tasks", "E1: 사건에서 지워지거나 바뀐 줄 1개")

    def test_new_event_goes_to_the_milestone_in_progress(self) -> None:
        self.replace("knowledge/prospective/Roadmap.md", "- [ ] M0-T2 다음 작업", "- [x] M0-T2 다음 작업\n\n## M1 다음 마일스톤\n\n- [~] M1-T1 새 작업")
        self.commit("I2(진행 중): 사건", "--no-verify")
        self.append("knowledge/episodic/Events-M0.md", _EVENT_2)
        self.assert_caught("check_tasks", "E2: 새 사건은 진행 중인 마일스톤의 사건 기록(Events-M1.md)에 적어야 함")

    def test_user_decision_names_an_event(self) -> None:
        self.append("knowledge/episodic/Ongoing.md", "\n### 결정 사항\n- 나중에 만든다(사용자 결정).\n")
        self.assert_caught("check_tasks", "I2: 사용자 결정에 사건 ID(E<n>)가 없음")
        self.replace("knowledge/episodic/Ongoing.md", "(사용자 결정).", "(사용자 결정, E1).")
        self.assert_clean()


_FACTS = """# 사실·결정 목록

전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.

- S1 결정: 오타는 경량 이슈로 고친다
  - 등록일: 2026-11-01
  - 근거: I1
  - 상태: 유효
"""


class FactRulesTest(ScenarioCase):
    """@doc: knowledge/semantic/design/Checkers.md#51-시나리오-테스트"""

    def setUp(self) -> None:
        super().setUp()
        self.write("knowledge/semantic/Facts.md", _FACTS)
        self.append("knowledge/index.md", "\n- [사실·결정 목록](semantic/Facts.md)\n")

    def test_valid_list_passes(self) -> None:
        self.assert_clean()

    def test_unknown_ground(self) -> None:
        self.replace("knowledge/semantic/Facts.md", "  - 근거: I1\n", "  - 근거: I9\n")
        self.assert_caught("check_tasks", "S1: 근거에 없는 ID: I9")

    def test_replacing_an_item(self) -> None:
        self.commit("I2(진행 중): 사실", "--no-verify")
        self.replace("knowledge/semantic/Facts.md", "  - 상태: 유효\n", "  - 상태: 대체됨, S2\n")
        self.append("knowledge/semantic/Facts.md", "- S2 결정: 오타도 일반 작업으로 고친다\n  - 등록일: 2026-11-02\n  - 근거: I2\n  - 상태: 유효\n")
        self.assert_clean()

    def test_changed_item_is_caught(self) -> None:
        self.commit("I2(진행 중): 사실", "--no-verify")
        self.replace("knowledge/semantic/Facts.md", "경량 이슈로", "일반 작업으로")
        self.assert_caught("check_tasks", "S1: 상태가 아닌 줄이 바뀌거나 지워짐 1개")
