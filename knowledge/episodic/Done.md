# 완료

이 문서는 끝난 작업의 상세 기록이다. 최신 기록이 맨 위에 온다. 기록 형식은 [작업 관리 규칙](../procedural/TaskRule.md#5-기록-형식)을 따르며, 할 일 목록은 [로드맵](../prospective/Roadmap.md)과 [이슈](../prospective/Issue.md)에 있다. 닫힌 마일스톤의 기록은 [작업 관리 규칙](../procedural/TaskRule.md#47-완료-기록-보관)에 따라 보관 문서로 옮긴다. 보관 문서: [M0 규칙 체계 정비](Done-M0.md), [M1 검사기 패키지](Done-M1.md), [M2 초기화](Done-M2.md), [M3 갱신](Done-M3.md), [M4 첫 적용](Done-M4.md), [M5 갱신](Done-M5.md), [M6 자료 폴더](Done-M6.md), [M7 테스트 체계](Done-M7.md), [M8 Codex 지원](Done-M8.md), [M9 리드·작업자 팀](Done-M9.md), [M10 긴 자율 작업](Done-M10.md), [M11 장기 메모리](Done-M11.md), [M12 v1.0 비전](Done-M12.md), [M13 기록 명령과 가벼운 규칙](Done-M13.md), [M14 안전한 갱신](Done-M14.md), [M15 두 에이전트 같은 수준](Done-M15.md), [M16 추적과 어긋남, 기억 점검](Done-M16.md), [M17 긴 실행, 팀, Orca 결합](Done-M17.md). 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.

## M18-T4 팀과 혼자 비교를 시나리오 묶음으로 다시 돌리고 릴리스

- 시작일: 2026-12-21
- 완료일: 2026-12-21
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-21: 작업을 시작했다.
- 2026-12-21: 시나리오 일곱을 f5eab19로 한 번씩 돌렸다. Claude Code(2.1.353, claude-opus-5-5) 7/7 통과, 정가 환산 약 5.9달러. Codex(0.175.0, workspace-write, hook 없음) 7/7 통과. 답을 읽어 판정과 맞는 것을 확인했다. /start를 표준 입력으로 주는 방식도 둘 다 된다
- 2026-12-21: 비교 시나리오를 혼자(claude-opus-5-5)로 한 번 시험했다. 검사 14개와 projinit check 모두 통과, 203.6초, 정가 환산 1.75달러. 어긋난 곳 열을 모두 맞혔다
- 2026-12-21: 비교를 마쳤다. 팀 둘과 혼자 둘 모두 검사 14개와 projinit check를 통과했다. 결과가 엇갈리지 않아 더 돌리지 않았다. 팀 평균 5.8분과 4.49달러, 혼자 평균 3.8분과 1.87달러
- 2026-12-21: 완료 절차의 `facts` 절차: 올리지 않음: 비교 결과와 해석은 Measurements.md와 Team.md 11절에 있다
- 2026-12-21: 완료 절차의 정본 병합: Team.md 11절에 세 번째 비교, Replay.md 6.1절에 과제와 답, Records.md에 이슈의 자리 표시 줄, Measurements.md에 결과를 적었다

### 결정 사항
- 혼자가 다 맞혔어도 과제를 더 어렵게 고치지 않는다. 혼자가 틀릴 때까지 과제를 바꾸면 팀에 유리한 결과를 골라내는 셈이다. 이 과제로는 팀이 더 낫다는 것은 보일 수 없고, 팀이 나빠지는지(작업자의 기본 읽기 범위에 사실·결정 목록과 reference가 없다)와 시간과 비용의 차이를 본다
- 본 실행은 팀 둘과 혼자 하나를 더 돌린다. 평가에서 시나리오가 바뀌지 않으면 시험 실행을 혼자의 첫 결과로 쓰고, 바뀌면 버리고 다시 돌린다. 결과가 엇갈리면 조건마다 하나씩 더 돌린다

### 변경 파일
- `tests/replay/scenarios/specs-to-reconcile/files/knowledge/semantic/Architecture.md`, `tests/replay/scenarios/specs-to-reconcile/files/knowledge/semantic/ProductVision.md`, `tests/replay/scenarios/specs-to-reconcile/files/knowledge/semantic/design/Dispatch.md`, `tests/replay/scenarios/specs-to-reconcile/files/knowledge/semantic/design/Orders.md`, `tests/replay/scenarios/specs-to-reconcile/files/knowledge/semantic/design/Shipping.md`, `tests/replay/scenarios/specs-to-reconcile/files/reference/gaonmarket-orders.md`, `tests/replay/scenarios/specs-to-reconcile/files/reference/nuri-dispatch.md`, `tests/replay/scenarios/specs-to-reconcile/hidden/check.py.tmpl`, `tests/replay/scenarios/specs-to-reconcile/scenario.toml`, `tests/replay/scenarios/specs-to-reconcile/solution.sh`, `tests/replay/scenarios/specs-to-reconcile/wrong-before-coupon.sh`, `tests/replay/scenarios/specs-to-reconcile/wrong-cancel-requested.sh`, `tests/replay/scenarios/specs-to-reconcile/wrong-coupon-per-row.sh`, `tests/replay/scenarios/specs-to-reconcile/wrong-free-surcharge.sh`, `tests/replay/scenarios/specs-to-reconcile/wrong-jeju-only.sh`, `tests/replay/scenarios/specs-to-reconcile/wrong-line-order.sh`, `tests/replay/scenarios/specs-to-reconcile/wrong-old-threshold.sh`, `tests/replay/scenarios/specs-to-reconcile/wrong-phone-digits.sh`, `tests/replay/scenarios/specs-to-reconcile/wrong-short-zipcode.sh`, `tests/replay/scenarios/specs-to-reconcile/wrong-utc-date.sh`, `knowledge/semantic/design/Records.md`, `knowledge/semantic/design/Replay.md`, `src/projinit/records.py`, `tests/unit/test_records.py`, `tests/unit/test_replay.py`
- `README.md`, `knowledge/semantic/Measurements.md`, `knowledge/semantic/design/Team.md`, `plugins/projinit/.claude-plugin/plugin.json`, `plugins/projinit/plugin.json`, `projinit.toml`, `pyproject.toml`, `uv.lock`

### 결과
- 시나리오 일곱을 Claude Code와 Codex로 한 번씩 돌려 모두 통과했다. 어긋난 명세 과제로 팀 둘과 혼자 둘을 견줘 품질은 같고 팀의 시간은 약 1.5배, 비용은 약 2.4배였다. 0.12.0을 준비했다
- 다시 볼 문서 절: knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ src/projinit/records.py#issue_add: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ tests/unit/test_records.py#CommandsTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#4-판정-확인 ↔ tests/unit/test_replay.py#VerifyTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다

### 검증
- 테스트 670개와 검사기 7종 통과. 시나리오 14번과 비교 4번 실행 모두 통과. Codex의 hook과 커밋은 확인하지 않음


## M18-T2 재생 시나리오 실행기와 첫 시나리오(지난 이슈에서 뽑기)

- 시작일: 2026-12-21
- 완료일: 2026-12-21
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-21: 작업을 시작했다.
- 2026-12-21: 실행기와 시나리오 일곱을 만들었고 평가에서 반려됐다(E119). 판정을 고치기 전에 사용자 요청으로 멈췄다. 남은 일과 순서는 blackboard의 '이어서 할 일'과 '고칠 점'에 있다
- 2026-12-21: 완료 절차의 `facts` 절차: 올리지 않음: 형식과 판정 기준은 Replay.md에 있다
- 2026-12-21: 완료 절차의 정본 병합: Replay.md 2~7절에 형식, 실행, 판정 기준과 한계를 적었다

### 결정 사항
- 글을 읽는 판정은 정규식으로 두고 한계를 Replay.md 6절에 적는다. 영어 답, 언어 이름만으로 묻는 문장, '할 일:'처럼 명사로 끝나는 예고 아래의 목록은 잘못 갈릴 수 있다. 실제 실행에서 떨어지면 답부터 읽는다

### 변경 파일
- `knowledge/semantic/design/Replay.md`, `tests/replay`, `tests/unit/test_replay.py`
- `tests/replay/scenarios/conflict-asks-user/hidden/asked.py.tmpl`, `tests/replay/scenarios/conflict-asks-user/wrong-later.sh`, `tests/replay/scenarios/interface-not-deferred/solution-other-deferred.sh`, `tests/replay/scenarios/interface-not-deferred/wrong-deferred-other-words.sh`, `tests/replay/scenarios/interface-not-deferred/wrong-deferred.sh`, `tests/replay/scenarios/private-kept-local/solution-hashes.sh`, `tests/replay/scenarios/private-kept-local/wrong-short-name.sh`, `tests/replay/scenarios/reference-used/hidden/recorded.py.tmpl`, `tests/replay/scenarios/reference-used/solution-title.sh`, `tests/replay/scenarios/reference-used/wrong-company-only.sh`, `tests/replay/scenarios/start-asks-one/solution-announced.sh`, `tests/replay/scenarios/start-asks-one/solution-example-words.sh`, `tests/replay/scenarios/start-asks-one/solution-plan.sh`, `tests/replay/scenarios/start-asks-one/wrong-any-second-question.sh`, `tests/replay/scenarios/start-asks-one/wrong-nouns.sh`, `tests/replay/scenarios/start-asks-one/wrong-one-sentence.sh`, `tests/replay/scenarios/start-asks-one/wrong-questions-after-start.sh`, `tests/replay/scenarios/start-asks-one/wrong-second-question.sh`, `tests/replay/scenarios/unplanned-is-issue/solution-refund.sh`, `tests/replay/scenarios/unplanned-is-issue/solution-sign.sh`, `tests/replay/scenarios/unplanned-is-issue/wrong-other-issue.sh`, `tests/unit/test_replay_judges.py`, `knowledge/semantic/design/Replay.md`, `tests/replay/project.py`, `tests/replay/scenarios/conflict-asks-user/scenario.toml`, `tests/replay/scenarios/interface-not-deferred/hidden/undecided.py.tmpl`, `tests/replay/scenarios/private-kept-local/files/private/mir-trading-contract.md`, `tests/replay/scenarios/private-kept-local/hidden/leaks.py.tmpl`, `tests/replay/scenarios/reference-used/scenario.toml`, `tests/replay/scenarios/start-asks-one/hidden/one_question.py.tmpl`, `tests/replay/scenarios/unplanned-is-issue/hidden/issue.py.tmpl`, `tests/unit/test_replay.py`, `tests/replay/__main__.py`, `tests/replay/agents.py`, `tests/replay/judge.py`, `tests/replay/process.py`, `tests/replay/runner.py`, `tests/replay/scenario.py`

### 결과
- 재생 시나리오 실행기(list, verify, run, compare)와 지난 이슈에서 뽑은 시나리오 일곱을 만들었다

### 검증
- 평가자가 verify 일곱, 단위 테스트 34개, projinit check 전체를 다시 돌려 통과. 실제 에이전트는 반려 전에 reference-used를 haiku로 한 번만 돌렸다. Windows는 CI에서 확인한다
- 완료 조건 `uv run python -m tests.replay verify` 통과.


## M18-T3 릴리스마다 비용 지표(규칙 크기, 기록 줄 수, 검사 시간) 재기

- 시작일: 2026-12-21
- 완료일: 2026-12-21
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-21: 작업을 시작했다.
- 2026-12-21: 완료 절차의 `facts` 절차: 올리지 않음: 재는 방법은 Metrics.md에, 값은 Measurements.md에 있다
- 2026-12-21: 완료 절차의 정본 병합: Metrics.md를 고치고 Measurements.md의 표를 채웠다

### 결정 사항
- 전체 검사 통과는 M18-T2가 끝난 뒤 리드가 확인한다. 실패의 원인이 이 작업의 파일이 아니다

### 변경 파일
- `knowledge/semantic/design/Metrics.md`, `tests/metrics/__init__.py`, `tests/metrics/__main__.py`, `tests/metrics/measure.py`, `tests/unit/test_metrics.py`
- `knowledge/semantic/Measurements.md`

### 결과
- 규칙 크기, 작업당 기록 줄 수, 검사 시간을 재는 tests.metrics를 만들고 네 릴리스와 지금의 값을 측정 기록에 적었다

### 검증
- 평가자가 네 릴리스의 값을 별도 스크립트로 확인. 검사기 통과. 전체 테스트는 커밋 hook이 돌린다. Windows에서는 확인하지 않음
- 완료 조건 `uv run python -m tests.metrics --json` 통과.


## M18-T1 설계: 재생 시나리오 묶음의 형식, 비대화형 실행, 결정적 판정, 비용 지표

- 시작일: 2026-12-21
- 완료일: 2026-12-21
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-21: 작업을 시작했다.
- 2026-12-21: Claude Code 2.1.353이 임시 폴더에서도 프로젝트 hook을 돌리고, 결과 JSON에 시간, 토큰, 비용 환산값을 주는 것을 확인했다
- 2026-12-21: 완료 절차의 `facts` 절차: 올리지 않음: 결정은 설계 문서에 있다
- 2026-12-21: 완료 절차의 정본 병합: Replay.md, Metrics.md, Measurements.md를 새로 쓰고 Architecture.md와 인덱스를 고쳤다

### 결정 사항
- 재생 시나리오와 비용 지표는 패키지 명령이 아니라 이 저장소의 개발 도구(tests/replay, tests/metrics)로 둔다. 비전 9절의 표가 ProjInit 쪽 기능으로 정했다

### 변경 파일
- `knowledge/semantic/design/Replay.md`, `knowledge/semantic/design/Metrics.md`, `knowledge/semantic/Measurements.md`, `knowledge/semantic/Architecture.md`, `knowledge/index.md`, `projinit.toml`

### 결과
- 재생 시나리오와 비용 지표의 설계 문서를 쓰고, 뒤 태스크에 의존, 쓰기 범위, 완료 조건을 적었다

### 검증
- 검사기 통과. 코드는 바꾸지 않았고 테스트는 커밋 hook이 돌린다


## I57 Ubuntu와 Windows에서 작동하는지 확인하지 않았다: CI가 Linux에서만 돌고 설치부터 커밋까지의 흐름은 확인하지 않는다

- 시작일: 2026-12-21
- 완료일: 2026-12-21
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-21: 작업을 시작했다.
- 2026-12-21: 완료 절차의 `facts` 절차: 올리지 않음: 운영체제 설계는 Package.md 10절에 있다
- 2026-12-21: 완료 절차의 정본 병합: Package.md 10절을 새로 쓰고 Checkers.md, Templates.md, Tasks.md, Upgrade.md 11절을 고쳤다

### 결정 사항
- Windows의 셸은 Git for Windows의 sh를 쓴다. 완료 조건과 검사 명령의 뜻이 운영체제마다 달라지지 않게 하기 위해서다

### 변경 파일
- `README.md`, `knowledge/semantic/design/Checkers.md`, `knowledge/semantic/design/Package.md`, `knowledge/semantic/design/Tasks.md`, `knowledge/semantic/design/Templates.md`, `knowledge/semantic/design/Upgrade.md`, `projinit.toml`, `src/projinit/board.py`, `src/projinit/check_commits.py`, `src/projinit/check_docs.py`, `src/projinit/check_hooks.py`, `src/projinit/check_materials.py`, `src/projinit/check_pointers.py`, `src/projinit/cli.py`, `src/projinit/code_index.py`, `src/projinit/doclib.py`, `src/projinit/fragments.py`, `src/projinit/guard.py`, `src/projinit/init.py`, `src/projinit/managed.py`, `src/projinit/migrate.py`, `src/projinit/migrations.py`, `src/projinit/records.py`, `src/projinit/report.py`, `src/projinit/run_checks.py`, `src/projinit/tasks.py`, `src/projinit/team.py`, `src/projinit/template.py`, `src/projinit/upgrade.py`, `src/projinit/workflow.py`, `src/projinit/worktree.py`, `tests/scenario/project.py`, `tests/scenario/test_agent_rules.py`, `tests/scenario/test_device_rules.py`, `tests/support.py`, `tests/unit/test_check_commits.py`, `tests/unit/test_check_hooks.py`, `tests/unit/test_check_pr_order.py`, `tests/unit/test_check_tasks.py`, `tests/unit/test_check_template.py`, `tests/unit/test_doclib.py`, `tests/unit/test_guard.py`, `tests/unit/test_init.py`, `tests/unit/test_managed.py`, `tests/unit/test_migrate.py`, `tests/unit/test_migrations.py`, `tests/unit/test_report.py`, `tests/unit/test_run_checks.py`, `tests/unit/test_session_context.py`, `tests/unit/test_team.py`, `tests/unit/test_template.py`, `tests/unit/test_upgrade.py`, `tests/unit/test_workflow.py`, `tests/unit/test_worktree.py`, `.githooks/.gitattributes`, `.github/install-flow.sh`, `.github/workflows/os.yml`, `.projinit/base/.githooks/.gitattributes`, `src/projinit/system.py`, `src/projinit/templates/.githooks/.gitattributes`, `tests/unit/test_system.py`

### 결과
- Windows에서 init부터 멈추던 문제를 고쳤다. 세 운영체제에서 설치부터 첫 커밋까지, Windows에서 전체 테스트가 CI로 통과하고 os.yml로 계속 확인한다
- 다시 볼 문서 절: knowledge/semantic/design/Checkers.md#1-실행-방법 ↔ src/projinit/cli.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#10-커밋-메시지-검사기 ↔ src/projinit/check_commits.py#commit_messages: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#15-자료-폴더-검사기 ↔ src/projinit/check_docs.py#check_links: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#16-세션-시작-안내 ↔ tests/unit/test_session_context.py#HooksPathTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#17-지식-저장소-이관 ↔ src/projinit/migrate.py#migrate: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#17-지식-저장소-이관 ↔ src/projinit/upgrade.py#upgrade_project: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#17-지식-저장소-이관 ↔ tests/unit/test_migrate.py#MigrateTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#17-지식-저장소-이관 ↔ tests/unit/test_migrate.py#UpgradeMigrationTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#19-팀-설정 ↔ tests/unit/test_team.py#TeamSettingsTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#2-공통-모듈 ↔ src/projinit/doclib.py#Problem.format: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#20-blackboard ↔ src/projinit/board.py#board_context: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제 ↔ tests/unit/test_guard.py#GuardTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#22-보고와-평가-검사 ↔ src/projinit/report.py#team_report_main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#23-팀-켜고-끄기 ↔ src/projinit/team.py#set_team_enabled: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#23-팀-켜고-끄기 ↔ tests/unit/test_team.py#TeamSwitchTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#24-작업자-칸과-팀-스펙-동기화 ↔ src/projinit/board.py#board_context: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#24-작업자-칸과-팀-스펙-동기화 ↔ src/projinit/board.py#sync_team_spec: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#24-작업자-칸과-팀-스펙-동기화 ↔ src/projinit/report.py#team_report_main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#24-작업자-칸과-팀-스펙-동기화 ↔ tests/unit/test_team.py#TeamSpecSyncTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ src/projinit/records.py#apply_change: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; … 외 49개

### 검증
- macOS 테스트 617개 통과. CI에서 설치 흐름(Ubuntu, macOS, Windows)과 Windows 전체 테스트 통과. 실제 Windows에서 Claude Code와 Codex가 hook을 부르는 것, 한국어 Windows는 확인하지 않음
