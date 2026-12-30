# 완료

이 문서는 끝난 작업의 상세 기록이다. 최신 기록이 맨 위에 온다. 기록 형식은 [작업 관리 규칙](../procedural/TaskRule.md#5-기록-형식)을 따르며, 할 일 목록은 [로드맵](../prospective/Roadmap.md)과 [이슈](../prospective/Issue.md)에 있다. 닫힌 마일스톤의 기록은 [작업 관리 규칙](../procedural/TaskRule.md#47-완료-기록-보관)에 따라 보관 문서로 옮긴다. 보관 문서: [M0 규칙 체계 정비](Done-M0.md), [M1 검사기 패키지](Done-M1.md), [M2 초기화](Done-M2.md), [M3 갱신](Done-M3.md), [M4 첫 적용](Done-M4.md), [M5 갱신](Done-M5.md), [M6 자료 폴더](Done-M6.md), [M7 테스트 체계](Done-M7.md), [M8 Codex 지원](Done-M8.md), [M9 리드·작업자 팀](Done-M9.md), [M10 긴 자율 작업](Done-M10.md), [M11 장기 메모리](Done-M11.md), [M12 v1.0 비전](Done-M12.md), [M13 기록 명령과 가벼운 규칙](Done-M13.md), [M14 안전한 갱신](Done-M14.md), [M15 두 에이전트 같은 수준](Done-M15.md), [M16 추적과 어긋남, 기억 점검](Done-M16.md), [M17 긴 실행, 팀, Orca 결합](Done-M17.md), [M18 측정](Done-M18.md), [M19 배우는 고리와 개선 보고](Done-M19.md), [M20 처음 쓰는 경험과 도움말](Done-M20.md), [M21 언어를 고르는 템플릿](Done-M21.md), [M23 Antigravity 지원](Done-M23.md). 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.


## M24-T2 테스트 속도 개선과 `I60` 해결: 표준 라이브러리 병렬 테스트 러너, 시나리오 인프로세스 호출, 단위 테스트 기준본 재사용

- 시작일: 2026-12-30
- 완료일: 2026-12-30
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 표준 라이브러리 병렬 테스트 러너(tests/run.py)를 추가하고, 시나리오 단일 검사기·인프로세스 호출, 단위 테스트 기준본 재사용, VerifyTest 병렬화로 I60(150초)을 해결한다.

### 진행 기록
- 2026-12-30: 작업을 시작했다.
- 2026-12-30: 완료 절차의 `facts` 절차: 올리지 않음: 테스트 실행 방식은 정본 문서(Architecture.md 3절, Checkers.md 5절)에 반영했다.
- 2026-12-30: 완료 절차의 정본 병합: Architecture.md 3절과 Checkers.md 5절에 병렬 러너와 시나리오 도우미를 반영했다.

### 결정 사항
- 없음

### 변경 파일
- `tests/run.py`, `tests/unit/test_run.py`, `tests/scenario/project.py`, `tests/scenario/test_commit_rules.py`, `tests/unit/test_replay.py`, `tests/unit/test_upgrade.py`, `tests/unit/test_managed.py`, `knowledge/semantic/design/Checkers.md`, `knowledge/semantic/Architecture.md`, `projinit.toml`

### 결과
- 표준 라이브러리 병렬 테스트 러너(tests/run.py)를 추가해 프로젝트 테스트 명령으로 바꾸고, 시나리오 단일 검사기·인프로세스 실행과 기준본 재사용으로 전체 테스트를 69초로 줄여 I60을 해결했다.
- 다시 볼 문서 절: knowledge/semantic/design/Agents.md#83-hook-정규-이벤트-하나-어댑터-둘 ↔ src/projinit/check_hooks.py#HOOK_ROOTS: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Agents.md#83-hook-정규-이벤트-하나-어댑터-둘 ↔ src/projinit/check_hooks.py#HOOK_SPECS: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Agents.md#83-hook-정규-이벤트-하나-어댑터-둘 ↔ src/projinit/check_hooks.py#agent_hook_command: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Agents.md#83-hook-정규-이벤트-하나-어댑터-둘 ↔ src/projinit/check_hooks.py#agent_hooks: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Agents.md#86-antigravity-m23 ↔ src/projinit/check_hooks.py#ANTIGRAVITY_ENTRY: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Agents.md#86-antigravity-m23 ↔ src/projinit/check_hooks.py#ANTIGRAVITY_HOOKS: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Agents.md#86-antigravity-m23 ↔ src/projinit/check_hooks.py#check_antigravity_hooks: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Agents.md#86-antigravity-m23 ↔ src/projinit/run_checks.py#post_edit_response: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Agents.md#87-목록에-없는-에이전트-알리기-i78 ↔ src/projinit/agent_env.py#AGENT_ENV: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Agents.md#87-목록에-없는-에이전트-알리기-i78 ↔ src/projinit/agent_env.py#AGENT_NAMES: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#14-템플릿-일치-검사기 ↔ src/projinit/check_template.py#check_skills: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#16-세션-시작-안내 ↔ src/projinit/session_context.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#19-팀-설정 ↔ tests/unit/test_team.py#TeamSettingsTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제 ↔ tests/unit/test_guard.py#GuardTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#22-보고와-평가-검사 ↔ src/projinit/run_checks.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#22-보고와-평가-검사 ↔ tests/unit/test_report.py#ReportTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#23-팀-켜고-끄기 ↔ src/projinit/check_template.py#check_skills: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#23-팀-켜고-끄기 ↔ src/projinit/template.py#render_common: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#23-팀-켜고-끄기 ↔ tests/unit/test_team.py#TeamSwitchTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#61-사건-기록-검사 ↔ tests/unit/test_events.py#EventsTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; … 외 56개

### 검증
- uv run python -m tests.run 1055개 통과(68.58초), check_docs·check_pointers·check_tasks·check_template·check_hooks 통과, 평가자 수락 권고(E400)


## M24-T4 에이전트 어댑터 추상화: `claude`·`codex`·`antigravity`의 흩어진 분기를 `AgentAdapter` 레지스트리로 통합

- 시작일: 2026-12-30
- 완료일: 2026-12-30
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- claude·codex·antigravity의 흩어진 분기를 AgentAdapter 레지스트리(src/projinit/agents.py)로 통합한다.

### 진행 기록
- 2026-12-30: 작업을 시작했다.
- 2026-12-30: 완료 절차의 `facts` 절차: 올리지 않음: 내부 어댑터 구조는 정본 설계 문서(Agents.md 8.8절)에만 반영
- 2026-12-30: 완료 절차의 정본 병합: Agents.md 8.8절에 AgentAdapter 레지스트리와 양방향 포인터를 추가했다.

### 결정 사항
- 없음

### 변경 파일
- `knowledge/semantic/design/Agents.md`, `src/projinit/agents.py`, `src/projinit/check_hooks.py`, `src/projinit/template.py`, `src/projinit/check_rules.py`, `src/projinit/check_template.py`, `src/projinit/agent_env.py`, `src/projinit/run_checks.py`, `src/projinit/session_context.py`, `src/projinit/init.py`, `src/projinit/lang/en.py`, `tests/unit/test_agents.py`

### 결과
- claude·codex·antigravity 에이전트별 차이를 AgentAdapter 레지스트리(src/projinit/agents.py)로 통합하고 9개 모듈(check_hooks·template·check_rules·check_template·agent_env·run_checks·session_context·init)을 어댑터 기반으로 정리했다.
- 다시 볼 문서 절: knowledge/semantic/design/Agents.md#83-hook-정규-이벤트-하나-어댑터-둘 ↔ src/projinit/check_hooks.py#HOOK_ROOTS: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Agents.md#83-hook-정규-이벤트-하나-어댑터-둘 ↔ src/projinit/check_hooks.py#HOOK_SPECS: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Agents.md#83-hook-정규-이벤트-하나-어댑터-둘 ↔ src/projinit/check_hooks.py#agent_hook_command: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Agents.md#83-hook-정규-이벤트-하나-어댑터-둘 ↔ src/projinit/check_hooks.py#agent_hooks: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Agents.md#86-antigravity-m23 ↔ src/projinit/check_hooks.py#ANTIGRAVITY_ENTRY: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Agents.md#86-antigravity-m23 ↔ src/projinit/check_hooks.py#ANTIGRAVITY_HOOKS: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Agents.md#86-antigravity-m23 ↔ src/projinit/check_hooks.py#check_antigravity_hooks: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Agents.md#86-antigravity-m23 ↔ src/projinit/run_checks.py#post_edit_response: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Agents.md#87-목록에-없는-에이전트-알리기-i78 ↔ src/projinit/agent_env.py#AGENT_ENV: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Agents.md#87-목록에-없는-에이전트-알리기-i78 ↔ src/projinit/agent_env.py#AGENT_NAMES: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#14-템플릿-일치-검사기 ↔ src/projinit/check_template.py#check_skills: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#16-세션-시작-안내 ↔ src/projinit/session_context.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#22-보고와-평가-검사 ↔ src/projinit/run_checks.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#22-보고와-평가-검사 ↔ tests/unit/test_report.py#ReportTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#23-팀-켜고-끄기 ↔ src/projinit/check_template.py#check_skills: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#23-팀-켜고-끄기 ↔ src/projinit/template.py#render_common: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#61-사건-기록-검사 ↔ tests/unit/test_events.py#EventsTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#8-강제-장치-검사기 ↔ src/projinit/check_hooks.py#ANTIGRAVITY_HOOKS: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#8-강제-장치-검사기 ↔ src/projinit/check_hooks.py#CLAUDE_SETTINGS: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#8-강제-장치-검사기 ↔ src/projinit/check_hooks.py#CODEX_HOOKS: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; … 외 39개

### 검증
- test_agents·test_antigravity·test_agent_env·test_check_hooks·test_template·test_check_template·test_init·test_run_checks·test_check_rules·test_messages·test_compat·test_system 등 282개 테스트 통과, check_docs·check_pointers 통과, 평가자 수락 권고(E396)


## M24-T7 평가자 반려 기준 정비(v1.2.0): 반려 기준을 다섯(완료 조건 미달, 결함, 요청 밖, 결정 충돌, 근거 없음)으로 정리하고 근거 없는 결함 반려 금지·새 결정 시 맡김 기록·간단 평가 규칙 일치·옛 기준 이름 하위 호환을 반영

- 시작일: 2026-12-30
- 완료일: 2026-12-30
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 평가자 반려 기준을 다섯(완료 조건 미달, 결함, 요청 밖, 결정 충돌, 근거 없음)으로 정비하고 근거 없는 결함 반려 방지·새 결정 시 맡김 기록·간단 평가 규칙 일치·옛 기준 하위 호환을 반영한다.

### 진행 기록
- 2026-12-30: 작업을 시작했다.
- 2026-12-30: 완료 절차의 `facts` 절차: 올리지 않음: 반려 기준과 평가 절차는 정본 문서(TeamRule.md, Team.md, Language.md)에 반영했다.
- 2026-12-30: 완료 절차의 정본 병합: Team.md, Language.md, 한·영 TaskRule·TeamRule·evaluator·team-review 템플릿과 공통 문서를 동기화했다.

### 결정 사항
- 없음

### 변경 파일
- `knowledge/semantic/design/Team.md`, `knowledge/semantic/design/Language.md`, `src/projinit/lang/table.py`, `src/projinit/lang/ko.py`, `src/projinit/lang/en.py`, `src/projinit/events.py`, `src/projinit/templates/ko/knowledge/procedural/TaskRule.md`, `src/projinit/templates/en/knowledge/procedural/TaskRule.md`, `src/projinit/templates/ko/knowledge/procedural/TeamRule.md`, `src/projinit/templates/en/knowledge/procedural/TeamRule.md`, `src/projinit/templates/ko/team/evaluator.md`, `src/projinit/templates/en/team/evaluator.md`, `src/projinit/templates/ko/skills/team-review/SKILL.md`, `src/projinit/templates/en/skills/team-review/SKILL.md`, `knowledge/procedural/TaskRule.md`, `knowledge/procedural/TeamRule.md`, `.claude/skills/team-review/SKILL.md`, `.claude/agents/evaluator.md`, `tests/unit/surface-1.0.json`, `tests/unit/test_events.py`, `tests/unit/test_report.py`, `tests/unit/test_words.py`

### 결과
- 평가자 반려 기준을 다섯(완료 조건 미달, 결함, 요청 밖, 결정 충돌, 근거 없음)으로 정비하고 근거 없는 결함 반려 금지·새 결정 시 맡김 기록·간단 평가 규칙 일치·옛 기준 하위 호환(Words.legacy_reject_criteria, check_events 허용)을 반영했다.
- 다시 볼 문서 절: knowledge/semantic/design/Agents.md#83-hook-정규-이벤트-하나-어댑터-둘 ↔ src/projinit/check_hooks.py#HOOK_ROOTS: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Agents.md#83-hook-정규-이벤트-하나-어댑터-둘 ↔ src/projinit/check_hooks.py#HOOK_SPECS: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Agents.md#83-hook-정규-이벤트-하나-어댑터-둘 ↔ src/projinit/check_hooks.py#agent_hook_command: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Agents.md#83-hook-정규-이벤트-하나-어댑터-둘 ↔ src/projinit/check_hooks.py#agent_hooks: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Agents.md#86-antigravity-m23 ↔ src/projinit/check_hooks.py#ANTIGRAVITY_ENTRY: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Agents.md#86-antigravity-m23 ↔ src/projinit/check_hooks.py#ANTIGRAVITY_HOOKS: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Agents.md#86-antigravity-m23 ↔ src/projinit/check_hooks.py#check_antigravity_hooks: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Agents.md#86-antigravity-m23 ↔ src/projinit/run_checks.py#post_edit_response: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Agents.md#87-목록에-없는-에이전트-알리기-i78 ↔ src/projinit/agent_env.py#AGENT_ENV: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Agents.md#87-목록에-없는-에이전트-알리기-i78 ↔ src/projinit/agent_env.py#AGENT_NAMES: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#14-템플릿-일치-검사기 ↔ src/projinit/check_template.py#check_skills: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#16-세션-시작-안내 ↔ src/projinit/session_context.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#22-보고와-평가-검사 ↔ src/projinit/run_checks.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#22-보고와-평가-검사 ↔ tests/unit/test_report.py#ReportTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#23-팀-켜고-끄기 ↔ src/projinit/check_template.py#check_skills: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#23-팀-켜고-끄기 ↔ src/projinit/template.py#render_common: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#61-사건-기록-검사 ↔ tests/unit/test_events.py#EventsTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#8-강제-장치-검사기 ↔ src/projinit/check_hooks.py#ANTIGRAVITY_HOOKS: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#8-강제-장치-검사기 ↔ src/projinit/check_hooks.py#CLAUDE_SETTINGS: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#8-강제-장치-검사기 ↔ src/projinit/check_hooks.py#CODEX_HOOKS: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; … 외 37개

### 검증
- test_events·test_report·test_words·test_language_parity·test_template·test_compat·test_system 107개 테스트 통과, python -m tests.compat·check_docs·check_pointers·check_tasks 통과, 평가자 수락 권고(E393)


## M24-T6 팀 기능 정식 편입(v1.2.0): 실험 표시를 비용 안내로 바꾸고 `[team]` 설정·`team` 명령·`Board.md` 기본 형식을 1.x 호환성 약속과 공개 표면 목록에 편입

- 시작일: 2026-12-30
- 완료일: 2026-12-30
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 팀 기능의 실험 표시를 비용 안내로 바꾸고 [team] 설정·team 명령과 옵션·Board.md 위치와 기본 형식을 1.x 호환성 약속과 공개 표면 목록에 편입한다.

### 진행 기록
- 2026-12-30: 작업을 시작했다.
- 2026-12-30: 완료 절차의 `facts` 절차: S10을 S18로 대체하고 Parallel.md·Records.md·Trace.md 인용을 갱신했다(E380).
- 2026-12-30: 완료 절차의 정본 병합: Compatibility.md, Team.md, Language.md, Parallel.md, help/team·upgrade, README 두 판, 한·영 TeamRule·team-* skill 템플릿과 공통 문서를 동기화했다.

### 결정 사항
- 없음

### 변경 파일
- `knowledge/semantic/design/Compatibility.md`, `knowledge/semantic/design/Team.md`, `knowledge/semantic/design/Language.md`, `knowledge/semantic/design/Parallel.md`, `knowledge/semantic/design/Records.md`, `knowledge/semantic/design/Trace.md`, `knowledge/semantic/Facts.md`, `src/projinit/team.py`, `src/projinit/lang/en.py`, `src/projinit/help/ko/team.md`, `src/projinit/help/en/team.md`, `src/projinit/help/ko/upgrade.md`, `src/projinit/help/en/upgrade.md`, `src/projinit/templates/ko/knowledge/procedural/TeamRule.md`, `src/projinit/templates/en/knowledge/procedural/TeamRule.md`, `src/projinit/templates/ko/skills/team-setup/SKILL.md`, `src/projinit/templates/en/skills/team-setup/SKILL.md`, `src/projinit/templates/ko/skills/team-assign/SKILL.md`, `src/projinit/templates/en/skills/team-assign/SKILL.md`, `src/projinit/templates/ko/skills/team-review/SKILL.md`, `src/projinit/templates/en/skills/team-review/SKILL.md`, `knowledge/procedural/TeamRule.md`, `.claude/skills/team-setup/SKILL.md`, `.claude/skills/team-assign/SKILL.md`, `.claude/skills/team-review/SKILL.md`, `README.ko.md`, `README.md`, `tests/compat.py`, `tests/unit/surface-1.0.json`, `tests/unit/test_compat.py`, `tests/unit/test_team.py`

### 결과
- 팀 기능의 실험 표시를 비용 안내(약 2배 비용, 작고 순서가 정해진 일은 혼자가 낫다)로 교체하고, [team] 설정·team 명령과 옵션·init --team·Board.md 위치와 기본 형식을 1.x 호환성 약속과 surface-1.0.json에 편입했다.
- 다시 볼 문서 절: knowledge/semantic/design/Checkers.md#19-팀-설정 ↔ tests/unit/test_team.py#TeamSettingsTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#23-팀-켜고-끄기 ↔ tests/unit/test_team.py#TeamSwitchTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Compatibility.md#4-공개-표면-목록과-검사 ↔ tests/compat.py#folder_surface: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#91-언어-패키지 ↔ src/projinit/lang/en.py#MESSAGES: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#98-메시지-표 ↔ src/projinit/init.py#codex_start_hint: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#98-메시지-표 ↔ src/projinit/init.py#language_note: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#98-메시지-표 ↔ src/projinit/init.py#start_hint: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#98-메시지-표 ↔ src/projinit/lang/__init__.py#MessageTable: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#98-메시지-표 ↔ src/projinit/lang/en.py#MESSAGES: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#98-메시지-표 ↔ src/projinit/status.py#unknown: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#98-메시지-표 ↔ src/projinit/upgrade.py#dry_run_note: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#98-메시지-표 ↔ src/projinit/upgrade.py#next_step: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#98-메시지-표 ↔ src/projinit/workflow.py#upgrade_pr_hint: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#4-판정-확인 ↔ tests/unit/test_replay.py#VerifyTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#65-처음-쓰는-경험-first-setup과-guide-changes-setting ↔ tests/unit/test_replay.py#FirstRunTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Team.md#164-구현 ↔ src/projinit/team.py#main: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Team.md#164-구현 ↔ src/projinit/team.py#render_team_section: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Templates.md#10-갱신-명령 ↔ tests/unit/test_upgrade.py#UpgradeTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Templates.md#103-관리-파일과-기준본 ↔ tests/unit/test_managed.py#ManagedTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다

### 검증
- test_compat·test_team·test_help·test_messages·test_language_parity·test_template·test_system 102개 테스트 통과, python -m tests.compat 통과, check_docs·check_pointers 통과, 평가자 수락 권고(E386)


## M24-T3 CI 워크플로 최적화: `concurrency`, `setup-uv` 캐시, `os.yml` 경로 필터, Windows 샤드 균등화, 템플릿 `verify.yml` 반영

- 시작일: 2026-12-30
- 완료일: 2026-12-30
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- verify.yml·os.yml과 두 언어 템플릿 verify.yml에 concurrency, setup-uv 캐시, os.yml paths 필터, Windows 5샤드 균등 분배를 반영한다.

### 진행 기록
- 2026-12-30: 작업을 시작했다.
- 2026-12-30: 완료 절차의 `facts` 절차: 올리지 않음: CI 워크플로 최적화는 정본 설계 문서(Package.md 10절)에만 반영
- 2026-12-30: 완료 절차의 정본 병합: Package.md 10절에 os.yml 경로 필터·동시성 취소·캐시·샤드 균등 분배를 반영했다.

### 결정 사항
- 없음

### 변경 파일
- `.github/workflows/os.yml`, `.github/workflows/verify.yml`, `.projinit/base/.github/workflows/verify.yml`, `src/projinit/templates/ko/.github/workflows/verify.yml`, `src/projinit/templates/en/.github/workflows/verify.yml`, `knowledge/semantic/design/Package.md`

### 결과
- verify.yml(한·영 템플릿 포함)과 os.yml에 concurrency 취소, setup-uv 캐시, os.yml paths 필터, Windows 5샤드 무거운 모듈 우선 균등 분배를 반영하고 init --refresh-common으로 동기화했다.
- 다시 볼 문서 절: knowledge/semantic/design/Templates.md#10-갱신-명령 ↔ tests/unit/test_upgrade.py#UpgradeTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Templates.md#103-관리-파일과-기준본 ↔ tests/unit/test_managed.py#ManagedTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다

### 검증
- test_language_parity·test_template·test_check_template·test_init·test_system·test_workflow 83개 테스트 통과, YAML 파싱 및 5샤드 분배 실측, 평가자 수락 권고(E382)


## M24-T1 검사기 엔진 핫스팟 최적화: `run_checks` 인프로세스 실행, `doclib`·`check_pointers` 중복 순회·캐시·인덱싱 개선

- 시작일: 2026-12-30
- 완료일: 2026-12-30
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- run_checks 인프로세스 실행과 doclib·check_pointers 핫스팟(find_code_files, actual_case, check_confirmations, check_reciprocity)을 최적화한다

### 진행 기록
- 2026-12-30: 작업을 시작했다.
- 2026-12-30: 완료 절차의 `facts` 절차: 올리지 않음: 내부 구현 최적화라 정본 설계 문서(Checkers.md)에만 반영
- 2026-12-30: 완료 절차의 정본 병합: Checkers.md 2·4·6·9절에 인프로세스 실행, 캐시·인덱싱·배치 읽기를 반영했다.

### 결정 사항
- 없음

### 변경 파일
- `src/projinit/run_checks.py`, `src/projinit/doclib.py`, `src/projinit/check_docs.py`, `src/projinit/check_pointers.py`, `src/projinit/check_tasks.py`, `knowledge/semantic/design/Checkers.md`, `tests/unit/test_doclib.py`

### 결과
- 8개 검사기 일괄 실행을 인프로세스로 전환하고 doclib·check_docs·check_pointers·check_tasks 핫스팟(find_code_files 단일 순회, actual_case 캐시, check_reciprocity 인덱싱, check_confirmations 변경 문서 필터, check_tasks git cat-file --batch)을 최적화해 검사기 8종 실행 시간을 1.48초까지 단축했다.
- 다시 볼 문서 절: knowledge/semantic/design/Checkers.md#15-자료-폴더-검사기 ↔ src/projinit/check_docs.py#check_links: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ src/projinit/check_tasks.py#collect_problems: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#3-문서-링크-검사기 ↔ src/projinit/check_docs.py#check_links: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#4-포인터-검사기 ↔ src/projinit/check_pointers.py#check_confirmations: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#4-포인터-검사기 ↔ src/projinit/check_pointers.py#check_coverage: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#4-포인터-검사기 ↔ src/projinit/check_pointers.py#check_doc_pointers: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#4-포인터-검사기 ↔ src/projinit/check_pointers.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행 ↔ src/projinit/run_checks.py#run_all: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다

### 검증
- 8개 검사기 모두 통과(1.48초), 단위 55모듈 및 시나리오 9모듈 전체 통과


## M22-T5 v1.0.0 릴리스

- 시작일: 2026-12-28
- 완료일: 2026-12-29
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-28: 작업을 시작했다.
- 2026-12-29: 완료 절차의 `facts` 절차: 없음
- 2026-12-29: 완료 절차의 정본 병합: README.md, README.ko.md, knowledge/semantic/design/Compatibility.md

### 결정 사항
- 없음

### 변경 파일
- `README.ko.md`, `README.md`, `plugins/projinit/.claude-plugin/plugin.json`, `plugins/projinit/plugin.json`, `pyproject.toml`, `tests/unit/test_run_checks.py`, `uv.lock`

### 결과
- v1.0.0을 릴리스했다: PR #74 병합(09c63e1), 태그 v1.0.0과 GitHub 릴리스, uvx 설치로 새 프로젝트 init과 check 통과, 두 템플릿 저장소를 1.0.0으로 갱신(projinit-template 290868a, projinit-template-en c81cb37, 영어판에 한국어 없음)
- 다시 볼 문서 절: knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행 ↔ tests/unit/test_run_checks.py#PreCommitStagedTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다

### 검증
- CI: verify, Ubuntu·Windows 설치 흐름, Windows 테스트 다섯 묶음 통과. macOS는 러너가 없어 로컬 install-flow smoke: ok


## M22-T4 README를 영어판과 한국어판 두 가지로 새로 쓰기: 영어판은 번역이 아니라 읽는 사람과 써야 할 내용을 분석해 목차부터 새로 짜고, 한국어판도 1.0 기준으로 고친다

- 시작일: 2026-12-28
- 완료일: 2026-12-28
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-28: 작업을 시작했다.
- 2026-12-28: 완료 절차의 `facts` 절차: README는 정본 문서의 안내라 사실 목록에 올리지 않음
- 2026-12-28: 완료 절차의 정본 병합: README.md, README.ko.md. 설계·규칙 문서는 바뀌지 않음

### 결정 사항
- 없음

### 변경 파일
- `knowledge/episodic/Board.md`

### 결과
- 두 README를 1.0 기준으로 새로 썼다. 영어판은 읽는 사람 분석에서 목차를 새로 짰고(english), 한국어판은 같은 목차로 리드가 고쳤다(각 395줄)

### 검증
- test_help·test_release·test_check_materials·test_language_parity 78 OK, check_docs 통과, 평가자가 명령·기본값·경로를 코드와 대어 봄


## M22-T2 호환성 약속을 문서로 정하고 검사로 지키기

- 시작일: 2026-12-27
- 완료일: 2026-12-27
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-27: 작업을 시작했다.
- 2026-12-27: 사용자 결정 E316을 비전 8절에 적고, 설계 문서와 공개 표면 검사를 core에 맡겼다(E317)
- 2026-12-27: 완료 절차의 `facts` 절차: 약속의 범위와 바꾸는 법은 비전 8절과 Compatibility.md에 정본으로 있어 올리지 않음
- 2026-12-27: 완료 절차의 정본 병합: VisionV1.md 8절, Compatibility.md(새), Upgrade.md 2절, 도움말 upgrade 주제(두 언어)

### 결정 사항
- 없음

### 변경 파일
- `.claude/skills/team-review/SKILL.md`, `.projinit/base/.claude/skills/team-review/SKILL.md`, `knowledge/episodic/Board.md`, `knowledge/semantic/vision/VisionV1.md`, `src/projinit/templates/en/skills/team-review/SKILL.md`, `src/projinit/templates/ko/skills/team-review/SKILL.md`

### 결과
- 1.0 호환성 약속을 Compatibility.md로 정하고, 공개 표면 목록(tests/unit/surface-1.0.json)에서 사라지거나 목록 없이 생긴 것을 test_compat이 잡는다

### 검증
- 단위 863 OK, 시나리오 143 OK(1 건너뜀), tests.compat 차이 없음, 평가자 재실행 같음
