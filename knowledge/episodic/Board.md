# blackboard

이 문서는 리드가 작업자에게 주는 지금의 작업 기억이다. 형식은 [팀 규칙](../procedural/TeamRule.md#3-blackboard)을 따르며 리드만 쓴다. 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.

## 맡긴 일

### M19-T2 → core
- 목표: 프로젝트가 겪은 문제를 신호로 쌓고, 신호와 사건 기록에서 규칙 후보를 결정적으로 골라 검토 대기 목록에 올린다.
- 범위: core의 쓰는 곳 안에서 한다. 새 모듈 예: `src/projinit/signals.py`, `src/projinit/rules.py`. 고칠 곳 예: `run_checks.py`(검사 실패와 stop-limit 신호), `report.py`(auto-reject 신호), `upgrade.py`와 pre-commit(upgrade-fix 신호), `events.py`와 `records.py`(`event add --rule`과 `규칙` 필드), `cli.py`(`rules` 명령). 설계 `knowledge/semantic/design/Learning.md`의 구현·테스트 절을 쓴다.
- 완료 조건: 아래를 모두 채운다.
  - `Learning.md` 2~4절대로 동작한다. 신호 네 종류(`check-fail`, `stop-limit`, `upgrade-fix`, `auto-reject`)를 `<git 폴더>/projinit/signals.jsonl`에 적고, 열쇠를 정규화하며(경로, ID, 숫자, 따옴표 속 값을 자리 표시로), 쓸 때 90일 지난 줄을 지운다. 신호 기록이 실패해도 검사와 hook의 결과는 바뀌지 않는다.
  - 같은 열쇠가 세 번째로 쌓일 때, 질문 시점이 `now`면 hook 출력에 되풀이 신호와 `rules candidates`를 부르라는 한 줄을 더한다. `batch`면 더하지 않는다.
  - `event add --rule <규칙 ID>`가 사건에 `- 규칙: <규칙 ID>` 필드를 적고, 사건 검사가 규칙 ID 형식(`<규칙 문서 이름>#<절 번호>`, 그 문서와 절이 실제로 있는지)을 확인한다.
  - `projinit rules usage [--json]`이 규칙 ID마다 도운 일, 막은 일, 우회를 세고, 최근 세 마일스톤 동안 쓰임이 없는 절을 지울 후보로 표시한다. 검사기와 규칙 절의 대응표를 코드에 둔다.
  - `projinit rules candidates [--json] [--add]`가 후보를 고르고, `--add`면 검토 대기 목록에 `규칙 후보:` 제목, `멈춤`, `근거` 필드로 올린다. 같은 근거는 두 번 올리지 않는다. 검토 대기 목록 검사가 `근거` 필드를 받아들인다.
  - 단위 테스트 `tests/unit/test_signals.py`, `tests/unit/test_rules.py`가 위를 덮고 통과한다. `uv run projinit check`가 통과한다(작업 기록 형식의 규칙 문서는 리드가 고치는 중이니, 그 문서와 템플릿의 불일치는 리드에게 알린다).
- 참고: [배우는 고리 설계](../semantic/design/Learning.md) 2~4절과 9절, S9, S14. 규칙 문서(`TaskRule.md`의 사건 기록과 검토 대기 목록 형식)는 리드가 고친다.

## 공유 요약

### 지금 상태
M18을 닫고 v0.12.0을 냈다. M19(배우는 고리)를 하고 있다. 설계는 `knowledge/semantic/design/Learning.md`이고, 사용자가 9절의 네 가지를 정했다(E185, S14).

### 작업 순서
- 설계 문서를 먼저 고치고, 공개 심볼의 목업(`@stub: <작업 ID>`)을 만든 뒤 구현하고 표시를 지운다. 공개 심볼마다 자기 설계 문서의 절을 가리키는 `@doc:`을 두고, 그 문서가 심볼을 링크한다. 한국어 문서, 영어 docstring을 쓴다. 새 의존성은 넣지 않는다(S5).
- 두 작업이 같은 작업 트리에서 함께 돈다. 상대가 고치는 중인 파일 때문에 전체 검사가 실패하면 자기 파일의 문제인지 먼저 가린다. 테스트는 모듈을 네다섯 묶음으로 나눠 한 번에 동시에 돌린다.
- git 쓰기는 리드만 한다. 임시 저장소를 만드는 코드는 그 폴더가 저장소의 루트인지 확인한 뒤에만 커밋한다.
