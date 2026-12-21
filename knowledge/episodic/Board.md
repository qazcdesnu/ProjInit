# blackboard

이 문서는 리드가 작업자에게 주는 지금의 작업 기억이다. 형식은 [팀 규칙](../procedural/TeamRule.md#3-blackboard)을 따르며 리드만 쓴다. 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.

## 맡긴 일

### M18-T2 → replay
- 목표: 재생 시나리오 실행기와 첫 시나리오 일곱을 만든다. 설계는 `knowledge/semantic/design/Replay.md`다.
- 범위: `tests/replay/`, `tests/unit/test_replay*.py`, `Replay.md`. `src/projinit`은 고치지 않는다. 제품의 문제를 찾으면 보고의 근거에 적는다.
- 완료 조건: 아래를 모두 채운다.
  - `list`, `verify`, `run`, `compare`가 설계 2~5절대로 돈다. 설계와 다르게 해야 하면 설계를 먼저 고친다.
  - 6절의 시나리오 일곱이 모두 `verify`를 통과한다. 과제 글은 답을 알려 주지 않는다(예: `reference-used`는 자료를 보라고 말하지 않는다). 판정은 바른 답의 다른 모양을 떨어뜨리지 않게 쓴다.
  - 만든 저장소의 루트를 확인하지 못하면 아무것도 커밋하지 않고 멈춘다. 단위 테스트가 이를 본다.
  - 실행기의 단위 테스트는 에이전트를 부르지 않는다. 가짜 실행 파일로 성공, 시간 초과, `실행 못 함`, 깨진 출력을 본다. 단위 테스트가 모든 시나리오의 `verify`를 부르고, 동시에 돌려 1분 안에 끝난다.
  - Windows CI에서도 돈다. 셸은 `projinit.system`의 도우미를 쓰고, 파일은 UTF-8과 LF로 쓴다(`Package.md` 10절).
  - 실제 `claude`로 `reference-used` 하나를 `--model haiku`로 한 번 돌려 끝까지 도는지 본다. 그 밖의 실제 실행은 하지 않는다. 구독 사용량을 쓰기 때문이고, 나머지는 리드가 M18-T4에서 돌린다.
  - 새 의존성이 없고 `uv run projinit check`가 통과한다.
- 참고: `tests/support.py`, `tests/scenario/project.py`에 임시 프로젝트를 만드는 도우미가 있다. 권한 검사를 끄거나 샌드박스를 끄거나 hook 신뢰를 건너뛰는 옵션은 쓰지 않는다. `claude`와 `codex`의 옵션은 `--help`로 확인한다.

### M18-T3 → metrics
- 목표: 비용 지표를 재는 도구를 만든다. 설계는 `knowledge/semantic/design/Metrics.md`다.
- 범위: `tests/metrics/`, `tests/unit/test_metrics.py`, `Metrics.md`. 표(`knowledge/semantic/Measurements.md`)는 리드가 채운다.
- 완료 조건: 아래를 모두 채운다.
  - `uv run python -m tests.metrics`가 기본, `--json`, `--ref`로 설계 2절대로 돈다. 1분 안에 끝난다.
  - 규칙 크기는 `template.py`의 예산 테스트(`tests/unit/test_template.py`의 `RuleBudgetTest`)와 같은 파일을 같은 방법으로 센다. 다르면 이유를 설계에 적는다.
  - `--ref`가 `v0.8.0`부터 `v0.11.0`까지 네 태그에서 돈다. 그 네 줄과 작업 트리의 한 줄을 보고에 싣는다.
  - 기록 줄 수는 기존 기록 파서를 쓴다. 단위 테스트가 작은 임시 저장소로 세 지표를 본다. Windows CI에서도 돈다(`Package.md` 10절).
  - 새 의존성이 없고 `uv run projinit check`가 통과한다.
- 참고: `tests/unit/test_template.py`, `src/projinit/check_tasks.py`의 기록 파서, `tests/scenario/project.py`의 새 프로젝트 도우미.

## 공유 요약

### 작업 순서
- 설계 문서를 먼저 고치고, 공개 심볼의 목업(`@stub: <작업 ID>`)을 만든 뒤 구현하고 표시를 지운다. 공개 심볼마다 자기 설계 문서의 절을 가리키는 `@doc:`을 두고, 그 문서가 심볼을 링크한다. 한국어 문서, 영어 docstring을 쓴다. 새 의존성은 넣지 않는다(S5).
- 두 작업이 같은 작업 트리에서 함께 돈다. 상대가 고치는 중인 파일 때문에 전체 검사가 실패하면 자기 파일의 문제인지 먼저 가린다. 테스트는 모듈을 네다섯 묶음으로 나눠 한 번에 동시에 돌린다.
- git 쓰기는 리드만 한다. 임시 저장소를 만드는 코드는 그 폴더가 저장소의 루트인지 확인한 뒤에만 커밋한다.
