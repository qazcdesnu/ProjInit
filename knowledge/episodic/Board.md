# blackboard

이 문서는 리드가 작업자에게 주는 지금의 작업 기억이다. 형식은 [팀 규칙](../procedural/TeamRule.md#3-blackboard)을 따르며 리드만 쓴다. 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.

## 맡긴 일

### M17-T5 → records
- 목표: Orca 결합을 켠 프로젝트의 딸린 worktree에서 기록 명령이 작업별 기록 조각을 쓰고, 병합 뒤 `projinit task fold`로 합친다.
- 범위: records의 쓰는 곳 안. `records.py`, `check_tasks.py`, `tasks.py`, `check_docs.py`(조각 폴더를 고아 문서에서 뺀다)와 그 테스트, 설계 `Records.md`·`Tasks.md`. 조각 형식과 함수는 이미 있는 `projinit.fragments`를 쓴다(그 모듈은 orca의 범위라 고치지 않는다. 바꿔야 하면 막힌 점에 적는다).
- 완료 조건: (1) `fragments.uses_fragments(project)`가 참이면 `task start`·`log`·`decide`·`files`·`done`·`cancel`이 진행 중·완료 기록과 로드맵·이슈 줄 대신 조각 하나만 쓴다. (2) 작업 관리 검사기와 `tasks`가 조각의 상태를 그 작업의 상태로 본다(로드맵이 `[ ]`여도). 조각과 진행 중·완료 기록에 같은 작업이 함께 있으면 문제다. (3) 주 작업 트리에서 `projinit task fold [<작업 ID>…]`가 조각을 진행 중·완료 기록과 로드맵·이슈 줄에 합치고 조각을 지우며, 기록 보존 검사를 통과한다. 접은 뒤 마일스톤이 닫히면 보관도 한다. (4) 문서 검사기가 `knowledge/episodic/tasks/`의 조각을 고아 문서로 보지 않는다. (5) 조각을 쓰지 않는 프로젝트의 동작은 그대로다. (6) 검사는 `uv run python -m projinit.check_docs`, `uv run python -m projinit.check_pointers`와 자기 테스트를 통과한다(다른 역할이 고치는 중인 파일의 문제는 빼고 본다). 설계 문서를 코드보다 먼저 쓴다.
- 참고: `knowledge/semantic/design/Parallel.md` 6.1절, `knowledge/semantic/design/Orca.md`(조각 형식과 함수), 결정 E59.

### I54 → records
- 목표: 연결 이슈(`연결 작업: <ID>`)가 `[ ]`로 딸린 작업도 `task start`로 시작할 수 있게 한다.
- 범위: records의 쓰는 곳 안. `records.py`의 `task_start`와 테스트.
- 완료 조건: (1) `task start`가 작업을 `[~]`로 바꿀 때 그 작업에 연결된 `[ ]` 이슈도 `[~]`로 바꾼다. (2) 쓴 뒤 작업 관리 검사를 통과한다. (3) 재현 테스트가 고치기 전에 실패하고 고친 뒤 통과한다. (4) 검사는 `uv run python -m projinit.check_docs`, `uv run python -m projinit.check_pointers`와 자기 테스트를 통과한다(다른 역할이 고치는 중인 파일의 문제는 빼고 본다). 설계 문서를 코드보다 먼저 쓴다.
- 참고: 작업 관리 규칙 4.4절(연결 이슈는 상태를 연결 작업과 같게 맞춘다). M17-T5 → records를 먼저 하고 이어서 한다.

### I55 → records
- 목표: 딸린 worktree에서 조각으로 시작한 작업을 목업 표시 검사와 커밋 메시지 검사가 진행 중으로 본다.
- 범위: records의 쓰는 곳 안. `check_pointers.check_stubs`, `check_commits.work_statuses`와 그 테스트, 그것을 설명하는 설계 문장(검사기 설계는 리드가 고치니 필요한 문장은 보고에 적는다).
- 완료 조건: (1) 두 곳이 `check_tasks.apply_fragments`(또는 같은 일을 하는 공개 함수)로 조각 상태를 반영한다. (2) 조각으로 `[~]`인 작업의 `@stub:` 표시가 막히지 않고, 그 작업 ID로 커밋 메시지 검사를 통과하는 테스트가 있다. (3) 조각을 쓰지 않는 프로젝트는 그대로다. (4) 검사는 `uv run python -m projinit.check_docs`, `uv run python -m projinit.check_pointers`와 자기 테스트를 통과한다. 설계 문서를 코드보다 먼저 고친다.
- 참고: M17-T5 보고(조각으로 시작한 작업의 `@stub:` 판정).

### I56 → longrun
- 목표: 맥락 인계(`projinit handoff`)가 기록 조각의 진행 중 작업도 보인다.
- 범위: longrun의 쓰는 곳 안. `handoff.py`와 그 테스트, `LongRun.md` 9절.
- 완료 조건: (1) 조각을 쓰는 worktree에서 `handoff`가 조각의 `진행` 작업을 진행 중 작업으로 보인다(마지막 진행 기록과 결정 포함). (2) 조각을 쓰지 않는 프로젝트는 그대로다. (3) 검사는 `uv run python -m projinit.check_docs`, `uv run python -m projinit.check_pointers`와 자기 테스트를 통과한다. 설계 문서를 코드보다 먼저 고친다.
- 참고: `projinit.fragments`(`uses_fragments`, `list_fragments`)와 `check_tasks.apply_fragments`. 형식은 `Orca.md` 4절.

## 공유 요약

### 설정은 이미 있다
- `Config.stop_limit`, `Config.team.isolation`, `Config.orca`와 하위 명령 `tasks`, `handoff`, `worktree`의 등록은 리드가 만들었다. `config.py`, `cli.py`, `template.py`, `Checkers.md`, 규칙 문서는 리드가 고친다. 바꿔야 하면 보고의 `막힌 점`이나 `근거`에 적는다.

### 포인터 규칙
- 공개 심볼마다 자기 설계 문서의 절을 가리키는 `@doc:`을 두고, 그 문서가 심볼을 링크한다. `Parallel.md`를 `@doc:`으로 가리키지 않는다. 한국어 문서, 영어 docstring을 쓴다. 새 의존성은 넣지 않는다(S5).
