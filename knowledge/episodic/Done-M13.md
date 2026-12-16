# 완료 보관 M13 기록 명령과 가벼운 규칙

이 문서는 닫힌 마일스톤 M13의 완료 기록을 보관한다. 기록 형식은 [작업 관리 규칙](../procedural/TaskRule.md#5-기록-형식)을 따르며, 아직 닫히지 않은 마일스톤의 기록은 [완료](Done.md)에 있다.


## M13-T6 실제 작업으로 확인하고 릴리스

- 시작일: 2026-12-17
- 완료일: 2026-12-17
- 근거 문서: [기록 명령 설계](../semantic/design/Records.md#8-작업-나누기)
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 0.6.6으로 초기화한 새 프로젝트를 지금 코드로 갱신해 편집 뒤 검사 hook과 기록 명령이 동작하는지 확인한다.
- 버전을 0.7.0으로 올리고 README에 기록 명령을 적은 뒤 PR을 연다. 병합과 릴리스는 사용자에게 묻는다.

### 진행 기록
- 2026-12-17: 작업을 시작했다.
- 2026-12-17: v0.6.6으로 초기화한 새 프로젝트를 지금 코드로 갱신하니 편집 뒤 검사 hook과 바뀐 events·facts skill이 들어왔다. 그 프로젝트에서 task start, event add(사건 기록을 만들고 인덱스에 링크), fact add(사실·결정 목록을 만듦), issue add·done, task log, task show가 모두 동작했다. 이 저장소에서는 M13-T2부터 모든 기록을 명령으로 썼고, 기록 형식 오류로 검사에 막힌 일이 없었다.
- 2026-12-17: 버전을 0.7.0으로 올리고 README의 무엇을 해 주나와 명령 표에 기록 명령과 편집 뒤 검사를 적었다.
- 2026-12-17: 완료 절차의 `facts` 절차: 다시 쓸 새 결정이 없어 올리지 않았다.

### 결정 사항
- 없음

### 변경 파일
- `README.md`, `pyproject.toml`, `uv.lock`

### 결과
- M13의 기록 명령과 가벼운 규칙이 실제 프로젝트에서 동작함을 확인했고, 0.7.0을 낼 준비가 됐다.

### 검증
- `projinit check` 통과.


## M13-T5 검사 실패 메시지에 고치는 법과 Claude에게 맡기는 말 넣기, 빠른 검사를 편집 직후로

- 시작일: 2026-12-17
- 완료일: 2026-12-17
- 근거 문서: [v1.0 비전 초안 5.1절](../semantic/vision/VisionV1.md#51-강제되는-일하는-방식)
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 검사 실패 요약에 검사기마다 고치는 법과, 사람이 Claude에게 맡기는 말을 넣는다.
- 문서를 고친 직후 빠른 검사(문서 링크, 작업 관리)를 돌려 실패를 바로 알려 주는 Claude Code PostToolUse hook을 더하고, 강제 장치 검사기가 그 hook을 확인한다.

### 진행 기록
- 2026-12-17: 작업을 시작했다.
- 2026-12-17: 검사 실패 요약에 검사기마다 고치는 법(FIX_HINTS)과, 사람이 Claude에게 맡기는 말을 넣었다. 문서(.md)를 편집한 직후 문서 링크·작업 관리 검사만 돌려 실패를 Claude에게 알리는 PostToolUse hook(check --hook post-edit)을 더하고, 강제 장치 검사기가 그 hook을 확인한다. 테스트 4개를 더했다.
- 2026-12-17: 더한 설명 때문에 공통 규칙 문서가 크기 예산을 444바이트 넘었고, 예산 테스트가 이를 잡았다. 검증 도구의 다른 설명을 줄여 예산 안으로 맞췄다.
- 2026-12-17: 완료 절차의 `facts` 절차: 다시 쓸 새 결정이 없어 올리지 않았다. 동작은 검증 도구 8·9절에 있다.

### 결정 사항
- 편집 뒤 검사는 문서만 대상으로 하고 문서 링크·작업 관리 검사만 돌린다. 코드는 문서 우선 단계에서 포인터 검사가 일부러 실패하는 일이 잦고, 모든 검사를 편집마다 돌리면 느리기 때문이다. Codex의 편집 뒤 검사는 두 에이전트를 맞추는 M15에서 한다.

### 변경 파일
- `.claude/settings.json`, `knowledge/procedural/TaskRule.md`, `knowledge/procedural/VerificationTools.md`, `knowledge/semantic/design/Checkers.md`, `src/projinit/check_hooks.py`, `src/projinit/run_checks.py`, `src/projinit/templates/.claude/settings.json`, `src/projinit/templates/knowledge/procedural/TaskRule.md`, `src/projinit/templates/knowledge/procedural/VerificationTools.md`, `tests/unit/test_check_hooks.py`, `tests/unit/test_run_checks.py`

### 결과
- 검사 실패에 고치는 법이 함께 나오고, 문서를 고친 직후 링크와 기록 형식 오류를 바로 안다.

### 검증
- `projinit check` 통과.


## M13-T4 작은 일의 짧은 길 넓히기와 공통 규칙 문서 줄이기, 크기 예산 검사

- 시작일: 2026-12-17
- 완료일: 2026-12-17
- 근거 문서: [v1.0 비전 초안 5.1절](../semantic/vision/VisionV1.md#51-강제되는-일하는-방식)
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 경량 이슈의 조건을 넓힌다: 문서가 정한 동작대로 코드를 되돌리는 결함 수정도 경량으로 처리한다.
- 명령이 하게 된 절차의 손 설명을 줄여 공통 규칙 문서를 v0.6.6보다 작게 한다.
- 공통 규칙 문서의 크기 예산을 상수로 두고 테스트로 검사한다.

### 진행 기록
- 2026-12-17: 작업을 시작했다.
- 2026-12-17: 경량 이슈의 조건에 '설계 문서에 적힌 동작대로 코드를 되돌리는 결함 수정'을 더했다. 기록 명령이 하게 된 손 절차(4.4, 4.7, 4.14, 4.15)와 4.1, 4.8~4.13, 4.16의 중복 설명, 팀 규칙 2.1, 검증 도구 19절을 줄였다. 공통 규칙 템플릿은 M13-T3 뒤 158,849바이트에서 153,104바이트로 줄어 v0.6.6(153,113바이트)과 거의 같다. 새 기록 명령 설명을 더하고도 늘지 않은 것이지, 크게 줄인 것은 아니다.
- 2026-12-17: 템플릿 설계 11절에 규칙 문서 크기 예산을 적고, RULE_DOCS_BUDGET(153,113바이트)과 템플릿 합계가 예산 이하인지 보는 테스트를 더했다.
- 2026-12-17: 완료 절차의 `facts` 절차: 다시 쓸 새 결정이 없어 올리지 않았다. 예산은 템플릿 설계 11절에 있다.

### 결정 사항
- 크기 예산의 첫 값은 v0.6.6 합계로 한다. 지금보다 늘지 않게 막는 것이 먼저이고, 크게 줄이는 일은 도움말(M20)에서 설명을 도움말로 옮길 때와 언어 분리(M21) 때 다시 본다.

### 변경 파일
- `knowledge/procedural/TaskRule.md`, `knowledge/procedural/TeamRule.md`, `knowledge/procedural/VerificationTools.md`, `knowledge/semantic/design/Templates.md`, `src/projinit/template.py`, `src/projinit/templates/knowledge/procedural/TaskRule.md`, `src/projinit/templates/knowledge/procedural/TeamRule.md`, `src/projinit/templates/knowledge/procedural/VerificationTools.md`, `tests/unit/test_template.py`

### 결과
- 판단이 필요 없는 결함 수정도 경량 이슈로 처리하고, 공통 규칙 문서는 크기 예산 테스트로 더 늘지 않는다.

### 검증
- `projinit check` 통과.


## M13-T3 사건·사실·이슈 명령과 skill이 명령을 쓰게 바꾸기

- 시작일: 2026-12-17
- 완료일: 2026-12-17
- 근거 문서: [기록 명령 설계](../semantic/design/Records.md#33-이슈-projinit-issue)
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- issue add·done, event add, fact add·replace, run start·stop·resume·end를 records.py에 더하고 projinit issue, event, fact, run으로 연결한다.
- 작업 관리 규칙(4.6, 4.11, 4.14, 4.15)과 검증 도구 19절에 명령을 적고, events·facts skill이 명령을 쓰게 바꾼다.
- task done이 고른 변경 파일에 작업과 상관없는 작업 트리 변경이 들어가지 않게, 스테이징한 것이 있으면 그것만 쓴다.

### 진행 기록
- 2026-12-17: 작업을 시작했다.
- 2026-12-17: 작업 관리 규칙(4.6, 4.11, 4.14, 4.15), 검증 도구 19절, events·facts skill에 명령을 적고, 검사기 설계 25절에 issue_add, issue_done, event_add, fact_add, fact_replace, run_command, command_main을 적어 목업을 두었다.
- 2026-12-17: Codex용 events·facts skill 본문도 Claude Code와 같게 맞췄다.
- 2026-12-17: records.py에 issue add·done, event add, fact add·replace, run start·stop·resume·end를 구현하고 projinit issue, event, fact, run으로 연결했다. 사건 기록이 없으면 만들고 인덱스에 링크하며, 사실·결정 목록과 자율 실행 기록도 없으면 만든다. task done의 변경 파일은 스테이징한 것이 있으면 그것만 쓴다. 테스트 6개를 더했다.
- 2026-12-17: 완료 절차의 `facts` 절차: 다시 쓸 새 결정이 없어 올리지 않았다. 명령은 검증 도구 19절에 있다.

### 결정 사항
- 없음

### 변경 파일
- `.claude/skills/events/SKILL.md`, `.claude/skills/facts/SKILL.md`, `knowledge/procedural/TaskRule.md`, `knowledge/procedural/VerificationTools.md`, `knowledge/semantic/design/Checkers.md`, `src/projinit/cli.py`, `src/projinit/records.py`, `src/projinit/templates/.agents/skills/events/SKILL.md`, `src/projinit/templates/.agents/skills/facts/SKILL.md`, `src/projinit/templates/.claude/skills/events/SKILL.md`, `src/projinit/templates/.claude/skills/facts/SKILL.md`, `src/projinit/templates/knowledge/procedural/TaskRule.md`, `src/projinit/templates/knowledge/procedural/VerificationTools.md`, `tests/unit/test_records.py`

### 결과
- 이슈, 사건, 사실, 자율 실행 기록도 명령으로 쓴다. events·facts skill은 판단만 하고 쓰는 일은 명령에 맡긴다.

### 검증
- `projinit check` 통과.


## M13-T2 작업 기록 명령

- 시작일: 2026-12-17
- 완료일: 2026-12-17
- 근거 문서: [기록 명령 설계](../semantic/design/Records.md#31-작업-projinit-task)
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- `task start|log|decide|files|done|cancel|show`를 `records.py`로 구현하고 `projinit task`로 연결한다.
- 자리표시 줄을 기록 보존 검사에서 빼고, `check_tasks`의 검사를 `collect_problems`로 꺼내 명령이 쓰기 전후에 쓴다.
- 작업 관리 규칙과 검증 도구에 명령을 적는다.

### 진행 기록
- 2026-12-17: 작업 관리 규칙(4.1, 4.2, 4.3, 4.4의 명령, 4.5와 6.5의 자리표시 줄), 검증 도구 19절 기록 명령, 검사기 설계 25절을 적고 `records.py` 목업을 두었다. `check_tasks`의 `main`에서 검사를 `collect_problems`로 꺼냈다.
- 2026-12-17: records.py에 task start, log, decide, files, done, cancel, show를 구현하고 projinit task로 연결했다. 명령은 쓰기 전과 뒤에 collect_problems를 돌려, 뒤에서 문제가 생기면 쓴 파일을 되돌린다. 기록 보존 검사는 자리표시 줄을 비교하지 않는다. 시작, 덧붙이기와 자리표시 줄, 완료 이관·연결 이슈·보관, 취소, 되돌리기, JSON, git의 변경 파일을 확인하는 테스트 16개를 더했다.
- 2026-12-17: 이 작업의 진행 기록, 결정 사항, 완료를 새 명령으로 적었다.
- 2026-12-17: 완료 절차의 `facts` 절차: 다시 쓸 새 결정이 없어 올리지 않았다. 명령의 동작은 기록 명령 설계와 검증 도구 19절에 있다.

### 결정 사항
- 명령이 Done.md 전체를 다시 쓸 때 기록 사이 빈 줄을 두 줄로 맞춘다. 보존 검사는 빈 줄을 보지 않고, 기록 안의 내용은 그대로라서다.

### 변경 파일
- `knowledge/procedural/TaskRule.md`, `knowledge/procedural/VerificationTools.md`, `knowledge/semantic/design/Checkers.md`, `src/projinit/check_tasks.py`, `src/projinit/cli.py`, `src/projinit/records.py`, `src/projinit/templates/knowledge/procedural/TaskRule.md`, `src/projinit/templates/knowledge/procedural/VerificationTools.md`, `tests/unit/test_records.py`

### 결과
- 작업 기록을 projinit task 명령으로 시작, 기록, 완료, 취소, 보관할 수 있다. 자리표시 줄은 내용이 생기면 지울 수 있다.

### 검증
- `projinit check` 통과.


## M13-T1 기록 명령 설계

- 시작일: 2026-12-16
- 완료일: 2026-12-17
- 근거 문서: [기록 명령 설계](../semantic/design/Records.md)
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 작업 시작·완료, 이슈, 사건, 사실, 자율 실행 기록을 쓰는 명령과 `--json` 출력, 손 편집과 검사의 관계, 자리표시 줄 처리를 설계한다.
- 명령 이름과 출력은 1.0 호환성 약속의 대상인 공개 인터페이스라 미루지 않고 사용자에게 확인받는다.

### 진행 기록
- 2026-12-16: 사용자가 M13 진행을 맡겼다. 자율 실행 범위를 M13-T1 ~ M13으로 적었다.
- 2026-12-16: 작업 관리 규칙의 흐름과 형식, `check_tasks`·`events`·`facts`의 해석 함수, 지금의 `events` skill을 읽었다. M12에서 손 기록으로 막힌 두 경우(사건 번호, 이관 때 빠진 자리표시 줄)를 설계의 근거로 삼았다.
- 2026-12-16: 기록 명령 설계 문서를 썼다. 명령은 `task`(start, log, decide, files, done, cancel, show), `issue`(add, done), `event add`, `fact`(add, replace), `run`(start, stop, resume, end)으로 묶고, 모두 `--json`과 종료 코드 0·1·2를 쓴다. 자리표시 줄은 보존 검사에서 빼고 명령이 지운다.
- 2026-12-16: 설계를 사용자에게 확인받으려고 자율 실행을 멈췄다.
- 2026-12-17: 사용자가 설계를 그대로 확정했다(E39). 자율 실행을 다시 진행으로 바꿨다.
- 2026-12-17: 완료 절차의 `facts` 절차: 다시 쓸 새 결정이 없어 올리지 않았다. 설계는 기록 명령 설계 문서가 정본이다.

### 결정 사항
- 기록 명령의 이름, 묶음, 출력, 종료 코드, 자리표시 줄 규칙을 설계 문서대로 한다(사용자 결정, E39).

### 변경 파일
- `knowledge/semantic/design/Records.md`, `knowledge/index.md`, `knowledge/episodic/Events-M13.md`, `knowledge/episodic/AutonomousRunLog.md`

### 결과
- 기록 명령의 공개 인터페이스가 정해졌다.

### 검증
- `uv run projinit check` 통과.
