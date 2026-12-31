# 완료

이 문서는 끝난 작업의 상세 기록이다. 최신 기록이 맨 위에 온다. 기록 형식은 [작업 관리 규칙](../procedural/TaskRule.md#5-기록-형식)을 따르며, 할 일 목록은 [로드맵](../prospective/Roadmap.md)과 [이슈](../prospective/Issue.md)에 있다. 닫힌 마일스톤의 기록은 [작업 관리 규칙](../procedural/TaskRule.md#47-완료-기록-보관)에 따라 보관 문서로 옮긴다. 보관 문서: [M0 규칙 체계 정비](Done-M0.md), [M1 검사기 패키지](Done-M1.md), [M2 초기화](Done-M2.md), [M3 갱신](Done-M3.md), [M4 첫 적용](Done-M4.md), [M5 갱신](Done-M5.md), [M6 자료 폴더](Done-M6.md), [M7 테스트 체계](Done-M7.md), [M8 Codex 지원](Done-M8.md), [M9 리드·작업자 팀](Done-M9.md), [M10 긴 자율 작업](Done-M10.md), [M11 장기 메모리](Done-M11.md), [M12 v1.0 비전](Done-M12.md), [M13 기록 명령과 가벼운 규칙](Done-M13.md), [M14 안전한 갱신](Done-M14.md), [M15 두 에이전트 같은 수준](Done-M15.md), [M16 추적과 어긋남, 기억 점검](Done-M16.md), [M17 긴 실행, 팀, Orca 결합](Done-M17.md), [M18 측정](Done-M18.md), [M19 배우는 고리와 개선 보고](Done-M19.md), [M20 처음 쓰는 경험과 도움말](Done-M20.md), [M21 언어를 고르는 템플릿](Done-M21.md), [M23 Antigravity 지원](Done-M23.md), [M24 검사·CI 속도와 구조 정비](Done-M24.md), [M22 v1.0](Done-M22.md), [M25 v1.2.0](Done-M25.md), [M27 v1.2.1 검사와 CI 개선](Done-M27.md). 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.


## M28-T5 worktree 격리와, 멈춘 세션의 맡긴 일을 이어받는 절차를 실제 마일스톤에서 확인하고 고치기

- 시작일: 2026-12-31
- 완료일: 2026-12-31
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-31: 작업을 시작했다.
- 2026-12-31: 완료 절차의 `facts` 절차: 없음
- 2026-12-31: 완료 절차의 정본 병합: Team.md 16.2절, 20절, LongRun.md 9절, team-assign skill

### 결정 사항
- 없음

### 변경 파일
- `.agents/skills/team-assign/SKILL.md`, `.claude/skills/team-assign/SKILL.md`, `.gitignore`, `.projinit/base/.agents/skills/team-assign/SKILL.md`, `.projinit/base/.claude/skills/team-assign/SKILL.md`, `knowledge/episodic/Board.md`, `knowledge/semantic/design/Checkers.md`, `knowledge/semantic/design/LongRun.md`, `knowledge/semantic/design/Team.md`, `knowledge/semantic/design/Templates.md`, `projinit.toml`, `src/projinit/check_hooks.py`, `src/projinit/git_writes.py`, `src/projinit/handoff.py`, `src/projinit/init.py`, `src/projinit/lang/en.py`, `src/projinit/templates/en/knowledge/procedural/VerificationTools.md`, `src/projinit/templates/en/skills/team-assign/SKILL.md`, `src/projinit/templates/ko/skills/team-assign/SKILL.md`, `tests/unit/test_check_hooks.py`, `tests/unit/test_git_writes.py`, `tests/unit/test_handoff.py`, `tests/unit/test_init.py`

### 결과
- worktree 격리를 실제로 써서 세 일을 맡겼고, 드러난 결함 둘(hook 경로, 무시 규칙)을 고쳤다. 멈춘 세션의 맡긴 일을 이어받는 절차를 team-assign skill에, 남은 맡긴 일과 마지막 사건을 세션 시작 안내에 넣었다
- 다시 볼 문서 절: knowledge/semantic/design/Checkers.md#5-테스트 ↔ tests/unit/test_check_hooks.py#CheckHooksTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#91-언어-패키지 ↔ src/projinit/lang/en.py#MESSAGES: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#98-메시지-표 ↔ src/projinit/lang/en.py#MESSAGES: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/LongRun.md#93-구현 ↔ src/projinit/handoff.py#handoff_text: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Templates.md#9-초기화-명령 ↔ src/projinit/init.py#tracked_data: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다

### 검증
- `projinit check` 통과.


## M28-T2 팀 규칙, 역할 정의, 도움말을 세 에이전트의 실제 도구로 쓰고, 작업자가 일하는 중에 리드의 끝내기 검사가 막지 않게 하기

- 시작일: 2026-12-31
- 완료일: 2026-12-31
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-31: 작업을 시작했다.
- 2026-12-31: 완료 절차의 `facts` 절차: 없음
- 2026-12-31: 완료 절차의 정본 병합: TeamRule.md, TaskRule.md, VerificationTools.md, Team.md 18절

### 결정 사항
- 없음

### 변경 파일
- `.agents/agents/evaluator.md`, `.agents/agents/worker-1.md`, `.agents/agents/worker-2.md`, `.agents/agents/worker-3.md`, `.agents/agents/worker-4.md`, `.agents/hooks.json`, `.agents/skills/team-assign/SKILL.md`, `.agents/skills/team-review/SKILL.md`, `.agents/skills/team-setup/SKILL.md`, `.claude/agents/evaluator.md`, `.claude/agents/worker-1.md`, `.claude/agents/worker-2.md`, `.claude/agents/worker-3.md`, `.claude/agents/worker-4.md`, `.claude/skills/team-assign/SKILL.md`, `.claude/skills/team-review/SKILL.md`, `.claude/skills/team-setup/SKILL.md`, `.projinit/base/.agents/agents/evaluator.md`, `.projinit/base/.agents/agents/worker-1.md`, `.projinit/base/.agents/agents/worker-2.md`, `.projinit/base/.agents/agents/worker-3.md`, `.projinit/base/.agents/agents/worker-4.md`, `.projinit/base/.agents/hooks.json`, `.projinit/base/.agents/skills/team-assign/SKILL.md`, `.projinit/base/.agents/skills/team-review/SKILL.md`, `.projinit/base/.agents/skills/team-setup/SKILL.md`, `.projinit/base/.claude/agents/evaluator.md`, `.projinit/base/.claude/agents/worker-1.md`, `.projinit/base/.claude/agents/worker-2.md`, `.projinit/base/.claude/agents/worker-3.md`, `.projinit/base/.claude/agents/worker-4.md`, `.projinit/base/.claude/skills/team-assign/SKILL.md`, `.projinit/base/.claude/skills/team-review/SKILL.md`, `.projinit/base/.claude/skills/team-setup/SKILL.md`, `.projinit/base/knowledge/procedural/TaskRule.md`, `.projinit/base/knowledge/procedural/TeamRule.md`, `.projinit/base/knowledge/procedural/VerificationTools.md`, `README.ko.md`, `README.md`, `knowledge/procedural/TaskRule.md`, `knowledge/procedural/TeamRule.md`, `knowledge/procedural/VerificationTools.md`, `knowledge/semantic/design/Agents.md`, `knowledge/semantic/design/Checkers.md`, `knowledge/semantic/design/Compatibility.md`, `knowledge/semantic/design/Team.md`, `knowledge/semantic/design/Templates.md`, `knowledge/semantic/design/Upgrade.md`, `knowledge/semantic/vision/Vision12x.md`, `projinit.toml`, `src/projinit/agents.py`, `src/projinit/board.py`, `src/projinit/check_hooks.py`, `src/projinit/check_template.py`, `src/projinit/config.py`, `src/projinit/git_writes.py`, `src/projinit/guard.py`, `src/projinit/help/en/agents.md`, `src/projinit/help/en/team.md`, `src/projinit/help/ko/agents.md`, `src/projinit/help/ko/team.md`, `src/projinit/init.py`, `src/projinit/lang/en.py`, `src/projinit/managed.py`, `src/projinit/report.py`, `src/projinit/run_checks.py`, `src/projinit/team.py`, `src/projinit/team_events.py`, `src/projinit/team_state.py`, `src/projinit/template.py`, `src/projinit/templates/en/knowledge/procedural/TaskRule.md`, `src/projinit/templates/en/knowledge/procedural/TeamRule.md`, `src/projinit/templates/en/knowledge/procedural/VerificationTools.md`, `src/projinit/templates/en/skills/team-assign/SKILL.md`, `src/projinit/templates/en/skills/team-review/SKILL.md`, `src/projinit/templates/en/skills/team-setup/SKILL.md`, `src/projinit/templates/en/team/agents.toml`, `src/projinit/templates/en/team/evaluator.md`, `src/projinit/templates/en/team/worker.md`, `src/projinit/templates/ko/knowledge/procedural/TaskRule.md`, `src/projinit/templates/ko/knowledge/procedural/TeamRule.md`, `src/projinit/templates/ko/knowledge/procedural/VerificationTools.md`, `src/projinit/templates/ko/skills/team-assign/SKILL.md`, `src/projinit/templates/ko/skills/team-review/SKILL.md`, `src/projinit/templates/ko/skills/team-setup/SKILL.md`, `src/projinit/templates/ko/team/agents.toml`, `src/projinit/templates/ko/team/evaluator.md`, `src/projinit/templates/ko/team/worker.md`, `tests/unit/test_agents.py`, `tests/unit/test_antigravity.py`, `tests/unit/test_check_template.py`, `tests/unit/test_git_writes.py`, `tests/unit/test_guard.py`, `tests/unit/test_init.py`, `tests/unit/test_report.py`, `tests/unit/test_team.py`, `tests/unit/test_team_agents.py`

### 결과
- 팀 규칙, 팀 skill, 도움말, README를 세 에이전트의 실제 도구로 썼다. 작업자가 일하는 동안 리드의 끝내기 검사가 막지 않는다
- 다시 볼 문서 절: knowledge/semantic/design/Agents.md#83-hook-정규-이벤트-하나-어댑터-둘 ↔ src/projinit/run_checks.py#edited_paths: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Agents.md#86-antigravity-m23 ↔ tests/unit/test_antigravity.py#SharedSkillsTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Agents.md#88-에이전트-어댑터-레지스트리-m24-t4 ↔ src/projinit/agents.py#ADAPTERS: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Agents.md#88-에이전트-어댑터-레지스트리-m24-t4 ↔ src/projinit/agents.py#AgentAdapter: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Agents.md#88-에이전트-어댑터-레지스트리-m24-t4 ↔ tests/unit/test_agents.py#AgentAdapterRegistryTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#11-설정 ↔ src/projinit/config.py#load_config: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#14-템플릿-일치-검사기 ↔ src/projinit/check_template.py#check_common_files: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#19-팀-설정 ↔ src/projinit/config.py#load_config: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#19-팀-설정 ↔ src/projinit/team.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#19-팀-설정 ↔ tests/unit/test_team.py#TeamSettingsTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제 ↔ src/projinit/check_template.py#check_team_agents: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제 ↔ src/projinit/init.py#refresh_actions: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제 ↔ src/projinit/team.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제 ↔ src/projinit/team.py#matches: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#22-보고와-평가-검사 ↔ src/projinit/board.py#parse_board: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#22-보고와-평가-검사 ↔ src/projinit/report.py#report_path: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#23-팀-켜고-끄기 ↔ src/projinit/team.py#set_team_enabled: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#23-팀-켜고-끄기 ↔ src/projinit/template.py#render: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#23-팀-켜고-끄기 ↔ src/projinit/workflow.py#branch_problem: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#24-작업자-칸과-팀-스펙-동기화 ↔ src/projinit/board.py#sync_team_spec: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; … 외 41개

### 검증
- `projinit check` 통과.


## M28-T4 리드에게 전달되지 않은 보고와 평가를 리드가 다시 읽을 수 있게 하기

- 시작일: 2026-12-31
- 완료일: 2026-12-31
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-31: 작업을 시작했다.
- 2026-12-31: 세션 기록의 보고 204번을 봤다. 잃은 7번은 한 번 실행에 보고가 하나만 전달되는데 두 번 보낸 것이고, 39번은 보고 검사가 여러 줄로 쓴 필드를 읽지 못해 돌려보낸 것이 많았다(29번). 새 명령 대신 까닭을 없앤다
- 2026-12-31: 완료 절차의 `facts` 절차: 없음
- 2026-12-31: 완료 절차의 정본 병합: Team.md 19절, Checkers.md 22절

### 결정 사항
- 없음

### 변경 파일
- `knowledge/episodic/Board.md`, `knowledge/semantic/design/Checkers.md`, `knowledge/semantic/design/Team.md`, `src/projinit/git_writes.py`, `src/projinit/guard.py`, `tests/unit/test_git_writes.py`, `tests/unit/test_guard.py`

### 결과
- 보고가 빠지거나 헛되이 돌아가던 까닭을 찾아 없앴다. 작업자는 한 번 일하면 한 번만 보고하고, 보고 검사는 여러 줄로 쓴 필드를 읽는다. 새 명령은 두지 않았다
- 다시 볼 문서 절: knowledge/semantic/design/Agents.md#83-hook-정규-이벤트-하나-어댑터-둘 ↔ src/projinit/run_checks.py#edited_paths: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Agents.md#86-antigravity-m23 ↔ tests/unit/test_antigravity.py#SharedSkillsTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Agents.md#88-에이전트-어댑터-레지스트리-m24-t4 ↔ src/projinit/agents.py#ADAPTERS: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Agents.md#88-에이전트-어댑터-레지스트리-m24-t4 ↔ src/projinit/agents.py#AgentAdapter: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Agents.md#88-에이전트-어댑터-레지스트리-m24-t4 ↔ tests/unit/test_agents.py#AgentAdapterRegistryTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#11-설정 ↔ src/projinit/config.py#load_config: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#14-템플릿-일치-검사기 ↔ src/projinit/check_template.py#check_common_files: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#19-팀-설정 ↔ src/projinit/config.py#load_config: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#19-팀-설정 ↔ src/projinit/team.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#19-팀-설정 ↔ tests/unit/test_team.py#TeamSettingsTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제 ↔ src/projinit/check_template.py#check_team_agents: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제 ↔ src/projinit/init.py#refresh_actions: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제 ↔ src/projinit/team.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제 ↔ src/projinit/team.py#matches: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#22-보고와-평가-검사 ↔ src/projinit/board.py#parse_board: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#22-보고와-평가-검사 ↔ src/projinit/report.py#report_path: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#23-팀-켜고-끄기 ↔ src/projinit/team.py#set_team_enabled: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#23-팀-켜고-끄기 ↔ src/projinit/template.py#render: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#23-팀-켜고-끄기 ↔ src/projinit/workflow.py#branch_problem: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#24-작업자-칸과-팀-스펙-동기화 ↔ src/projinit/board.py#sync_team_spec: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; … 외 41개

### 검증
- 세션 기록의 보고 204번을 보고 까닭을 나눔, 평가자가 보고 모양 40여 가지로 확인, 작업자의 전체 검사 통과


## M28-T3 팀 가드의 빈 곳(`sh -c`, `git revert`)과 과한 막기(`git clean -n`)를 고치기

- 시작일: 2026-12-31
- 완료일: 2026-12-31
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-31: 작업을 시작했다.
- 2026-12-31: 평가는 반려 권고였으나 고칠 것이 리드 범위의 문서 한 항목뿐이라 리드가 더하고 수락했다
- 2026-12-31: 완료 절차의 `facts` 절차: 없음
- 2026-12-31: 완료 절차의 정본 병합: Team.md 4절, Checkers.md 21절

### 결정 사항
- 없음

### 변경 파일
- `.claude/skills/team-assign/SKILL.md`, `.claude/skills/team-review/SKILL.md`, `.claude/skills/team-setup/SKILL.md`, `.projinit/base/.claude/skills/team-assign/SKILL.md`, `.projinit/base/.claude/skills/team-review/SKILL.md`, `.projinit/base/.claude/skills/team-setup/SKILL.md`, `.projinit/base/knowledge/procedural/TaskRule.md`, `.projinit/base/knowledge/procedural/TeamRule.md`, `.projinit/base/knowledge/procedural/VerificationTools.md`, `README.ko.md`, `README.md`, `knowledge/episodic/Board.md`, `knowledge/procedural/TaskRule.md`, `knowledge/procedural/TeamRule.md`, `knowledge/procedural/VerificationTools.md`, `knowledge/semantic/design/Agents.md`, `knowledge/semantic/design/Team.md`, `knowledge/semantic/vision/Vision12x.md`, `src/projinit/help/en/agents.md`, `src/projinit/help/en/team.md`, `src/projinit/help/ko/agents.md`, `src/projinit/help/ko/team.md`, `src/projinit/templates/en/knowledge/procedural/TaskRule.md`, `src/projinit/templates/en/knowledge/procedural/TeamRule.md`, `src/projinit/templates/en/knowledge/procedural/VerificationTools.md`, `src/projinit/templates/en/skills/team-assign/SKILL.md`, `src/projinit/templates/en/skills/team-review/SKILL.md`, `src/projinit/templates/en/skills/team-setup/SKILL.md`, `src/projinit/templates/ko/knowledge/procedural/TaskRule.md`, `src/projinit/templates/ko/knowledge/procedural/TeamRule.md`, `src/projinit/templates/ko/knowledge/procedural/VerificationTools.md`, `src/projinit/templates/ko/skills/team-assign/SKILL.md`, `src/projinit/templates/ko/skills/team-review/SKILL.md`, `src/projinit/templates/ko/skills/team-setup/SKILL.md`

### 결과
- 팀 가드가 셸에 글로 넘긴 git 쓰기와 git revert까지 막고, 지우지 않는 git clean -n은 허용한다. 판정은 git_writes.py로 나눴다
- 다시 볼 문서 절: knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제 ↔ src/projinit/guard.py#guard: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#24-작업자-칸과-팀-스펙-동기화 ↔ src/projinit/guard.py#guard: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Team.md#162-worktree-격리 ↔ src/projinit/guard.py#guard: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다

### 검증
- 관련 단위 테스트 90개, check_pointers, check_docs 통과. 옛 판정과 새 판정을 쓰기 140개와 읽기 50개로 견줌(평가자)


## M29-T1 범위 제한과 보고 검사를 Codex와 Antigravity에 맞추기: hook으로 막을 수 없으면 worktree 격리와 합치기 전 범위 검사

- 시작일: 2026-12-31
- 완료일: 2026-12-31

### 계획
- 없음

### 진행 기록
- 2026-12-31: 취소했다. 하위 에이전트에서도 hook으로 막을 수 있음을 확인해 M28-T7로 옮겼다. Codex hook 승인을 한 번으로 줄인다

### 결정 사항
- 없음

### 변경 파일
- 없음

### 결과
- 취소: 하위 에이전트에서도 hook으로 막을 수 있음을 확인해 M28-T7로 옮겼다. Codex hook 승인을 한 번으로 줄인다

### 검증
- 취소해 검증하지 않았다.


## M28-T1 Codex와 Antigravity의 서브에이전트에서 hook이 도는지, 어느 작업자인지 알 수 있는지, 도구를 막을 수 있는지, 모델과 작업 공간을 고를 수 있는지 실제 세션에서 확인하기

- 시작일: 2026-12-31
- 완료일: 2026-12-31
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-31: 작업을 시작했다.
- 2026-12-31: Antigravity(agy 1.6.6) 확인: 하위 에이전트의 도구 호출, 세션 시작, 끝내기에서 프로젝트 hook이 돈다. conversationId와 rootConversationId가 다르면 하위 에이전트이고, 역할은 리드의 invoke_subagent 결과(conversationId와 TypeName)로 잇는다. PreToolUse의 deny로 파일 쓰기를 막고 Stop의 continue로 끝내기를 막는다. 리드의 Stop 입력 fullyIdle이 false면 하위 에이전트가 일하는 중이다. 역할 정의에 tools를 적지 않으면 쓰기 도구가 없다. Workspace branch와 share는 둘 다 git worktree를 만들고 그 안에서도 hook이 돌며, 커밋하지 않은 새 파일도 옮겨졌다. hook이 오류로 끝나면 막지 않는다. 보고는 끝내기 전에 send_message로 리드에게 먼저 간다
- 2026-12-31: Codex 0.180.0(codex exec, 사용자가 시험 폴더의 hook을 승인) 확인: 서브에이전트의 PreToolUse와 PostToolUse에도 agent_id와 agent_type이 들어오고, 종료 코드 2로 셸 쓰기를 막고, SubagentStop의 block으로 끝내기를 막는다. 작업자는 파일을 모두 셸로 썼다
- 2026-12-31: 완료 절차의 `facts` 절차: S20
- 2026-12-31: 완료 절차의 정본 병합: Team.md 18절

### 결정 사항
- 없음

### 변경 파일
- `knowledge/index.md`, `knowledge/semantic/design/Team.md`

### 결과
- Codex와 Antigravity 모두 하위 에이전트에서 hook이 돌고, 작업자를 구분하고, 쓰기와 끝내기를 막을 수 있음을 실제 세션에서 확인했다. 비교표와 방향을 설계에 적었다

### 검증
- `projinit check` 통과.


## M26-T2 팀 기능을 Codex와 Antigravity로 넓히기: 역할 정의, 맡기기와 되돌려 보내기, 범위 제한, 도움말

- 시작일: 2026-12-30
- 완료일: 2026-12-30

### 계획
- 없음

### 진행 기록
- 2026-12-30: 취소했다. 1.2.x로 옮김: M28-T2(규칙과 역할), M29-T1(범위 제한과 보고 검사)

### 결정 사항
- 없음

### 변경 파일
- 없음

### 결과
- 취소: 1.2.x로 옮김: M28-T2(규칙과 역할), M29-T1(범위 제한과 보고 검사)

### 검증
- 취소해 검증하지 않았다.


## M26-T1 Codex와 Antigravity의 서브에이전트에서 hook이 도는지, 어느 작업자인지 알 수 있는지 시험하고, 작업자마다 고칠 수 있는 파일을 제한하는 방법을 정한다(안 되면 worktree 격리와 합치기 전 범위 검사)

- 시작일: 2026-12-30
- 완료일: 2026-12-30

### 계획
- 없음

### 진행 기록
- 2026-12-30: 취소했다. 1.2.x로 옮김: M28-T1

### 결정 사항
- 없음

### 변경 파일
- 없음

### 결과
- 취소: 1.2.x로 옮김: M28-T1

### 검증
- 취소해 검증하지 않았다.
