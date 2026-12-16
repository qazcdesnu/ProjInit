# 완료

이 문서는 끝난 작업의 상세 기록이다. 최신 기록이 맨 위에 온다. 기록 형식은 [작업 관리 규칙](../procedural/TaskRule.md#5-기록-형식)을 따르며, 할 일 목록은 [로드맵](../prospective/Roadmap.md)과 [이슈](../prospective/Issue.md)에 있다. 닫힌 마일스톤의 기록은 [작업 관리 규칙](../procedural/TaskRule.md#47-완료-기록-보관)에 따라 보관 문서로 옮긴다. 보관 문서: [M0 규칙 체계 정비](Done-M0.md), [M1 검사기 패키지](Done-M1.md), [M2 초기화](Done-M2.md), [M3 갱신](Done-M3.md), [M4 첫 적용](Done-M4.md), [M5 갱신](Done-M5.md), [M6 자료 폴더](Done-M6.md), [M7 테스트 체계](Done-M7.md), [M8 Codex 지원](Done-M8.md), [M9 리드·작업자 팀](Done-M9.md), [M10 긴 자율 작업](Done-M10.md), [M11 장기 메모리](Done-M11.md). 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.


## M12-T2 유사 프로젝트 조사

- 시작일: 2026-12-16
- 완료일: 2026-12-16
- 근거 문서: [v1.0 비전 조사](../semantic/vision/Survey.md#2-범주와-선정-기준)
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 일곱 범주의 오픈소스를 조사 설계의 선정 기준과 비교 축으로 범주별 조사 문서에 정리하고, 범주를 가로지르는 요약을 조사 문서 6절에 쓴다.

### 진행 기록
- 2026-12-16: 범주끼리 기대지 않으므로 범주마다 조사 서브에이전트 하나를 띄워 함께 조사한다. 각 서브에이전트는 자기 범주 문서 하나만 쓴다.
- 2026-12-16: 일곱 서브에이전트가 모두 끝났다. 프로젝트 73개를 보고 21개를 깊게 봤다. 각자 자기 범주 문서만 썼고, 한 서브에이전트가 지시와 달리 읽기 전용 `git status`를 한 번 실행했다고 보고했다(쓰기 없음). 확인하지 못한 점은 범주 문서마다 `확인 못 함`과 `추정`으로 표시되어 있다.
- 2026-12-16: 범주 요약을 읽고 범주를 가로지르는 요약(결정적 강제는 드묾, 내용의 어긋남은 아무도 못 잡음, 원본 하나 출력 여럿, 해시 매니페스트와 이전, 제안과 반영을 나눈 자기개선, 측정 없음)을 조사 문서 6절에 적었다.
- 2026-12-16: 완료 절차의 `facts` 절차: 다시 쓸 새 결정이 없어 올리지 않았다. 조사 결과는 조사 문서에 있다.

### 결정 사항
- 아직 없음
- 리드는 서브에이전트가 쓴 범주 문서의 개별 주장을 다시 확인하지 않았다. 출처 URL과 표시를 남기게 하고, 비전 결정에 직접 쓰이는 주장만 비교 분석에서 다시 확인한다.

### 변경 파일
- 아직 없음
- `knowledge/semantic/vision/survey/`(범주 문서 일곱 개), `knowledge/semantic/vision/Survey.md`

### 결과
- 아직 없음
- 일곱 범주 73개 프로젝트의 조사와 범주를 가로지르는 요약이 생겼다.

### 검증
- 아직 없음
- `uv run projinit check` 통과.


## M12-T3 ProjInit 자기 진단

- 시작일: 2026-12-16
- 완료일: 2026-12-16
- 근거 문서: [v1.0 비전 조사](../semantic/vision/Survey.md#4-결과-문서)
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- ProjInit의 지금 기능과 실제 사용 기록(다른 프로젝트의 사용 분석, 갱신에서 나온 이슈, 자기 적용)에서 드러난 강점과 약점을 조사의 비교 축으로 자기 진단 문서에 정리한다.

### 진행 기록
- 2026-12-16: 조사와 기대지 않으므로 조사와 함께 시작했다.
- 2026-12-16: 제품 규모, 이슈 52개, 다른 프로젝트의 사용 기록(I46~I51), 팀과 혼자 비교 실험, 이 저장소에서 부딪친 문제를 근거로 비교 축별 상태, 약점(무게, 갱신, 팀, 범위), 강점, 비교 분석에 가져갈 질문 일곱 가지를 자기 진단 문서에 적었다.
- 2026-12-16: 완료 절차의 `facts` 절차: 다시 쓸 새 결정이 없어 올리지 않았다. 진단 결과는 자기 진단 문서에 있다.

### 결정 사항
- 약점은 무게, 갱신, 팀, 범위의 넷으로 묶는다. 비교 분석에서 다른 프로젝트의 해법과 맞대기 쉽게 하기 위해서다.

### 변경 파일
- `knowledge/semantic/vision/SelfAssessment.md`, `knowledge/semantic/vision/Survey.md`

### 결과
- ProjInit v0.6.6의 강점과 약점이 비교 축으로 정리되었다.

### 검증
- `uv run projinit check` 통과.


## M12-T1 v1.0 비전 조사 설계

- 시작일: 2026-12-16
- 완료일: 2026-12-16
- 근거 문서: [v1.0 비전 조사](../semantic/vision/Survey.md)
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 조사 질문, 비교할 오픈소스의 범주와 선정 기준, 비교 축, 결과 문서 구조, 조사 방법을 정한다.

### 진행 기록
- 2026-12-16: 사용자가 ProjInit과 공통점이 있는 오픈소스를 모두 모아 v1.0 비전을 설계하는 마일스톤 하나를 요청했다(E35). 로드맵에 M12를 만들고, 작업 방식(`milestone`, `batch`)에 따라 M12-T1 ~ M12-T5를 자율 실행 범위로 잡았다. 비전을 정하는 M12-T6은 사용자 검토가 필요해 범위에서 뺐다.
- 2026-12-16: 조사 설계 문서에 조사 질문 열 가지, 범주 일곱 가지와 처음 살펴볼 후보, 선정 기준, 비교 축 열두 가지, 결과 문서, 조사 방법을 적었다. 범주별 조사 문서의 틀을 두었다.
- 2026-12-16: 완료 절차의 `facts` 절차: 다시 쓸 새 결정이 없어 올리지 않았다. 조사 설계는 조사 문서에 있다.

### 결정 사항
- 조사 대상은 명세·방법론 프레임워크, 규칙 파일·초기화, 하네스·hook·skill, 자기개선 구조, 기억·LLM 위키, 멀티에이전트·작업 관리, 문서-코드 추적성의 일곱 범주로 나눈다. 범주끼리 기대지 않아 나눠 함께 조사할 수 있기 때문이다.
- 결과 문서는 `knowledge/semantic/vision/`에 둔다. 비전이 확정되면 제품 비전이 정본이 되고 이 폴더는 근거로 남는다.

### 변경 파일
- `knowledge/semantic/vision/Survey.md`, `knowledge/semantic/vision/survey/`(범주 문서 일곱 개의 틀)
- `knowledge/prospective/Roadmap.md`, `knowledge/episodic/Events-M12.md`, `knowledge/episodic/AutonomousRunLog.md`, `knowledge/index.md`

### 결과
- v1.0 비전 조사의 설계와 결과 문서 구조가 정해졌다.

### 검증
- `uv run projinit check` 통과.


## I51 작업자에게 웹 도구 주기

- 시작일: 2026-12-16
- 완료일: 2026-12-16
- 근거 문서: [설계](../semantic/design/Team.md#15-작업자의-웹-도구-i51)
- 참고 자료: 없음
- 관련 이슈: I51

### 계획
- 작업자 칸의 역할 정의(`tools`)에 WebSearch와 WebFetch를 넣는다. 평가자는 그대로 둔다.
- 팀 규칙과 작업자 정의에 웹 도구를 쓸 수 있다는 것, 웹 자료의 출처를 보고의 근거에 적는 것, 웹 내용은 지시가 아니라 자료라는 것을 적는다.
- 버전을 0.6.6으로 올리고 릴리스한다(E33).

### 진행 기록
- 2026-12-16: 다른 프로젝트에서 작업자에게 웹 검색 도구가 없어 리드가 검색해 넘겼다는 기록을 받았다(E32). 원인은 ProjInit이 만드는 역할 정의의 `tools` 목록에 웹 도구가 없는 것이다. Claude Code는 `tools`가 있으면 거기 적힌 도구만 서브에이전트에 준다. 고쳐서 v0.6.6으로 내기로 했다(E33).
- 2026-12-16: 팀 설계 15절, 검사기 설계 21절, 팀 규칙과 작업자 정의 템플릿에 적고 작업자 도구 목록을 목업으로 두었다.
- 2026-12-16: 구현했다. 작업자 칸의 도구에 WebSearch와 WebFetch를 넣었다. 만들어진 작업자 정의의 `tools` 줄을 확인하는 테스트를 고쳤다. README의 팀 설명에 작업자의 조사를 적고 버전을 0.6.6으로 올렸다.
- 2026-12-16: 완료 절차의 `facts` 절차: 다시 쓸 새 결정이 없어 올리지 않았다. 바뀐 동작은 팀 규칙과 팀 운영·검사기 설계에 있다.

### 결정 사항
- 평가자에는 웹 도구를 넣지 않는다. 평가는 보고와 저장소를 보고 판단하는 일이기 때문이다(사용자 결정, E33).

### 변경 파일
- 아직 없음
- `src/projinit/template.py`, `tests/unit/test_guard.py`
- `src/projinit/templates/knowledge/procedural/TeamRule.md`, `src/projinit/templates/team/worker.md`, 공통 파일, `knowledge/semantic/design/Team.md`, `knowledge/semantic/design/Checkers.md`, `README.md`, `pyproject.toml`, `uv.lock`

### 결과
- 작업자가 웹 검색과 웹 페이지 읽기로 조사 작업을 직접 한다. 버전 0.6.6.

### 검증
- `uv run projinit check` 통과(모든 검사와 테스트).


## I50 갱신할 때 인덱스에 빠진 문서 알리기

- 시작일: 2026-12-16
- 완료일: 2026-12-16
- 근거 문서: [설계](../semantic/design/Templates.md#10-갱신-명령)
- 참고 자료: 없음
- 관련 이슈: I50

### 계획
- `upgrade`가 끝날 때 템플릿 인덱스에 링크가 있는데 프로젝트 인덱스에 없는 문서의 줄을 알려 준다. 인덱스는 고치지 않는다.

### 진행 기록
- 2026-12-16: 다른 프로젝트를 v0.6.4로 올리다 나온 문제 넷(I47~I50)을 받았다(E30). 고쳐서 v0.6.5로 내기로 했다(E31).
- 원인: 인덱스는 프로젝트 파일이라 `upgrade`가 손대지 않고, 새 버전의 템플릿 인덱스에 생긴 줄과 비교하지도 않는다.
- 2026-12-16: 템플릿 설계 10절에 인덱스에 빠진 줄 알리기를 적고 `missing_index_lines`를 목업으로 두었다.
- 2026-12-16: 구현했다. `missing_index_lines`로 `upgrade`가 템플릿 인덱스의 줄 가운데 프로젝트 인덱스가 링크하지 않는 문서의 줄을 알리게 했다. 인덱스는 고치지 않는다. 팀 규칙과 사실·결정 목록 줄을 지운 인덱스로 확인하는 테스트를 더했다.
- 2026-12-16: 완료 절차의 `facts` 절차: 다시 쓸 새 결정이 없어 올리지 않았다. 바뀐 동작은 작업 관리 규칙, 검증 도구, 검사기·템플릿 설계에 있다.

### 결정 사항
- 인덱스는 고치지 않고 붙일 줄을 알려만 준다. 프로젝트마다 인덱스의 표와 설명을 바꿔 쓰기 때문이다(사용자 결정, E31).

### 변경 파일
- 아직 없음
- `src/projinit/upgrade.py`, `tests/unit/test_migrate.py`
- `src/projinit/templates/knowledge/procedural/`(`TaskRule.md`, `VerificationTools.md`), 공통 파일, `knowledge/semantic/design/Checkers.md`, `knowledge/semantic/design/Templates.md`, `README.md`, `pyproject.toml`, `uv.lock`

### 결과
- 갱신할 때 인덱스에 빠진 새 문서의 줄을 알려 준다. 버전 0.6.5.

### 검증
- `uv run projinit check` 통과(모든 검사와 테스트).


## I49 이관 뒤 남은 옛 문서 경로 알리기

- 시작일: 2026-12-16
- 완료일: 2026-12-16
- 근거 문서: [설계](../semantic/design/Checkers.md#17-지식-저장소-이관)
- 참고 자료: 없음
- 관련 이슈: I49

### 계획
- 이관이 설정 파일(`projinit.toml`)의 주석에 남은 옛 문서 경로를 고친다. ProjInit이 만든 문구이기 때문이다.
- `upgrade`가 이관한 뒤 git이 추적하는 텍스트 파일에서 옛 문서 경로가 남은 곳(파일과 줄)을 목록으로 알려 준다. 고치지는 않는다.

### 진행 기록
- 2026-12-16: 다른 프로젝트를 v0.6.4로 올리다 나온 문제 넷(I47~I50)을 받았다(E30). 고쳐서 v0.6.5로 내기로 했다(E31).
- 원인: 이관은 마크다운 링크와 `@doc:` 포인터만 고치고, 그 밖의 주석이나 설정에 남은 `docs/…`는 알리지도 않는다.
- 2026-12-16: 검사기 설계 17절에 설정 파일의 옛 경로 고치기와 남은 곳 알리기를 적고 `rewrite_plain_paths`, `find_old_paths`를 목업으로 두었다.
- 2026-12-16: 구현했다. `rewrite_plain_paths`로 이관이 설정 파일 주석의 옛 문서 경로를 고치고, `find_old_paths`로 `upgrade`가 이관 뒤 남은 옛 경로를 파일과 줄로 알리게 했다(50곳까지). 고칠 수 없는 기록과 기존 프로젝트·로컬 자료 폴더는 보지 않는다.
- 2026-12-16: 완료 절차의 `facts` 절차: 다시 쓸 새 결정이 없어 올리지 않았다. 바뀐 동작은 작업 관리 규칙, 검증 도구, 검사기·템플릿 설계에 있다.

### 결정 사항
- 옛 경로는 자동으로 고치지 않고 알려만 준다. 내용 해시로 버전을 가리는 파일처럼 주석만 바뀌어도 의미가 달라지는 파일이 있기 때문이다(사용자 결정, E31).

### 변경 파일
- 아직 없음
- `src/projinit/migrate.py`, `src/projinit/upgrade.py`, `tests/unit/test_migrate.py`
- `src/projinit/templates/knowledge/procedural/`(`TaskRule.md`, `VerificationTools.md`), 공통 파일, `knowledge/semantic/design/Checkers.md`, `knowledge/semantic/design/Templates.md`, `README.md`, `pyproject.toml`, `uv.lock`

### 결과
- 이관 뒤 옛 문서 경로가 남은 곳을 알려 준다. 고치지는 않는다. 설정 파일 첫 줄의 옛 경로는 고친다. 버전 0.6.5.

### 검증
- `uv run projinit check` 통과(모든 검사와 테스트).


## I48 이관 때 `reference/` 링크 고치기와 검사

- 시작일: 2026-12-16
- 완료일: 2026-12-16
- 근거 문서: [설계](../semantic/design/Checkers.md#17-지식-저장소-이관)
- 참고 자료: 없음
- 관련 이슈: I48

### 계획
- 이관이 `reference/`의 마크다운 링크도 고친다.
- 링크 검사가 `reference/` 문서에서 자료 폴더 밖(프로젝트 문서)으로 가는 링크를 본다.

### 진행 기록
- 2026-12-16: 다른 프로젝트를 v0.6.4로 올리다 나온 문제 넷(I47~I50)을 받았다(E30). 고쳐서 v0.6.5로 내기로 했다(E31).
- 원인: 이관은 옮긴 문서·진입 문서·README의 링크만 고치고, 링크 검사는 지식 저장소·진입 문서·README만 본다.
- 2026-12-16: 검증 도구 3절과 검사기 설계 3·17절에 `reference/` 링크 고치기와 검사를 적고 `find_reference_docs`를 목업으로 두었다.
- 2026-12-16: 구현했다. `find_reference_docs`를 더해 이관이 `reference/` 문서의 링크도 고치고, 링크 검사가 `reference/` 문서에서 자료 폴더 밖으로 가는 링크를 보게 했다. 고아 문서 검사에는 넣지 않았다.
- 2026-12-16: 완료 절차의 `facts` 절차: 다시 쓸 새 결정이 없어 올리지 않았다. 바뀐 동작은 작업 관리 규칙, 검증 도구, 검사기·템플릿 설계에 있다.

### 결정 사항
- `reference/` 문서의 링크는 자료 폴더 밖을 가리키는 것만 검사한다. 자료끼리의 링크는 밖에서 가져온 자료의 것일 수 있기 때문이다(리드 판단).

### 변경 파일
- 아직 없음
- `src/projinit/doclib.py`, `src/projinit/check_docs.py`, `src/projinit/migrate.py`, `tests/unit/test_check_docs.py`, `tests/unit/test_migrate.py`
- `src/projinit/templates/knowledge/procedural/`(`TaskRule.md`, `VerificationTools.md`), 공통 파일, `knowledge/semantic/design/Checkers.md`, `knowledge/semantic/design/Templates.md`, `README.md`, `pyproject.toml`, `uv.lock`

### 결과
- 이관이 `reference/` 문서의 링크를 고치고, 링크 검사가 `reference/`에서 프로젝트 문서로 가는 깨진 링크를 잡는다. 버전 0.6.5.

### 검증
- `uv run projinit check` 통과(모든 검사와 테스트).


## I47 완료·보관 기록의 다른 뜻의 `R<n>`을 검토 항목 참조로 보지 않기

- 시작일: 2026-12-16
- 완료일: 2026-12-16
- 근거 문서: [설계](../semantic/design/Checkers.md#6-작업-관리-검사기)
- 참고 자료: 없음
- 관련 이슈: I47

### 계획
- 검토 항목 참조 검사에서 완료 기록과 보관 기록 가운데 `HEAD`에 이미 있던 줄은 뺀다. 고칠 수 없는 기록의 다른 뜻의 `R<n>`(예: `FHIR R4`)이 커밋을 막지 않게 한다.
- 버전을 0.6.5로 올리고 릴리스한다(E31).

### 진행 기록
- 2026-12-16: 다른 프로젝트를 v0.6.4로 올리다 나온 문제 넷(I47~I50)을 받았다(E30). 고쳐서 v0.6.5로 내기로 했다(E31).
- 원인: 검토 항목 참조 검사가 완료·보관 기록의 모든 줄에서 문맥 없이 `R<숫자>`를 찾는다. 완료 기록은 고칠 수 없어 인라인 코드로 감쌀 수도 없다.
- 2026-12-16: 작업 관리 규칙과 검사기 설계 6절에 완료·보관 기록의 `HEAD` 줄을 검토 항목 참조 검사에서 빼는 것을 적었다.
- 2026-12-16: 구현했다. `check_references`가 문서별로 고정된 줄(`frozen`)을 받아 검토 항목 ID를 보지 않게 하고, `main`이 완료 기록과 보관 문서에 `HEAD`의 완료·보관 기록 줄을 넘기게 했다. 커밋된 완료 기록의 `FHIR R4`는 통과하고 새로 쓴 줄의 `R5`는 잡히는 테스트를 더했다.
- 2026-12-16: 완료 절차의 `facts` 절차: 다시 쓸 새 결정이 없어 올리지 않았다. 바뀐 동작은 작업 관리 규칙, 검증 도구, 검사기·템플릿 설계에 있다.

### 결정 사항
- 네 문제를 고쳐 v0.6.5로 낸다(사용자 결정, E31).
- 작업 ID 참조는 지금처럼 모든 줄에서 본다. 제보된 것은 검토 항목 ID뿐이고, 작업 ID(`M1-T1`, `I3`)는 다른 뜻의 글과 겹치기 어렵기 때문이다(리드 판단).

### 변경 파일
- 아직 없음
- `src/projinit/check_tasks.py`, `tests/unit/test_check_tasks.py`
- `src/projinit/templates/knowledge/procedural/`(`TaskRule.md`, `VerificationTools.md`), 공통 파일, `knowledge/semantic/design/Checkers.md`, `knowledge/semantic/design/Templates.md`, `README.md`, `pyproject.toml`, `uv.lock`

### 결과
- 완료·보관 기록에서 `HEAD`에 있던 줄은 검토 항목 참조 검사를 받지 않는다. 고칠 수 없는 기록의 다른 뜻의 `R<n>`이 커밋을 막지 않는다. 버전 0.6.5.

### 검증
- `uv run projinit check` 통과(모든 검사와 테스트).


## I46 팀 실제 사용 기록에서 드러난 리드 쪽 문제 막기

- 시작일: 2026-12-16
- 완료일: 2026-12-16
- 근거 문서: [팀 운영 설계](../semantic/design/Team.md#14-실제-사용-기록에서-고친-것-i46)
- 참고 자료: 없음
- 관련 이슈: I46

### 계획
- 반려 기준에 `완료 조건 미달`을 더하고, 완료 조건을 덜 채운 보고는 수락 후 보완이 아니라 반려한다.
- blackboard 맡긴 일의 `범위`를 역할의 쓰는 곳 안으로 적고 고칠 파일은 예시로만 적는다. 범위 밖이 필요하면 작업자가 막힘으로 올린다.
- 팀 작업자가 일하는 중이면 pre-commit과 `check --staged`가 스테이징한 내용의 스냅숏을 검사해, 리드가 수락한 결과를 기다리지 않고 바로 커밋한다.
- 맡긴 일에 선택 필드 `평가: 간단`을 두어 작은 변경은 평가자가 바뀐 줄, 완료 조건, 검사만 본다.
- 공개 인터페이스의 예를 적고, 평가자가 보고에 잠정으로 들어간 미루지 않는 결정을 `올릴 결정`으로 리드에게 알린다.
- 마일스톤을 시작할 때 시스템 구조로 역할을 한 번에 정하고, 사용자와 이야기 중인 주제에 걸린 작업은 맡기지 않는다.
- 버전을 0.6.4로 올리고 릴리스한다(E29).

### 진행 기록
- 2026-12-16: 다른 프로젝트에서 팀을 실제로 쓴 M1 기록의 분석을 받았다(E28). 평가자 검증과 병렬화는 잘 됐고, 흔들린 곳은 역할 설계, 맡긴 범위, 맡기는 시점, 결정 미루기, 수락 후 보완, 막힌 커밋, 작은 일의 평가 비용이었다. 반려 기준에 완료 조건 미달이 없고, blackboard 범위 설명이 파일 목록을 유도하며, pre-commit이 작업 트리 전체를 봐 다른 작업자가 일하는 중에는 커밋할 수 없는 것이 ProjInit 쪽 원인이었다. 일곱 가지를 고쳐 v0.6.4로 내기로 했다(E29).
- 2026-12-16: 팀 운영 설계 6.3·6.4·7절과 새 14절, 검사기 설계 9·20·22절, 장기 메모리 설계 6절, 팀 규칙, 작업 관리 규칙 4.10·6.10, 검증 도구 9절, 평가자·작업자 정의, `team-assign`·`team-review`·`team-setup` skill을 고쳤다. 반려 기준에 `완료 조건 미달`을 더하고 `staged_snapshot`, `run_staged`를 목업으로 두었다.
- 2026-12-16: 구현했다. `staged_snapshot`(인덱스의 트리를 임시 worktree에 올림, hook의 git 환경 변수를 뺌)과 `run_staged`, `check --staged`, 작업자가 일하는 중의 pre-commit 스냅숏 검사, blackboard의 선택 필드 `평가: 간단` 검사를 더하고 테스트를 썼다. README 팀 절을 고치고 버전을 0.6.4로 올렸다.
- 2026-12-16: 이 저장소를 새로 클론해 팀을 켜고, 작업자 표시를 둔 채 고아 문서 초안을 스테이징하지 않고 README만 스테이징해 `git commit`을 하자 "스테이징한 내용을 검사한다"로 통과했고 임시 worktree가 남지 않았다. 표시를 지우고 같은 커밋을 하자 고아 문서로 막혔다. hook이 넘기는 `GIT_INDEX_FILE`이 새 테스트의 임시 저장소로 새어 실패한 것을 찾아, 테스트에서 git 환경 변수를 뺐다.
- 2026-12-16: 완료 절차의 `facts` 절차: 다시 쓸 새 결정이 없어 올리지 않았다. 고친 내용은 팀 규칙, 작업 관리 규칙, 검증 도구에 있다.

### 결정 사항
- 일곱 가지를 고쳐 v0.6.4로 낸다(사용자 결정, E29).
- 스냅숏 검사는 검사기만 돌리고 프로젝트 명령은 돌리지 않는다. 임시 작업 폴더에 가상 환경과 의존성이 없기 때문이다(리드 판단).
- 평가의 `올릴 결정`은 넣지 않아도 되는 필드로 둔다. 이전 평가자 정의로 만든 평가도 통과하게 하기 위해서다(리드 판단).
- 칸 수 경고는 더하지 않는다. 역할이 칸보다 많으면 설정 검사가 이미 오류로 알린다(리드 판단).

### 변경 파일
- `src/projinit/run_checks.py`, `src/projinit/events.py`, `src/projinit/board.py`, 테스트
- `src/projinit/templates/knowledge/procedural/`(`TeamRule.md`, `TaskRule.md`, `VerificationTools.md`), `src/projinit/templates/team/`(`evaluator.md`, `worker.md`), `src/projinit/templates/.claude/skills/`(`team-assign`, `team-review`, `team-setup`), 공통 파일
- `knowledge/semantic/design/Team.md`, `knowledge/semantic/design/Checkers.md`, `knowledge/semantic/design/Memory.md`
- `README.md`, `pyproject.toml`, `uv.lock`

### 결과
- 반려 기준에 `완료 조건 미달`이 생겨 덜 된 보고는 반려로 남는다. 맡긴 일의 범위는 역할 범위 안에서 적고, 작은 변경은 `평가: 간단`으로 가볍게 평가한다. 평가자가 사용자에게 묻지 않은 공개 인터페이스 결정을 `올릴 결정`으로 알린다. 작업자가 일하는 중에는 pre-commit이 스테이징한 내용의 스냅숏을 검사해 리드가 수락한 결과를 바로 커밋한다. 역할은 마일스톤 시작 때 정하고, 논의 중인 주제는 맡기지 않는다. 버전 0.6.4.

### 검증
- `uv run projinit check` 통과(모든 검사와 테스트).
- 새 클론에서 작업자가 일하는 중의 커밋은 스냅숏 검사로 통과하고, 표시가 없으면 작업 트리 검사로 막히는 것을 확인했다.


## I45 팀의 PR 단위와 실행 환경이 정한 브랜치

- 시작일: 2026-12-16
- 완료일: 2026-12-16
- 근거 문서: [팀 운영 설계](../semantic/design/Team.md#7-검사-커밋-브랜치)
- 참고 자료: 없음
- 관련 이슈: I45

### 계획
- 팀을 켜면 PR 단위를 마일스톤으로 하고, I44의 대표 작업 브랜치 규칙을 마일스톤 브랜치로 바꾼다.
- 설정에 실행 환경이 정한 브랜치 패턴(예: `claude/*`)을 두고, 그 브랜치는 이름 검사를 건너뛰고 PR 제목으로 작업 ID를 본다.
- Claude Code를 클라우드 환경에서 실행할 때 ProjInit의 다른 가정(git hook 설정, `gh` 로그인, `uvx` 네트워크)이 깨지는지 확인하고 함께 고친다.
- 버전을 0.6.3으로 올리고 릴리스한다(E27).

### 진행 기록
- 2026-12-16: 다른 프로젝트의 클라우드 세션이 정해진 브랜치(`claude/…`)에만 push할 수 있어 브랜치 이름 검사와 부딪혔고, 팀에서 함께 시작한 작업(M1-T1, I2)이 대표 작업 브랜치에 들어가 브랜치 이름과 PR 내용이 어긋났다(E26). 고쳐서 v0.6.3으로 내기로 했다(E27).

- 2026-12-16: 클라우드 세션의 공식 문서를 조사했다. 새로 클론해 `core.hooksPath`가 없고, GitHub 프록시가 GraphQL과 태그 push를 막아 `gh pr create`가 403이며, 저장소 hook은 저장소 하나로 연 세션에서만 실린다. github.com과 PyPI는 기본 네트워크에서 열려 있고 `uv`가 깔려 있어 `uvx`로 ProjInit을 받는 데는 문제가 없다. 팀 운영 설계 7·13절, 검사기 설계 10·11·16·23절, PR 규칙, 작업 관리 규칙, 팀 규칙, 검증 도구, `team-assign`을 고치고 `is_host_branch`, `ensure_hooks_path`를 목업으로 두었다.
- 2026-12-16: 구현했다. `is_host_branch`와 `check_branch`·`check_pr_title`의 실행 환경 브랜치 처리, 설정 `workflow.host_branches`(기본 `claude/*`), `ensure_hooks_path`(세션 시작 안내가 먼저 부름), `team on`이 PR 단위를 `milestone`으로 바꾸기(태스크 브랜치에서는 바꾸지 않고 알림)를 더하고 테스트를 썼다. README에 클라우드에서 쓰기 절을 더하고 버전을 0.6.3으로 올렸다.
- 2026-12-16: 이 저장소를 새로 클론해 `projinit context`를 돌리자 비어 있던 `core.hooksPath`가 `.githooks`로 설정되었고, `projinit commits --branch claude/sharp-galileo-un26de`가 작업 ID 제목(`I44, I45: …`)과 마일스톤 제목(`M9: …`)을 모두 통과시켰다.
- 2026-12-16: 완료 절차의 `facts` 절차: 다시 쓸 새 결정이 없어 올리지 않았다. 팀의 PR 단위와 실행 환경 브랜치는 PR 규칙과 팀 규칙에 있다.

### 결정 사항
- 팀이면 PR 단위를 마일스톤으로 하고 I44의 대표 작업 브랜치 규칙은 없앤다(사용자 결정, E27).
- `host_branches`의 기본값을 `claude/*`로 둔다. 클라우드 세션을 따로 설정하지 않고 쓸 수 있게 하기 위해서다(리드 판단).
- 팀을 켤 때만 PR 단위를 바꾸고, 팀이 켜진 채 `task`로 바꾸는 것은 막지 않는다. 사용자가 원하면 작업 하나씩 맡기면 되기 때문이다(리드 판단).

### 변경 파일
- `src/projinit/check_commits.py`, `src/projinit/config.py`, `src/projinit/session_context.py`, `src/projinit/team.py`, 테스트
- `src/projinit/templates/knowledge/procedural/`(`TeamRule.md`, `PullRequestRule.md`, `TaskRule.md`, `VerificationTools.md`), `src/projinit/templates/.claude/skills/team-assign/SKILL.md`, 공통 파일
- `knowledge/semantic/design/Team.md`, `knowledge/semantic/design/Checkers.md`, `README.md`

### 결과
- 팀을 켜면 PR 단위가 마일스톤이 되어 함께 맡긴 작업이 마일스톤 브랜치 하나에 들어간다. 실행 환경이 정한 브랜치(`claude/*`)는 이름 검사를 건너뛰고 PR 제목으로 ID를 본다. 세션 시작 때 비어 있는 `core.hooksPath`를 설정하고, PR 규칙에 클라우드의 PR 만들기와 태그 제약을 적었다. 버전 0.6.3.

### 검증
- `uv run projinit check` 통과(모든 검사와 테스트).
- 새 클론에서 `core.hooksPath` 설정과 `claude/…` 브랜치의 PR 검사를 확인했다.


## I44 팀에서 독립 작업을 함께 맡기고 보고의 절대 경로를 바로 읽기

- 시작일: 2026-12-16
- 완료일: 2026-12-16
- 근거 문서: [팀 운영 설계](../semantic/design/Team.md#12-독립-작업-함께-맡기기-i44)
- 참고 자료: 없음
- 관련 이슈: I44

### 계획
- 팀 규칙 1절, `team-assign` skill, PR 규칙의 브랜치, 작업 관리 규칙 4.1에 서로 독립인 작업을 함께 맡기고 대표 작업 브랜치 하나에서 하는 규칙을 더한다.
- 보고 검사가 바꾼 파일의 절대 경로를 프로젝트 기준 경로로 바꿔 보게 한다(`report_path`).
- 버전을 0.6.2로 올리고 PR, 병합, 태그, 릴리스까지 한다(E25).

### 진행 기록
- 2026-12-16: 사용자가 작업자가 하나만 켜지는 것 같다며 병렬 실행이 망가졌는지 확인하라고 했다(E24). 헤드리스 세션(Haiku 4.5)에서 역할 둘(alpha `a/**`, beta `b/**`)의 칸을 한 응답에서 백그라운드로 띄우자 실행 시간이 겹쳤다(10:03:33~58, 10:03:36~04:01). 장치는 동작하고, 작업 하나 기준의 맡기기 절차와 작업마다 브랜치를 만드는 규칙 때문에 차례로 맡기게 됨을 확인했다. 같은 확인에서 작업자가 바꾼 파일을 절대 경로로 적자 보고 검사가 범위 밖으로 잘못 판단했다.
- 2026-12-16: 사용자가 세 가지를 고쳐 v0.6.2로 내라고 했다(E25). 팀 운영 설계 7·12절, 검사기 설계 22절, 팀 규칙, `team-assign`, PR 규칙, 작업 관리 규칙을 고치고 `report_path`를 목업으로 두었다.

- 2026-12-16: `report_path`를 구현했다. 프로젝트 안의 절대 경로(심볼릭 링크로 들어온 경로 포함)는 프로젝트 기준 경로로 바꾸고, 그 밖의 경로는 앞뒤 `/`와 `./`를 떼어 정규화한다. 앞에 `/`를 붙인 프로젝트 기준 경로를 그대로 읽던 기존 동작은 지켰다. 버전을 0.6.2로 올리고 README 팀 절에 함께 맡기기를 적었다.

- 2026-12-16: 헤드리스 Claude Code 세션(Sonnet 4.6)에서 확인했다. 서로 독립인 태스크 둘(M1-T1 `a/`, M1-T2 `b/`)이 있는 프로젝트(PR 단위 `task`)에서 "M1을 끝까지 진행해"라고만 하자, 리드가 두 태스크를 함께 시작해(`M1-T1, M1-T2(진행 중)`) 대표 작업 브랜치 하나에서 하고, 두 작업자 칸을 한 응답에서 함께 띄웠다. 평가자가 둘을 함께 검토했고 리드가 작업 ID마다 따로 커밋했다. 비용 $2.80, 약 5분.
- 2026-12-16: 완료 절차의 `facts` 절차: 다시 쓸 새 결정이 없어 올리지 않았다. 브랜치 규칙은 PR 규칙 문서에 있다.

### 결정 사항
- 함께 시작한 작업은 PR 단위가 작업이어도 대표 작업의 브랜치 하나에서 하고, PR 하나로 연다. 작업 폴더 하나에서 두 브랜치를 동시에 쓸 수 없고, 기존 브랜치 이름·PR 제목 형식으로 표현되기 때문이다(사용자 결정, E25).
- 작업마다 git worktree를 두는 방식은 쓰지 않는다. 기록 문서가 작업 트리마다 갈라지고 리드가 커밋할 곳이 여럿이 되기 때문이다(리드 판단).

### 변경 파일
- `src/projinit/report.py`, `tests/unit/test_report.py`
- `src/projinit/templates/knowledge/procedural/TeamRule.md`, `PullRequestRule.md`, `TaskRule.md`, `src/projinit/templates/.claude/skills/team-assign/SKILL.md`, 공통 파일(`init --refresh-common`)
- `knowledge/semantic/design/Team.md`, `knowledge/semantic/design/Checkers.md`

### 결과
- 팀에서 서로 독립인 작업을 함께 맡겨 작업자를 병렬로 띄우고, 함께 시작한 작업은 대표 작업 브랜치 하나에서 한다. 보고 검사가 바꾼 파일의 절대 경로를 프로젝트 기준 경로로 읽는다. 버전 0.6.2.

### 검증
- `uv run projinit check` 통과(모든 검사와 테스트).
- 헤드리스 세션에서 두 작업자가 함께 떠 M1을 마쳤다.


## I43 팀 구성을 리드가 정하고 알리기

- 시작일: 2026-12-15
- 완료일: 2026-12-15
- 근거 문서: [팀 운영 설계](../semantic/design/Team.md#8-켜고-끄기와-명령)
- 참고 자료: 없음
- 관련 이슈: I43

### 계획
- 팀 규칙에 2.1 팀 구성 바꾸기를 더한다. 리드가 역할과 범위를 정해 바꾸고 알리며, 사용자가 지시하면 따른다.
- `team-setup`, `team-assign`, `events` skill과 작업 관리 규칙의 사건 종류에 `사용자에게 알림`을 더한다.
- 리드가 팀 스펙(`projinit.toml`의 `[team]`)을 직접 고칠 수 있게 리드 기본 범위에 넣고, 고치면 hook이 `.claude/`를 다시 만든다(E23).
- 역할마다 역할 정의를 만들지 않고 작업자 칸 `worker-1` ~ `worker-<slots>`를 만들어, 세션 중에도 역할을 칸에 배정해 곧바로 띄운다(E23). README의 팀 절을 사용자가 쓰는 흐름으로 고친다.

### 진행 기록
- 2026-12-15: 사용자가 팀 구성을 물어 가며 정하는 것이 불편하다며, 리드가 정하고 알리기만 하고 사용자가 지시하면 따르게 하라고 했다(E22).
- 2026-12-15: 세션 중에 새 역할을 띄울 수 있는지 헤드리스 세션으로 확인했다. 세션 중에 만든 역할 정의 파일은 Agent 도구가 모른다고 했다("Agent type 'probe-worker' not found"). Claude Code는 역할 정의를 세션 시작 때만 읽는다. 반면 범위는 hook이 부를 때마다 설정을 읽으므로 곧바로 바뀐다. 그래서 세션 중에는 기존 역할의 범위를 넓혀 맡기고, 새 역할은 다음 세션부터 쓰게 했다. 또 `.claude/` 아래는 Claude Code가 편집 도구의 쓰기를 따로 확인하므로, 역할 정의는 `projinit team` 명령으로만 바꾼다.
- 2026-12-15: 팀 규칙 2.1, `team-setup`, `team-assign`, `events` skill, 작업 관리 규칙(4.14, 4.16, 6.10), 팀 운영 설계 8절, README를 고쳤다.
- 2026-12-15: 사용자가 리드가 팀을 마음대로 다루지 못하면 의미가 없다며, `.claude/` 밖의 팀 스펙을 정본으로 하고 리드가 그 권한을 갖게 하라고 했다. 새 역할을 세션 중에 띄우는 방법으로 작업자 칸을 골랐다(E23). 팀 운영 설계 2·3·4·8·9절, 팀 규칙, 검증 도구 11·18절, skill, README, 검사기 설계 24절을 고치고 `slot_names`, `role_of`, `sync_team_spec`를 목업으로 두었다.
- 2026-12-15: 작업자 칸을 구현했다. 설정에 `slots`(기본 4)와 역할의 `slot`을 더하고, 칸 이름·범위·겹침·역할 수를 검사하며 칸을 비운 역할에 남은 칸을 준다(`slot_names`, `role_of`). 역할 정의는 평가자와 칸마다 만들고, 범위 강제·blackboard·보고 hook이 칸을 역할로 바꿔 매번 스펙을 읽는다. 칸이 시작하면 배정된 역할과 범위를 맥락에 넣는다. 리드 기본 범위에 `projinit.toml`을 넣고, 리드가 편집 도구로 고치면 `team-board` hook이 `.claude/`를 다시 만들며 칸 없는 역할의 칸을 스펙에 적어 고정한다(`sync_team_spec`). 스펙에 설정 오류가 있으면 리드에게 알리고 `.claude/`는 그대로 둔다. 사건 종류에 `사용자에게 알림`을 더했다.
- 2026-12-15: 헤드리스 Claude Code 세션에서 확인했다. 역할 없이 팀을 켠 프로젝트에서 리드가 편집 도구로 `projinit.toml`에 역할 `notes`를 더하자 `worker-1`에 배정되었고, 세션을 다시 열지 않고 `worker-1`을 띄웠다. 작업자의 `notes/a.md` 쓰기는 통과했고 `src/b.py` 쓰기는 `team-guard`가 "notes(worker-1)는 자기 범위(notes/**)만 쓴다"로 막았다.
- 2026-12-15: 버전을 `0.6.1`로 올리고 README의 설치 명령을 고쳤다.
- 2026-12-15: v0.6.0으로 팀(역할 `api`)을 켠 프로젝트를 이번 작업 트리로 `upgrade`해, `.claude/agents/api.md`가 지워지고 작업자 칸 넷이 생기며 `api`가 `worker-1`에 배정되고 템플릿 일치 검사가 통과함을 확인했다. README에 칸 수, 스펙을 직접 고치는 예, 이전 버전에서 올릴 때의 변화를 적었다.
- 2026-12-15: 완료 절차의 `facts` 절차: 사용자 선호(묻는 것을 줄이고 리드가 정해 알림)를 S6으로 올렸다.

### 결정 사항
- 팀 구성은 리드가 정하고 알린다. 알림은 새 사건 종류 `사용자에게 알림`으로 적는다. 답이 필요한 `사용자에게 올림`과 구분하기 위해서다(E22).
- 사용자 지시로 정한 구성과 어긋나게 바꿔야 하면 그때만 사용자에게 올린다(리드 판단).
- 작업자 칸은 기본 4칸이다. 칸 수를 늘리는 것만 다음 세션부터 적용되므로 넉넉히 두되, 칸마다 역할 정의 파일 하나라 부담이 적다(리드 판단).
- 역할의 모델은 칸의 역할 정의에 넣지 않고 리드가 띄울 때 넘긴다. 칸 하나가 여러 역할을 맡을 수 있기 때문이다(리드 판단).

### 변경 파일
- `src/projinit/config.py`, `src/projinit/team.py`, `src/projinit/template.py`, `src/projinit/guard.py`, `src/projinit/board.py`, `src/projinit/report.py`, `src/projinit/events.py`, `src/projinit/templates/team/worker.md`
- `src/projinit/templates/knowledge/procedural/TeamRule.md`, `src/projinit/templates/knowledge/procedural/VerificationTools.md`, `src/projinit/templates/knowledge/procedural/TaskRule.md`, `src/projinit/templates/.claude/skills/`(`team-setup`, `team-assign`, `events`), `src/projinit/templates/.agents/skills/events/SKILL.md`, 공통 파일(`init --refresh-common`)
- `tests/unit/test_team.py`, `tests/unit/test_guard.py`, `tests/unit/test_board.py`, `tests/unit/test_report.py`, `tests/unit/test_events.py`
- `knowledge/semantic/design/Team.md`, `knowledge/semantic/design/Checkers.md`(19~21, 24절), `knowledge/semantic/Facts.md`(S6), `README.md`, `pyproject.toml`, `uv.lock`
- `knowledge/prospective/Issue.md`, `knowledge/episodic/`(기록, 사건 기록)

### 결과
- 팀 구성은 리드가 정해 사용자에게 알리고, 사용자가 지시하면 따른다. 팀 스펙의 정본은 `projinit.toml`의 `[team]`이고 리드가 직접 고칠 수 있으며, `.claude/`는 스펙에 맞춰 자동으로 다시 만들어진다.
- 작업자 칸으로 세션 중에도 역할을 더하거나 바꿔 곧바로 띄운다. 버전 `0.6.1`.

### 검증
- `uv run projinit check`: 모든 검사와 테스트 통과.
- 헤드리스 Claude Code 세션으로 세션 중 역할 추가, 칸 띄우기, 범위 강제를 확인했다.

## I42 팀과 혼자 비교

- 시작일: 2026-12-15
- 완료일: 2026-12-15
- 근거 문서: [팀 운영 설계](../semantic/design/Team.md)
- 참고 자료: 없음
- 관련 이슈: I42

### 계획
- 확인용 계산기 프로젝트를 더 키워(계산 함수, 수식 해석기, 명령줄의 세 태스크) 같은 시작 커밋과 같은 프롬프트로 팀을 켠 조건과 끈 조건을 두 번씩 실행한다.
- 에이전트에게 보이지 않는 인수 테스트, `projinit check`, 걸린 시간, 비용, 턴 수, 커밋과 기록으로 비교하고 결과를 팀 운영 설계에 적는다.

### 진행 기록
- 2026-12-15: 사용자가 같은 과제로 팀과 혼자의 차이를 비교해야 한다고 해 시작했다(E20).
- 2026-12-15: 사건을 적다가 결함을 찾았다. `[~]` 태스크가 없을 때 진행 중인 마일스톤을 가장 최근에 시작한 태스크 하나로 정하는데, 같은 날 시작한 태스크가 여러 마일스톤에 있으면 먼저 읽은 것만 골라 M9 대신 M11을 요구했다. 같은 날이면 그 마일스톤 모두로 고치고 테스트와 작업 관리 규칙 4.14를 고쳤다.
- 2026-12-15: 실험 설계: 계산 함수(`core`), 수식 해석기(`parser`), 명령줄(`cli`)의 세 태스크로 키운 계산기를 시작 커밋 하나로 만들고, 팀을 켠 것과 끈 것만 다른 사본 넷(팀 둘, 혼자 둘)을 같은 프롬프트로 동시에 실행했다. 두 조건 모두 질문 시점 `batch`이고, 프롬프트는 묻지 말고 끝까지 하라고 한다. 결과는 에이전트가 보지 못하는 인수 테스트 35개(정상 23, 오류 12)로 잰다.
- 2026-12-15: 네 실행이 모두 M1을 끝냈다. 인수 테스트가 모두 35/35여서 차이가 드러나지 않아, 명세에는 있지만 예시로 적지 않은 경계 사례 18개를 실행 뒤에 더해 쟀는데 이것도 모두 통과했다. 팀은 시간 약 10.5분·비용 약 $4.5, 혼자는 약 3.8분·약 $1.7이었다. 팀은 테스트를 더 많이 썼고(30, 54개 대 25, 16개) 사건 기록이 모두 남았다. 태스크가 차례로 이어져 작업자를 동시에 띄우지 못했다. 결과와 해석을 팀 운영 설계 11절에 적었다.
- 2026-12-15: 사용자가 백엔드와 프론트엔드로 나뉜 웹사이트로 다시 해 보자고 했다(E21). 할 일 웹사이트를 두 태스크(백엔드, 프론트엔드)로 만들고 API 계약과 화면 요소를 제품 비전에 정했다. 숨긴 테스트(API 35개, 실제 Chrome으로 하는 화면 13개)는 따로 만든 기준 구현으로 먼저 확인했고, 그때 거르기 확인이 한 가지 숨김 방식만 알아보는 것을 찾아 보이는 항목만 세게 고쳤다. 팀과 혼자를 셋씩 동시에 실행했다.
- 2026-12-15: 여섯 실행 모두 숨긴 테스트를 전부 통과했다. 작업자를 함께 띄운 팀은 시간이 혼자와 비슷했고(6.6~7.2분 대 6.4~7.1분), 차례로 띄운 팀 하나는 10.2분이었다. 비용은 약 1.9배, 쓴 테스트는 약 1.6배였고, 팀 하나에서 평가자가 커밋 단위의 결함(백엔드만 담은 커밋에서 실패하는 테스트)을 잡아 반려했다. 결과와 해석을 팀 운영 설계 11절에 더했다.
- 2026-12-15: 완료 절차의 `facts` 절차: 결과는 팀 운영 설계에 있고, 다시 쓸 결정이나 선호는 생기지 않아 사실·결정 목록에 올릴 것이 없었다.

### 결정 사항
- 숨긴 테스트는 에이전트가 볼 수 없는 확인용 폴더에 두고, 저장소에 넣지 않는다. 결과만 설계 문서에 적는다(리드 판단).

### 변경 파일
- `knowledge/semantic/design/Team.md`(11절), `knowledge/index.md`
- `src/projinit/check_tasks.py`, `tests/unit/test_events.py`, `src/projinit/templates/knowledge/procedural/TaskRule.md`(4.14), 공통 파일
- `knowledge/prospective/Issue.md`, `knowledge/episodic/`(기록, 사건 기록)

### 결과
- 같은 과제를 팀과 혼자로 두 번 비교했다. 두 과제 모두 품질은 같았고, 팀은 비용이 약 2~2.6배, 테스트가 더 많고 과정이 기록에 남았다. 동시에 할 수 있는 과제에서 시간은 혼자와 비슷했다.
- 진행 중인 마일스톤을 고를 때 같은 날 시작한 태스크의 동률을 고쳤다.

### 검증
- 숨긴 테스트를 기준 구현으로 먼저 확인했다(API 35/35, 화면 13/13).
- `uv run projinit check`: 모든 검사와 테스트 통과.
