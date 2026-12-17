# 완료 보관 M16 추적과 어긋남, 기억 점검

이 문서는 닫힌 마일스톤 M16의 완료 기록을 보관한다. 기록 형식은 [작업 관리 규칙](../procedural/TaskRule.md#5-기록-형식)을 따르며, 아직 닫히지 않은 마일스톤의 기록은 [완료](Done.md)에 있다.


## M16-T6 `memory search` 회수율 평가와 `recall` skill 다듬기, 릴리스

- 시작일: 2026-12-17
- 완료일: 2026-12-17
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-17: 작업을 시작했다.
- 2026-12-17: 이 저장소의 지식 저장소로 실제 질문 30개와 답 ID를 `tests/fixtures/recall/questions.json`에 두고 recall@5를 쟀다. 처음 27/30(0.90), 조사·어미 떼기(`korean_stem`) 뒤 28/30, 후보를 넓혀 사실·사건 단위에 2.0배 가산점을 준 뒤 29/30(0.97). 1.5배는 효과가 없었다. 남은 하나는 동사 어미라 그대로 둔다.
- 2026-12-17: `recall` skill에 점검 단계(대체된 결정은 대체한 항목을 쓰고, 문서와 결정이 어긋나 보이면 사용자에게 알림)와 검색이 찾지 못하는 말의 안내를 더했다. 버전을 0.10.0(플러그인 매니페스트 포함)으로 올리고 README에 `projinit trace`와 다시 볼 문서 절을 적었다. 태그와 릴리스는 사용자 요청 뒤에 만든다.
- 2026-12-17: 완료 절차의 `facts` 절차: 올리지 않음: 바뀐 동작은 추적과 어긋남 설계 7절에 있다
- 2026-12-17: 완료 절차의 정본 병합: 검사기 설계 18절(search), 추적과 어긋남 설계 7절(잰 값), recall skill, README에 반영했다

### 결정 사항
- 회수율 테스트의 하한은 지금 값이 아니라 처음 값(27)으로 둔다. 기록이 늘면 순위가 바뀌어 테스트가 흔들리기 때문이다(리드 판단).

### 변경 파일
- `.claude/skills/recall/SKILL.md`, `.projinit/base/.claude/skills/recall/SKILL.md`, `README.md`, `knowledge/semantic/design/Checkers.md`, `knowledge/semantic/design/Trace.md`, `plugins/projinit/.claude-plugin/plugin.json`, `plugins/projinit/plugin.json`, `pyproject.toml`, `src/projinit/memory.py`, `src/projinit/templates/skills/recall/SKILL.md`, `tests/fixtures/recall/questions.json`, `tests/unit/test_recall.py`, `uv.lock`

### 결과
- memory search의 회수율을 실제 질문 30개로 재 0.90에서 0.97로 올리고, recall skill에 점검 단계를 더했으며, 0.10.0으로 올렸다.

### 검증
- `projinit check` 통과.


## M16-T5 semantic lint(대체된 결정 인용, 근거 문자열)와 완료 절차의 정본 병합 단계

- 시작일: 2026-12-17
- 완료일: 2026-12-17
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-17: 작업을 시작했다.
- 2026-12-17: 구현했다: `facts.check_fact_citations`(설계·규칙 문서의 대체된 결정 인용, 작업 관리 검사에 연결), `task done --canon`과 진행 기록의 정본 병합 줄, 작업 관리 규칙 4.3절의 6단계와 6.11절의 규칙, 검증 도구 19절.
- 2026-12-17: 한국어 조사가 ID에 붙으면(`S2대로`) 파이썬 `\w`가 한글을 글자로 보아 인용을 놓치는 것을 테스트로 찾아, ID 경계를 ASCII 글자로만 보게 고쳤다.
- 2026-12-17: 완료 절차의 `facts` 절차: 올리지 않음: R8이 사용자 검토 전이다
- 2026-12-17: 완료 절차의 정본 병합: 추적과 어긋남 설계 6절, 검사기 설계 6.2·25절, 기록 명령 설계, 작업 관리 규칙 4.3·6.11절에 반영했다

### 결정 사항
- 없는 근거 ID 검사는 하지 않는다. `S3`(AWS), `R4`(FHIR)처럼 다른 뜻의 글과 겹쳐 오탐이 크기 때문이다(리드 판단).
- 규칙 문서 크기 예산을 155,203바이트로 올린다. 정본 병합 단계와 대체된 결정 인용 규칙은 새 규칙이다(리드 판단).
- 정본 병합 줄은 `--canon`을 필수로 받아 남긴다(R8 잠정 결정).

### 변경 파일
- `.projinit/base/knowledge/procedural/TaskRule.md`, `.projinit/base/knowledge/procedural/VerificationTools.md`, `knowledge/procedural/TaskRule.md`, `knowledge/procedural/VerificationTools.md`, `knowledge/semantic/design/Checkers.md`, `knowledge/semantic/design/Records.md`, `knowledge/semantic/design/Templates.md`, `knowledge/semantic/design/Trace.md`, `src/projinit/check_tasks.py`, `src/projinit/facts.py`, `src/projinit/records.py`, `src/projinit/template.py`, `src/projinit/templates/knowledge/procedural/TaskRule.md`, `src/projinit/templates/knowledge/procedural/VerificationTools.md`, `tests/unit/test_facts.py`, `tests/unit/test_records.py`

### 결과
- 설계·규칙 문서가 대체된 결정을 인용하면 검사가 잡고, 완료 절차에 정본 병합 단계를 두어 task done이 그 줄을 요구한다.
- 다시 볼 문서 절: knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ src/projinit/check_tasks.py#collect_problems: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Templates.md#11-규칙-문서-크기-예산 ↔ src/projinit/template.py#RULE_DOCS_BUDGET: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다

### 검증
- `projinit check` 통과.


## M16-T4 `projinit trace` 질의와 JSON 내보내기

- 시작일: 2026-12-17
- 완료일: 2026-12-17
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-17: 작업을 시작했다.
- 2026-12-17: 구현했다: `trace.query`, `pair_json`, `main`과 `projinit trace` 하위 명령(대상 질의, `--all --json`, `--suspects [--base]`), 검증 도구 1절의 명령 줄. 규칙 문서 예산에 맞추려고 hook 명령 줄 둘을 합쳤다. 검사기 설계 1절의 "하위 명령은 일곱"이 오래전부터 틀려 있어 함께 고쳤다.
- 2026-12-17: 완료 절차의 `facts` 절차: 올리지 않음: 바뀐 동작은 추적과 어긋남 설계 5절에 있다

### 결정 사항
- 없음

### 변경 파일
- `.projinit/base/knowledge/procedural/VerificationTools.md`, `knowledge/procedural/VerificationTools.md`, `knowledge/semantic/design/Checkers.md`, `knowledge/semantic/design/Trace.md`, `src/projinit/cli.py`, `src/projinit/templates/knowledge/procedural/VerificationTools.md`, `src/projinit/trace.py`, `tests/unit/test_trace.py`

### 결과
- projinit trace로 심볼·문서 절의 포인터를 묻고, 모든 쌍을 JSON으로 내보내고, 의심 포인터를 볼 수 있다.
- 다시 볼 문서 절: knowledge/semantic/design/Checkers.md#1-실행-방법 ↔ src/projinit/cli.py#main: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다

### 검증
- `projinit check` 통과.


## M16-T3 바뀐 심볼에 이어진 문서 절을 작업 마무리에 제시

- 시작일: 2026-12-17
- 완료일: 2026-12-17
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-17: 작업을 시작했다.
- 2026-12-17: 구현했다: `records.work_base`(작업 시작 커밋, `changed_files`에서 떼어 냄)와 `review_sections`, `task done`의 `- 다시 볼 문서 절:` 결과 줄과 출력 안내. 의심 포인터 계산을 흉내 낸 테스트를 더했다.
- 2026-12-17: 완료 절차의 `facts` 절차: 올리지 않음: 바뀐 동작은 추적과 어긋남 설계 4절에 있다

### 결정 사항
- 없음

### 변경 파일
- `knowledge/semantic/design/Checkers.md`, `src/projinit/records.py`, `tests/unit/test_records.py`

### 결과
- 작업을 완료할 때 그 작업이 한쪽만 바꾼 포인터를 다시 볼 문서 절로 완료 기록과 출력에 알린다.
- 다시 볼 문서 절: knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ src/projinit/records.py#changed_files: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ src/projinit/records.py#task_done: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ tests/unit/test_records.py#CommandsTest: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ tests/unit/test_records.py#PlaceholderPreservationTest: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다

### 검증
- `projinit check` 통과.


## M16-T2 포인터 내용 지문과 의심 포인터 보고

- 시작일: 2026-12-17
- 완료일: 2026-12-17
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-17: 작업을 시작했다.
- 2026-12-17: 구현했다: 언어 모듈 `Definition`의 끝 줄(`end`), `trace.py`의 포인터 쌍(두 방향 합치기), 절과 심볼 본문 범위, 비교용 정규화, 기준 커밋과 비교한 의심 포인터. 모듈 쌍은 빼고, 문서 쪽은 그 심볼을 링크하는 줄만 본다.
- 2026-12-17: 이 저장소로 재 보니 M15 전체 범위에서 처음 109개였던 의심이 문서 쪽을 링크 줄로 좁히자 38개가 되었다. 그중 하나로 M15에서 진입 문서 기본값을 `AGENTS.md`로 바꾸고 검사기 설계의 `Config` 설명은 고치지 않은 것을 찾아 고쳤다.
- 2026-12-17: 완료 절차의 `facts` 절차: 올리지 않음: R7이 사용자 검토 전이다

### 결정 사항
- 모듈을 가리키는 쌍은 의심에서 뺀다. 파일 어디가 바뀌어도 바뀌어 알림만 늘기 때문이다(리드 판단).

### 변경 파일
- `knowledge/semantic/design/Checkers.md`, `knowledge/semantic/design/Trace.md`, `src/projinit/languages.py`, `src/projinit/trace.py`, `tests/unit/test_trace.py`

### 결과
- 문서 절과 심볼의 포인터 쌍을 만들고, 기준 커밋과 비교해 한쪽만 바뀐 의심 포인터를 계산한다.

### 검증
- `projinit check` 통과.


## M16-T1 설계: 포인터 내용 지문과 의심 포인터, diff에서 문서 절 계산, 포인터 질의와 JSON, semantic lint, 정본 병합 단계

- 시작일: 2026-12-17
- 완료일: 2026-12-17
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-17: 작업을 시작했다.
- 2026-12-17: 지금의 포인터 검사·기억 검색을 살피고 추적과 어긋남, 기억 점검 설계를 썼다. 지문을 저장하는 대신 git 비교로 의심 포인터를 알리는 방식(R7)과 정본 병합 줄 필수(R8)를 잠정 결정으로 검토 대기 목록에 남겼다.
- 2026-12-17: 설계를 쓰며 사실·결정 목록의 S8이 R5(E52)로 바뀐 플러그인 범위를 반영하지 않은 것을 찾아 S12로 대체했다. M15 완료 때 사실·결정 목록 절차가 놓친 것이다.
- 2026-12-17: 완료 절차의 `facts` 절차: S12: S8을 대체해 플러그인 범위(R5)를 반영했다

### 결정 사항
- 의심 포인터는 막지 않고 알린다. 본문을 바꿔도 문서가 그대로 맞는 경우가 흔하기 때문이다(R7 잠정 결정).

### 변경 파일
- `knowledge/index.md`, `knowledge/prospective/ReviewQueue.md`, `knowledge/semantic/design/Trace.md`

### 결과
- 포인터 쌍과 의심 포인터, 다시 볼 문서 절, projinit trace, semantic lint, 정본 병합 단계, 기억 회수율 평가를 설계했다.

### 검증
- `projinit check` 통과.
