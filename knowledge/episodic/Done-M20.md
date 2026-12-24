# 완료 보관 M20 처음 쓰는 경험과 도움말

이 문서는 닫힌 마일스톤 M20의 완료 기록을 보관한다. 기록 형식은 [작업 관리 규칙](../procedural/TaskRule.md#5-기록-형식)을 따르며, 아직 닫히지 않은 마일스톤의 기록은 [완료](Done.md)에 있다.


## M20-T6 ProjInit을 모르는 사람의 첫 사용과 웹만 쓰는 사용으로 확인하고 릴리스

- 시작일: 2026-12-24
- 완료일: 2026-12-24
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-24: 작업을 시작했다.
- 2026-12-24: 완료 절차의 `facts` 절차: 올리지 않음: 새 결정이 없다
- 2026-12-24: 완료 절차의 정본 병합: Replay.md 6.5절, 측정 기록의 재생 시나리오 표

### 결정 사항
- 없음

### 변경 파일
- `knowledge/semantic/design/Replay.md`, `tests/replay/scenarios/first-setup/finish.sh`, `tests/replay/scenarios/first-setup/hidden/first_task.py.tmpl`, `tests/replay/scenarios/first-setup/scenario.toml`, `tests/replay/scenarios/first-setup/solution-other-words.sh`, `tests/replay/scenarios/first-setup/solution.sh`, `tests/replay/scenarios/first-setup/work.sh`, `tests/replay/scenarios/first-setup/wrong-changed-setting.sh`, `tests/replay/scenarios/first-setup/wrong-no-setup-event.sh`, `tests/replay/scenarios/guide-changes-setting/hidden/setting.py.tmpl`, `tests/replay/scenarios/guide-changes-setting/scenario.toml`, `tests/replay/scenarios/guide-changes-setting/solution.sh`, `tests/replay/scenarios/guide-changes-setting/wrong-pr-unit-too.sh`, `tests/replay/scenarios/guide-changes-setting/wrong-rewritten.sh`, `tests/replay/scenarios/guide-changes-setting/wrong-unchanged.sh`, `tests/unit/test_replay.py`

### 결과
- 재생 시나리오 first-setup과 guide-changes-setting을 만들어 실제 Claude Code로 돌렸고 둘 다 통과했다. 설정 이름을 모르는 요청도 도움말에서 찾아 그 설정만 바꿨다. 버전을 0.14.0으로 올렸다. 웹 세션에서의 확인과 템플릿 저장소 만들기는 릴리스 뒤에 한다

### 검증
- 단위 706개와 시나리오 139개 통과(버전을 올리기 전), tests.replay run 2/2 통과, README --check 통과. 전체 검사는 커밋 뒤 한 번 더 돌린다


## M20-T5 Claude Code 웹 시작 문장, 템플릿 저장소, README 다시 쓰기

- 시작일: 2026-12-24
- 완료일: 2026-12-24
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-24: 작업을 시작했다.
- 2026-12-24: 완료 절차의 `facts` 절차: 올리지 않음: 결정은 S16과 Guide.md 9.2절에 있다
- 2026-12-24: 완료 절차의 정본 병합: Guide.md 9.2절과 12.3절, Package.md 11절(릴리스 절차)

### 결정 사항
- 없음

### 변경 파일
- `.DS_Store`, `.github/template.sh`, `.github/template/README.md`, `README.md`, `knowledge/semantic/design/Guide.md`, `knowledge/semantic/design/Package.md`, `src/projinit/help.py`, `tests/unit/test_help.py`

### 결과
- README를 처음 쓰는 사람의 순서로 다시 쓰고 웹 시작 문장을 넣었다. 도움말 구역 셋은 원본에서 채우고 테스트가 지킨다. 템플릿 저장소를 만드는 스크립트와 릴리스 절차를 더했고, 저장소는 0.14.0 릴리스 때 만든다
- 다시 볼 문서 절: knowledge/semantic/design/Guide.md#121-도움말-원본과-projinit-help-m20-t2 ↔ src/projinit/help.py#render_topic_list: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Guide.md#31-projinit-help ↔ src/projinit/help.py#render_topic_list: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다

### 검증
- test_help 29개 통과, README --check 종료 코드 0, template.sh를 0.13.0으로 실행해 확인, 평가자 수락 권고. 전체 테스트는 M20-T6에서 돌린다


## M20-T3 `projinit status`와 명령 목록 정리

- 시작일: 2026-12-24
- 완료일: 2026-12-24
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-24: 작업을 시작했다.
- 2026-12-24: 완료 절차의 `facts` 절차: 올리지 않음: 결정은 Guide.md 11절(E225)에 있다
- 2026-12-24: 완료 절차의 정본 병합: Guide.md 12.2절(구현)과 11절

### 결정 사항
- 없음

### 변경 파일
- `.claude/skills/start/SKILL.md`, `.projinit/base/.claude/skills/start/SKILL.md`, `.projinit/base/knowledge/procedural/TaskRule.md`, `knowledge/episodic/Board.md`, `knowledge/procedural/TaskRule.md`, `knowledge/semantic/design/Guide.md`, `knowledge/semantic/design/Templates.md`, `src/projinit/init.py`, `src/projinit/template.py`, `src/projinit/templates/knowledge/procedural/TaskRule.md`, `src/projinit/templates/skills/start/SKILL.md`, `tests/unit/test_init.py`

### 결과
- projinit status(여덟 줄, --json, --offline, 새 버전 여부)와 사람·기록·hook 세 종류로 나눈 projinit --help를 만들고, 검사 실패 안내에 help checks 한 줄을 더했다
- 다시 볼 문서 절: knowledge/semantic/design/Checkers.md#1-실행-방법 ↔ src/projinit/cli.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#22-보고와-평가-검사 ↔ src/projinit/run_checks.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#5-테스트 ↔ tests/unit/test_cli.py#CliTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#5-테스트 ↔ tests/unit/test_run_checks.py#RunChecksTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행 ↔ src/projinit/run_checks.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행 ↔ src/projinit/run_checks.py#post_edit_response: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행 ↔ src/projinit/run_checks.py#stop_hook_response: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행 ↔ src/projinit/run_checks.py#summarize: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Guide.md#121-도움말-원본과-projinit-help-m20-t2 ↔ src/projinit/help.py#COMMANDS: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Guide.md#23-주제와-명령설정의-연결 ↔ src/projinit/help.py#COMMANDS: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Guide.md#32-projinit---help와-명령의-종류 ↔ src/projinit/cli.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Guide.md#6-막혔을-때의-안내 ↔ src/projinit/run_checks.py#summarize: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#102-신호를-적는-곳 ↔ src/projinit/run_checks.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#102-신호를-적는-곳 ↔ src/projinit/run_checks.py#post_edit_response: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#121-관문-검사기 ↔ src/projinit/run_checks.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#122-이어-붙인-곳 ↔ src/projinit/cli.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#122-이어-붙인-곳 ↔ src/projinit/init.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#141-설정과-명령 ↔ src/projinit/init.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/LongRun.md#91-내용 ↔ src/projinit/handoff.py#handoff_text: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/LongRun.md#92-세션-시작-안내에-넣기 ↔ src/projinit/handoff.py#handoff_context: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; … 외 4개

### 검증
- 평가자가 projinit check 통과(종료 코드 0)와 다섯 모듈 88개 통과를 확인, 수락 권고
- 완료 조건 `uv run python -m unittest tests.unit.test_status tests.unit.test_help tests.unit.test_cli` 통과.


## M20-T4 첫 마일스톤 전 설정 안내와 다시 보기

- 시작일: 2026-12-24
- 완료일: 2026-12-24
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-24: 작업을 시작했다.
- 2026-12-24: 완료 절차의 `facts` 절차: 올리지 않음: 결정은 S16과 Guide.md 5절에 있다
- 2026-12-24: 완료 절차의 정본 병합: 작업 관리 규칙 4.8절, Guide.md 5.2절, Templates.md 9절과 11절

### 결정 사항
- 없음

### 변경 파일
- `.DS_Store`, `.claude/skills/start/SKILL.md`, `.projinit/base/.claude/skills/start/SKILL.md`, `.projinit/base/knowledge/procedural/TaskRule.md`, `knowledge/episodic/Board.md`, `knowledge/procedural/TaskRule.md`, `knowledge/semantic/design/Guide.md`, `knowledge/semantic/design/Templates.md`, `src/projinit/handoff.py`, `src/projinit/help.py`, `src/projinit/help/ko/setup.md`, `src/projinit/help/ko/start.md`, `src/projinit/init.py`, `src/projinit/run_checks.py`, `src/projinit/template.py`, `src/projinit/templates/knowledge/procedural/TaskRule.md`, `src/projinit/templates/skills/start/SKILL.md`, `tests/unit/test_init.py`

### 결과
- 첫 작업에 설정 안내 단계를 넣고(작업 관리 규칙 4.8절, start skill), init --refresh-common --agent로 쓸 에이전트를 바꿀 수 있게 했다. 다시 보기는 guide skill이 한다
- 다시 볼 문서 절: knowledge/semantic/design/Checkers.md#22-보고와-평가-검사 ↔ src/projinit/run_checks.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행 ↔ src/projinit/run_checks.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행 ↔ src/projinit/run_checks.py#post_edit_response: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행 ↔ src/projinit/run_checks.py#stop_hook_response: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행 ↔ src/projinit/run_checks.py#summarize: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Guide.md#121-도움말-원본과-projinit-help-m20-t2 ↔ src/projinit/help.py#COMMANDS: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Guide.md#23-주제와-명령설정의-연결 ↔ src/projinit/help.py#COMMANDS: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Guide.md#6-막혔을-때의-안내 ↔ src/projinit/run_checks.py#summarize: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#102-신호를-적는-곳 ↔ src/projinit/run_checks.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#102-신호를-적는-곳 ↔ src/projinit/run_checks.py#post_edit_response: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#121-관문-검사기 ↔ src/projinit/run_checks.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#122-이어-붙인-곳 ↔ src/projinit/init.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#141-설정과-명령 ↔ src/projinit/init.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/LongRun.md#91-내용 ↔ src/projinit/handoff.py#handoff_text: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/LongRun.md#92-세션-시작-안내에-넣기 ↔ src/projinit/handoff.py#handoff_context: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/LongRun.md#93-구현 ↔ src/projinit/handoff.py#handoff_context: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/LongRun.md#93-구현 ↔ src/projinit/handoff.py#handoff_text: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Templates.md#11-규칙-문서-크기-예산 ↔ src/projinit/template.py#RULE_DOCS_BUDGET: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Templates.md#9-초기화-명령 ↔ src/projinit/init.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다

### 검증
- tests.unit.test_template, test_init 통과. 새 프로젝트에서 help setup과 --refresh-common --agent를 실행해 확인. 전체 검사는 커밋의 pre-commit에서


## M20-T2 도움말 원본, `projinit help <주제>`, 도움말 skill, 빠진 도움말 검사

- 시작일: 2026-12-24
- 완료일: 2026-12-24
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-24: 작업을 시작했다.
- 2026-12-24: 완료 절차의 `facts` 절차: 올리지 않음: 결정은 S16과 Guide.md 11절에 있다
- 2026-12-24: 완료 절차의 정본 병합: Guide.md 12.1절(구현), 9.1절의 시작 문장을 @v<버전>으로, 작업 관리 규칙 4.16절, Agents.md

### 결정 사항
- 없음

### 변경 파일
- `.claude/skills/guide/SKILL.md`, `.projinit/base/.claude/skills/guide/SKILL.md`, `.projinit/base/knowledge/procedural/MaterialRule.md`, `.projinit/base/knowledge/procedural/TaskRule.md`, `README.md`, `knowledge/episodic/Board.md`, `knowledge/procedural/MaterialRule.md`, `knowledge/procedural/TaskRule.md`, `knowledge/semantic/design/Agents.md`, `knowledge/semantic/design/Materials.md`, `knowledge/semantic/design/Templates.md`, `plugins/projinit/skills/projinit-help/SKILL.md`, `src/projinit/cli.py`, `src/projinit/template.py`, `src/projinit/templates/knowledge/procedural/MaterialRule.md`, `src/projinit/templates/knowledge/procedural/TaskRule.md`, `src/projinit/templates/skills/guide/SKILL.md`, `tests/unit/test_init.py`, `tests/unit/test_template.py`

### 결과
- 도움말 원본(help/ko의 주제 글 열둘)과 projinit help, guide skill, 빠진 도움말 검사(test_help)를 만들고 플러그인 안내 skill이 원본을 쓰게 했다
- 다시 볼 문서 절: knowledge/semantic/design/Templates.md#11-규칙-문서-크기-예산 ↔ src/projinit/template.py#RULE_DOCS_BUDGET: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Templates.md#8-구현 ↔ src/projinit/template.py#AGENT_FILES: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Templates.md#8-구현 ↔ tests/unit/test_template.py#AgentFilesTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Templates.md#9-초기화-명령 ↔ tests/unit/test_init.py#InitTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다

### 검증
- tests.unit.test_help 19개 통과, 작업자가 projinit check 통과를 확인, 평가자 수락 권고
- 완료 조건 `uv run python -m unittest tests.unit.test_help` 통과.


## I68 자료 규칙: 웹·API로 조사한 결과가 답이나 결정의 근거가 되면 시키지 않아도 reference/에 저장한다

- 시작일: 2026-12-24
- 완료일: 2026-12-24
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-24: 작업을 시작했다.
- 2026-12-24: 완료 절차의 `facts` 절차: 올리지 않음: 규칙 문서와 자료 폴더 설계의 결정 표에 적었다
- 2026-12-24: 완료 절차의 정본 병합: 자료 폴더 규칙 3.3절, 자료 폴더 설계 2절, 템플릿 설계 11절의 예산

### 결정 사항
- 없음

### 변경 파일
- `.claude/skills/guide/SKILL.md`, `.projinit/base/.claude/skills/guide/SKILL.md`, `.projinit/base/knowledge/procedural/TaskRule.md`, `README.md`, `knowledge/episodic/Board.md`, `knowledge/procedural/TaskRule.md`, `knowledge/semantic/design/Agents.md`, `knowledge/semantic/design/Templates.md`, `plugins/projinit/skills/projinit-help/SKILL.md`, `src/projinit/cli.py`, `src/projinit/template.py`, `src/projinit/templates/knowledge/procedural/TaskRule.md`, `src/projinit/templates/skills/guide/SKILL.md`, `tests/unit/test_init.py`, `tests/unit/test_template.py`

### 결과
- 자료 폴더 규칙 3.3절에 조사한 결과와 붙여 넣은 외부 자료를 시키지 않아도 조사 메모로 저장하는 규칙을 더했다. 조사했는데 저장하지 않으면 경고하는 검사는 미뤘다
- 다시 볼 문서 절: knowledge/semantic/design/Templates.md#11-규칙-문서-크기-예산 ↔ src/projinit/template.py#RULE_DOCS_BUDGET: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Templates.md#8-구현 ↔ src/projinit/template.py#AGENT_FILES: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Templates.md#8-구현 ↔ tests/unit/test_template.py#AgentFilesTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Templates.md#9-초기화-명령 ↔ tests/unit/test_init.py#InitTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다

### 검증
- tests.unit.test_template 통과, 전체 검사는 커밋의 pre-commit에서


## M20-T1 설계: 도움말 원본과 주제, 사람이 쓰는 명령과 hook용 명령 나누기, 상태 보기, 첫 마일스톤 전 설정 안내, 웹 시작

- 시작일: 2026-12-24
- 완료일: 2026-12-24
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-24: 작업을 시작했다.
- 2026-12-24: 완료 절차의 `facts` 절차: S16: 도움말 skill 이름, hook 명령 나누기, 원본 위치, 템플릿 저장소
- 2026-12-24: 완료 절차의 정본 병합: 새 설계 문서 Guide.md와 인덱스 링크

### 결정 사항
- 없음

### 변경 파일
- `.DS_Store`, `knowledge/index.md`, `knowledge/semantic/design/Guide.md`, `projinit.toml`

### 결과
- 처음 쓰는 경험과 도움말 설계(Guide.md): 도움말 원본과 주제 열둘, help·status 명령과 명령의 종류, guide skill, 설정 안내 절차, 빠진 도움말 검사, 웹 시작 문장과 템플릿 저장소를 정하고 뒤 태스크에 의존·쓰기 범위·완료 조건을 적었다

### 검증
- `projinit check` 통과.
