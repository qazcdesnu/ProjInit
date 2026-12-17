# blackboard

이 문서는 리드가 작업자에게 주는 지금의 작업 기억이다. 형식은 [팀 규칙](../procedural/TeamRule.md#3-blackboard)을 따르며 리드만 쓴다. 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.

## 맡긴 일

### M17-T2 → records
- 목표: 로드맵 태스크와 이슈에 `의존`, `쓰기 범위`, `완료 조건` 필드를 두고, 시작할 수 있는 작업을 계산하는 `projinit tasks`와 완료 조건 실행을 만든다.
- 범위: records의 쓰는 곳 안. 새 모듈 `src/projinit/tasks.py`(`main` 포함, `cli.py`에는 이미 등록됨), `check_tasks.py`의 필드 읽기와 검사, `records.py`의 `task start`·`task done`. 설계 문서 `knowledge/semantic/design/Tasks.md`를 먼저 쓴다.
- 완료 조건: (1) 세 필드를 로드맵과 이슈에서 읽고, 없는 ID·자기 자신·순환 의존과 인라인 코드가 아닌 값을 문제로 보고한다. (2) `task start`는 의존 작업이 `[x]`가 아니면 거부한다. (3) `task done`은 일괄 검사 뒤 완료 조건을 저장소 루트에서 돌려 하나라도 실패하면 아무것도 쓰지 않는다(`--verify`를 주어도 돌린다). (4) `run_criteria(project, work_id)` 같은 공개 함수로 완료 조건 실행을 떼어 내 다른 모듈이 쓸 수 있고, 명령마다 시간 제한이 있다. (5) `projinit tasks [--ready] [--json]`의 출력과 JSON 필드가 설계 2절과 같고 `--ready`가 네 조건을 모두 본다. (6) glob 겹침 판정은 확실히 겹치지 않을 때만 안 겹친다고 한다. (7) 필드가 없는 작업은 지금과 똑같이 돈다. (8) 검사는 `uv run python -m projinit.check_docs`, `uv run python -m projinit.check_pointers`와 자기 테스트를 통과한다(다른 역할이 고치는 중인 파일의 문제는 빼고 본다).
- 참고: `knowledge/semantic/design/Parallel.md` 1·2절, 결정 E58. 기록 명령의 쓰기·되돌리기 방식은 `Records.md`. 기록 조각(6.1절)은 이번 일이 아니다.

### M17-T3 → longrun
- 목표: 자율 실행의 Stop 반복 상한과, 기록에서 계산하는 맥락 인계를 만든다.
- 범위: longrun의 쓰는 곳 안. `run_checks.py`의 Stop 처리, 새 모듈 `src/projinit/handoff.py`(`main` 포함, `cli.py`에는 이미 등록됨), `session_context.py`. 설계 문서 `LongRun.md`에 절을 먼저 더한다.
- 완료 조건: (1) 검사가 통과하고 자율 실행에 남은 태스크가 있으면 진척 없이 `config.stop_limit`번까지 막고, 그다음은 놓아 주며 `멈춤`으로 바꾸라고 알린다. (2) 남은 태스크 목록이나 `HEAD`가 바뀌면 횟수가 0이 된다. (3) 횟수는 git 폴더 안에 세션 ID별로 두고, 딸린 worktree에서도 쓸 수 있으며, 파일이 깨졌거나 쓸 수 없어도 세션을 가두지 않는다. (4) 검사 실패와 실행이 없는 경우의 동작은 지금과 같다. (5) `projinit handoff`가 설계 4절의 내용을 짧게 출력하고, 세션 시작 안내가 진행 중인 작업이나 자율 실행이 있을 때만 넣는다. 안내의 길이에 상한이 있다. (6) Codex(`--agent codex`)에서도 출력 형식이 맞다. (7) 검사는 `uv run python -m projinit.check_docs`, `uv run python -m projinit.check_pointers`와 자기 테스트를 통과한다(다른 역할이 고치는 중인 파일의 문제는 빼고 본다).
- 참고: `knowledge/semantic/design/Parallel.md` 1·3·4절, 결정 E60과 잠정 결정 R12. `projinit.tasks`는 records가 만드는 중이므로, 다음에 시작할 수 있는 작업은 그 모듈이 없으면 빼고 있으면 쓰게 한다.

### M17-T5 → orca
- 목표: Orca 최소 결합의 파일 내용, worktree 점검, 어댑터, 기록 조각의 형식과 읽기·쓰기 함수를 만든다.
- 범위: orca의 쓰는 곳 안. 새 모듈 `orca.py`(파일 내용과 어댑터), `worktree.py`(`main` 포함, `cli.py`에는 이미 등록됨), `fragments.py`. 설계 문서 `knowledge/semantic/design/Orca.md`를 먼저 쓴다.
- 완료 조건: (1) `orca.yaml`과 `.worktreeinclude`의 내용을 돌려주는 함수가 있다(관리 파일 등록은 리드가 한다). `orca.yaml`의 키는 지금 Orca 공식 문서로 확인하고 출처를 설계에 적는다. (2) `projinit worktree setup`이 git hook 경로, 켠 에이전트의 hook 파일, 실행 명령을 점검해 문제면 종료 코드 1, 브랜치와 작업 ID가 이어지지 않으면 경고만 한다. `worktree archive`는 끝내지 않은 작업을 알리고 늘 0이다. (3) 딸린 worktree인지 판별하는 함수가 있다. (4) 조각은 `knowledge/episodic/tasks/<작업 ID>.md` 하나이고, 읽기·쓰기·목록 함수가 있으며 다른 모듈이 부를 수 있다. (5) 어댑터는 Orca가 있는지와 버전만 보고, 없어도 오류가 아니다. (6) 검사는 `uv run python -m projinit.check_docs`, `uv run python -m projinit.check_pointers`와 자기 테스트를 통과한다(다른 역할이 고치는 중인 파일의 문제는 빼고 본다).
- 참고: `knowledge/semantic/design/Parallel.md` 1·6절, `knowledge/semantic/vision/Integration.md` 5.2·5.4·5.7·5.9절, 결정 E59. 기록 명령이 조각을 쓰게 하는 일과 `task fold`는 records가 뒤에 한다.

## 공유 요약

### 설정은 이미 있다
- `Config.stop_limit`, `Config.team.isolation`, `Config.orca`와 하위 명령 `tasks`, `handoff`, `worktree`의 등록은 리드가 만들었다. `config.py`, `cli.py`, `template.py`, `Checkers.md`, 규칙 문서는 리드가 고친다. 바꿔야 하면 보고의 `막힌 점`이나 `근거`에 적는다.

### 포인터 규칙
- 공개 심볼마다 자기 설계 문서의 절을 가리키는 `@doc:`을 두고, 그 문서가 심볼을 링크한다. `Parallel.md`를 `@doc:`으로 가리키지 않는다. 한국어 문서, 영어 docstring을 쓴다. 새 의존성은 넣지 않는다(S5).
