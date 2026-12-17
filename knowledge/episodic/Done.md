# 완료

이 문서는 끝난 작업의 상세 기록이다. 최신 기록이 맨 위에 온다. 기록 형식은 [작업 관리 규칙](../procedural/TaskRule.md#5-기록-형식)을 따르며, 할 일 목록은 [로드맵](../prospective/Roadmap.md)과 [이슈](../prospective/Issue.md)에 있다. 닫힌 마일스톤의 기록은 [작업 관리 규칙](../procedural/TaskRule.md#47-완료-기록-보관)에 따라 보관 문서로 옮긴다. 보관 문서: [M0 규칙 체계 정비](Done-M0.md), [M1 검사기 패키지](Done-M1.md), [M2 초기화](Done-M2.md), [M3 갱신](Done-M3.md), [M4 첫 적용](Done-M4.md), [M5 갱신](Done-M5.md), [M6 자료 폴더](Done-M6.md), [M7 테스트 체계](Done-M7.md), [M8 Codex 지원](Done-M8.md), [M9 리드·작업자 팀](Done-M9.md), [M10 긴 자율 작업](Done-M10.md), [M11 장기 메모리](Done-M11.md), [M12 v1.0 비전](Done-M12.md), [M13 기록 명령과 가벼운 규칙](Done-M13.md). 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.


## M14-T5 새 검사를 그 뒤의 기록에만 적용하는 기록 형식 버전

- 시작일: 2026-12-17
- 완료일: 2026-12-17
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-17: 작업을 시작했다.
- 2026-12-17: 설계(작업 관리 규칙 6.4·6.5절의 고정된 기록, 검사기 설계 6·9절)와 CI 템플릿의 `--base`를 적고, 고정 기준 심볼의 목업을 만들었다. 규칙 문서 크기 예산에 맞추려고 6.10·6.11절 문구를 줄였다.
- 2026-12-17: 구현했다: `check_tasks`의 BASE_ENV, frozen_ref, frozen_lines와 완료·보관 기록 필드·절 검사, 사건 필드 검사, 검토 항목 참조에서 고정된 기록 빼기, `check --base`. 커밋된 옛 형식 기록은 통과하고 새 기록은 잡히며, 기준을 앞 커밋으로 주면 그 뒤 기록이 다시 검사되는 테스트를 더했다.
- 2026-12-17: 완료 절차의 `facts` 절차: 올리지 않음: R4가 아직 사용자 검토 전이다

### 결정 사항
- 읽기 형식 오류, 완료일 차례, 번호 중복·차례는 고정된 기록에서도 검사한다. 문서 전체의 사실이고, 줄로 거르면 새 기록이 일으킨 문제가 옛 줄에 보고될 때 놓치기 때문이다(리드 판단).
- 보존 검사와 사건 위치 검사는 계속 `HEAD`와 비교하고, CI의 merge base는 고정 판단에만 쓴다. PR 전체 범위로 넓히면 마일스톤이 바뀐 뒤의 사건 위치에서 오탐할 수 있기 때문이다(리드 판단).
- 기록 형식 버전 번호는 두지 않는다(R4 잠정 결정).

### 변경 파일
- `.github/workflows/verify.yml`, `knowledge/procedural/TaskRule.md`, `knowledge/semantic/design/Checkers.md`, `knowledge/semantic/design/Upgrade.md`, `src/projinit/check_tasks.py`, `src/projinit/events.py`, `src/projinit/run_checks.py`, `src/projinit/templates/.github/workflows/verify.yml`, `src/projinit/templates/knowledge/procedural/TaskRule.md`, `tests/unit/test_check_tasks.py`

### 결과
- 완료·보관·사건 기록에서 비교 기준에 이미 있던 기록은 형식 검사를 받지 않게 하고, CI의 PR은 check --base로 대상 브랜치와의 merge base를 기준으로 삼게 했다.

### 검증
- uv run projinit check --base origin/main 통과(테스트 포함)


## M14-T3 이전 목록으로 지금의 이관 코드 옮기기와 `upgrade --dry-run`

- 시작일: 2026-12-17
- 완료일: 2026-12-17
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-17: 작업을 시작했다.
- 2026-12-17: 설계(안전한 갱신 6절, 템플릿 구성 10.1·10.2절)와 작업 관리 규칙 4.9절의 `--dry-run`을 적고, 이전 목록·미리 보기 심볼의 목업을 만들었다.
- 2026-12-17: 구현했다: `migrations.py`(Migration, version_key, MIGRATIONS, pending_migrations), `init.py`(FileAction, refresh_actions, in_scratch_copy, `--refresh-common --dry-run`), `upgrade.py`(UpgradeReport, `--dry-run`). 미리 보기는 추적·무시하지 않는 파일만 임시 사본에 복사해 같은 코드로 돈다.
- 2026-12-17: 실제 확인: v0.4.0으로 초기화한 프로젝트를 `upgrade --dry-run` 뒤 `upgrade`로 올렸다. macOS 임시 폴더가 심볼릭 링크라 미리 보기가 실패하는 것을 찾아 고쳤고, 옛 경로 알림이 갱신이 곧 다시 쓰는 관리 파일까지 알리던 것과 차례가 사본마다 다른 것을 고쳤다. 고친 뒤 미리 보기와 실제 출력이 같고, 올린 프로젝트는 검사를 모두 통과했다.
- 2026-12-17: 완료 절차의 `facts` 절차: 올리지 않음: 바뀐 동작은 템플릿 구성 10절과 안전한 갱신 설계에 있다

### 결정 사항
- 미리 보기는 계획을 따로 계산하지 않고 임시 사본에서 실제 갱신을 돌린다. 이전이 구조를 바꾼 뒤의 공통 파일 동작까지 정확히 보이고, 미리 보기와 적용이 같은 코드라 어긋날 수 없기 때문이다(리드 판단).
- `.gitignore` 줄은 설정에서 정해지는 일이라 이전 항목이 아니라 매번 하는 다시 만들기에 둔다(리드 판단).

### 변경 파일
- `knowledge/procedural/TaskRule.md`, `knowledge/semantic/design/Checkers.md`, `knowledge/semantic/design/Templates.md`, `knowledge/semantic/design/Upgrade.md`, `src/projinit/init.py`, `src/projinit/migrate.py`, `src/projinit/migrations.py`, `src/projinit/team.py`, `src/projinit/templates/knowledge/procedural/TaskRule.md`, `src/projinit/upgrade.py`, `tests/unit/test_guard.py`, `tests/unit/test_init.py`, `tests/unit/test_migrate.py`, `tests/unit/test_migrations.py`, `tests/unit/test_upgrade.py`

### 결과
- 갱신의 구조 이전을 버전 조건이 붙은 이전 목록으로 옮기고, upgrade와 init --refresh-common에 같은 코드로 도는 --dry-run을 더했다.

### 검증
- `projinit check` 통과.


## M14-T1 갱신 설계: 관리 파일 해시 매니페스트, 버전 조건이 붙은 이전 목록, 공통 문서 3-way 병합, 기록 형식 버전

- 시작일: 2026-12-17
- 완료일: 2026-12-17
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-17: 작업을 시작했다.
- 2026-12-17: 갱신의 문제(손으로 못 고치는 공통 파일, 덮어쓰기, 흩어진 이관, 미리보기 없음, 옛 기록 오탐)를 정리하고 안전한 갱신 설계를 썼다.
- 2026-12-17: 기준본 저장 방식(R1), 고칠 수 있는 파일의 경계(R2), 갱신 PR 설정(R3)은 저장 구조·공개 인터페이스라 멈춤 항목으로, 기록 형식 방식(R4)은 잠정 결정으로 검토 대기 목록에 남겼다. R1~R3에 걸리지 않는 T3, T5를 먼저 한다.
- 2026-12-17: 사용자 요청으로 원칙 1을 바꿨다: 사용자 수정을 다시 고치거나 지우기 전에는 반드시 질문을 남기고(`.projinit/questions.md`), 에이전트는 사용자 답을 사건 기록에 적은 뒤에만 고친다. 고정 파일 덮어쓰기와 첫 갱신의 덮어쓰기도 질문으로 바꿨다.
- 2026-12-17: 완료 절차의 `facts` 절차: 올리지 않음: 핵심 결정(R1~R3)이 아직 사용자 검토 전이다

### 결정 사항
- 기준본은 (가) 사본 `.projinit/base/`을 권장안으로 두고, 정해질 때까지 T2를 멈춘다(R1, 멈춤).
- 기록 형식은 버전 번호 없이 비교 기준 시점에 있던 기록을 고정으로 보는 안으로 잠정 결정한다(R4).
- `upgrade`와 `init --refresh-common`은 같은 계획 함수를 쓰고, 이전 목록은 `since` 버전과 `needed` 판단을 함께 쓴다(리드 판단).

### 변경 파일
- `knowledge/index.md`, `knowledge/prospective/ReviewQueue.md`, `knowledge/semantic/design/Templates.md`, `knowledge/semantic/design/Upgrade.md`

### 결과
- 안전한 갱신 설계(기준본, 관리 파일 분류, 사용자 수정 앞의 질문, 이전 목록과 갱신 계획·--dry-run, 3-way 병합, 검사, 기록 형식, 갱신 PR)를 쓰고, 사용자가 정할 것을 검토 대기 R1~R4로 남겼다.

### 검증
- `projinit check` 통과.
