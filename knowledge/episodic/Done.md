# 완료

이 문서는 끝난 작업의 상세 기록이다. 최신 기록이 맨 위에 온다. 기록 형식은 [작업 관리 규칙](../procedural/TaskRule.md#5-기록-형식)을 따르며, 할 일 목록은 [로드맵](../prospective/Roadmap.md)과 [이슈](../prospective/Issue.md)에 있다. 닫힌 마일스톤의 기록은 [작업 관리 규칙](../procedural/TaskRule.md#47-완료-기록-보관)에 따라 보관 문서로 옮긴다. 보관 문서: [M0 규칙 체계 정비](Done-M0.md), [M1 검사기 패키지](Done-M1.md), [M2 초기화](Done-M2.md), [M3 갱신](Done-M3.md), [M4 첫 적용](Done-M4.md), [M5 갱신](Done-M5.md), [M6 자료 폴더](Done-M6.md), [M7 테스트 체계](Done-M7.md), [M8 Codex 지원](Done-M8.md), [M9 리드·작업자 팀](Done-M9.md), [M10 긴 자율 작업](Done-M10.md), [M11 장기 메모리](Done-M11.md), [M12 v1.0 비전](Done-M12.md), [M13 기록 명령과 가벼운 규칙](Done-M13.md), [M14 안전한 갱신](Done-M14.md), [M15 두 에이전트 같은 수준](Done-M15.md), [M16 추적과 어긋남, 기억 점검](Done-M16.md). 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.


## M17-T4 팀을 실험 기능으로 표시하고 worktree 격리 선택지와 검사 실패의 자동 반려

- 시작일: 2026-12-18
- 완료일: 2026-12-18
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-18: 작업을 시작했다.
- 2026-12-18: team이 팀 실험 표시, worktree 격리(`guard`의 worktree 판정, `team set --isolation`), 작업자 보고 때 완료 조건 자동 반려(`report`)를 만들었고 평가를 거쳐 수락했다. 리드는 보고 hook 시간 제한을 1800초로 늘리고 팀 규칙에 적었다. worktree 서브에이전트의 hook 입력은 M17-T6에서 실제로 확인한다.
- 2026-12-18: 완료 절차의 `facts` 절차: 올리지 않음: 결정은 S10, E58과 Team.md 16절에 있다
- 2026-12-18: 완료 절차의 정본 병합: Team.md 16절, 검사기 설계 23절, 팀 규칙 1·2절, 검증 도구 19절, 템플릿 구성 11절을 고쳤다

### 결정 사항
- 작업자 보고 hook(SubagentStop)의 시간 제한을 1800초로 둔다. 완료 조건 명령이 하나에 600초까지 돌고, hook 시간이 넘으면 자동 반려 없이 통과하기 때문이다(리드 판단).

### 변경 파일
- `.claude/agents/evaluator.md`, `.claude/agents/worker-1.md`, `.claude/agents/worker-2.md`, `.claude/agents/worker-3.md`, `.claude/agents/worker-4.md`, `.claude/settings.json`, `.claude/skills/team-assign/SKILL.md`, `.claude/skills/team-review/SKILL.md`, `.claude/skills/team-setup/SKILL.md`, `.projinit/base/.claude/agents/evaluator.md`, `.projinit/base/.claude/agents/worker-1.md`, `.projinit/base/.claude/agents/worker-2.md`, `.projinit/base/.claude/agents/worker-3.md`, `.projinit/base/.claude/agents/worker-4.md`, `.projinit/base/.claude/settings.json`, `.projinit/base/.claude/skills/team-assign/SKILL.md`, `.projinit/base/.claude/skills/team-review/SKILL.md`, `.projinit/base/.claude/skills/team-setup/SKILL.md`, `.projinit/base/knowledge/procedural/TeamRule.md`, `.projinit/base/knowledge/procedural/VerificationTools.md`, `knowledge/episodic/Board.md`, `knowledge/procedural/TeamRule.md`, `knowledge/procedural/VerificationTools.md`, `knowledge/semantic/design/Checkers.md`, `knowledge/semantic/design/Team.md`, `knowledge/semantic/design/Templates.md`, `projinit.toml`, `src/projinit/guard.py`, `src/projinit/report.py`, `src/projinit/team.py`, `src/projinit/template.py`, `src/projinit/templates/knowledge/procedural/TeamRule.md`, `src/projinit/templates/knowledge/procedural/VerificationTools.md`, `src/projinit/templates/skills/team-assign/SKILL.md`, `src/projinit/templates/skills/team-review/SKILL.md`, `src/projinit/templates/skills/team-setup/SKILL.md`, `src/projinit/templates/team/evaluator.md`, `src/projinit/templates/team/worker.md`, `tests/unit/test_guard.py`, `tests/unit/test_report.py`, `tests/unit/test_team.py`

### 결과
- 팀을 실험 기능으로 표시하고, 작업자를 git worktree에 격리하는 선택지와 작업자 보고 때 완료 조건이 실패하면 리드를 거치지 않고 되돌리는 자동 반려를 두었다.
- 다시 볼 문서 절: knowledge/semantic/design/Checkers.md#10-커밋-메시지-검사기 ↔ src/projinit/check_commits.py#work_statuses: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#19-팀-설정 ↔ src/projinit/team.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#19-팀-설정 ↔ src/projinit/team.py#render_team_section: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#19-팀-설정 ↔ tests/unit/test_team.py#TeamSettingsTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제 ↔ src/projinit/guard.py#guard: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제 ↔ src/projinit/team.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#22-보고와-평가-검사 ↔ src/projinit/report.py#check_worker_report: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#22-보고와-평가-검사 ↔ src/projinit/report.py#report_path: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#22-보고와-평가-검사 ↔ src/projinit/report.py#team_report_main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#23-팀-켜고-끄기 ↔ src/projinit/template.py#with_team_hooks: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#24-작업자-칸과-팀-스펙-동기화 ↔ src/projinit/guard.py#guard: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#24-작업자-칸과-팀-스펙-동기화 ↔ src/projinit/report.py#team_report_main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#24-작업자-칸과-팀-스펙-동기화 ↔ src/projinit/team.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ src/projinit/check_tasks.py#collect_problems: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ src/projinit/records.py#Change: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ src/projinit/records.py#apply_change: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ src/projinit/records.py#task_append: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ src/projinit/records.py#task_cancel: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ src/projinit/records.py#task_done: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ src/projinit/records.py#task_show: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; … 외 8개

### 검증
- team 테스트 31개, 전체 595개, 문서·포인터 검사 통과(평가자가 다시 돌림)


## I53 커밋 hook 안에서 도는 프로젝트 명령(테스트)이 hook의 git 환경 변수를 물려받아 임시 저장소를 쓰는 테스트가 실패한다

- 시작일: 2026-12-18
- 완료일: 2026-12-18
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-18: 작업을 시작했다.
- 2026-12-18: longrun이 `run_all`의 프로젝트 명령에 hook 환경 변수를 뺀 환경을 넘기고 회귀 테스트를 더했다. 평가를 거쳐 수락했다.
- 2026-12-18: 완료 절차의 `facts` 절차: 올리지 않음: 결함 수정이다
- 2026-12-18: 완료 절차의 정본 병합: 검사기 설계 9절(run_all)에 적었다

### 결정 사항
- 없음

### 변경 파일
- `.DS_Store`, `.projinit/base/knowledge/procedural/TaskRule.md`, `.projinit/base/knowledge/procedural/VerificationTools.md`, `knowledge/episodic/Board.md`, `knowledge/procedural/TaskRule.md`, `knowledge/procedural/VerificationTools.md`, `knowledge/semantic/design/Checkers.md`, `knowledge/semantic/design/LongRun.md`, `knowledge/semantic/design/Parallel.md`, `knowledge/semantic/design/Records.md`, `knowledge/semantic/design/Tasks.md`, `knowledge/semantic/design/Templates.md`, `knowledge/semantic/vision/Integration.md`, `src/projinit/check_tasks.py`, `src/projinit/handoff.py`, `src/projinit/records.py`, `src/projinit/run_checks.py`, `src/projinit/session_context.py`, `src/projinit/tasks.py`, `src/projinit/template.py`, `src/projinit/templates/knowledge/procedural/TaskRule.md`, `src/projinit/templates/knowledge/procedural/VerificationTools.md`, `tests/scenario/test_task_rules.py`, `tests/unit/test_check_tasks.py`, `tests/unit/test_handoff.py`, `tests/unit/test_records.py`, `tests/unit/test_run_checks.py`, `tests/unit/test_session_context.py`, `tests/unit/test_tasks.py`

### 결과
- 커밋 hook 안에서 도는 프로젝트 명령이 hook의 git 환경 변수를 물려받지 않아, 임시 저장소를 쓰는 테스트가 커밋 때도 통과한다.
- 다시 볼 문서 절: knowledge/semantic/design/Checkers.md#22-보고와-평가-검사 ↔ src/projinit/run_checks.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ src/projinit/check_tasks.py#collect_problems: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#5-테스트 ↔ tests/unit/test_run_checks.py#AutonomousRunTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#5-테스트 ↔ tests/unit/test_run_checks.py#ProjectCommandsTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#5-테스트 ↔ tests/unit/test_run_checks.py#StagedSnapshotTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#51-시나리오-테스트 ↔ tests/scenario/test_task_rules.py#TaskRulesTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행 ↔ src/projinit/run_checks.py#autonomous_run_reminder: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행 ↔ src/projinit/run_checks.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Templates.md#11-규칙-문서-크기-예산 ↔ src/projinit/template.py#RULE_DOCS_BUDGET: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다

### 검증
- records·longrun 테스트와 문서·포인터·작업 관리 검사 통과(평가자가 다시 돌림). 커밋 hook을 흉내 낸 일괄 검사와 전체 테스트 통과(I53 평가)


## M17-T2 작업의 완료 조건·의존성·쓰기 범위 필드와 `projinit tasks --ready --json`

- 시작일: 2026-12-18
- 완료일: 2026-12-18
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-18: 작업을 시작했다.
- 2026-12-18: records가 작업 필드 읽기와 검사(`check_tasks`), `projinit tasks`, 완료 조건 실행(`tasks.run_criteria`)과 `task start`·`task done` 연결을 만들었고 평가를 거쳐 수락했다. JSON 바깥 모양은 사용자가 `result`로 정했다(E74). 작업 중 컴퓨터 잠자기로 한 번 끊겼다가 이어졌다.
- 2026-12-18: 완료 절차의 `facts` 절차: 올리지 않음: 결정은 사건 기록(E58, E74)과 Tasks.md에 있다
- 2026-12-18: 완료 절차의 정본 병합: Tasks.md를 새로 쓰고 Parallel.md 2절, Integration.md 5.3절, 검사기 설계 6·25절, 작업 관리 규칙 6.1절, 검증 도구 19절을 고쳤다

### 결정 사항
- `projinit tasks --json`은 `{ok, result, unknown_scopes}`다(사용자 결정, E74).

### 변경 파일
- `.projinit/base/knowledge/procedural/TaskRule.md`, `.projinit/base/knowledge/procedural/VerificationTools.md`, `knowledge/episodic/Board.md`, `knowledge/index.md`, `knowledge/procedural/TaskRule.md`, `knowledge/procedural/VerificationTools.md`, `knowledge/prospective/ReviewQueue.md`, `knowledge/semantic/design/Checkers.md`, `knowledge/semantic/design/Orca.md`, `knowledge/semantic/design/Parallel.md`, `src/projinit/cli.py`, `src/projinit/config.py`, `src/projinit/fragments.py`, `src/projinit/orca.py`, `src/projinit/templates/knowledge/procedural/TaskRule.md`, `src/projinit/templates/knowledge/procedural/VerificationTools.md`, `src/projinit/worktree.py`, `tests/unit/test_config.py`, `tests/unit/test_fragments.py`, `tests/unit/test_orca.py`, `tests/unit/test_worktree.py`

### 결과
- 로드맵·이슈의 의존·쓰기 범위·완료 조건 필드를 읽고 검사하며, projinit tasks가 지금 시작할 수 있는 작업을 계산하고, task start·done이 의존과 완료 조건을 본다.
- 다시 볼 문서 절: knowledge/semantic/design/Checkers.md#1-실행-방법 ↔ src/projinit/cli.py#main: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#11-설정 ↔ src/projinit/config.py#Config.template_values: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#11-설정 ↔ src/projinit/config.py#load_config: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#19-팀-설정 ↔ src/projinit/config.py#TeamConfig: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#19-팀-설정 ↔ src/projinit/config.py#load_config: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#22-보고와-평가-검사 ↔ src/projinit/run_checks.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#24-작업자-칸과-팀-스펙-동기화 ↔ src/projinit/config.py#TeamConfig: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#24-작업자-칸과-팀-스펙-동기화 ↔ src/projinit/config.py#load_config: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ src/projinit/check_tasks.py#collect_problems: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#5-테스트 ↔ tests/unit/test_run_checks.py#AutonomousRunTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#5-테스트 ↔ tests/unit/test_run_checks.py#ProjectCommandsTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#5-테스트 ↔ tests/unit/test_run_checks.py#StagedSnapshotTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#51-시나리오-테스트 ↔ tests/scenario/test_task_rules.py#TaskRulesTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행 ↔ src/projinit/run_checks.py#autonomous_run_reminder: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행 ↔ src/projinit/run_checks.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Templates.md#11-규칙-문서-크기-예산 ↔ src/projinit/template.py#RULE_DOCS_BUDGET: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다

### 검증
- records·longrun 테스트와 문서·포인터·작업 관리 검사 통과(평가자가 다시 돌림). 커밋 hook을 흉내 낸 일괄 검사와 전체 테스트 통과(I53 평가)


## M17-T3 Stop hook의 완료 판정, 반복 상한, 맥락 인계 절차

- 시작일: 2026-12-18
- 완료일: 2026-12-18
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-18: 작업을 시작했다.
- 2026-12-18: longrun이 반복 상한(`run_checks`)과 `projinit handoff`, 세션 시작 안내를 만들었고 평가를 거쳐 수락했다. 리드는 검사기 설계 9·16절과 규칙 문서를 맞췄다. Claude Code에는 도구 호출 없이 8번 이어서 막으면 스스로 턴을 끝내는 상한이 따로 있다.
- 2026-12-18: 완료 절차의 `facts` 절차: 올리지 않음: 결정은 사건 기록(E60)과 LongRun.md에 있고 R12는 검토 전이다
- 2026-12-18: 완료 절차의 정본 병합: LongRun.md 8·9절, Checkers.md 9·16절, 작업 관리 규칙 4.11절, 검증 도구 9·11절을 고쳤다

### 결정 사항
- 맥락 인계는 기록에서 계산한다(R12 잠정 결정).
- 규칙 문서 크기 예산을 155,382바이트로 올린다. 반복 상한은 새 규칙이다(리드 판단).

### 변경 파일
- `.projinit/base/knowledge/procedural/TaskRule.md`, `.projinit/base/knowledge/procedural/VerificationTools.md`, `knowledge/episodic/Board.md`, `knowledge/index.md`, `knowledge/procedural/TaskRule.md`, `knowledge/procedural/VerificationTools.md`, `knowledge/prospective/ReviewQueue.md`, `knowledge/semantic/design/Checkers.md`, `knowledge/semantic/design/LongRun.md`, `knowledge/semantic/design/Orca.md`, `knowledge/semantic/design/Parallel.md`, `knowledge/semantic/design/Templates.md`, `src/projinit/cli.py`, `src/projinit/config.py`, `src/projinit/fragments.py`, `src/projinit/handoff.py`, `src/projinit/orca.py`, `src/projinit/run_checks.py`, `src/projinit/session_context.py`, `src/projinit/template.py`, `src/projinit/templates/knowledge/procedural/TaskRule.md`, `src/projinit/templates/knowledge/procedural/VerificationTools.md`, `src/projinit/worktree.py`, `tests/unit/test_config.py`, `tests/unit/test_fragments.py`, `tests/unit/test_handoff.py`, `tests/unit/test_orca.py`, `tests/unit/test_run_checks.py`, `tests/unit/test_session_context.py`, `tests/unit/test_worktree.py`

### 결과
- 자율 실행에서 진척 없이 멈추려 하면 stop_limit번까지 막고, 새 세션은 기록에서 계산한 인계로 이어 간다.
- 다시 볼 문서 절: knowledge/semantic/design/Checkers.md#1-실행-방법 ↔ src/projinit/cli.py#main: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#11-설정 ↔ src/projinit/config.py#Config.template_values: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#11-설정 ↔ src/projinit/config.py#load_config: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#19-팀-설정 ↔ src/projinit/config.py#TeamConfig: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#19-팀-설정 ↔ src/projinit/config.py#load_config: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#22-보고와-평가-검사 ↔ src/projinit/run_checks.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#24-작업자-칸과-팀-스펙-동기화 ↔ src/projinit/config.py#TeamConfig: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#24-작업자-칸과-팀-스펙-동기화 ↔ src/projinit/config.py#load_config: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ src/projinit/check_tasks.py#collect_problems: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ src/projinit/records.py#task_done: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ src/projinit/records.py#task_start: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ tests/unit/test_records.py#RecordsTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#5-테스트 ↔ tests/unit/test_run_checks.py#AutonomousRunTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#5-테스트 ↔ tests/unit/test_run_checks.py#StagedSnapshotTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#51-시나리오-테스트 ↔ tests/scenario/test_task_rules.py#TaskRulesTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#6-작업-관리-검사기 ↔ src/projinit/check_tasks.py#WorkItem: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#6-작업-관리-검사기 ↔ src/projinit/check_tasks.py#collect_problems: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#6-작업-관리-검사기 ↔ src/projinit/check_tasks.py#parse_issues: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#6-작업-관리-검사기 ↔ src/projinit/check_tasks.py#parse_roadmap: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행 ↔ src/projinit/run_checks.py#autonomous_run_reminder: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; … 외 2개

### 검증
- longrun 테스트 52개와 문서·포인터 검사 통과(평가자가 다시 돌림). 전체 테스트는 규칙 문서 예산 하나만 실패했고 예산을 맞췄다


## M17-T1 설계: 기계가 읽는 완료 조건, 반복 상한, 맥락 인계, 작업 의존성과 쓰기 범위 필드, 팀의 실험 표시와 worktree, Orca 최소 결합

- 시작일: 2026-12-18
- 완료일: 2026-12-18
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-18: 작업을 시작했다.
- 2026-12-18: 팀을 켜고 역할 넷(records, longrun, team, orca)을 모듈 배치로 정했다. 설정·명령 등록·템플릿·규칙 문서는 여러 역할이 함께 쓰므로 리드 범위에 두었다.
- 2026-12-18: 긴 실행과 병렬 작업 설계(`Parallel.md`)를 쓰고, 사용자가 정할 것 셋(R9 작업 필드, R10 기록 조각, R11 반복 상한)을 멈춤으로, 맥락 인계 방식(R12)을 잠정 결정으로 남겼다.
- 2026-12-18: 완료 절차의 `facts` 절차: 올리지 않음: 핵심 결정(R9~R11)이 사용자 검토 전이다
- 2026-12-18: 완료 절차의 정본 병합: 새 설계 문서 Parallel.md를 썼다. 고칠 기존 정본은 없다

### 결정 사항
- Stop hook은 완료 조건 명령을 돌리지 않고 `task done`과 작업자 보고 때만 돌린다. 문서만 고쳐도 hook이 임의 명령을 돌리는 길을 만들지 않기 위해서다(리드 판단).

### 변경 파일
- `.claude/agents/evaluator.md`, `.claude/agents/worker-1.md`, `.claude/agents/worker-2.md`, `.claude/agents/worker-3.md`, `.claude/agents/worker-4.md`, `.claude/settings.json`, `.claude/skills/team-assign/SKILL.md`, `.claude/skills/team-review/SKILL.md`, `.projinit/base/.claude/agents/evaluator.md`, `.projinit/base/.claude/agents/worker-1.md`, `.projinit/base/.claude/agents/worker-2.md`, `.projinit/base/.claude/agents/worker-3.md`, `.projinit/base/.claude/agents/worker-4.md`, `.projinit/base/.claude/settings.json`, `.projinit/base/.claude/skills/team-assign/SKILL.md`, `.projinit/base/.claude/skills/team-review/SKILL.md`, `knowledge/index.md`, `knowledge/prospective/ReviewQueue.md`, `knowledge/semantic/design/Parallel.md`, `projinit.toml`

### 결과
- 작업 필드, 반복 상한, 맥락 인계, 팀 격리와 자동 반려, Orca 최소 결합을 설계하고 팀 구성을 정했다.

### 검증
- `projinit check` 통과.
