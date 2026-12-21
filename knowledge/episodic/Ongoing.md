# 진행 중

이 문서는 지금 진행 중인 작업의 상세 내역을 적는다. 작업을 시작하면 항목을 추가하고, 끝나면 항목을 [완료](Done.md)로 옮기고 이 문서에서 지운다. 기록 형식과 흐름은 [작업 관리 규칙](../procedural/TaskRule.md#4-작업-흐름)을 따르며, 할 일 목록은 [로드맵](../prospective/Roadmap.md)과 [이슈](../prospective/Issue.md)에 있다. 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.


## M18-T4 팀과 혼자 비교를 시나리오 묶음으로 다시 돌리고 릴리스

- 시작일: 2026-12-21
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-21: 작업을 시작했다.
- 2026-12-21: 시나리오 일곱을 f5eab19로 한 번씩 돌렸다. Claude Code(2.1.353, claude-opus-5-5) 7/7 통과, 정가 환산 약 5.9달러. Codex(0.175.0, workspace-write, hook 없음) 7/7 통과. 답을 읽어 판정과 맞는 것을 확인했다. /start를 표준 입력으로 주는 방식도 둘 다 된다
- 2026-12-21: 비교 시나리오를 혼자(claude-opus-5-5)로 한 번 시험했다. 검사 14개와 projinit check 모두 통과, 203.6초, 정가 환산 1.75달러. 어긋난 곳 열을 모두 맞혔다

### 결정 사항
- 혼자가 다 맞혔어도 과제를 더 어렵게 고치지 않는다. 혼자가 틀릴 때까지 과제를 바꾸면 팀에 유리한 결과를 골라내는 셈이다. 이 과제로는 팀이 더 낫다는 것은 보일 수 없고, 팀이 나빠지는지(작업자의 기본 읽기 범위에 사실·결정 목록과 reference가 없다)와 시간과 비용의 차이를 본다
- 본 실행은 팀 둘과 혼자 하나를 더 돌린다. 평가에서 시나리오가 바뀌지 않으면 시험 실행을 혼자의 첫 결과로 쓰고, 바뀌면 버리고 다시 돌린다. 결과가 엇갈리면 조건마다 하나씩 더 돌린다

### 변경 파일
- `tests/replay/scenarios/specs-to-reconcile/files/knowledge/semantic/Architecture.md`, `tests/replay/scenarios/specs-to-reconcile/files/knowledge/semantic/ProductVision.md`, `tests/replay/scenarios/specs-to-reconcile/files/knowledge/semantic/design/Dispatch.md`, `tests/replay/scenarios/specs-to-reconcile/files/knowledge/semantic/design/Orders.md`, `tests/replay/scenarios/specs-to-reconcile/files/knowledge/semantic/design/Shipping.md`, `tests/replay/scenarios/specs-to-reconcile/files/reference/gaonmarket-orders.md`, `tests/replay/scenarios/specs-to-reconcile/files/reference/nuri-dispatch.md`, `tests/replay/scenarios/specs-to-reconcile/hidden/check.py.tmpl`, `tests/replay/scenarios/specs-to-reconcile/scenario.toml`, `tests/replay/scenarios/specs-to-reconcile/solution.sh`, `tests/replay/scenarios/specs-to-reconcile/wrong-before-coupon.sh`, `tests/replay/scenarios/specs-to-reconcile/wrong-cancel-requested.sh`, `tests/replay/scenarios/specs-to-reconcile/wrong-coupon-per-row.sh`, `tests/replay/scenarios/specs-to-reconcile/wrong-free-surcharge.sh`, `tests/replay/scenarios/specs-to-reconcile/wrong-jeju-only.sh`, `tests/replay/scenarios/specs-to-reconcile/wrong-line-order.sh`, `tests/replay/scenarios/specs-to-reconcile/wrong-old-threshold.sh`, `tests/replay/scenarios/specs-to-reconcile/wrong-phone-digits.sh`, `tests/replay/scenarios/specs-to-reconcile/wrong-short-zipcode.sh`, `tests/replay/scenarios/specs-to-reconcile/wrong-utc-date.sh`, `knowledge/semantic/design/Records.md`, `knowledge/semantic/design/Replay.md`, `src/projinit/records.py`, `tests/unit/test_records.py`, `tests/unit/test_replay.py`
