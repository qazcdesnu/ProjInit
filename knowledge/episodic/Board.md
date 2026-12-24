# blackboard

이 문서는 리드가 작업자에게 주는 지금의 작업 기억이다. 형식은 [팀 규칙](../procedural/TeamRule.md#3-blackboard)을 따르며 리드만 쓴다. 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.

## 맡긴 일

### M20-T3 → core
- 목표: `projinit status`와 사람이 읽는 `projinit --help`의 글을 만든다. 설계는 `knowledge/semantic/design/Guide.md`의 3.2절, 3.3절, 3.4절, 6절, 8.2절이다.
- 범위: `src/projinit/status.py`(새 파일, `main(argv)`), `src/projinit/help.py`에 `usage()`(3.2절의 글 전체를 문자열로)와 `unknown_command(name)`(모르는 명령일 때 표준 오류에 적을 글)을 더하고 `COMMANDS`에 `status`를 넣기, `src/projinit/run_checks.py`의 실패 안내에 `help checks` 한 줄, `tests/unit/test_status.py`, `tests/unit/test_help.py`, 주제 글에서 `status`를 안내할 곳, Guide.md의 구현 절. `cli.py`와 `tests/unit/test_cli.py`는 리드 파일이라 건드리지 않는다. 리드가 보고를 받은 뒤 `cli.py`에 `status`와 `usage()`를 연결한다. 그때까지 `test_help`의 "명령 표와 COMMANDS가 같다" 검사가 `status` 때문에 실패하는 것은 보고에 적기만 한다.
- 완료 조건: (1) `python -m projinit.status`가 3.3절의 여덟 줄을 보이고 줄마다 도움말 주제를 적으며, `--json`, `--root`, `--offline`을 받고, 초기화하지 않은 폴더면 종료 코드 1이고, 읽지 못한 줄은 "확인하지 못함"으로 두며 아무것도 쓰지 않는다. (2) 새 버전 여부는 3.4절대로 `git ls-remote --tags`를 3초 제한으로 부르고 실패하면 "새 버전 확인하지 못함"이며, 테스트는 네트워크를 쓰지 않는다(부르는 곳을 갈아 끼운다). (3) `help.usage()`가 3.2절의 세 종류를 차례로 한국어로 보이고 명령의 종류가 3.2절의 표와 같으며 끝에 `projinit help`를 안내한다. (4) 일괄 실행이 실패로 끝날 때 `<projinit> help checks`를 안내하는 줄이 한 번 나온다. (5) `uv run python -m unittest tests.unit.test_status tests.unit.test_help tests.unit.test_run_checks`가 통과하고(위의 `status` 연결 검사 하나는 예외), 새 공개 심볼마다 `@doc:`이 있고 Guide.md가 링크한다.
- 참고: S16, S5(새 의존성 없음). 팀·검토 대기·진행 중·초안을 읽는 함수는 이미 있는 것(`team.py`, `records.py`, `feedback.py`, `session_context.py`)을 쓴다. 전체 검사는 끝에 한 번만 돌리고 테스트를 겹쳐 띄우지 않는다. 리드가 같은 작업 트리에서 `init.py`와 규칙 문서(M20-T4)를 고치는 중이라, 전체 검사가 그 파일 때문에 실패하면 자기 파일의 문제인지 먼저 가린다.

## 공유 요약

### 지금 상태
0.13.0을 릴리스했고 M20(처음 쓰는 경험과 도움말)을 하는 중이다. 설계는 `knowledge/semantic/design/Guide.md`다. 도움말 원본은 패키지의 `src/projinit/help/ko/`에 한 벌만 두고 프로젝트에 복사하지 않는다.

### 작업 순서
- 설계 문서를 먼저 고치고, 공개 심볼의 목업(`@stub: <작업 ID>`)을 만든 뒤 구현하고 표시를 지운다. 공개 심볼마다 자기 설계 문서의 절을 가리키는 `@doc:`을 두고, 그 문서가 심볼을 링크한다. 한국어 문서, 영어 docstring을 쓴다. 새 의존성은 넣지 않는다(S5).
- 두 작업이 같은 작업 트리에서 함께 돈다. 상대가 고치는 중인 파일 때문에 전체 검사가 실패하면 자기 파일의 문제인지 먼저 가린다. 테스트는 모듈을 네다섯 묶음으로 나눠 한 번에 동시에 돌린다.
- git 쓰기는 리드만 한다. 임시 저장소를 만드는 코드는 그 폴더가 저장소의 루트인지 확인한 뒤에만 커밋한다.
