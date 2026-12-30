# 완료

이 문서는 끝난 작업의 상세 기록이다. 최신 기록이 맨 위에 온다. 기록 형식은 [작업 관리 규칙](../procedural/TaskRule.md#5-기록-형식)을 따르며, 할 일 목록은 [로드맵](../prospective/Roadmap.md)과 [이슈](../prospective/Issue.md)에 있다. 닫힌 마일스톤의 기록은 [작업 관리 규칙](../procedural/TaskRule.md#47-완료-기록-보관)에 따라 보관 문서로 옮긴다. 보관 문서: [M0 규칙 체계 정비](Done-M0.md), [M1 검사기 패키지](Done-M1.md), [M2 초기화](Done-M2.md), [M3 갱신](Done-M3.md), [M4 첫 적용](Done-M4.md), [M5 갱신](Done-M5.md), [M6 자료 폴더](Done-M6.md), [M7 테스트 체계](Done-M7.md), [M8 Codex 지원](Done-M8.md), [M9 리드·작업자 팀](Done-M9.md), [M10 긴 자율 작업](Done-M10.md), [M11 장기 메모리](Done-M11.md), [M12 v1.0 비전](Done-M12.md), [M13 기록 명령과 가벼운 규칙](Done-M13.md), [M14 안전한 갱신](Done-M14.md), [M15 두 에이전트 같은 수준](Done-M15.md), [M16 추적과 어긋남, 기억 점검](Done-M16.md), [M17 긴 실행, 팀, Orca 결합](Done-M17.md), [M18 측정](Done-M18.md), [M19 배우는 고리와 개선 보고](Done-M19.md), [M20 처음 쓰는 경험과 도움말](Done-M20.md), [M21 언어를 고르는 템플릿](Done-M21.md). 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.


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


## M23-T3 재생 시나리오를 Antigravity로 돌리기

- 시작일: 2026-12-30
- 완료일: 2026-12-30
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-30: 작업을 시작했다.
- 2026-12-30: agy 1.6.5(로그인됨)로 확인: agy -p는 폴더 신뢰를 묻지 않고 프로젝트의 .agents/hooks.json을 돌린다(SessionStart, PostToolUse, Stop). Stop의 continue도 먹힌다. --output-format json은 conversation_id, status(SUCCESS 등), response, duration_seconds, num_turns, usage(input_tokens, output_tokens, thinking_tokens, cache_read_tokens, total_tokens)를 내고 비용은 없다. 종료 코드 0
- 2026-12-30: 리드 결정: 어댑터가 출력 형식을 json 대신 stream-json으로 한 것을 받아들인다. json 결과는 거부된 명령을 알려 주지 않아 실패 원인을 가릴 수 없기 때문이다. 실제 실행을 1회가 아니라 3회 한 것도 앞의 두 번이 어댑터 허용 목록 문제였으므로 받아들인다
- 2026-12-30: 완료 절차의 `facts` 절차: 없음
- 2026-12-30: 완료 절차의 정본 병합: Replay.md 3·6절, Measurements.md

### 결정 사항
- 없음

### 변경 파일
- `knowledge/episodic/Board.md`, `knowledge/semantic/Measurements.md`, `knowledge/semantic/design/Agents.md`, `knowledge/semantic/design/Guide.md`, `knowledge/semantic/design/Replay.md`, `src/projinit/agent_env.py`, `src/projinit/cli.py`, `src/projinit/help/en/agents.md`, `src/projinit/help/ko/agents.md`, `src/projinit/lang/en.py`, `src/projinit/status.py`, `tests/__init__.py`, `tests/replay/agents.py`, `tests/replay/process.py`, `tests/replay/runner.py`, `tests/replay/scenario.py`, `tests/replay/scenarios/doc-follows-code/scenario.toml`, `tests/unit/surface-1.0.json`, `tests/unit/test_agent_env.py`, `tests/unit/test_replay.py`, `tests/unit/test_status.py`

### 결과
- 재생 실행기에 Antigravity 어댑터(agy -p, stream-json, accept-edits, sandbox, 실행 한정 허용 목록, 권한 우회 없음)를 더하고 doc-follows-code를 실제로 돌려 통과했다
- 다시 볼 문서 절: knowledge/semantic/design/Checkers.md#1-실행-방법 ↔ src/projinit/cli.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Guide.md#122-상태-보기와-명령-목록-m20-t3 ↔ src/projinit/cli.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Guide.md#122-상태-보기와-명령-목록-m20-t3 ↔ src/projinit/status.py#main: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Guide.md#122-상태-보기와-명령-목록-m20-t3 ↔ src/projinit/status.py#unknown: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Guide.md#32-projinit---help와-명령의-종류 ↔ src/projinit/cli.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#91-언어-패키지 ↔ src/projinit/lang/en.py#MESSAGES: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#98-메시지-표 ↔ src/projinit/cli.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#98-메시지-표 ↔ src/projinit/lang/en.py#MESSAGES: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#122-이어-붙인-곳 ↔ src/projinit/cli.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#7-구현 ↔ tests/replay/agents.py#AgentRun: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#7-구현 ↔ tests/replay/agents.py#ClaudeAdapter: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#7-구현 ↔ tests/replay/agents.py#CodexAdapter: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#7-구현 ↔ tests/replay/agents.py#Request: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#7-구현 ↔ tests/replay/agents.py#run_agent: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#7-구현 ↔ tests/replay/runner.py#Job: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#7-구현 ↔ tests/replay/runner.py#compare_results: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#7-구현 ↔ tests/replay/runner.py#run_jobs: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다

### 검증
- test_replay와 test_replay_judges 65개, 실제 실행 통과(163.5초), 평가자 수락 권고(E374)


## I78 설정 agents에 없는 에이전트로 일해도 그 에이전트가 알지 못하고 아무도 알리지 않는다

- 시작일: 2026-12-30
- 완료일: 2026-12-30
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-30: 작업을 시작했다.
- 2026-12-30: 완료 절차의 `facts` 절차: 없음
- 2026-12-30: 완료 절차의 정본 병합: Agents.md 8.7절, Guide.md 3.3절, TaskRule 4.1

### 결정 사항
- 없음

### 변경 파일
- `.projinit/base/knowledge/procedural/TaskRule.md`, `README.ko.md`, `README.md`, `knowledge/episodic/Board.md`, `knowledge/index.md`, `knowledge/procedural/TaskRule.md`, `knowledge/semantic/design/Agents.md`, `knowledge/semantic/design/Checkers.md`, `knowledge/semantic/design/Templates.md`, `knowledge/semantic/design/Upgrade.md`, `src/projinit/check_hooks.py`, `src/projinit/check_rules.py`, `src/projinit/check_template.py`, `src/projinit/config.py`, `src/projinit/help/en/agents.md`, `src/projinit/help/en/setup.md`, `src/projinit/help/en/start.md`, `src/projinit/help/en/terms.md`, `src/projinit/help/ko/agents.md`, `src/projinit/help/ko/setup.md`, `src/projinit/help/ko/start.md`, `src/projinit/help/ko/terms.md`, `src/projinit/init.py`, `src/projinit/lang/en.py`, `src/projinit/lang/ko.py`, `src/projinit/lang/table.py`, `src/projinit/run_checks.py`, `src/projinit/session_context.py`, `src/projinit/template.py`, `src/projinit/templates/en/knowledge/procedural/TaskRule.md`, `src/projinit/templates/en/projinit.toml`, `src/projinit/templates/ko/knowledge/procedural/TaskRule.md`, `src/projinit/templates/ko/projinit.toml`, `tests/unit/surface-1.0.json`, `tests/unit/test_antigravity.py`

### 결과
- 에이전트가 남기는 환경 변수(CODEX_THREAD_ID, ANTIGRAVITY_AGENT/ANTIGRAVITY_CONVERSATION_ID, CLAUDECODE)로 지금 에이전트를 알아보고, 설정 agents에 없으면 check(커밋 hook 포함), commit-msg, task, event, issue 뒤 stderr에 경고 한 줄과 더하는 명령을 낸다. status에 지금 에이전트 줄과 --json current_agent. TaskRule 4.1 6단계에 같은 규칙
- 다시 볼 문서 절: knowledge/semantic/design/Agents.md#83-hook-정규-이벤트-하나-어댑터-둘 ↔ src/projinit/check_hooks.py#HOOK_ROOTS: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Agents.md#83-hook-정규-이벤트-하나-어댑터-둘 ↔ src/projinit/check_hooks.py#HOOK_SPECS: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Agents.md#83-hook-정규-이벤트-하나-어댑터-둘 ↔ src/projinit/check_hooks.py#agent_hook_command: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Agents.md#83-hook-정규-이벤트-하나-어댑터-둘 ↔ src/projinit/check_hooks.py#agent_hooks: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Agents.md#83-hook-정규-이벤트-하나-어댑터-둘 ↔ src/projinit/run_checks.py#edited_paths: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#1-실행-방법 ↔ src/projinit/cli.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#16-세션-시작-안내 ↔ src/projinit/session_context.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#22-보고와-평가-검사 ↔ src/projinit/run_checks.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#23-팀-켜고-끄기 ↔ src/projinit/check_template.py#check_skills: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#23-팀-켜고-끄기 ↔ src/projinit/template.py#render_common: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행 ↔ src/projinit/check_hooks.py#hook_commands: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행 ↔ src/projinit/run_checks.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행 ↔ src/projinit/run_checks.py#stop_hook_response: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Guide.md#122-상태-보기와-명령-목록-m20-t3 ↔ src/projinit/cli.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Guide.md#122-상태-보기와-명령-목록-m20-t3 ↔ src/projinit/status.py#main: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Guide.md#122-상태-보기와-명령-목록-m20-t3 ↔ src/projinit/status.py#unknown: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Guide.md#32-projinit---help와-명령의-종류 ↔ src/projinit/cli.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#91-언어-패키지 ↔ src/projinit/lang/en.py#MESSAGES: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#91-언어-패키지 ↔ src/projinit/lang/en.py#WORDS: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#91-언어-패키지 ↔ src/projinit/lang/ko.py#WORDS: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; … 외 25개

### 검증
- 단위 892, 시나리오 143(1 건너뜀), tests.compat, 평가자가 임시 프로젝트에서 명령 여덟 가지 확인, 수락 권고


## M23-T2 설정 `agents`에 `antigravity`를 더하고 hook 어댑터, 강제 장치 검사, 도움말, README를 맞추기

- 시작일: 2026-12-30
- 완료일: 2026-12-30
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-30: 작업을 시작했다.
- 2026-12-30: 실제 Antigravity 앱(작업 트리 코드)으로 확인: 깨진 링크 문서를 만들자 편집 뒤 검사가 문제 2건을 도구 결과로 에이전트에 보였고, 끝내기 전 검사가 한 번 계속시켰으며 continuationActive 뒤 멈췄다. 에이전트가 돌린 명령의 환경에 ANTIGRAVITY_AGENT=1과 ANTIGRAVITY_CONVERSATION_ID가 있다
- 2026-12-30: 완료 절차의 `facts` 절차: Codex와 Antigravity는 .agents/skills/ 한 벌을 쓰고 그 내용은 켠 조합과 무관하게 같다(E361)
- 2026-12-30: 완료 절차의 정본 병합: Agents.md 8.3·8.6절, Templates.md 8절, Checkers.md 8·9절, help agents

### 결정 사항
- 없음

### 변경 파일
- `.projinit/base/knowledge/procedural/TaskRule.md`, `README.ko.md`, `README.md`, `knowledge/episodic/Board.md`, `knowledge/index.md`, `knowledge/procedural/TaskRule.md`, `knowledge/semantic/design/Agents.md`, `knowledge/semantic/design/Checkers.md`, `knowledge/semantic/design/Templates.md`, `knowledge/semantic/design/Upgrade.md`, `src/projinit/check_hooks.py`, `src/projinit/check_rules.py`, `src/projinit/check_template.py`, `src/projinit/config.py`, `src/projinit/help/en/agents.md`, `src/projinit/help/en/setup.md`, `src/projinit/help/en/start.md`, `src/projinit/help/en/terms.md`, `src/projinit/help/ko/agents.md`, `src/projinit/help/ko/setup.md`, `src/projinit/help/ko/start.md`, `src/projinit/help/ko/terms.md`, `src/projinit/init.py`, `src/projinit/lang/en.py`, `src/projinit/lang/ko.py`, `src/projinit/lang/table.py`, `src/projinit/run_checks.py`, `src/projinit/session_context.py`, `src/projinit/template.py`, `src/projinit/templates/en/knowledge/procedural/TaskRule.md`, `src/projinit/templates/en/projinit.toml`, `src/projinit/templates/ko/knowledge/procedural/TaskRule.md`, `src/projinit/templates/ko/projinit.toml`, `tests/unit/surface-1.0.json`, `tests/unit/test_antigravity.py`

### 결과
- 설정 agents에 antigravity를 더했다. init --agent antigravity가 .agents/hooks.json(세션 시작, 편집 뒤 검사, 끝내기 전 검사)과 Codex와 함께 쓰는 .agents/skills/를 만들고, hook은 종료 0과 JSON(injectSteps, overwriteResult, decision continue)을 낸다. 공유 skill은 Codex, Antigravity 가운데 무엇을 켰든 같고 나중에 더해도 바뀌지 않는다. README와 도움말에 Antigravity를 넣었다
- 다시 볼 문서 절: knowledge/semantic/design/Agents.md#83-hook-정규-이벤트-하나-어댑터-둘 ↔ src/projinit/check_hooks.py#HOOK_ROOTS: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Agents.md#83-hook-정규-이벤트-하나-어댑터-둘 ↔ src/projinit/check_hooks.py#HOOK_SPECS: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Agents.md#83-hook-정규-이벤트-하나-어댑터-둘 ↔ src/projinit/check_hooks.py#agent_hook_command: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Agents.md#83-hook-정규-이벤트-하나-어댑터-둘 ↔ src/projinit/check_hooks.py#agent_hooks: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Agents.md#83-hook-정규-이벤트-하나-어댑터-둘 ↔ src/projinit/run_checks.py#edited_paths: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#16-세션-시작-안내 ↔ src/projinit/session_context.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#22-보고와-평가-검사 ↔ src/projinit/run_checks.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#23-팀-켜고-끄기 ↔ src/projinit/check_template.py#check_skills: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#23-팀-켜고-끄기 ↔ src/projinit/template.py#render_common: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행 ↔ src/projinit/check_hooks.py#hook_commands: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행 ↔ src/projinit/run_checks.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행 ↔ src/projinit/run_checks.py#stop_hook_response: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#91-언어-패키지 ↔ src/projinit/lang/en.py#MESSAGES: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#91-언어-패키지 ↔ src/projinit/lang/en.py#WORDS: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#91-언어-패키지 ↔ src/projinit/lang/ko.py#WORDS: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#91-언어-패키지 ↔ src/projinit/lang/table.py#Words: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#97-낱말-표 ↔ src/projinit/lang/en.py#WORDS: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#97-낱말-표 ↔ src/projinit/lang/ko.py#WORDS: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#97-낱말-표 ↔ src/projinit/lang/table.py#Words: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#98-메시지-표 ↔ src/projinit/lang/en.py#MESSAGES: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; … 외 13개

### 검증
- 단위 884, 시나리오 143(1 건너뜀), install-flow, tests.compat, 실제 Antigravity 앱 확인, 평가자 수락 권고


## M23-T1 Antigravity 앱에서 hook의 입력과 동작(도구 이름, 경로 필드, 끝내기 전 계속하기, 작업 폴더)을 실제로 확인하기

- 시작일: 2026-12-30
- 완료일: 2026-12-30
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-30: 작업을 시작했다.
- 2026-12-30: Antigravity 앱 첫 시험: 폴더 신뢰됨. SessionStart, PreToolUse, PostToolUse, Stop이 모두 불렸다. hook은 .agents/ 폴더에서 돌고(입력의 cwd와 workspacePaths는 프로젝트 루트), 프로젝트 루트 환경 변수는 없다(ANTIGRAVITY_CONVERSATION_ID만 있음). 도구 이름은 run_command, read_file, write_file이고 경로는 args.Path(절대 경로). Stop에 {decision: continue, reason}을 내면 에이전트가 이어서 일했고 두 번째 Stop에는 continuationActive가 true였다
- 2026-12-30: 두 번째 시험: 기존 파일 고치기는 edit_file(args Path, Target, Replacement), 새 파일은 write_file(args Path, Content, Overwrite). /probe로 .agents/skills의 skill이 불렸다. SessionStart는 대화마다 한 번. 공식 문서: SessionStart는 stdout {injectSteps: [{systemMessage: {systemMessage: 글}}]}로 맥락을 넣고, PostToolUse는 overwriteResult로만 에이전트에 보이는 글을 바꾸며, Stop의 continue reason은 시스템 메시지로 들어간다. 여러 곳 고치기나 지우기 도구는 문서에 없다
- 2026-12-30: 완료 절차의 `facts` 절차: Antigravity hook: .agents/hooks.json, 이름 붙인 항목 아래 SessionStart·PostToolUse(matcher edit_file|write_file)·Stop. Stop 계속은 종료 0과 {decision: continue, reason}, 다시 멈출 때 continuationActive가 true. SessionStart 맥락은 injectSteps systemMessage
- 2026-12-30: 완료 절차의 정본 병합: Antigravity 공식 문서 hooks, skills, workspace-trust

### 결정 사항
- 없음

### 변경 파일
- `.DS_Store`

### 결과
- Antigravity 앱에서 hook 네 가지(SessionStart, PreToolUse, PostToolUse, Stop)가 불리고 Stop의 continue가 에이전트를 이어 일하게 함을 확인했다. hook은 .agents/에서 돌고 입력 cwd가 프로젝트 루트이며 루트 환경 변수는 없다. 편집 도구는 edit_file, write_file이고 경로는 args.Path(절대 경로). .agents/skills의 skill이 /이름으로 불린다

### 검증
- 시험 프로젝트에서 앱으로 두 번 대화해 hook 입력 로그 25개 확인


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


## I75 갱신 PR이 켜져 있어도 기본 브랜치에 워크플로가 없거나 Actions의 PR 생성 권한이 꺼져 있으면 알리지 않는다

- 시작일: 2026-12-28
- 완료일: 2026-12-28
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-28: 작업을 시작했다.
- 2026-12-28: 완료 절차의 `facts` 절차: 없음
- 2026-12-28: 완료 절차의 정본 병합: LongRun.md 7.4, Guide.md 3.3, help workflow·upgrade

### 결정 사항
- 없음

### 변경 파일
- `.githooks/pre-commit`, `.github/workflows/os.yml`, `.github/workflows/verify.yml`, `.projinit/base/.githooks/pre-commit`, `.projinit/base/.github/workflows/verify.yml`, `.projinit/base/knowledge/procedural/TeamRule.md`, `.projinit/base/knowledge/procedural/VerificationTools.md`, `knowledge/episodic/Board.md`, `knowledge/procedural/TeamRule.md`, `knowledge/procedural/VerificationTools.md`, `knowledge/semantic/design/Checkers.md`, `knowledge/semantic/design/Templates.md`, `src/projinit/run_checks.py`, `src/projinit/templates/en/.githooks/pre-commit`, `src/projinit/templates/en/.github/workflows/projinit-upgrade.yml`, `src/projinit/templates/en/.github/workflows/verify.yml`, `src/projinit/templates/en/knowledge/procedural/TeamRule.md`, `src/projinit/templates/en/knowledge/procedural/VerificationTools.md`, `src/projinit/templates/ko/.githooks/pre-commit`, `src/projinit/templates/ko/.github/workflows/projinit-upgrade.yml`, `src/projinit/templates/ko/.github/workflows/verify.yml`, `src/projinit/templates/ko/knowledge/procedural/TeamRule.md`, `src/projinit/templates/ko/knowledge/procedural/VerificationTools.md`, `tests/unit/test_run_checks.py`, `tests/unit/test_signals.py`

### 결과
- 갱신 PR이 켜져 있으면 status, upgrade, workflow가 gh로 기본 브랜치의 갱신 워크플로와 Actions의 PR 생성 권한을 확인해 문제를 한 줄씩 알린다. 설정과 종료 코드는 바꾸지 않는다. SSH 별칭 원격도 gh가 판단한다
- 다시 볼 문서 절: knowledge/semantic/design/Checkers.md#22-보고와-평가-검사 ↔ src/projinit/run_checks.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행 ↔ src/projinit/report.py#running_agents: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행 ↔ src/projinit/run_checks.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Guide.md#122-상태-보기와-명령-목록-m20-t3 ↔ src/projinit/status.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Guide.md#33-projinit-status ↔ src/projinit/status.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Guide.md#33-projinit-status ↔ tests/unit/test_status.py#StatusTests: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#91-언어-패키지 ↔ src/projinit/lang/en.py#MESSAGES: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#98-메시지-표 ↔ src/projinit/lang/en.py#MESSAGES: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#101-신호-기록 ↔ tests/unit/test_signals.py#UpgradeFixTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#102-신호를-적는-곳 ↔ src/projinit/run_checks.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#102-신호를-적는-곳 ↔ src/projinit/upgrade.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#102-신호를-적는-곳 ↔ tests/unit/test_signals.py#HookTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#121-관문-검사기 ↔ src/projinit/run_checks.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#122-이어-붙인-곳 ↔ src/projinit/upgrade.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#122-이어-붙인-곳 ↔ src/projinit/workflow.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/LongRun.md#71-cli ↔ src/projinit/init.py#refresh_actions: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/LongRun.md#71-cli ↔ src/projinit/workflow.py#upgrade_pr_hint: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/LongRun.md#73-구현 ↔ src/projinit/workflow.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Templates.md#10-갱신-명령 ↔ src/projinit/upgrade.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다

### 검증
- 단위 875, 시나리오 143(1 건너뜀), install-flow, tests.compat, 리드가 이 저장소에서 실제 GitHub에 물어 두 줄 확인, 평가자 수락 권고


## I77 생성한 GitHub 워크플로가 Node 20에서 도는 actions/checkout@v4와 astral-sh/setup-uv@v6을 써서 사용 중단 경고가 난다

- 시작일: 2026-12-28
- 완료일: 2026-12-28
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-28: 작업을 시작했다.
- 2026-12-28: 완료 절차의 `facts` 절차: 없음
- 2026-12-28: 완료 절차의 정본 병합: Templates.md

### 결정 사항
- 없음

### 변경 파일
- `.githooks/pre-commit`, `.projinit/base/.githooks/pre-commit`, `knowledge/episodic/Board.md`, `knowledge/semantic/design/Checkers.md`, `knowledge/semantic/design/Templates.md`, `src/projinit/run_checks.py`, `src/projinit/templates/en/.githooks/pre-commit`, `src/projinit/templates/ko/.githooks/pre-commit`, `tests/unit/test_run_checks.py`, `tests/unit/test_signals.py`

### 결과
- 생성 워크플로(verify.yml, projinit-upgrade.yml)와 저장소 워크플로를 actions/checkout@v5, astral-sh/setup-uv@v7로 올려 Node 24로 돈다
- 다시 볼 문서 절: knowledge/semantic/design/Checkers.md#22-보고와-평가-검사 ↔ src/projinit/run_checks.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행 ↔ src/projinit/report.py#running_agents: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행 ↔ src/projinit/run_checks.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Guide.md#122-상태-보기와-명령-목록-m20-t3 ↔ src/projinit/status.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Guide.md#33-projinit-status ↔ src/projinit/status.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Guide.md#33-projinit-status ↔ tests/unit/test_status.py#StatusTests: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#91-언어-패키지 ↔ src/projinit/lang/en.py#MESSAGES: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#98-메시지-표 ↔ src/projinit/lang/en.py#MESSAGES: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#101-신호-기록 ↔ tests/unit/test_signals.py#UpgradeFixTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#102-신호를-적는-곳 ↔ src/projinit/run_checks.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#102-신호를-적는-곳 ↔ src/projinit/upgrade.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#102-신호를-적는-곳 ↔ tests/unit/test_signals.py#HookTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#121-관문-검사기 ↔ src/projinit/run_checks.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#122-이어-붙인-곳 ↔ src/projinit/upgrade.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#122-이어-붙인-곳 ↔ src/projinit/workflow.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/LongRun.md#71-cli ↔ src/projinit/init.py#refresh_actions: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/LongRun.md#71-cli ↔ src/projinit/workflow.py#upgrade_pr_hint: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/LongRun.md#73-구현 ↔ src/projinit/workflow.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Templates.md#10-갱신-명령 ↔ src/projinit/upgrade.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다

### 검증
- 단위 874, 시나리오 143(1 건너뜀), install-flow smoke: ok, 평가자 수락 권고


## I76 check --staged가 통과한 커밋을 pre-commit이 스테이징하지 않은 파일 때문에 막고, 무엇 때문인지 알리지 않는다

- 시작일: 2026-12-28
- 완료일: 2026-12-28
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-28: 작업을 시작했다.
- 2026-12-28: 완료 절차의 `facts` 절차: 없음
- 2026-12-28: 완료 절차의 정본 병합: VerificationTools.md 9절, TeamRule.md 7절, Checkers.md 9절

### 결정 사항
- 없음

### 변경 파일
- `.projinit/base/knowledge/procedural/TeamRule.md`, `.projinit/base/knowledge/procedural/VerificationTools.md`, `knowledge/procedural/TeamRule.md`, `knowledge/procedural/VerificationTools.md`, `src/projinit/templates/en/knowledge/procedural/TeamRule.md`, `src/projinit/templates/en/knowledge/procedural/VerificationTools.md`, `src/projinit/templates/ko/knowledge/procedural/TeamRule.md`, `src/projinit/templates/ko/knowledge/procedural/VerificationTools.md`

### 결과
- pre-commit hook이 팀 상태와 관계없이 스테이징한 내용의 스냅숏을 검사하고 프로젝트 명령은 돌리지 않는다. 스냅숏을 만들 수 없으면 알리고 작업 트리를 검사한다
- 다시 볼 문서 절: knowledge/semantic/design/Checkers.md#22-보고와-평가-검사 ↔ src/projinit/run_checks.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행 ↔ src/projinit/report.py#running_agents: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행 ↔ src/projinit/run_checks.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#101-신호-기록 ↔ tests/unit/test_signals.py#UpgradeFixTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#102-신호를-적는-곳 ↔ src/projinit/run_checks.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#102-신호를-적는-곳 ↔ tests/unit/test_signals.py#HookTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#121-관문-검사기 ↔ src/projinit/run_checks.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다

### 검증
- 단위 866, 시나리오 143(1 건너뜀), install-flow smoke: ok, 평가자 수락 권고(E340)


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


## I74 task fold가 작업 기록 조각을 지운 뒤에도 사건 기록의 근거 링크가 그 조각을 가리켜 깨진다

- 시작일: 2026-12-27
- 완료일: 2026-12-27
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-27: 작업을 시작했다.
- 2026-12-27: 완료 절차의 `facts` 절차: 정본에 있어 올리지 않음
- 2026-12-27: 완료 절차의 정본 병합: Records.md 9.3·9.4절

### 결정 사항
- 없음

### 변경 파일
- `.DS_Store`, `.projinit/base/knowledge/procedural/TaskRule.md`, `knowledge/procedural/TaskRule.md`, `knowledge/semantic/design/Checkers.md`, `knowledge/semantic/design/Records.md`, `src/projinit/events.py`, `src/projinit/records.py`, `src/projinit/templates/en/knowledge/procedural/TaskRule.md`, `src/projinit/templates/ko/knowledge/procedural/TaskRule.md`, `tests/unit/test_events.py`, `tests/unit/test_records.py`

### 결과
- task fold가 접는 조각을 가리키는 링크를 접은 기록의 자리로 고쳐 쓴다(relink_fragments)
- 다시 볼 문서 절: knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ src/projinit/check_tasks.py#current_milestones: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#105-사건과-검토-대기-목록 ↔ src/projinit/records.py#event_add: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Records.md#93-task-fold ↔ src/projinit/records.py#task_fold: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다

### 검증
- 단위 857 OK, 시나리오 143 OK(1 건너뜀), 평가자 재실행 같음


## I59 새 마일스톤의 첫 작업을 시작하기 전에 사건을 적으면 지난 마일스톤의 사건 기록에 들어가고, 커밋하지 않은 채로는 task start가 그 사건 때문에 막힌다

- 시작일: 2026-12-27
- 완료일: 2026-12-27
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-27: 작업을 시작했다.
- 2026-12-27: 완료 절차의 `facts` 절차: 정본에 있어 올리지 않음
- 2026-12-27: 완료 절차의 정본 병합: Checkers.md 6.1절, TaskRule.md 4.14·6.10(네 벌)

### 결정 사항
- 없음

### 변경 파일
- `.DS_Store`, `.projinit/base/knowledge/procedural/TaskRule.md`, `knowledge/procedural/TaskRule.md`, `knowledge/semantic/design/Checkers.md`, `knowledge/semantic/design/Records.md`, `src/projinit/events.py`, `src/projinit/records.py`, `src/projinit/templates/en/knowledge/procedural/TaskRule.md`, `src/projinit/templates/ko/knowledge/procedural/TaskRule.md`, `tests/unit/test_events.py`, `tests/unit/test_records.py`

### 결과
- 시작 전인 뒤 마일스톤 작업의 사건은 그 마일스톤 기록에 들어가고 task start가 막히지 않는다(events.event_milestone)
- 다시 볼 문서 절: knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ src/projinit/check_tasks.py#current_milestones: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#105-사건과-검토-대기-목록 ↔ src/projinit/records.py#event_add: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Records.md#93-task-fold ↔ src/projinit/records.py#task_fold: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다

### 검증
- 단위 857 OK, 시나리오 143 OK(1 건너뜀), 평가자 재실행 같음


## I73 작업 기록 조각만 있으면 event add가 조각의 상태를 보지 않아 이전 마일스톤의 사건 기록에 적는다

- 시작일: 2026-12-27
- 완료일: 2026-12-27
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-27: 작업을 시작했다.
- 2026-12-27: 리드 결정: 평가자가 올린 결정은 사용자에게 묻지 않고 리드가 정했다. 규칙 문서 TaskRule 4.14와 6.10의 사건 자리 문장을 새 동작(시작 전인 뒤 마일스톤 작업의 사건은 그 기록)에 맞췄다. I59를 고친다는 이미 정한 일의 결과를 글에 맞춘 것이라 새 결정이 아니다. event_milestone은 내부 함수라 호환성 약속 밖이고, fold가 커밋된 사건 줄의 링크 대상만 고치는 것은 규칙이 허락한다
- 2026-12-27: 완료 절차의 `facts` 절차: 정본(Checkers.md, Records.md, TaskRule 4.14)에 있어 올리지 않음
- 2026-12-27: 완료 절차의 정본 병합: Checkers.md 6.1·25절, Records.md 9.2절, TaskRule.md 4.14·6.10(네 벌)

### 결정 사항
- 없음

### 변경 파일
- `.DS_Store`, `.projinit/base/knowledge/procedural/TaskRule.md`, `knowledge/procedural/TaskRule.md`, `knowledge/semantic/design/Checkers.md`, `knowledge/semantic/design/Records.md`, `src/projinit/events.py`, `src/projinit/records.py`, `src/projinit/templates/en/knowledge/procedural/TaskRule.md`, `src/projinit/templates/ko/knowledge/procedural/TaskRule.md`, `tests/unit/test_events.py`, `tests/unit/test_records.py`

### 결과
- event add가 조각을 반영한 작업 상태로 진행 중 마일스톤을 고른다
- 다시 볼 문서 절: knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ src/projinit/check_tasks.py#current_milestones: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#105-사건과-검토-대기-목록 ↔ src/projinit/records.py#event_add: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Records.md#93-task-fold ↔ src/projinit/records.py#task_fold: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다

### 검증
- 단위 857 OK, 시나리오 143 OK(1 건너뜀), 평가자 재실행 같음


## I72 private/의 목적이 규칙마다 달라 로컬 자료, 비밀값, 실행 데이터가 섞이고 평가자만 private/를 읽지 못한다

- 시작일: 2026-12-27
- 완료일: 2026-12-27
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-27: 작업을 시작했다.
- 2026-12-27: 규칙 문서(자료 폴더 규칙 5절, 네 벌)에 모든 역할이 private/를 읽고, 데이터 폴더와 비밀값의 자리를 적었다. 같은 절을 줄여 규칙 문서 예산을 올리지 않았다. 코드와 설계 문서는 core에 맡겼다(E298)
- 2026-12-27: 리드 결정: *session* 이름 패턴은 session_context.py 같은 소스 파일을 비밀값으로 잘못 잡으므로 *.session, session*.json, *cookie*로 좁힌다. 비밀값 알림은 막지 않는 알림이라 놓치는 비용보다 잘못 알리는 비용이 크다
- 2026-12-27: 리드 결정: 안전장치는 갱신이 그 폴더에 추적된 파일을 보면 .gitignore 줄을 넣지 않고 projinit.toml에 paths.data = ""(데이터 폴더 끔)를 적어 알린다. 빈 값이면 데이터 폴더의 ignore, 검사, 비밀값 알림을 모두 하지 않는다. 사용자가 손으로 고칠 것이 남지 않게 하기 위해서다
- 2026-12-27: 리드 결정: 사용자가 적은 data 값은 갱신이 그대로 둔다(작업자 해석대로). 새 init이 추적된 localdata/를 만나면 설정은 바꾸지 않고 .gitignore 줄만 빼며 검사가 알린다. 이름이 드물어 그런 저장소는 거의 없고, init은 사용자가 지켜보며 하는 일이라 그대로 둔다
- 2026-12-27: 완료 절차의 `facts` 절차: 결정은 자료 폴더 규칙 5절과 Materials.md에 정본으로 있어 사실 목록에 따로 올리지 않음
- 2026-12-27: 완료 절차의 정본 병합: MaterialRule.md 5절(네 벌), Materials.md, Team.md, Upgrade.md, Checkers.md, Templates.md, Package.md, Guide.md

### 결정 사항
- 없음

### 변경 파일
- `.projinit/base/knowledge/procedural/MaterialRule.md`, `knowledge/episodic/Board.md`, `knowledge/procedural/MaterialRule.md`, `knowledge/semantic/design/Templates.md`, `src/projinit/templates/en/knowledge/procedural/MaterialRule.md`, `src/projinit/templates/ko/knowledge/procedural/MaterialRule.md`

### 결과
- private/는 커밋하지 않는 로컬 자료로 모든 역할이 읽고, 프로그램 데이터는 localdata/(paths.data, 갱신이 추적 파일을 보면 끔), 비밀값은 저장소 밖에 두며 비밀값 같은 이름을 검사와 갱신이 알린다
- 다시 볼 문서 절: knowledge/semantic/design/Checkers.md#11-설정 ↔ src/projinit/config.py#Config.template_values: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#11-설정 ↔ src/projinit/config.py#Project.code_roots: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#11-설정 ↔ src/projinit/config.py#Project.doc_path: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#11-설정 ↔ src/projinit/config.py#Project.entry_doc: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#11-설정 ↔ src/projinit/config.py#Project.in_materials: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#11-설정 ↔ src/projinit/config.py#Project.in_private: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#11-설정 ↔ src/projinit/config.py#Project.index_doc: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#11-설정 ↔ src/projinit/config.py#Project.knowledge_dir: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#11-설정 ↔ src/projinit/config.py#Project.legacy_dir: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#11-설정 ↔ src/projinit/config.py#Project.private_dir: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#11-설정 ↔ src/projinit/config.py#Project.reference_dir: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#15-자료-폴더-검사기 ↔ src/projinit/check_materials.py#check_private: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제 ↔ src/projinit/guard.py#guard: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제 ↔ src/projinit/init.py#FileAction: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제 ↔ src/projinit/init.py#refresh_actions: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제 ↔ tests/unit/test_guard.py#GuardTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#23-팀-켜고-끄기 ↔ src/projinit/init.py#refresh_actions: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#24-작업자-칸과-팀-스펙-동기화 ↔ src/projinit/guard.py#guard: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Guide.md#121-도움말-원본과-projinit-help-m20-t2 ↔ src/projinit/help.py#TOPICS: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Guide.md#23-주제와-명령설정의-연결 ↔ src/projinit/help.py#TOPICS: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; … 외 17개

### 검증
- 단위 851 OK, 시나리오 143 OK(1 건너뜀), 평가자 재실행 같음, 도움말·언어 대응 47 OK
