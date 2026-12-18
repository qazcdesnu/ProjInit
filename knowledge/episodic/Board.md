# blackboard

이 문서는 리드가 작업자에게 주는 지금의 작업 기억이다. 형식은 [팀 규칙](../procedural/TeamRule.md#3-blackboard)을 따르며 리드만 쓴다. 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.

## 맡긴 일

### M17-T4 → team
- 목표: 팀을 실험 기능으로 표시하고, 작업자를 git worktree에 격리하는 선택지와, 작업자가 끝낼 때 검사에 실패하면 리드를 거치지 않고 되돌리는 자동 반려를 만든다.
- 범위: team의 쓰는 곳 안. `team.py`(`team on`의 안내), `guard.py`(worktree 안 경로), `report.py`(작업자 보고 hook), `templates/team/**`(역할 본문), 팀 skill(`team-assign`, `team-review`, `team-setup`). 설계 문서 `Team.md`에 절을 먼저 더한다.
- 완료 조건: (1) `team on`과 `team`(값 없이)의 출력, 팀 skill이 팀을 실험 기능이라 알린다. (2) `config.team.isolation == "worktree"`면 `team-assign` skill이 리드에게 Agent 도구의 `isolation: "worktree"`로 띄우라고 하고, 범위 hook(`guard`)이 이 저장소의 git worktree 안 경로를 그 worktree의 루트 기준 경로로 판정한다. Claude Code가 그 worktree를 어디에 만드는지와 그때 hook 입력의 경로·`cwd`가 어떤지는 공식 문서로 확인해 설계에 출처를 적는다. 확인하지 못한 것은 확인하지 못했다고 적는다. (3) 작업자가 `결과: 완료`로 끝내려 할 때 보고 hook이 맡은 작업의 완료 조건을 `projinit.tasks.run_criteria(project, work_id)`로 돌리고, 하나라도 실패하면 실패 요약으로 그 작업자를 되돌린다(막기). 같은 작업자·같은 작업에 3번까지이고, 넘으면 통과시키되 보고에 리드가 볼 표시를 남긴다. 횟수는 git 폴더 안에 둔다. 완료 조건이 없으면 지금과 같다. (4) `isolation = "worktree"`면 (3)에 더해 그 worktree에서 바뀐 파일이 역할의 `paths` 안인지 보고 밖이면 같은 방식으로 되돌린다. (5) `isolation = "none"`(기본)에서 지금 동작은 그대로다. (6) 검사는 `uv run python -m projinit.check_docs`, `uv run python -m projinit.check_pointers`와 자기 테스트를 통과한다(다른 역할이 고치는 중인 파일의 문제는 빼고 본다). 설계 문서를 코드보다 먼저 쓴다.
- 참고: `knowledge/semantic/design/Parallel.md` 1·5절, 결정 E58(완료 조건 실행은 task done과 작업자 보고 때만), S10(팀은 실험 기능). `projinit.tasks`는 이미 커밋되어 있다(`run_criteria`, `CriterionResult.describe`). 팀 규칙 문서와 README는 리드가 고친다. 필요한 문장은 보고에 적는다.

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

## 공유 요약

### 설정은 이미 있다
- `Config.stop_limit`, `Config.team.isolation`, `Config.orca`와 하위 명령 `tasks`, `handoff`, `worktree`의 등록은 리드가 만들었다. `config.py`, `cli.py`, `template.py`, `Checkers.md`, 규칙 문서는 리드가 고친다. 바꿔야 하면 보고의 `막힌 점`이나 `근거`에 적는다.

### 포인터 규칙
- 공개 심볼마다 자기 설계 문서의 절을 가리키는 `@doc:`을 두고, 그 문서가 심볼을 링크한다. `Parallel.md`를 `@doc:`으로 가리키지 않는다. 한국어 문서, 영어 docstring을 쓴다. 새 의존성은 넣지 않는다(S5).
