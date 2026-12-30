# 완료 보관 M24 검사·CI 속도와 구조 정비

이 문서는 닫힌 마일스톤 M24의 완료 기록을 보관한다. 기록 형식은 [작업 관리 규칙](../procedural/TaskRule.md#5-기록-형식)을 따르며, 아직 닫히지 않은 마일스톤의 기록은 [완료](Done.md)에 있다.


## M24-T5 거버넌스·보안·위생 보강: `check_rules` 승인 재사용 검토, `guard.py` 보강, `.DS_Store` 제거, 에이전트 중립 문구, `check_skills` 양방향 검사

- 시작일: 2026-12-30
- 완료일: 2026-12-30
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- check_rules 승인 R<n> 재사용·대상 이슈 검증, guard.py git 쓰기·심볼릭 링크 보강, .DS_Store 무시, upgrade·run_checks 에이전트 중립 안내 문구, check_skills 양방향 검사를 구현한다.

### 진행 기록
- 2026-12-30: 작업을 시작했다.
- 2026-12-30: 완료 절차의 `facts` 절차: 올리지 않음: 결정은 정본 문서(Learning.md 12.1절, Checkers.md 14절, TaskRule 4.16)에 반영했다.
- 2026-12-30: 완료 절차의 정본 병합: Learning.md, Checkers.md, Team.md, Guide.md, Memory.md, Templates.md와 두 언어의 TaskRule·VerificationTools를 고쳤다.

### 결정 사항
- 규칙 후보 재사용은 되돌린 커밋과 amend까지 포함해 엄격하게 막는다(E405)
- 짝 검사는 두 폴더에 함께 있는 skill의 본문만 보고, 프로젝트 고유 skill은 한쪽에만 있어도 된다(E407, E404를 대체)

### 변경 파일
- `.gitignore`, `.projinit/base/knowledge/procedural/TaskRule.md`, `.projinit/base/knowledge/procedural/VerificationTools.md`, `knowledge/procedural/TaskRule.md`, `knowledge/procedural/VerificationTools.md`, `knowledge/semantic/design/Checkers.md`, `knowledge/semantic/design/Guide.md`, `knowledge/semantic/design/Learning.md`, `knowledge/semantic/design/Memory.md`, `knowledge/semantic/design/Team.md`, `knowledge/semantic/design/Templates.md`, `src/projinit/check_rules.py`, `src/projinit/check_template.py`, `src/projinit/guard.py`, `src/projinit/lang/en.py`, `src/projinit/run_checks.py`, `src/projinit/templates/en/knowledge/procedural/TaskRule.md`, `src/projinit/templates/en/knowledge/procedural/VerificationTools.md`, `src/projinit/templates/ko/knowledge/procedural/TaskRule.md`, `src/projinit/templates/ko/knowledge/procedural/VerificationTools.md`, `src/projinit/upgrade.py`, `tests/unit/test_check_rules.py`, `tests/unit/test_check_template.py`, `tests/unit/test_guard.py`, `tests/unit/test_run_checks.py`, `tests/unit/test_words.py`

### 결과
- 규칙 후보 재사용과 작업 ID 불일치를 막고, 팀 가드가 전역 옵션 뒤의 git 쓰기와 심볼릭 링크 탈출을 잡되 읽기 전용 tag는 허용하며, 프로젝트 고유 skill을 한쪽 폴더에만 둘 수 있게 했다. 안내 문구를 에이전트 중립으로 바꾸고 .DS_Store 추적을 끝냈다.
- 다시 볼 문서 절: knowledge/semantic/design/Checkers.md#14-템플릿-일치-검사기 ↔ src/projinit/check_template.py#check_common_files: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제 ↔ tests/unit/test_guard.py#GuardTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#23-팀-켜고-끄기 ↔ src/projinit/check_template.py#check_skills: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Guide.md#122-상태-보기와-명령-목록-m20-t3 ↔ src/projinit/run_checks.py#summarize: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#4-낱말-표 ↔ tests/unit/test_words.py#EnglishRecordsTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#91-언어-패키지 ↔ src/projinit/lang/en.py#MESSAGES: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#98-메시지-표 ↔ src/projinit/lang/en.py#MESSAGES: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#98-메시지-표 ↔ src/projinit/upgrade.py#next_step: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#4-판정-확인 ↔ tests/unit/test_replay.py#VerifyTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#65-처음-쓰는-경험-first-setup과-guide-changes-setting ↔ tests/unit/test_replay.py#FirstRunTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Team.md#164-구현 ↔ src/projinit/guard.py#locate: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Team.md#165-테스트 ↔ tests/unit/test_guard.py#WorktreeGuardTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Templates.md#103-관리-파일과-기준본 ↔ tests/unit/test_managed.py#ManagedTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다

### 검증
- uv run python -m tests.run 통과(Ran 1058 tests across 67 modules in 74.02s), tests.compat 통과, check_docs·check_pointers·check_template·check_tasks 통과, 평가자 수락 권고(E410)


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
