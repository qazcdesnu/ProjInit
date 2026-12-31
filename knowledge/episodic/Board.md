# blackboard

이 문서는 리드가 작업자에게 주는 지금의 작업 기억이다. 형식은 [팀 규칙](../procedural/TeamRule.md#3-blackboard)을 따르며 리드만 쓴다. 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.

## 맡긴 일

### M28-T3 → core

- 목표: 팀 가드가 놓치는 `sh -c 'git commit …'`과 `git revert`를 막고, 아무것도 지우지 않는 `git clean -n`은 허용한다
- 범위: 팀 가드 모듈의 git 쓰기 판정과 그 단위 테스트. 설계는 `knowledge/semantic/design/Team.md` 4절(리드가 고쳤다). 역할마다의 판정이나 hook 입력을 읽는 부분은 M28-T7에서 바꾸므로 건드리지 않는다
- 완료 조건: (1) `git revert`를 막는다. (2) `sh`, `bash`, `zsh`의 `-c`(묶은 `-lc` 포함)와 `eval`에 따옴표로 넘긴 git 쓰기 명령을 막고, 셸 안의 셸도 막는다. (3) `git clean -n`, `git clean -nd`, `git clean --dry-run`은 허용하고 `-n`이 없는 `clean`은 지금처럼 막는다. (4) `echo "git commit"`, `git log --grep=commit`, `sh -c 'git status'`처럼 쓰지 않는 명령을 막지 않는다. (5) 지금 막거나 허용하는 경우의 테스트가 그대로 통과한다. (6) 이상한 입력(닫히지 않은 따옴표, 매우 긴 명령)에서 오류나 눈에 띄는 느려짐이 없다. (7) 관련 단위 테스트, `uv run python -m projinit.check_pointers`, `uv run python -m projinit.check_docs` 통과
- 참고: 의존성을 더하지 않는다(S5). 표준 라이브러리 `shlex`는 써도 된다

## 공유 요약

### 지금 상태
v1.2.1(M27, 검사와 CI 개선)을 릴리스했다. 다음은 M28(1.2.2, 팀 안정화), M29(1.2.3, 팀 효율화)이고, 1.2.x가 안정된 뒤 M26(1.3.0)을 시작한다. 기준은 `knowledge/semantic/vision/Vision12x.md`다.

이전: M20(처음 쓰는 경험과 도움말)을 닫고 0.14.0을 준비했다. 도움말 원본(`src/projinit/help/ko/`), `projinit help`·`status`, `guide` skill, 첫 작업의 설정 안내, 웹 시작 문장이 들어갔다. 설계는 `knowledge/semantic/design/Guide.md`, 릴리스 절차는 `knowledge/semantic/design/Package.md` 11절이다.

### 작업 순서
- 설계 문서를 먼저 고치고, 공개 심볼의 목업(`@stub: <작업 ID>`)을 만든 뒤 구현하고 표시를 지운다. 공개 심볼마다 자기 설계 문서의 절을 가리키는 `@doc:`을 두고, 그 문서가 심볼을 링크한다. 한국어 문서, 영어 docstring을 쓴다. 새 의존성은 넣지 않는다(S5).
- 두 작업이 같은 작업 트리에서 함께 돈다. 상대가 고치는 중인 파일 때문에 전체 검사가 실패하면 자기 파일의 문제인지 먼저 가린다. 테스트는 모듈을 네다섯 묶음으로 나눠 한 번에 동시에 돌린다.
- git 쓰기는 리드만 한다. 임시 저장소를 만드는 코드는 그 폴더가 저장소의 루트인지 확인한 뒤에만 커밋한다.
