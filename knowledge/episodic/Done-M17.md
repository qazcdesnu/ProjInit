# 완료 보관 M17 긴 실행, 팀, Orca 결합

이 문서는 닫힌 마일스톤 M17의 완료 기록을 보관한다. 기록 형식은 [작업 관리 규칙](../procedural/TaskRule.md#5-기록-형식)을 따르며, 아직 닫히지 않은 마일스톤의 기록은 [완료](Done.md)에 있다.


## M17-T6 Orca worktree 둘에서 Claude Code와 Codex로 확인하고 릴리스

- 시작일: 2026-12-18
- 완료일: 2026-12-21
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-18: 작업을 시작했다.
- 2026-12-21: 임시 저장소에 worktree 둘을 만들어 Orca의 setup 단계를 흉내 냈다(Orca 앱은 설치돼 있지 않다). Claude Code는 M0-T2를 커밋까지 끝냈고, Codex는 샌드박스를 켠 채 M0-T3의 기록과 파일 쓰기를 끝냈다. 커밋은 리드가 했다. 충돌 없이 병합됐고 task fold와 check가 통과했다
- 2026-12-21: 확인하지 않은 것: 실제 Orca 앱, Codex의 hook과 직접 커밋, 격리한 서브에이전트에서 hook이 받는 작업 폴더
- 2026-12-21: 완료 절차의 `facts` 절차: 올리지 않음: 결정은 M17 설계와 R9~R11 기록에 이미 있다
- 2026-12-21: 완료 절차의 정본 병합: Templates.md의 ORCA_FILES와 common_files, Checkers.md 25절의 collect_problems를 고쳤다

### 결정 사항
- Codex는 샌드박스를 끄거나 hook 신뢰를 건너뛰지 않고 확인한다. 자동 모드가 그 실행을 막았고 사용자가 샌드박스 안에서 확인하는 안을 골랐다

### 변경 파일
- `README.md`, `knowledge/semantic/design/Templates.md`, `knowledge/semantic/design/Checkers.md`, `plugins/projinit/.claude-plugin/plugin.json`, `plugins/projinit/plugin.json`, `pyproject.toml`, `src/projinit/init.py`, `src/projinit/template.py`, `tests/unit/test_template.py`, `uv.lock`

### 결과
- Orca 파일을 공통 파일로 등록하고, worktree 둘에서 Claude Code와 Codex가 작업한 기록이 충돌 없이 합쳐지는 것을 확인했다. README와 버전 0.11.0을 준비했다
- 다시 볼 문서 절: knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제 ↔ src/projinit/init.py#refresh_actions: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#23-팀-켜고-끄기 ↔ src/projinit/init.py#refresh_actions: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#23-팀-켜고-끄기 ↔ src/projinit/template.py#render_common: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ src/projinit/check_tasks.py#collect_problems: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/LongRun.md#71-cli ↔ src/projinit/init.py#refresh_actions: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Templates.md#10-갱신-명령 ↔ src/projinit/init.py#refresh_actions: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Templates.md#102-미리-보기 ↔ src/projinit/init.py#refresh_actions: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Templates.md#103-관리-파일과-기준본 ↔ src/projinit/init.py#refresh_actions: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Templates.md#9-초기화-명령 ↔ src/projinit/init.py#refresh_actions: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다

### 검증
- 테스트 600개와 검사기 7종 통과. 임시 저장소 시나리오에서 병합 충돌 없음, task fold와 projinit check 통과. 실제 Orca 앱, Codex hook과 Codex의 직접 커밋은 확인하지 않음


## I56 맥락 인계가 기록 조각의 진행 중 작업을 보이지 않는다

- 시작일: 2026-12-18
- 완료일: 2026-12-18
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-18: 작업을 시작했다.
- 2026-12-18: longrun이 맥락 인계가 `진행` 조각을 진행 중 작업으로 보이게 했고 평가를 거쳐 수락했다.
- 2026-12-18: 완료 절차의 `facts` 절차: 올리지 않음: 결함 수정이다
- 2026-12-18: 완료 절차의 정본 병합: LongRun.md 9.1·9.2절을 고쳤다

### 결정 사항
- 인계는 조각 폴더를 주 작업 트리에서도 읽는다. 병합한 뒤 합치기 전에는 주 작업 트리에도 조각이 있어 그 작업이 보여야 하기 때문이다(리드 판단).

### 변경 파일
- `.claude/agents/evaluator.md`, `.claude/agents/worker-1.md`, `.claude/agents/worker-2.md`, `.claude/agents/worker-3.md`, `.claude/agents/worker-4.md`, `.claude/settings.json`, `.claude/skills/team-assign/SKILL.md`, `.claude/skills/team-review/SKILL.md`, `.claude/skills/team-setup/SKILL.md`, `.projinit/base/.claude/agents/evaluator.md`, `.projinit/base/.claude/agents/worker-1.md`, `.projinit/base/.claude/agents/worker-2.md`, `.projinit/base/.claude/agents/worker-3.md`, `.projinit/base/.claude/agents/worker-4.md`, `.projinit/base/.claude/settings.json`, `.projinit/base/.claude/skills/team-assign/SKILL.md`, `.projinit/base/.claude/skills/team-review/SKILL.md`, `.projinit/base/.claude/skills/team-setup/SKILL.md`, `.projinit/base/knowledge/procedural/TeamRule.md`, `.projinit/base/knowledge/procedural/VerificationTools.md`, `knowledge/episodic/Board.md`, `knowledge/procedural/TeamRule.md`, `knowledge/procedural/VerificationTools.md`, `knowledge/semantic/design/Checkers.md`, `knowledge/semantic/design/Team.md`, `knowledge/semantic/design/Templates.md`, `src/projinit/guard.py`, `src/projinit/report.py`, `src/projinit/team.py`, `src/projinit/template.py`, `src/projinit/templates/knowledge/procedural/TeamRule.md`, `src/projinit/templates/knowledge/procedural/VerificationTools.md`, `src/projinit/templates/skills/team-assign/SKILL.md`, `src/projinit/templates/skills/team-review/SKILL.md`, `src/projinit/templates/skills/team-setup/SKILL.md`, `src/projinit/templates/team/evaluator.md`, `src/projinit/templates/team/worker.md`, `tests/unit/test_guard.py`, `tests/unit/test_report.py`, `tests/unit/test_team.py`

### 결과
- 맥락 인계가 기록 조각의 진행 중 작업도 보인다.
- 다시 볼 문서 절: knowledge/semantic/design/Checkers.md#19-팀-설정 ↔ src/projinit/team.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#19-팀-설정 ↔ src/projinit/team.py#render_team_section: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#19-팀-설정 ↔ tests/unit/test_team.py#TeamSettingsTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제 ↔ src/projinit/guard.py#guard: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제 ↔ src/projinit/team.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#22-보고와-평가-검사 ↔ src/projinit/report.py#check_worker_report: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#22-보고와-평가-검사 ↔ src/projinit/report.py#report_path: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#22-보고와-평가-검사 ↔ src/projinit/report.py#team_report_main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#23-팀-켜고-끄기 ↔ src/projinit/template.py#with_team_hooks: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#24-작업자-칸과-팀-스펙-동기화 ↔ src/projinit/guard.py#guard: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#24-작업자-칸과-팀-스펙-동기화 ↔ src/projinit/report.py#team_report_main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#24-작업자-칸과-팀-스펙-동기화 ↔ src/projinit/team.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ src/projinit/check_tasks.py#collect_problems: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ src/projinit/records.py#task_append: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ src/projinit/records.py#task_cancel: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ src/projinit/records.py#task_done: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ src/projinit/records.py#task_show: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ src/projinit/records.py#task_start: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ src/projinit/records.py#work_base: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#5-테스트 ↔ tests/unit/test_check_docs.py#CheckDocsTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; … 외 2개

### 검증
- 관련 테스트와 전체 599개, 문서·포인터·작업 관리 검사 통과(평가자가 다시 돌림)


## I55 딸린 worktree에서 조각으로 시작한 작업을 목업 표시 검사와 커밋 메시지 검사가 진행 중으로 보지 않는다

- 시작일: 2026-12-18
- 완료일: 2026-12-18
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-18: 작업을 시작했다.
- 2026-12-18: records가 `check_tasks.read_work_items`를 두고 목업 표시 검사와 커밋 메시지 검사가 조각 상태를 보게 했고 평가를 거쳐 수락했다.
- 2026-12-18: 완료 절차의 `facts` 절차: 올리지 않음: 결함 수정이다
- 2026-12-18: 완료 절차의 정본 병합: Records.md 9.2절, 검사기 설계 4·10절을 고쳤다

### 결정 사항
- 없음

### 변경 파일
- `.claude/agents/evaluator.md`, `.claude/agents/worker-1.md`, `.claude/agents/worker-2.md`, `.claude/agents/worker-3.md`, `.claude/agents/worker-4.md`, `.claude/settings.json`, `.claude/skills/team-assign/SKILL.md`, `.claude/skills/team-review/SKILL.md`, `.claude/skills/team-setup/SKILL.md`, `.projinit/base/.claude/agents/evaluator.md`, `.projinit/base/.claude/agents/worker-1.md`, `.projinit/base/.claude/agents/worker-2.md`, `.projinit/base/.claude/agents/worker-3.md`, `.projinit/base/.claude/agents/worker-4.md`, `.projinit/base/.claude/settings.json`, `.projinit/base/.claude/skills/team-assign/SKILL.md`, `.projinit/base/.claude/skills/team-review/SKILL.md`, `.projinit/base/.claude/skills/team-setup/SKILL.md`, `.projinit/base/knowledge/procedural/TeamRule.md`, `.projinit/base/knowledge/procedural/VerificationTools.md`, `knowledge/episodic/Board.md`, `knowledge/procedural/TeamRule.md`, `knowledge/procedural/VerificationTools.md`, `knowledge/semantic/design/Checkers.md`, `knowledge/semantic/design/Team.md`, `knowledge/semantic/design/Templates.md`, `src/projinit/guard.py`, `src/projinit/report.py`, `src/projinit/team.py`, `src/projinit/template.py`, `src/projinit/templates/knowledge/procedural/TeamRule.md`, `src/projinit/templates/knowledge/procedural/VerificationTools.md`, `src/projinit/templates/skills/team-assign/SKILL.md`, `src/projinit/templates/skills/team-review/SKILL.md`, `src/projinit/templates/skills/team-setup/SKILL.md`, `src/projinit/templates/team/evaluator.md`, `src/projinit/templates/team/worker.md`, `tests/unit/test_guard.py`, `tests/unit/test_report.py`, `tests/unit/test_team.py`

### 결과
- 딸린 worktree에서 조각으로 시작한 작업을 목업 표시 검사와 커밋 메시지 검사가 진행 중으로 본다.
- 다시 볼 문서 절: knowledge/semantic/design/Checkers.md#19-팀-설정 ↔ src/projinit/team.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#19-팀-설정 ↔ src/projinit/team.py#render_team_section: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#19-팀-설정 ↔ tests/unit/test_team.py#TeamSettingsTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제 ↔ src/projinit/guard.py#guard: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제 ↔ src/projinit/team.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#22-보고와-평가-검사 ↔ src/projinit/report.py#check_worker_report: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#22-보고와-평가-검사 ↔ src/projinit/report.py#report_path: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#22-보고와-평가-검사 ↔ src/projinit/report.py#team_report_main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#23-팀-켜고-끄기 ↔ src/projinit/template.py#with_team_hooks: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#24-작업자-칸과-팀-스펙-동기화 ↔ src/projinit/guard.py#guard: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#24-작업자-칸과-팀-스펙-동기화 ↔ src/projinit/report.py#team_report_main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#24-작업자-칸과-팀-스펙-동기화 ↔ src/projinit/team.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ src/projinit/check_tasks.py#collect_problems: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ src/projinit/records.py#task_append: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ src/projinit/records.py#task_cancel: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ src/projinit/records.py#task_done: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ src/projinit/records.py#task_show: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ src/projinit/records.py#task_start: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ src/projinit/records.py#work_base: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#5-테스트 ↔ tests/unit/test_check_docs.py#CheckDocsTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; … 외 2개

### 검증
- 관련 테스트와 전체 599개, 문서·포인터·작업 관리 검사 통과(평가자가 다시 돌림)


## I54 연결 이슈가 [ ]인 작업은 task start가 거부된다: 시작할 때 연결 이슈의 상태를 함께 바꾸지 않는다

- 시작일: 2026-12-18
- 완료일: 2026-12-18
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-18: 작업을 시작했다.
- 2026-12-18: records가 `task start`가 연결된 `[ ]` 이슈도 `[~]`로 바꾸게 고쳤고 평가를 거쳐 수락했다.
- 2026-12-18: 완료 절차의 `facts` 절차: 올리지 않음: 결함 수정이다
- 2026-12-18: 완료 절차의 정본 병합: Records.md 3.1절을 고쳤다

### 결정 사항
- 없음

### 변경 파일
- `.claude/agents/evaluator.md`, `.claude/agents/worker-1.md`, `.claude/agents/worker-2.md`, `.claude/agents/worker-3.md`, `.claude/agents/worker-4.md`, `.claude/settings.json`, `.claude/skills/team-assign/SKILL.md`, `.claude/skills/team-review/SKILL.md`, `.claude/skills/team-setup/SKILL.md`, `.projinit/base/.claude/agents/evaluator.md`, `.projinit/base/.claude/agents/worker-1.md`, `.projinit/base/.claude/agents/worker-2.md`, `.projinit/base/.claude/agents/worker-3.md`, `.projinit/base/.claude/agents/worker-4.md`, `.projinit/base/.claude/settings.json`, `.projinit/base/.claude/skills/team-assign/SKILL.md`, `.projinit/base/.claude/skills/team-review/SKILL.md`, `.projinit/base/.claude/skills/team-setup/SKILL.md`, `.projinit/base/knowledge/procedural/TeamRule.md`, `.projinit/base/knowledge/procedural/VerificationTools.md`, `knowledge/episodic/Board.md`, `knowledge/procedural/TeamRule.md`, `knowledge/procedural/VerificationTools.md`, `knowledge/semantic/design/Checkers.md`, `knowledge/semantic/design/Team.md`, `knowledge/semantic/design/Templates.md`, `projinit.toml`, `src/projinit/guard.py`, `src/projinit/report.py`, `src/projinit/team.py`, `src/projinit/template.py`, `src/projinit/templates/knowledge/procedural/TeamRule.md`, `src/projinit/templates/knowledge/procedural/VerificationTools.md`, `src/projinit/templates/skills/team-assign/SKILL.md`, `src/projinit/templates/skills/team-review/SKILL.md`, `src/projinit/templates/skills/team-setup/SKILL.md`, `src/projinit/templates/team/evaluator.md`, `src/projinit/templates/team/worker.md`, `tests/unit/test_guard.py`, `tests/unit/test_report.py`, `tests/unit/test_team.py`

### 결과
- 연결 이슈가 [ ]로 딸린 작업도 task start로 시작하며, 연결 이슈가 함께 [~]가 된다.
- 다시 볼 문서 절: knowledge/semantic/design/Checkers.md#19-팀-설정 ↔ src/projinit/team.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#19-팀-설정 ↔ src/projinit/team.py#render_team_section: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#19-팀-설정 ↔ tests/unit/test_team.py#TeamSettingsTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제 ↔ src/projinit/guard.py#guard: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제 ↔ src/projinit/team.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#22-보고와-평가-검사 ↔ src/projinit/report.py#check_worker_report: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#22-보고와-평가-검사 ↔ src/projinit/report.py#report_path: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#22-보고와-평가-검사 ↔ src/projinit/report.py#team_report_main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#23-팀-켜고-끄기 ↔ src/projinit/template.py#with_team_hooks: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#24-작업자-칸과-팀-스펙-동기화 ↔ src/projinit/guard.py#guard: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#24-작업자-칸과-팀-스펙-동기화 ↔ src/projinit/report.py#team_report_main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#24-작업자-칸과-팀-스펙-동기화 ↔ src/projinit/team.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ src/projinit/check_tasks.py#collect_problems: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ src/projinit/records.py#task_append: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ src/projinit/records.py#task_cancel: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ src/projinit/records.py#task_done: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ src/projinit/records.py#task_show: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ src/projinit/records.py#task_start: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ src/projinit/records.py#work_base: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#5-테스트 ↔ tests/unit/test_check_docs.py#CheckDocsTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; … 외 2개

### 검증
- 관련 테스트와 전체 599개, 문서·포인터·작업 관리 검사 통과(평가자가 다시 돌림)


## M17-T5 Orca 결합: `[integrations.orca]`로 `orca.yaml`·`.worktreeinclude` 만들기, worktree 점검, 작업별 기록 조각, 어댑터

- 시작일: 2026-12-18
- 완료일: 2026-12-18
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-18: 작업을 시작했다.
- 2026-12-18: orca가 `orca.py`, `worktree.py`, `fragments.py`와 설계 문서를 만들었고 평가를 거쳐 수락했다. 작업자는 설계 문서를 코드 뒤에 썼고 목업을 두지 않았다. 이 기기에 Orca 앱이 없어 실제로 돌려 보지 못했다.
- 2026-12-18: records가 기록 명령의 조각 쓰기와 `task fold`, 조각 폴더의 고아 문서 예외를 만들었고 평가를 거쳐 수락했다. 다른 검사가 조각 상태를 보게 하는 일은 I55, I56으로 나눴다.
- 2026-12-18: 완료 절차의 `facts` 절차: 올리지 않음: 결정은 사건 기록(E59)과 Orca.md, Records.md 9절에 있다
- 2026-12-18: 완료 절차의 정본 병합: Orca.md, Records.md 9절, Parallel.md 6절, 검사기 설계 3·25절, 검증 도구 19절을 고쳤다

### 결정 사항
- Orca와 함께 쓸 때는 PR 단위를 `task`로 둔다. worktree마다 브랜치와 PR이 따로 나오므로 브랜치 검사를 느슨하게 하지 않아도 된다. `tasks`가 주는 브랜치 이름은 `<작업 ID 소문자>-work`다(리드 판단).

### 변경 파일
- `.claude/agents/evaluator.md`, `.claude/agents/worker-1.md`, `.claude/agents/worker-2.md`, `.claude/agents/worker-3.md`, `.claude/agents/worker-4.md`, `.claude/settings.json`, `.claude/skills/team-assign/SKILL.md`, `.claude/skills/team-review/SKILL.md`, `.claude/skills/team-setup/SKILL.md`, `.projinit/base/.claude/agents/evaluator.md`, `.projinit/base/.claude/agents/worker-1.md`, `.projinit/base/.claude/agents/worker-2.md`, `.projinit/base/.claude/agents/worker-3.md`, `.projinit/base/.claude/agents/worker-4.md`, `.projinit/base/.claude/settings.json`, `.projinit/base/.claude/skills/team-assign/SKILL.md`, `.projinit/base/.claude/skills/team-review/SKILL.md`, `.projinit/base/.claude/skills/team-setup/SKILL.md`, `.projinit/base/knowledge/procedural/TaskRule.md`, `.projinit/base/knowledge/procedural/TeamRule.md`, `.projinit/base/knowledge/procedural/VerificationTools.md`, `knowledge/episodic/Board.md`, `knowledge/index.md`, `knowledge/procedural/TaskRule.md`, `knowledge/procedural/TeamRule.md`, `knowledge/procedural/VerificationTools.md`, `knowledge/prospective/ReviewQueue.md`, `knowledge/semantic/design/Checkers.md`, `knowledge/semantic/design/LongRun.md`, `knowledge/semantic/design/Orca.md`, `knowledge/semantic/design/Parallel.md`, `knowledge/semantic/design/Records.md`, `knowledge/semantic/design/Tasks.md`, `knowledge/semantic/design/Team.md`, `knowledge/semantic/design/Templates.md`, `knowledge/semantic/vision/Integration.md`, `projinit.toml`, `src/projinit/check_tasks.py`, `src/projinit/cli.py`, `src/projinit/config.py`, `src/projinit/fragments.py`, `src/projinit/guard.py`, `src/projinit/handoff.py`, `src/projinit/orca.py`, `src/projinit/records.py`, `src/projinit/report.py`, `src/projinit/run_checks.py`, `src/projinit/session_context.py`, `src/projinit/tasks.py`, `src/projinit/team.py`, `src/projinit/template.py`, `src/projinit/templates/knowledge/procedural/TaskRule.md`, `src/projinit/templates/knowledge/procedural/TeamRule.md`, `src/projinit/templates/knowledge/procedural/VerificationTools.md`, `src/projinit/templates/skills/team-assign/SKILL.md`, `src/projinit/templates/skills/team-review/SKILL.md`, `src/projinit/templates/skills/team-setup/SKILL.md`, `src/projinit/templates/team/evaluator.md`, `src/projinit/templates/team/worker.md`, `src/projinit/worktree.py`, `tests/scenario/test_task_rules.py`, `tests/unit/test_check_tasks.py`, `tests/unit/test_config.py`, `tests/unit/test_fragments.py`, `tests/unit/test_guard.py`, `tests/unit/test_handoff.py`, `tests/unit/test_orca.py`, `tests/unit/test_records.py`, `tests/unit/test_report.py`, `tests/unit/test_run_checks.py`, `tests/unit/test_session_context.py`, `tests/unit/test_tasks.py`, `tests/unit/test_team.py`, `tests/unit/test_worktree.py`

### 결과
- Orca 결합을 켠 프로젝트의 딸린 worktree에서는 기록 명령이 작업별 기록 조각만 쓰고, 병합 뒤 task fold로 합친다. orca.yaml·.worktreeinclude 내용, worktree 점검, 어댑터도 둔다.
- 다시 볼 문서 절: knowledge/semantic/design/Checkers.md#1-실행-방법 ↔ src/projinit/cli.py#main: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#11-설정 ↔ src/projinit/config.py#Config.template_values: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#11-설정 ↔ src/projinit/config.py#load_config: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#19-팀-설정 ↔ src/projinit/config.py#TeamConfig: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#19-팀-설정 ↔ src/projinit/config.py#load_config: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#19-팀-설정 ↔ src/projinit/team.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#19-팀-설정 ↔ src/projinit/team.py#render_team_section: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#19-팀-설정 ↔ tests/unit/test_team.py#TeamSettingsTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제 ↔ src/projinit/guard.py#guard: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제 ↔ src/projinit/team.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#22-보고와-평가-검사 ↔ src/projinit/report.py#check_worker_report: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#22-보고와-평가-검사 ↔ src/projinit/report.py#report_path: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#22-보고와-평가-검사 ↔ src/projinit/report.py#team_report_main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#22-보고와-평가-검사 ↔ src/projinit/run_checks.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#23-팀-켜고-끄기 ↔ src/projinit/template.py#with_team_hooks: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#24-작업자-칸과-팀-스펙-동기화 ↔ src/projinit/config.py#TeamConfig: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#24-작업자-칸과-팀-스펙-동기화 ↔ src/projinit/config.py#load_config: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#24-작업자-칸과-팀-스펙-동기화 ↔ src/projinit/guard.py#guard: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#24-작업자-칸과-팀-스펙-동기화 ↔ src/projinit/report.py#team_report_main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#24-작업자-칸과-팀-스펙-동기화 ↔ src/projinit/team.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; … 외 13개

### 검증
- 관련 테스트와 전체 599개, 문서·포인터·작업 관리 검사 통과(평가자가 다시 돌림)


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
