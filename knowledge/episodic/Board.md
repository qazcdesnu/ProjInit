# blackboard

이 문서는 리드가 작업자에게 주는 지금의 작업 기억이다. 형식은 [팀 규칙](../procedural/TeamRule.md#3-blackboard)을 따르며 리드만 쓴다. 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.

## 맡긴 일

### M27-T4 → core

- 목표: Windows CI의 가장 느린 묶음(251초)을 줄인다. 원인은 `tests/unit/test_replay.py`의 `VerifyTest.test_every_scenario_can_tell_answers_apart` 하나다. 이 컴퓨터에서 39초이고 스레드로 CPU를 이미 다 써서, 한 묶음 안에서 나눠서는 줄지 않는다
- 범위: 설계 `knowledge/semantic/design/Package.md`의 "Windows 5묶음 균등 분배". `tests/run.py`에 `--part <k>/<n>`(k는 0부터), `tests/unit/test_replay.py`의 그 테스트를 시나리오를 나눈 클래스 여럿으로, 그 테스트들. `.github/workflows/os.yml`은 리드가 고친다. M27-T1의 파일(run_checks, reuse, local_state, config, help와 그 테스트, Checkers.md, LongRun.md)은 평가 중이라 건드리지 않는다. Checkers.md 5절에 고칠 것이 있으면 보고에 적는다
- 완료 조건: (1) 지금 확인하던 시나리오와 변형이 하나도 빠지지 않고 겹치지 않는다(테스트로 지킨다. 새 시나리오를 더해도 자동으로 들어간다). (2) `--part 0/5`부터 `4/5`까지 합치면 전체 실행 단위와 같고 겹치지 않으며, 잘못된 값은 오류다(테스트). (3) 나눈 시나리오 클래스가 서로 다른 묶음에 배정된다(테스트). (4) `--part` 없이 돌린 `uv run python -m tests.run`의 테스트가 줄지 않고 통과하며 지금보다 뚜렷이 느려지지 않는다. (5) `uv run python -m projinit.check_docs`와 `check_pointers` 통과
- 참고: `knowledge/semantic/design/Replay.md` 4절, Checkers.md 5절. Windows 기계는 코어가 넷이다

## 공유 요약

### 지금 상태
M24와 M22를 닫고 병합했다. v1.2.0(M25)을 릴리스했다. 이제 1.2.x에서 CI 시간과 사용성을 다루고, 안정된 뒤 M26(1.3.0)을 시작한다.

이전: M20(처음 쓰는 경험과 도움말)을 닫고 0.14.0을 준비했다. 도움말 원본(`src/projinit/help/ko/`), `projinit help`·`status`, `guide` skill, 첫 작업의 설정 안내, 웹 시작 문장이 들어갔다. 설계는 `knowledge/semantic/design/Guide.md`, 릴리스 절차는 `knowledge/semantic/design/Package.md` 11절이다.

### 작업 순서
- 설계 문서를 먼저 고치고, 공개 심볼의 목업(`@stub: <작업 ID>`)을 만든 뒤 구현하고 표시를 지운다. 공개 심볼마다 자기 설계 문서의 절을 가리키는 `@doc:`을 두고, 그 문서가 심볼을 링크한다. 한국어 문서, 영어 docstring을 쓴다. 새 의존성은 넣지 않는다(S5).
- 두 작업이 같은 작업 트리에서 함께 돈다. 상대가 고치는 중인 파일 때문에 전체 검사가 실패하면 자기 파일의 문제인지 먼저 가린다. 테스트는 모듈을 네다섯 묶음으로 나눠 한 번에 동시에 돌린다.
- git 쓰기는 리드만 한다. 임시 저장소를 만드는 코드는 그 폴더가 저장소의 루트인지 확인한 뒤에만 커밋한다.
