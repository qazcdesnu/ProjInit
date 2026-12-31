# blackboard

이 문서는 리드가 작업자에게 주는 지금의 작업 기억이다. 형식은 [팀 규칙](../procedural/TeamRule.md#3-blackboard)을 따르며 리드만 쓴다. 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.

## 맡긴 일

### M28-T5 → core

- 목표: 읽기만 하는 git 명령(`git merge-base`, `git merge-tree`)이 `merge`로 읽혀 막히지 않게 한다
- 범위: `src/projinit/git_writes.py`의 `_GIT_WRITE_RE`와 `tests/unit/test_git_writes.py`, 필요하면 Checkers.md 21절의 `find_git_write` 설명 한 줄. worktree 격리를 켠 첫 실행이므로 자기 worktree에서만 일한다
- 완료 조건: (1) `git merge-base …`는 `--is-ancestor`가 있어도 통과한다. (2) `git merge-tree`는 통과한다. 작업 트리의 파일을 바꾸는 `git merge-file`은 `-p`나 `--stdout`이 없으면 막고, 명령 이름 뒤에 `-`가 이어지는 다른 이름을 잘못 읽지 않는다. (3) `git merge x`와 지금 막는 다른 명령은 그대로 막는다. (4) `test_git_writes`와 `test_guard`가 통과한다
- 참고: `git checkout-index`, `git commit-tree`, `git apply`처럼 이름이 이어지거나 저장소에 쓰는 명령을 새로 풀지 않는다. 보고에 지금 폴더(`pwd`)와 `git log --oneline -1`을 적는다

### M28-T5 → english

- 목표: 영어 검증 도구 규칙의 PR 순서 검사 예시를 한국어 원본과 같게 한다
- 범위: `src/projinit/templates/en/knowledge/procedural/VerificationTools.md` 13절의 `gh pr list` 한 줄. worktree 격리를 켠 첫 실행이므로 자기 worktree에서만 일한다
- 완료 조건: (1) `--state open` 뒤에 `--limit 200`이 있고 한국어 원본의 줄과 같다. (2) `uv run python -m unittest tests.unit.test_language_parity tests.unit.test_template`이 통과한다
- 평가: 간단
- 참고: 보고에 지금 폴더(`pwd`)와 `git log --oneline -1`을 적는다

## 공유 요약

### 지금 상태
v1.2.1(M27, 검사와 CI 개선)을 릴리스했다. 다음은 M28(1.2.2, 팀 안정화), M29(1.2.3, 팀 효율화)이고, 1.2.x가 안정된 뒤 M26(1.3.0)을 시작한다. 기준은 `knowledge/semantic/vision/Vision12x.md`다.

이전: M20(처음 쓰는 경험과 도움말)을 닫고 0.14.0을 준비했다. 도움말 원본(`src/projinit/help/ko/`), `projinit help`·`status`, `guide` skill, 첫 작업의 설정 안내, 웹 시작 문장이 들어갔다. 설계는 `knowledge/semantic/design/Guide.md`, 릴리스 절차는 `knowledge/semantic/design/Package.md` 11절이다.

### 작업 순서
- 설계 문서를 먼저 고치고, 공개 심볼의 목업(`@stub: <작업 ID>`)을 만든 뒤 구현하고 표시를 지운다. 공개 심볼마다 자기 설계 문서의 절을 가리키는 `@doc:`을 두고, 그 문서가 심볼을 링크한다. 한국어 문서, 영어 docstring을 쓴다. 새 의존성은 넣지 않는다(S5).
- 두 작업이 같은 작업 트리에서 함께 돈다. 상대가 고치는 중인 파일 때문에 전체 검사가 실패하면 자기 파일의 문제인지 먼저 가린다. 테스트는 모듈을 네다섯 묶음으로 나눠 한 번에 동시에 돌린다.
- git 쓰기는 리드만 한다. 임시 저장소를 만드는 코드는 그 폴더가 저장소의 루트인지 확인한 뒤에만 커밋한다.
