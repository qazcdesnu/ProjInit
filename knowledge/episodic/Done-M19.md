# 완료 보관 M19 배우는 고리와 개선 보고

이 문서는 닫힌 마일스톤 M19의 완료 기록을 보관한다. 기록 형식은 [작업 관리 규칙](../procedural/TaskRule.md#5-기록-형식)을 따르며, 아직 닫히지 않은 마일스톤의 기록은 [완료](Done.md)에 있다.


## M19-T6 실제 프로젝트에서 두 고리를 한 번씩 끝까지 돌리고 릴리스

- 시작일: 2026-12-23
- 완료일: 2026-12-23
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-23: 작업을 시작했다.
- 2026-12-23: 완료 절차의 `facts` 절차: 없음
- 2026-12-23: 완료 절차의 정본 병합: README.md, knowledge/semantic/design/Learning.md

### 결정 사항
- 이 저장소에서 두 고리를 끝까지 돌렸다. 규칙 후보 R13, R14를 사용자가 변경으로 정해 I64로 팀 규칙을 고쳤고, 커밋은 규칙 후보: R13으로 관문을 지났다. 개선 보고 F1을 승인받아 GitHub #66으로 보내 I64로 분류했다. 돌리다 드러난 I65(upgrade-fix 오탐), I66(검사기가 지키는 절의 지울 후보), I67(제목 머리말 두 번)을 고쳤다. 이 저장소의 개선 보고 모드는 batch로 둔다

### 변경 파일
- `.projinit/base/knowledge/procedural/TeamRule.md`, `knowledge/procedural/TeamRule.md`, `knowledge/prospective/ReviewQueue.md`, `knowledge/semantic/design/Learning.md`, `knowledge/semantic/design/Templates.md`, `projinit.toml`, `src/projinit/check_rules.py`, `src/projinit/feedback.py`, `src/projinit/rules.py`, `src/projinit/signals.py`, `src/projinit/template.py`, `src/projinit/templates/knowledge/procedural/TeamRule.md`, `tests/unit/test_feedback.py`, `tests/unit/test_rules.py`, `tests/unit/test_signals.py`

### 결과
- ProjInit 저장소에서 규칙 후보 고리(R13·R14 → I64, 규칙 후보: R13 커밋)와 개선 보고 고리(F1 → GitHub #66 → I64 분류)를 한 번씩 끝까지 돌렸다. 드러난 I65, I66, I67을 고쳤고 0.13.0을 준비했다. 태그와 릴리스는 병합 뒤 사용자 승인으로 한다
- 다시 볼 문서 절: knowledge/semantic/design/Learning.md#121-관문-검사기 ↔ src/projinit/check_rules.py#SOURCE_ENV: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#121-관문-검사기 ↔ src/projinit/signals.py#upgrade_commit_blobs: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#122-이어-붙인-곳 ↔ src/projinit/signals.py#upgrade_fix_entries: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#143-초안-파일 ↔ src/projinit/feedback.py#Draft: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#146-보내기 ↔ src/projinit/feedback.py#TITLE_PREFIX: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#146-보내기 ↔ src/projinit/feedback.py#issue_body: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Templates.md#11-규칙-문서-크기-예산 ↔ src/projinit/template.py#RULE_DOCS_BUDGET: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다

### 검증
- projinit check 통과


## M19-T4 개선 보고: `[feedback]` 설정, 신호에서 초안, 거르기 검사, 승인 뒤 보내기

- 시작일: 2026-12-22
- 완료일: 2026-12-22
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-22: 작업을 시작했다.
- 2026-12-22: 완료 절차의 `facts` 절차: 없음
- 2026-12-22: 완료 절차의 정본 병합: knowledge/semantic/design/Learning.md

### 결정 사항
- 초안 상태에 링크(gh가 없어 채운 링크를 준 상태)를 둔다. 링크 상태는 edit, send, discard로 다시 다룰 수 있다. 같은 문제로 보이는 이슈가 있으면 send는 보내지 않고 종료 코드 1로 끝나며 --comment N이나 --new로 다시 부른다

### 변경 파일
- `.DS_Store`, `.claude/skills/feedback/SKILL.md`, `.projinit/base/.claude/skills/feedback/SKILL.md`, `.projinit/base/knowledge/procedural/TaskRule.md`, `README.md`, `knowledge/procedural/TaskRule.md`, `knowledge/semantic/design/Agents.md`, `knowledge/semantic/design/Checkers.md`, `knowledge/semantic/design/Learning.md`, `knowledge/semantic/design/Templates.md`, `src/projinit/cli.py`, `src/projinit/config.py`, `src/projinit/feedback.py`, `src/projinit/init.py`, `src/projinit/signals.py`, `src/projinit/template.py`, `src/projinit/templates/knowledge/procedural/TaskRule.md`, `src/projinit/templates/skills/feedback/SKILL.md`, `src/projinit/workflow.py`, `tests/unit/test_feedback.py`, `tests/unit/test_init.py`, `tests/unit/test_template.py`

### 결과
- 개선 보고를 만들었다: [feedback] mode(off, batch, now), 신호에서 초안, feedback list/draft/show/edit/check/send/discard, 거르기 검사(이메일·git 이름, 키 모양, 절대 경로, 프로젝트·원격 이름), gh 또는 채운 링크로 보내기. 에이전트 절차는 feedback skill과 작업 관리 규칙 4.17
- 다시 볼 문서 절: knowledge/semantic/design/Checkers.md#1-실행-방법 ↔ src/projinit/cli.py#main: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#11-설정 ↔ src/projinit/config.py#Config.template_values: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#11-설정 ↔ src/projinit/config.py#load_config: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#19-팀-설정 ↔ src/projinit/config.py#load_config: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#24-작업자-칸과-팀-스펙-동기화 ↔ src/projinit/config.py#load_config: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#101-신호-기록 ↔ src/projinit/signals.py#report_signals: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#101-신호-기록 ↔ src/projinit/signals.py#signals_file: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#102-신호를-적는-곳 ↔ src/projinit/signals.py#report_signals: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#122-이어-붙인-곳 ↔ src/projinit/config.py#Config: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#122-이어-붙인-곳 ↔ src/projinit/init.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/LongRun.md#71-cli ↔ src/projinit/workflow.py#set_workflow_value: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/LongRun.md#73-구현 ↔ src/projinit/workflow.py#set_workflow_value: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Templates.md#11-규칙-문서-크기-예산 ↔ src/projinit/template.py#RULE_DOCS_BUDGET: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Templates.md#8-구현 ↔ src/projinit/template.py#AGENT_FILES: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Templates.md#8-구현 ↔ tests/unit/test_template.py#AgentFilesTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Templates.md#9-초기화-명령 ↔ src/projinit/init.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Templates.md#9-초기화-명령 ↔ tests/unit/test_init.py#InitTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다

### 검증
- tests.unit.test_feedback 30개, 전체 다섯 묶음 통과, projinit check 통과
- 완료 조건 `uv run python -m unittest tests.unit.test_feedback` 통과.


## M19-T3 규칙 변경 관문(크기, 보존, 보호 줄, 규칙과 검사기 분리)과 규칙 항목 ID

- 시작일: 2026-12-22
- 완료일: 2026-12-22
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-22: 작업을 시작했다.
- 2026-12-22: 완료 절차의 `facts` 절차: S15
- 2026-12-22: 완료 절차의 정본 병합: knowledge/semantic/design/Learning.md

### 결정 사항
- team, team-board, workflow가 공통 파일을 다시 쓸 때도 갱신 기록을 남긴다. 그다음 커밋이 그 파일을 고치면 upgrade-fix 신호가 쌓이는데, 만든 파일을 다시 고쳐야 했다는 같은 뜻이라 받아들인다. 이 저장소의 [rules] check_paths에는 이 설정을 읽는 config.py도 넣는다

### 변경 파일
- `.DS_Store`, `knowledge/semantic/design/Checkers.md`, `knowledge/semantic/design/Learning.md`, `projinit.toml`, `src/projinit/check_rules.py`, `src/projinit/cli.py`, `src/projinit/config.py`, `src/projinit/init.py`, `src/projinit/rule_ids.py`, `src/projinit/rules.py`, `src/projinit/run_checks.py`, `src/projinit/signals.py`, `src/projinit/upgrade.py`, `src/projinit/workflow.py`, `tests/unit/test_check_rules.py`, `tests/unit/test_run_checks.py`

### 결과
- 규칙 변경 관문 check_rules를 만들었다. 크기와 분리는 pre-commit과 일괄 검사에서, 보존과 보호는 commit-msg에서 본다. [rules] check_paths, 갱신 커밋의 내용 해시 확인, 병합 커밋 건너뛰기
- 다시 볼 문서 절: knowledge/semantic/design/Checkers.md#1-실행-방법 ↔ src/projinit/cli.py#main: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#11-설정 ↔ src/projinit/config.py#Config.template_values: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#23-팀-켜고-끄기 ↔ src/projinit/init.py#refresh_common: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#24-작업자-칸과-팀-스펙-동기화 ↔ src/projinit/init.py#refresh_common: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#5-테스트 ↔ tests/unit/test_run_checks.py#RunChecksTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#51-시나리오-테스트 ↔ src/projinit/run_checks.py#CHECKS: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행 ↔ src/projinit/run_checks.py#FIX_HINTS: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#101-신호-기록 ↔ src/projinit/signals.py#upgrade_fix_entries: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#102-신호를-적는-곳 ↔ src/projinit/upgrade.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#103-규칙-항목-id ↔ src/projinit/rule_ids.py#rule_sections: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/LongRun.md#71-cli ↔ src/projinit/workflow.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/LongRun.md#73-구현 ↔ src/projinit/workflow.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Templates.md#10-갱신-명령 ↔ src/projinit/upgrade.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Templates.md#9-초기화-명령 ↔ src/projinit/init.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Templates.md#9-초기화-명령 ↔ src/projinit/init.py#refresh_common: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다

### 검증
- tests.unit.test_check_rules 38개, 전체 53개 모듈 통과, projinit check 통과
- 완료 조건 `uv run python -m unittest tests.unit.test_check_rules` 통과.


## M19-T2 사건 기록에서 규칙 후보 모으기와 검토 대기 목록 연결

- 시작일: 2026-12-22
- 완료일: 2026-12-22
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-22: 작업을 시작했다.
- 2026-12-22: 완료 절차의 `facts` 절차: 없음
- 2026-12-22: 완료 절차의 정본 병합: knowledge/semantic/design/Learning.md

### 결정 사항
- 규칙 문서 크기 예산을 157,440바이트로 올린다. 사건의 규칙 필드와 검토 대기 목록의 근거 필드는 규칙 후보를 결정적으로 고르는 데 필요한 형식이다
- 지울 후보는 rules usage와 rules candidates의 출력에만 보이고 --add가 검토 대기 목록에 올리지 않는다. 기록의 링크로는 규칙의 쓰임을 다 잡지 못해 이 저장소에서 지울 후보가 수십 개 나왔다. 자동으로 올리는 것은 신호에서 나온 고칠 후보와 우회 후보다

### 변경 파일
- `.github/ISSUE_TEMPLATE/feedback.yml`, `.projinit/base/knowledge/procedural/TaskRule.md`, `knowledge/episodic/Board.md`, `knowledge/procedural/TaskRule.md`, `knowledge/semantic/design/Learning.md`, `knowledge/semantic/design/Templates.md`, `src/projinit/template.py`, `src/projinit/templates/knowledge/procedural/TaskRule.md`

### 결과
- 신호 기록(signals.jsonl), projinit rules usage와 rules candidates [--add], event add --rule과 사건의 규칙 필드를 만들었다. 지울 후보는 출력에만 보이고 검토 대기 목록에 올리지 않는다
- 다시 볼 문서 절: knowledge/semantic/design/Checkers.md#10-커밋-메시지-검사기 ↔ src/projinit/check_commits.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#22-보고와-평가-검사 ↔ src/projinit/run_checks.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ src/projinit/check_tasks.py#collect_problems: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ src/projinit/records.py#event_add: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#6-작업-관리-검사기 ↔ src/projinit/check_tasks.py#collect_problems: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#6-작업-관리-검사기 ↔ src/projinit/events.py#check_events: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#61-사건-기록-검사 ↔ src/projinit/events.py#check_events: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행 ↔ src/projinit/run_checks.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행 ↔ src/projinit/run_checks.py#post_edit_response: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/LongRun.md#81-판정 ↔ src/projinit/run_checks.py#autonomous_run_response: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/LongRun.md#83-구현 ↔ src/projinit/run_checks.py#autonomous_run_response: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Team.md#163-자동-반려 ↔ src/projinit/report.py#auto_reject: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Team.md#164-구현 ↔ src/projinit/report.py#auto_reject: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Templates.md#10-갱신-명령 ↔ src/projinit/upgrade.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Templates.md#11-규칙-문서-크기-예산 ↔ src/projinit/template.py#RULE_DOCS_BUDGET: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다

### 검증
- uv run python -m unittest tests.unit.test_signals tests.unit.test_rules (35개 통과), 전체 unittest 724개와 시나리오 139개 통과
- 완료 조건 `uv run python -m unittest tests.unit.test_signals tests.unit.test_rules` 통과.


## M19-T5 ProjInit 쪽 보고용 이슈 양식과 라벨, 받은 보고를 이슈로 분류하는 절차

- 시작일: 2026-12-22
- 완료일: 2026-12-22
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-22: 작업을 시작했다.
- 2026-12-22: 완료 절차의 `facts` 절차: 올리지 않음: 양식과 절차는 설계 문서 7절이 정본이다
- 2026-12-22: 완료 절차의 정본 병합: Learning.md 7.1·7.2절

### 결정 사항
- 없음

### 변경 파일
- `.DS_Store`, `.github/ISSUE_TEMPLATE/feedback.yml`, `.projinit/base/knowledge/procedural/TaskRule.md`, `knowledge/episodic/Board.md`, `knowledge/procedural/TaskRule.md`, `knowledge/semantic/design/Learning.md`, `knowledge/semantic/design/Templates.md`, `src/projinit/template.py`, `src/projinit/templates/knowledge/procedural/TaskRule.md`

### 결과
- ProjInit 저장소에 개선 보고용 이슈 양식(feedback.yml)과 라벨 feedback, triaged를 만들고, 받은 보고를 이슈 문서로 분류하는 절차와 양식을 채우는 링크 형식을 Learning.md 7절에 적었다
- 다시 볼 문서 절: knowledge/semantic/design/Templates.md#11-규칙-문서-크기-예산 ↔ src/projinit/template.py#RULE_DOCS_BUDGET: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다

### 검증
- check_docs, check_tasks, check_template, check_pointers 통과. core가 같은 작업 트리에서 M19-T2를 하는 중이라 전체 단위 테스트는 T2 수락 때 돌린다. 양식 YAML 구문 확인


## M19-T1 설계: 규칙 후보 모으기, 결정적 관문, 규칙 항목 ID와 쓰임 세기, 동의형 개선 보고의 설정·신호·거르기·보내기

- 시작일: 2026-12-22
- 완료일: 2026-12-22
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-22: 작업을 시작했다.
- 2026-12-22: 완료 절차의 `facts` 절차: S14: 규칙 항목 ID, 관문 상한과 승인 경로, 초안 위치
- 2026-12-22: 완료 절차의 정본 병합: 새 설계 문서 Learning.md와 인덱스 링크

### 결정 사항
- 없음

### 변경 파일
- `.DS_Store`, `knowledge/index.md`, `knowledge/semantic/design/Learning.md`, `projinit.toml`

### 결과
- 배우는 고리 설계(Learning.md): 신호 기록, 규칙 항목 ID와 쓰임, 규칙 후보, 규칙 변경 관문, 동의형 개선 보고, 받은 보고 분류를 정하고 뒤 태스크에 의존·쓰기 범위·완료 조건을 적었다

### 검증
- `projinit check` 통과.
