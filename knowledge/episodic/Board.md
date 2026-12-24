# blackboard

이 문서는 리드가 작업자에게 주는 지금의 작업 기억이다. 형식은 [팀 규칙](../procedural/TeamRule.md#3-blackboard)을 따르며 리드만 쓴다. 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.

## 맡긴 일

### M20-T2 → core
- 목표: 도움말 원본 한 벌과 `projinit help`를 만든다. 설계는 `knowledge/semantic/design/Guide.md`의 2절, 3.1절, 7절, 8.1절이다.
- 범위: `src/projinit/help.py`(새 파일: `TOPICS`, `COMMANDS`, `UNGUIDED`, 주제 읽기와 보여 주기, `main`), `src/projinit/help/ko/*.md`(주제 글 열둘), `tests/unit/test_help.py`, 설계 문서 Guide.md에 구현 절(공개 심볼 링크) 더하기. `cli.py`의 `help` 연결, `guide` skill, `template.py`의 skill 목록, 플러그인 skill은 리드가 이미 했거나 하고 있으니 건드리지 않는다. `status`와 `projinit --help`의 글은 M20-T3이라 이번에 만들지 않는다. `COMMANDS`에는 지금 `cli.py`에 있는 명령만 넣는다(`status`는 T3에서 더한다).
- 완료 조건: (1) `uv run projinit help`가 주제 열둘의 열쇠·제목·한 줄 설명을 보이고, `help <주제>`가 글을 보이며 프로젝트 안이면 `지금 값` 절이 붙고, `help <명령>`이 그 명령의 주제를 보이고, 모르는 이름이면 종료 코드 1이다(Guide.md 3.1절). (2) 주제 글 열둘이 Guide.md 2.2절의 형식을 지키고, `<projinit>`이 프로젝트 안에서는 그 프로젝트의 실행 명령으로 바뀐다. (3) `tests/unit/test_help.py`가 Guide.md 7절의 1~6을 검사한다. 6은 `template.py`의 skill 목록에서 이름을 읽는다. (4) 주제 글의 내용이 지금 코드·규칙 문서·README와 맞는다(없는 명령이나 옵션을 적지 않는다). `setup`의 표와 절차는 Guide.md 5절과 같다. 5.2절의 `init --refresh-common --agent`는 M20-T4에서 생기므로 글에는 적되 지금 동작을 확인하려 하지 않는다. (5) `uv run python -m unittest tests.unit.test_help`와 `uv run projinit check`가 통과한다. 새 공개 심볼마다 `@doc:`이 있고 Guide.md가 링크한다.
- 참고: S16(도움말 결정), S5(새 의존성 없음). 주제 글은 한국어이고 처음 쓰는 사람이 읽는다: 짧은 문장, 낱말은 `terms`에 있는 것만. 내용의 출처는 README, `knowledge/procedural/*.md`, 각 명령의 `--help`다.

## 공유 요약

### 지금 상태
0.13.0을 릴리스했고 M20(처음 쓰는 경험과 도움말)을 하는 중이다. 설계는 `knowledge/semantic/design/Guide.md`다. 도움말 원본은 패키지의 `src/projinit/help/ko/`에 한 벌만 두고 프로젝트에 복사하지 않는다.

### 작업 순서
- 설계 문서를 먼저 고치고, 공개 심볼의 목업(`@stub: <작업 ID>`)을 만든 뒤 구현하고 표시를 지운다. 공개 심볼마다 자기 설계 문서의 절을 가리키는 `@doc:`을 두고, 그 문서가 심볼을 링크한다. 한국어 문서, 영어 docstring을 쓴다. 새 의존성은 넣지 않는다(S5).
- 두 작업이 같은 작업 트리에서 함께 돈다. 상대가 고치는 중인 파일 때문에 전체 검사가 실패하면 자기 파일의 문제인지 먼저 가린다. 테스트는 모듈을 네다섯 묶음으로 나눠 한 번에 동시에 돌린다.
- git 쓰기는 리드만 한다. 임시 저장소를 만드는 코드는 그 폴더가 저장소의 루트인지 확인한 뒤에만 커밋한다.
