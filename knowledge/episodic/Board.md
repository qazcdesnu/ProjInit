# blackboard

이 문서는 리드가 작업자에게 주는 지금의 작업 기억이다. 형식은 [팀 규칙](../procedural/TeamRule.md#3-blackboard)을 따르며 리드만 쓴다. 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.

## 맡긴 일

없음

## 공유 요약

### 설정은 이미 있다
- `Config.stop_limit`, `Config.team.isolation`, `Config.orca`와 하위 명령 `tasks`, `handoff`, `worktree`의 등록은 리드가 만들었다. `config.py`, `cli.py`, `template.py`, `Checkers.md`, 규칙 문서는 리드가 고친다. 바꿔야 하면 보고의 `막힌 점`이나 `근거`에 적는다.

### 포인터 규칙
- 공개 심볼마다 자기 설계 문서의 절을 가리키는 `@doc:`을 두고, 그 문서가 심볼을 링크한다. `Parallel.md`를 `@doc:`으로 가리키지 않는다. 한국어 문서, 영어 docstring을 쓴다. 새 의존성은 넣지 않는다(S5).
