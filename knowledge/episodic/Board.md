# blackboard

이 문서는 리드가 작업자에게 주는 지금의 작업 기억이다. 형식은 [팀 규칙](../procedural/TeamRule.md#3-blackboard)을 따르며 리드만 쓴다. 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.

## 맡긴 일

### M24-T5 → metrics
- 목표: 규칙 변경 관문·팀 범위 가드·스킬 양방향 검사·중립 문구·저장소 위생을 보강한다.
- 범위: `src/projinit/check_rules.py`, `src/projinit/guard.py`, `src/projinit/upgrade.py`, `src/projinit/run_checks.py`, `src/projinit/check_template.py`, `src/projinit/lang/en.py`, `.gitignore`, `tests/unit/test_check_rules.py`, `tests/unit/test_guard.py`, `tests/unit/test_check_template.py`, `tests/unit/test_run_checks.py`, `knowledge/semantic/design/Learning.md#121-관문-검사기`, `knowledge/semantic/design/Templates.md#10-갱신-명령`. (`.DS_Store` `git rm --cached` 및 커밋은 리드가 마무리)
- 완료 조건: `test_check_rules`·`test_guard`·`test_check_template`·`test_run_checks`·`test_messages`·`test_compat`·`test_system` 및 `check_docs`·`check_pointers` 통과
- 참고: `Checkers.md`와 `test_upgrade.py`는 M24-T2가 편집 중이므로 건드리지 말 것, `test_messages`에 미사용 번역 키가 남지 않게 유지

## 공유 요약

### 지금 상태
M24(검사·CI 속도와 구조 정비)를 `m24-speed-and-polish` 브랜치에서 진행 중. I79, M24-T1, M24-T2(I60), M24-T3, M24-T4, M24-T6, M24-T7 완료. 마지막 작업 M24-T5 평가 중.

이전: M20(처음 쓰는 경험과 도움말)을 닫고 0.14.0을 준비했다. 도움말 원본(`src/projinit/help/ko/`), `projinit help`·`status`, `guide` skill, 첫 작업의 설정 안내, 웹 시작 문장이 들어갔다. 설계는 `knowledge/semantic/design/Guide.md`, 릴리스 절차는 `knowledge/semantic/design/Package.md` 11절이다.

### 작업 순서
- 설계 문서를 먼저 고치고, 공개 심볼의 목업(`@stub: <작업 ID>`)을 만든 뒤 구현하고 표시를 지운다. 공개 심볼마다 자기 설계 문서의 절을 가리키는 `@doc:`을 두고, 그 문서가 심볼을 링크한다. 한국어 문서, 영어 docstring을 쓴다. 새 의존성은 넣지 않는다(S5).
- 두 작업이 같은 작업 트리에서 함께 돈다. 상대가 고치는 중인 파일 때문에 전체 검사가 실패하면 자기 파일의 문제인지 먼저 가린다. 테스트는 모듈을 네다섯 묶음으로 나눠 한 번에 동시에 돌린다.
- git 쓰기는 리드만 한다. 임시 저장소를 만드는 코드는 그 폴더가 저장소의 루트인지 확인한 뒤에만 커밋한다.
