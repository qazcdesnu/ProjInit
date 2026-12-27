# blackboard

이 문서는 리드가 작업자에게 주는 지금의 작업 기억이다. 형식은 [팀 규칙](../procedural/TeamRule.md#3-blackboard)을 따르며 리드만 쓴다. 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.

## 맡긴 일

### I72 → core

- 목표: `private/`를 "커밋하지 않는 로컬 자료" 한 뜻으로 정리한다(GitHub #71). 평가자의 `private/` 예외를 없애고, 프로그램이 만드는 데이터를 둘 데이터 폴더 설정을 더하고, 비밀값처럼 보이는 파일을 알린다.
- 범위: 사용자 결정 E288대로 아래를 한다. 고칠 파일은 예다.
  - 평가자 예외 없애기: `src/projinit/guard.py`의 평가자 `private/` 차단, `src/projinit/templates/ko/team/evaluator.md`와 `templates/en/team/evaluator.md`의 "(`private/` 제외)", `knowledge/semantic/design/Team.md` 표. 리드, 작업자, 평가자가 모두 `private/`를 읽는다. 평가자는 여전히 아무것도 쓰지 않는다.
  - 데이터 폴더 설정 `[paths] data`(기본 `"data"`): `config.py`(키 표, 기본값, `Project.data_dir`), 초기화와 갱신이 `.gitignore`에 `/data/` 줄을 넣는다(`private`과 같은 방식, 다른 줄은 건드리지 않음, 폴더는 만들지 않음). `check_materials`가 데이터 폴더가 git에서 빠졌는지와 이미 추적되는 파일이 없는지 `private`처럼 본다. 데이터 폴더는 링크 금지 대상이 아니며 세션 시작 안내에 목록을 싣지 않는다. 도움말(`help/ko`, `help/en`의 설정 주제)에 키를 적는다.
  - 비밀값 이름 경고: `check_materials`가 `private/`와 데이터 폴더에서 비밀값처럼 보이는 이름(예: `.env`, `.env.*`, `*.pem`, `*.key`, `*.p12`, `id_rsa*`, `*credential*`, `*secret*`, `*token*`, `*session*`, 대소문자 무시)을 찾으면 알린다. 내용은 읽지 않는다. 커밋과 검사를 막지 않는 알림이다(지금 검사기에 막지 않는 알림 방식이 있으면 그것을 쓰고, 없으면 출력만 하고 종료 코드는 바꾸지 않는다). 메시지는 "에이전트가 읽으면 모델로 전송된다. 저장소 밖(사용자 설정 폴더나 비밀 보관소)으로 옮긴다"는 뜻.
  - 세션 시작 안내 한 줄: `private/` 목록 앞의 안내에 "커밋하지 않는 로컬 자료다. 읽어도 되지만 읽은 내용은 모델로 전송된다"는 뜻을 더한다(ko/en).
  - 갱신 알림: `projinit upgrade`가 끝날 때 `private/`나 데이터 폴더에 비밀값처럼 보이는 파일이 있으면 파일 수와 몇 개 이름, 옮길 곳을 알린다. 파일은 옮기지 않는다.
  - 설계 문서: `Materials.md`(폴더 셋의 뜻과 비밀값의 자리), `Team.md`, `Upgrade.md`, `Checkers.md`에서 바뀐 동작을 고친다.
  - 규칙 문서(`knowledge/procedural/**`, 템플릿의 `knowledge/**`)는 리드가 고치므로 건드리지 않는다.
- 완료 조건: 아래를 모두 채운다.
  - 평가자 역할로 `private/` 안 파일을 Read해도 guard가 막지 않는 테스트가 있고 통과한다. 평가자의 쓰기와 git 쓰기 차단은 그대로다.
  - `[paths] data` 기본값과 다른 값에서 초기화와 갱신이 `.gitignore`에 줄을 한 번만 넣는 테스트, 데이터 폴더 파일이 git에 추적되면 `check_materials`가 문제로 내는 테스트가 통과한다.
  - 비밀값 이름 경고가 나오되 종료 코드가 0인 테스트, 내용을 읽지 않는 것, 이름이 평범하면 나오지 않는 것이 테스트로 있다.
  - 세션 시작 안내의 새 줄이 ko/en 모두 나온다. upgrade 알림이 테스트로 있다.
  - 도움말 검사(`tests/unit/test_help.py`)와 언어 대응 검사(`tests/unit/test_language_parity.py`)가 통과한다. 새 메시지는 영어 글도 채운다.
  - 단위 테스트 전체와 시나리오 테스트 전체가 통과한다(`uv run python -m unittest discover -s tests/unit -t .`, `uv run python -m unittest discover -s tests/scenario -t .`를 나란히).
- 참고: GitHub #71의 지적(평가자 예외의 까닭이 없음, Bash로는 뚫림, 비밀값과 데이터의 자리 없음). `knowledge/semantic/design/Materials.md`, `Team.md` 2절 표, `config.py`의 `private` 처리(`in_private`, `private_dir`), `init.py`의 `.gitignore` 처리, `check_materials.check_private`. 새 설정 키는 1.0 호환성 약속에 든다.

## 공유 요약

### 지금 상태
M21(한국어·영어)을 v0.15.0으로 냈고 M22(v1.0)를 시작했다. v1.0 완료 기준 점검 결과는 knowledge/semantic/vision/V1Readiness.md에 있다.

이전: M20(처음 쓰는 경험과 도움말)을 닫고 0.14.0을 준비했다. 도움말 원본(`src/projinit/help/ko/`), `projinit help`·`status`, `guide` skill, 첫 작업의 설정 안내, 웹 시작 문장이 들어갔다. 설계는 `knowledge/semantic/design/Guide.md`, 릴리스 절차는 `knowledge/semantic/design/Package.md` 11절이다.

### 작업 순서
- 설계 문서를 먼저 고치고, 공개 심볼의 목업(`@stub: <작업 ID>`)을 만든 뒤 구현하고 표시를 지운다. 공개 심볼마다 자기 설계 문서의 절을 가리키는 `@doc:`을 두고, 그 문서가 심볼을 링크한다. 한국어 문서, 영어 docstring을 쓴다. 새 의존성은 넣지 않는다(S5).
- 두 작업이 같은 작업 트리에서 함께 돈다. 상대가 고치는 중인 파일 때문에 전체 검사가 실패하면 자기 파일의 문제인지 먼저 가린다. 테스트는 모듈을 네다섯 묶음으로 나눠 한 번에 동시에 돌린다.
- git 쓰기는 리드만 한다. 임시 저장소를 만드는 코드는 그 폴더가 저장소의 루트인지 확인한 뒤에만 커밋한다.
