# blackboard

이 문서는 리드가 작업자에게 주는 지금의 작업 기억이다. 형식은 [팀 규칙](../procedural/TeamRule.md#3-blackboard)을 따르며 리드만 쓴다. 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.

## 맡긴 일

### M22-T4 → english

- 목표: 영어 README(`README.md`)를 1.0 기준으로 새로 쓴다. 한국어판의 번역이 아니라, 처음 보는 영어 사용자가 무엇을 알아야 하는지 분석해 목차부터 새로 짠다.
- 범위: `README.md`만 고친다. 한국어판 `README.ko.md`는 리드가 따로 고친다.
  - 먼저 읽는 사람을 분석한다. 예: GitHub에서 처음 본 개발자(Claude Code나 Codex를 쓰는)가 1분 안에 "무엇이고, 왜 쓰고, 어떻게 시작하는지"를 알아야 하고, 쓰기 시작한 사용자가 나중에 찾아올 것(설정, 갱신, 팀, Orca, 명령)은 뒤에 둔다. 분석과 목차를 보고에 적는다.
  - 1.0 기준 내용: 시작하는 세 길(템플릿 저장소 `qazcdesnu/projinit-template-en`의 "Use this template", Claude Code 웹에 붙여 넣는 시작 문장, 터미널의 `uvx ... projinit init --language en`), 만들어지는 것, 매일 쓰는 흐름, 갱신(`projinit upgrade`), 1.x 호환성 약속(`knowledge/semantic/design/Compatibility.md`, 도움말 `upgrade` 주제의 "What 1.x keeps"), 자료 폴더(`reference/`, `legacy/`, `private/`, 데이터 폴더 `localdata/`, 비밀값은 저장소 밖), 팀(실험 기능), Orca와 함께 쓰기(지금 README의 절차는 실제로 확인한 순서라 내용을 지키고 다듬기만 한다), 요구 사항, ProjInit 개발.
  - 지켜야 할 것: 도움말에서 만드는 세 영역(`<!-- projinit:help setup -->`, `topics`, `commands`와 닫는 줄)은 그대로 두고 안을 손으로 고치지 않는다(`tests/unit/test_help.py`가 도움말 원본과 견준다). 지금 버전 `v0.16.0`을 적는다(`tests/unit/test_release.py`). 링크는 저장소 안 경로로 하고 `private/` 안은 링크하지 않는다. 사실과 다른 기능을 적지 않는다. 확실하지 않으면 도움말(`uv run projinit help <주제>`)과 설계 문서로 확인한다.
  - 문체: 짧은 문장, 평이한 영어, 명령은 코드 블록. 지금보다 짧게(지금 464줄) 하되 필요한 것은 빼지 않는다.
- 완료 조건: 아래를 모두 채운다.
  - 보고에 읽는 사람 분석과 새 목차가 있고, README가 그 목차대로다.
  - 위 1.0 기준 내용이 모두 들어 있다.
  - `uv run python -m unittest tests.unit.test_help tests.unit.test_release`가 통과하고, `.venv/bin/python -m projinit.check_docs --root .`가 통과한다.
  - 한국어 README와 사실(명령, 설정 이름, 기본값)이 어긋나지 않는다(한국어판의 문장 구성은 달라도 된다).
- 참고: 지금 `README.md`, `README.ko.md`, `src/projinit/help/en/*.md`, `knowledge/semantic/vision/VisionV1.md` 8·9절, `knowledge/semantic/design/Compatibility.md`, `knowledge/semantic/design/Language.md`, 사용자 결정 E316, E320, E302.

## 공유 요약

### 지금 상태
M21(한국어·영어)을 v0.15.0으로 냈고 M22(v1.0)를 시작했다. v1.0 완료 기준 점검 결과는 knowledge/semantic/vision/V1Readiness.md에 있다.

이전: M20(처음 쓰는 경험과 도움말)을 닫고 0.14.0을 준비했다. 도움말 원본(`src/projinit/help/ko/`), `projinit help`·`status`, `guide` skill, 첫 작업의 설정 안내, 웹 시작 문장이 들어갔다. 설계는 `knowledge/semantic/design/Guide.md`, 릴리스 절차는 `knowledge/semantic/design/Package.md` 11절이다.

### 작업 순서
- 설계 문서를 먼저 고치고, 공개 심볼의 목업(`@stub: <작업 ID>`)을 만든 뒤 구현하고 표시를 지운다. 공개 심볼마다 자기 설계 문서의 절을 가리키는 `@doc:`을 두고, 그 문서가 심볼을 링크한다. 한국어 문서, 영어 docstring을 쓴다. 새 의존성은 넣지 않는다(S5).
- 두 작업이 같은 작업 트리에서 함께 돈다. 상대가 고치는 중인 파일 때문에 전체 검사가 실패하면 자기 파일의 문제인지 먼저 가린다. 테스트는 모듈을 네다섯 묶음으로 나눠 한 번에 동시에 돌린다.
- git 쓰기는 리드만 한다. 임시 저장소를 만드는 코드는 그 폴더가 저장소의 루트인지 확인한 뒤에만 커밋한다.
