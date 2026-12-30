# 완료 보관 M27 v1.2.1 검사와 CI 개선

이 문서는 닫힌 마일스톤 M27의 완료 기록을 보관한다. 기록 형식은 [작업 관리 규칙](../procedural/TaskRule.md#5-기록-형식)을 따르며, 아직 닫히지 않은 마일스톤의 기록은 [완료](Done.md)에 있다.


## M27-T5 플러그인 `projinit-init` skill의 에이전트 선택지에 Antigravity를 넣고 v1.2.1 릴리스

- 시작일: 2026-12-30
- 완료일: 2026-12-30
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-30: 작업을 시작했다.
- 2026-12-30: 버전을 1.2.1로 올리고 지표를 쟀다. 1.2.0으로 만든 한국어·영어 프로젝트를 1.2.1로 올려 검사기가 통과함을 확인했다(시험 커밋의 제목 때문에 난 check_commits 실패 하나는 갱신과 무관). 새 설정 키는 파일에 더해지지 않고 기본값으로 켜진다
- 2026-12-30: 완료 절차의 `facts` 절차: 올리지 않음: 릴리스 기록
- 2026-12-30: 완료 절차의 정본 병합: Measurements.md의 v1.2.1 줄, Package.md 10·11절

### 결정 사항
- 없음

### 변경 파일
- `.github/workflows/os.yml`, `.github/workflows/verify.yml`, `.projinit/base/.github/workflows/verify.yml`, `.projinit/base/knowledge/procedural/PullRequestRule.md`, `.projinit/base/knowledge/procedural/VerificationTools.md`, `README.ko.md`, `README.md`, `knowledge/episodic/Board.md`, `knowledge/procedural/PullRequestRule.md`, `knowledge/procedural/VerificationTools.md`, `knowledge/semantic/Measurements.md`, `knowledge/semantic/design/Checkers.md`, `knowledge/semantic/design/LongRun.md`, `knowledge/semantic/design/Package.md`, `knowledge/semantic/design/Replay.md`, `plugins/projinit/.claude-plugin/plugin.json`, `plugins/projinit/plugin.json`, `plugins/projinit/skills/projinit-init/SKILL.md`, `pyproject.toml`, `src/projinit/config.py`, `src/projinit/help.py`, `src/projinit/help/en/checks.md`, `src/projinit/help/ko/checks.md`, `src/projinit/lang/en.py`, `src/projinit/local_state.py`, `src/projinit/reuse.py`, `src/projinit/run_checks.py`, `src/projinit/templates/en/.github/workflows/verify.yml`, `src/projinit/templates/en/knowledge/procedural/PullRequestRule.md`, `src/projinit/templates/en/knowledge/procedural/VerificationTools.md`, `src/projinit/templates/en/projinit.toml`, `src/projinit/templates/ko/.github/workflows/verify.yml`, `src/projinit/templates/ko/knowledge/procedural/PullRequestRule.md`, `src/projinit/templates/ko/knowledge/procedural/VerificationTools.md`, `src/projinit/templates/ko/projinit.toml`, `tests/run.py`, `tests/unit/surface-1.0.json`, `tests/unit/test_check_pr_order.py`, `tests/unit/test_config.py`, `tests/unit/test_replay.py`, `tests/unit/test_reuse.py`, `tests/unit/test_run.py`, `tests/unit/test_run_checks.py`, `uv.lock`

### 결과
- v1.2.1을 릴리스했다. PR 검사 전체가 2분 6초, 바뀐 것이 없는 턴 끝 검사가 약 2초다. 템플릿 저장소 둘을 갱신하고 GitHub #72를 닫았다
- 다시 볼 문서 절: knowledge/semantic/design/Checkers.md#11-설정 ↔ src/projinit/config.py#Config.template_values: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#22-보고와-평가-검사 ↔ src/projinit/run_checks.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#5-테스트 ↔ tests/run.py#ModuleResult: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#5-테스트 ↔ tests/run.py#discover_modules: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#5-테스트 ↔ tests/run.py#expand_modules: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#5-테스트 ↔ tests/run.py#order_modules: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#5-테스트 ↔ tests/run.py#run_modules: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행 ↔ src/projinit/run_checks.py#run_staged: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Guide.md#121-도움말-원본과-projinit-help-m20-t2 ↔ src/projinit/help.py#TOPICS: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Guide.md#23-주제와-명령설정의-연결 ↔ src/projinit/help.py#TOPICS: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#21-설정-키 ↔ src/projinit/config.py#Config: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#91-언어-패키지 ↔ src/projinit/lang/en.py#MESSAGES: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#92-설정과-지금-언어 ↔ src/projinit/config.py#Config: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#98-메시지-표 ↔ src/projinit/lang/en.py#MESSAGES: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#102-신호를-적는-곳 ↔ src/projinit/run_checks.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#121-관문-검사기 ↔ src/projinit/run_checks.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#122-이어-붙인-곳 ↔ src/projinit/config.py#Config: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#122-이어-붙인-곳 ↔ src/projinit/run_checks.py#run_staged: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#141-설정과-명령 ↔ src/projinit/config.py#Config: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/LongRun.md#83-구현 ↔ src/projinit/run_checks.py#clear_stop: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; … 외 1개

### 검증
- 전체 검사 통과(1115개, 1bc2d78), main의 verify와 os(macOS 포함) 통과, uvx로 v1.2.1 설치 확인


## M27-T4 이 저장소의 CI: Windows 묶음을 모듈별 시간으로 다시 나누고, macOS 설치 확인을 PR에서 main과 릴리스 전으로 옮기기

- 시작일: 2026-12-30
- 완료일: 2026-12-30
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-30: 작업을 시작했다.
- 2026-12-30: 완료 절차의 `facts` 절차: 올리지 않음: 이 저장소 CI의 설계는 Package.md에 있음
- 2026-12-30: 완료 절차의 정본 병합: Package.md 10·11절, Replay.md 4절, Checkers.md 5절

### 결정 사항
- 없음

### 변경 파일
- `.github/workflows/os.yml`, `.github/workflows/verify.yml`, `.projinit/base/.github/workflows/verify.yml`, `.projinit/base/knowledge/procedural/PullRequestRule.md`, `.projinit/base/knowledge/procedural/VerificationTools.md`, `knowledge/episodic/Board.md`, `knowledge/procedural/PullRequestRule.md`, `knowledge/procedural/VerificationTools.md`, `knowledge/semantic/design/Checkers.md`, `knowledge/semantic/design/LongRun.md`, `knowledge/semantic/design/Package.md`, `knowledge/semantic/design/Replay.md`, `plugins/projinit/skills/projinit-init/SKILL.md`, `src/projinit/config.py`, `src/projinit/help.py`, `src/projinit/help/en/checks.md`, `src/projinit/help/ko/checks.md`, `src/projinit/lang/en.py`, `src/projinit/local_state.py`, `src/projinit/reuse.py`, `src/projinit/run_checks.py`, `src/projinit/templates/en/.github/workflows/verify.yml`, `src/projinit/templates/en/knowledge/procedural/PullRequestRule.md`, `src/projinit/templates/en/knowledge/procedural/VerificationTools.md`, `src/projinit/templates/en/projinit.toml`, `src/projinit/templates/ko/.github/workflows/verify.yml`, `src/projinit/templates/ko/knowledge/procedural/PullRequestRule.md`, `src/projinit/templates/ko/knowledge/procedural/VerificationTools.md`, `src/projinit/templates/ko/projinit.toml`, `tests/run.py`, `tests/unit/surface-1.0.json`, `tests/unit/test_check_pr_order.py`, `tests/unit/test_config.py`, `tests/unit/test_replay.py`, `tests/unit/test_reuse.py`, `tests/unit/test_run.py`, `tests/unit/test_run_checks.py`

### 결과
- Windows의 가장 느린 묶음이 251초에서 126초로 줄고(실행 52717856675, 나머지 68~100초) macOS 설치 확인은 PR 밖으로 옮겼다
- 다시 볼 문서 절: knowledge/semantic/design/Checkers.md#11-설정 ↔ src/projinit/config.py#Config.template_values: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#22-보고와-평가-검사 ↔ src/projinit/run_checks.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#5-테스트 ↔ tests/run.py#ModuleResult: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#5-테스트 ↔ tests/run.py#discover_modules: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#5-테스트 ↔ tests/run.py#expand_modules: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#5-테스트 ↔ tests/run.py#order_modules: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#5-테스트 ↔ tests/run.py#run_modules: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행 ↔ src/projinit/run_checks.py#run_staged: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Guide.md#121-도움말-원본과-projinit-help-m20-t2 ↔ src/projinit/help.py#TOPICS: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Guide.md#23-주제와-명령설정의-연결 ↔ src/projinit/help.py#TOPICS: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#21-설정-키 ↔ src/projinit/config.py#Config: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#91-언어-패키지 ↔ src/projinit/lang/en.py#MESSAGES: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#92-설정과-지금-언어 ↔ src/projinit/config.py#Config: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#98-메시지-표 ↔ src/projinit/lang/en.py#MESSAGES: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#102-신호를-적는-곳 ↔ src/projinit/run_checks.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#121-관문-검사기 ↔ src/projinit/run_checks.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#122-이어-붙인-곳 ↔ src/projinit/config.py#Config: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#122-이어-붙인-곳 ↔ src/projinit/run_checks.py#run_staged: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#141-설정과-명령 ↔ src/projinit/config.py#Config: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/LongRun.md#83-구현 ↔ src/projinit/run_checks.py#clear_stop: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; … 외 1개

### 검증
- 전체 검사(uv run projinit check) 통과: 검사기 여덟과 테스트 1115개, 84.7초(3a691cc); GitHub os 실행의 Windows와 Ubuntu 작업 일곱 통과


## M27-T3 검사와 프로젝트 명령마다 걸린 시간을 출력하기

- 시작일: 2026-12-30
- 완료일: 2026-12-30
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-30: 작업을 시작했다.
- 2026-12-30: 완료 절차의 `facts` 절차: 올리지 않음: 출력 문구는 약속이 아님
- 2026-12-30: 완료 절차의 정본 병합: Checkers.md 9.2절, 도움말 checks

### 결정 사항
- 없음

### 변경 파일
- `.github/workflows/os.yml`, `.github/workflows/verify.yml`, `.projinit/base/.github/workflows/verify.yml`, `.projinit/base/knowledge/procedural/PullRequestRule.md`, `.projinit/base/knowledge/procedural/VerificationTools.md`, `knowledge/index.md`, `knowledge/procedural/PullRequestRule.md`, `knowledge/procedural/VerificationTools.md`, `knowledge/semantic/design/Checkers.md`, `knowledge/semantic/design/LongRun.md`, `knowledge/semantic/design/Package.md`, `knowledge/semantic/design/Replay.md`, `plugins/projinit/skills/projinit-init/SKILL.md`, `src/projinit/config.py`, `src/projinit/help.py`, `src/projinit/help/en/checks.md`, `src/projinit/help/ko/checks.md`, `src/projinit/lang/en.py`, `src/projinit/local_state.py`, `src/projinit/reuse.py`, `src/projinit/run_checks.py`, `src/projinit/templates/en/.github/workflows/verify.yml`, `src/projinit/templates/en/knowledge/procedural/PullRequestRule.md`, `src/projinit/templates/en/knowledge/procedural/VerificationTools.md`, `src/projinit/templates/en/projinit.toml`, `src/projinit/templates/ko/.github/workflows/verify.yml`, `src/projinit/templates/ko/knowledge/procedural/PullRequestRule.md`, `src/projinit/templates/ko/knowledge/procedural/VerificationTools.md`, `src/projinit/templates/ko/projinit.toml`, `tests/run.py`, `tests/unit/surface-1.0.json`, `tests/unit/test_check_pr_order.py`, `tests/unit/test_config.py`, `tests/unit/test_replay.py`, `tests/unit/test_reuse.py`, `tests/unit/test_run.py`, `tests/unit/test_run_checks.py`

### 결과
- 검사기와 프로젝트 명령마다 걸린 시간과 전체 시간을 출력한다
- 다시 볼 문서 절: knowledge/semantic/design/Checkers.md#11-설정 ↔ src/projinit/config.py#Config.template_values: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#22-보고와-평가-검사 ↔ src/projinit/run_checks.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#5-테스트 ↔ tests/run.py#ModuleResult: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#5-테스트 ↔ tests/run.py#discover_modules: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#5-테스트 ↔ tests/run.py#expand_modules: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#5-테스트 ↔ tests/run.py#order_modules: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#5-테스트 ↔ tests/run.py#run_modules: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행 ↔ src/projinit/run_checks.py#run_staged: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Guide.md#121-도움말-원본과-projinit-help-m20-t2 ↔ src/projinit/help.py#TOPICS: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Guide.md#23-주제와-명령설정의-연결 ↔ src/projinit/help.py#TOPICS: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#21-설정-키 ↔ src/projinit/config.py#Config: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#91-언어-패키지 ↔ src/projinit/lang/en.py#MESSAGES: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#92-설정과-지금-언어 ↔ src/projinit/config.py#Config: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#98-메시지-표 ↔ src/projinit/lang/en.py#MESSAGES: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#102-신호를-적는-곳 ↔ src/projinit/run_checks.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#121-관문-검사기 ↔ src/projinit/run_checks.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#122-이어-붙인-곳 ↔ src/projinit/config.py#Config: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#122-이어-붙인-곳 ↔ src/projinit/run_checks.py#run_staged: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#141-설정과-명령 ↔ src/projinit/config.py#Config: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/LongRun.md#83-구현 ↔ src/projinit/run_checks.py#clear_stop: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; … 외 1개

### 검증
- 전체 검사(uv run projinit check) 통과: 검사기 여덟과 테스트 1115개, 84.7초(3a691cc)


## M27-T2 `verify.yml`에서 PR 제목·브랜치·순서를 테스트보다 먼저 검사하고, 도중에 바뀐 대상 브랜치가 판정을 뒤집지 않게 하기(GitHub 이슈 #72)

- 시작일: 2026-12-30
- 완료일: 2026-12-30
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-30: 작업을 시작했다.
- 2026-12-30: 세 겹으로 쌓은 PR(대상 브랜치의 대상 브랜치에 새 커밋이 오른 경우)은 #72의 범위 밖이라 설계 13절에 한계로 적고 고치지 않는다
- 2026-12-30: 완료 절차의 `facts` 절차: 올리지 않음: 설계와 규칙에 적힌 동작
- 2026-12-30: 완료 절차의 정본 병합: Checkers.md 5·13절, VerificationTools.md 12절

### 결정 사항
- 없음

### 변경 파일
- `.github/workflows/os.yml`, `.github/workflows/verify.yml`, `.projinit/base/.github/workflows/verify.yml`, `.projinit/base/knowledge/procedural/PullRequestRule.md`, `.projinit/base/knowledge/procedural/VerificationTools.md`, `knowledge/episodic/Board.md`, `knowledge/procedural/PullRequestRule.md`, `knowledge/procedural/VerificationTools.md`, `knowledge/semantic/design/Checkers.md`, `knowledge/semantic/design/LongRun.md`, `knowledge/semantic/design/Package.md`, `knowledge/semantic/design/Replay.md`, `plugins/projinit/skills/projinit-init/SKILL.md`, `src/projinit/config.py`, `src/projinit/help.py`, `src/projinit/help/en/checks.md`, `src/projinit/help/ko/checks.md`, `src/projinit/lang/en.py`, `src/projinit/local_state.py`, `src/projinit/reuse.py`, `src/projinit/run_checks.py`, `src/projinit/templates/en/.github/workflows/verify.yml`, `src/projinit/templates/en/knowledge/procedural/PullRequestRule.md`, `src/projinit/templates/en/knowledge/procedural/VerificationTools.md`, `src/projinit/templates/en/projinit.toml`, `src/projinit/templates/ko/.github/workflows/verify.yml`, `src/projinit/templates/ko/knowledge/procedural/PullRequestRule.md`, `src/projinit/templates/ko/knowledge/procedural/VerificationTools.md`, `src/projinit/templates/ko/projinit.toml`, `tests/run.py`, `tests/unit/surface-1.0.json`, `tests/unit/test_check_pr_order.py`, `tests/unit/test_config.py`, `tests/unit/test_replay.py`, `tests/unit/test_reuse.py`, `tests/unit/test_run.py`, `tests/unit/test_run_checks.py`

### 결과
- PR 제목·브랜치·순서를 전체 검사보다 먼저 보고 대상 브랜치 자신의 PR을 순서 검사에서 뺀다. 두 언어 템플릿과 이 저장소의 워크플로를 테스트로 지킨다
- 다시 볼 문서 절: knowledge/semantic/design/Checkers.md#11-설정 ↔ src/projinit/config.py#Config.template_values: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#22-보고와-평가-검사 ↔ src/projinit/run_checks.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#5-테스트 ↔ tests/run.py#ModuleResult: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#5-테스트 ↔ tests/run.py#discover_modules: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#5-테스트 ↔ tests/run.py#expand_modules: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#5-테스트 ↔ tests/run.py#order_modules: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#5-테스트 ↔ tests/run.py#run_modules: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행 ↔ src/projinit/run_checks.py#run_staged: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Guide.md#121-도움말-원본과-projinit-help-m20-t2 ↔ src/projinit/help.py#TOPICS: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Guide.md#23-주제와-명령설정의-연결 ↔ src/projinit/help.py#TOPICS: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#21-설정-키 ↔ src/projinit/config.py#Config: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#91-언어-패키지 ↔ src/projinit/lang/en.py#MESSAGES: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#92-설정과-지금-언어 ↔ src/projinit/config.py#Config: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#98-메시지-표 ↔ src/projinit/lang/en.py#MESSAGES: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#102-신호를-적는-곳 ↔ src/projinit/run_checks.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#121-관문-검사기 ↔ src/projinit/run_checks.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#122-이어-붙인-곳 ↔ src/projinit/config.py#Config: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#122-이어-붙인-곳 ↔ src/projinit/run_checks.py#run_staged: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#141-설정과-명령 ↔ src/projinit/config.py#Config: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/LongRun.md#83-구현 ↔ src/projinit/run_checks.py#clear_stop: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; … 외 1개

### 검증
- 전체 검사(uv run projinit check) 통과: 검사기 여덟과 테스트 1115개, 84.7초(3a691cc)


## M27-T1 전체 검사가 통과한 뒤 바뀐 것이 없으면 턴 끝에서 그 결과를 다시 쓰기: 같은 내용의 판정, 다시 쓰지 않을 경우, 끄는 방법과 기본값

- 시작일: 2026-12-30
- 완료일: 2026-12-30
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-30: 작업을 시작했다.
- 2026-12-30: 검사기는 늘 새로 돌리고 프로젝트 명령만 다시 쓰기로 설계했다(Checkers.md 9.1절). 검사기 1.9초, 전체 74초, 내용 열쇠 0.1초로 쟀다
- 2026-12-30: 평가자가 올린 둘은 공개 인터페이스가 아니라 한계를 적는 일이라 리드가 정했다: git이 정규화하는 차이, 저장소 밖 심볼릭 링크, 빈 폴더는 알 수 없는 것으로 9.1절에 적는다
- 2026-12-30: 같은 기준으로 두 번 반려해 완료의 선을 다시 적었다: git의 기본 설정으로 보통처럼 쓸 때 놓치지 않으면 되고, 일부러 만들어야 생기는 경우(인덱스에 대소문자만 다른 두 이름)는 9.1절의 한계로 둔다
- 2026-12-30: 완료 절차의 `facts` 절차: S19
- 2026-12-30: 완료 절차의 정본 병합: Checkers.md 9.1절, LongRun.md 8.3절, VerificationTools.md 9·11절, PullRequestRule.md 3절, 도움말 checks

### 결정 사항
- 없음

### 변경 파일
- `.github/workflows/os.yml`, `.github/workflows/verify.yml`, `.projinit/base/.github/workflows/verify.yml`, `.projinit/base/knowledge/procedural/PullRequestRule.md`, `.projinit/base/knowledge/procedural/VerificationTools.md`, `knowledge/index.md`, `knowledge/procedural/PullRequestRule.md`, `knowledge/procedural/VerificationTools.md`, `knowledge/semantic/design/Checkers.md`, `knowledge/semantic/design/LongRun.md`, `knowledge/semantic/design/Package.md`, `knowledge/semantic/design/Replay.md`, `plugins/projinit/skills/projinit-init/SKILL.md`, `src/projinit/config.py`, `src/projinit/help.py`, `src/projinit/help/en/checks.md`, `src/projinit/help/ko/checks.md`, `src/projinit/lang/en.py`, `src/projinit/local_state.py`, `src/projinit/reuse.py`, `src/projinit/run_checks.py`, `src/projinit/templates/en/.github/workflows/verify.yml`, `src/projinit/templates/en/knowledge/procedural/PullRequestRule.md`, `src/projinit/templates/en/knowledge/procedural/VerificationTools.md`, `src/projinit/templates/en/projinit.toml`, `src/projinit/templates/ko/.github/workflows/verify.yml`, `src/projinit/templates/ko/knowledge/procedural/PullRequestRule.md`, `src/projinit/templates/ko/knowledge/procedural/VerificationTools.md`, `src/projinit/templates/ko/projinit.toml`, `tests/run.py`, `tests/unit/surface-1.0.json`, `tests/unit/test_check_pr_order.py`, `tests/unit/test_config.py`, `tests/unit/test_replay.py`, `tests/unit/test_reuse.py`, `tests/unit/test_run.py`, `tests/unit/test_run_checks.py`

### 결과
- 바뀐 것이 없는 턴 끝 검사가 84.7초에서 2.1초로 줄었다. 두 번 반려해 대소문자만 바꾼 이름과 .gitignore 예외를 놓치던 것을 고쳤다
- 다시 볼 문서 절: knowledge/semantic/design/Checkers.md#11-설정 ↔ src/projinit/config.py#Config.template_values: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#22-보고와-평가-검사 ↔ src/projinit/run_checks.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#5-테스트 ↔ tests/run.py#ModuleResult: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#5-테스트 ↔ tests/run.py#discover_modules: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#5-테스트 ↔ tests/run.py#expand_modules: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#5-테스트 ↔ tests/run.py#order_modules: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#5-테스트 ↔ tests/run.py#run_modules: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행 ↔ src/projinit/run_checks.py#run_staged: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Guide.md#121-도움말-원본과-projinit-help-m20-t2 ↔ src/projinit/help.py#TOPICS: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Guide.md#23-주제와-명령설정의-연결 ↔ src/projinit/help.py#TOPICS: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#21-설정-키 ↔ src/projinit/config.py#Config: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#91-언어-패키지 ↔ src/projinit/lang/en.py#MESSAGES: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#92-설정과-지금-언어 ↔ src/projinit/config.py#Config: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#98-메시지-표 ↔ src/projinit/lang/en.py#MESSAGES: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#102-신호를-적는-곳 ↔ src/projinit/run_checks.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#121-관문-검사기 ↔ src/projinit/run_checks.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#122-이어-붙인-곳 ↔ src/projinit/config.py#Config: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#122-이어-붙인-곳 ↔ src/projinit/run_checks.py#run_staged: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#141-설정과-명령 ↔ src/projinit/config.py#Config: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/LongRun.md#83-구현 ↔ src/projinit/run_checks.py#clear_stop: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; … 외 1개

### 검증
- 전체 검사(uv run projinit check) 통과: 검사기 여덟과 테스트 1115개, 84.7초(3a691cc)


## I80 1.2.x(속도와 편의성)의 목표, 할 일, 1.3.0으로 넘어갈 기준을 비전 문서로 정한다

- 시작일: 2026-12-30
- 완료일: 2026-12-30
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-30: 작업을 시작했다.
- 2026-12-30: 1.2.x 비전 초안을 썼다. 사용자 확인을 기다린다
- 2026-12-30: 1.2.x 비전 초안에 팀 안정화(4.3절)를 넣고 M26-T1, T2를 당기는 안을 사용자가 정할 것에 더했다
- 2026-12-30: 두 축을 검사·CI 개선과 팀 안정화·효율화로 고치고 로드맵에 M27, M28을 더했다
- 2026-12-30: 다른 세션이 더한 팀 안정화 절에 효율화와 근거를 합쳤다. 로드맵에는 M27(검사와 CI), M28(팀 안정화), M29(팀 효율화)를 더했다
- 2026-12-30: 세션 기록으로 캐시 만료와 긴 맥락을 확인해 근거로 넣고, 사용자의 개선안 다섯을 4.3절과 M29에 반영했다
- 2026-12-30: 완료 절차의 `facts` 절차: 없음(비전 문서가 정본)
- 2026-12-30: 완료 절차의 정본 병합: Vision12x.md, Roadmap.md M26~M29, index.md

### 결정 사항
- 없음

### 변경 파일
- `knowledge/index.md`, `knowledge/semantic/vision/Vision12x.md`

### 결과
- 1.2.x를 검사·CI 개선(M27)과 팀 안정화(M28)·효율화(M29)로 정하고, 1.3.0은 그 뒤 자동 선택(M26)으로 좁혔다

### 검증
- projinit check, 세션 기록과 CI 기록에서 잰 값
