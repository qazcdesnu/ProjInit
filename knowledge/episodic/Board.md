# blackboard

이 문서는 리드가 작업자에게 주는 지금의 작업 기억이다. 형식은 [팀 규칙](../procedural/TeamRule.md#3-blackboard)을 따르며 리드만 쓴다. 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.

## 맡긴 일

### M21-T4 → core
- 목표: 사람에게 보이는 메시지(오류, 알림, 검사기의 문제 설명, hook의 안내, `--help`의 설명, `status`·`handoff`·`help`의 출력)를 Language.md 5.1절의 메시지 표(`t`)로 감싸고 영어 메시지를 채운다. 영어 프로젝트에서 명령과 검사기가 영어로 말하고, 한국어 프로젝트는 한 글자도 바뀌지 않는다.
- 범위: `src/projinit/**`(리드 파일인 `cli.py`, `config.py`, `init.py`, `template.py`, `check_template.py`, `check_hooks.py`, `upgrade.py`, `workflow.py`, `managed.py`, `migrations.py`, `doclib.py`도 이 일에서는 고친다. `src/projinit/templates/**`와 `src/projinit/help/**`는 고치지 않는다), `tests/**`(다만 `tests/unit/test_language_parity.py`는 english의 것), `knowledge/semantic/design/Language.md`의 구현 절. 영어 템플릿과 영어 도움말 글(M21-T5, M21-T6)은 쓰지 않는다.
- 완료 조건: (1) `src/projinit/*.py`의 사람에게 보이는 한국어 글이 모두 `t("<한국어 글>", 이름=값)`을 거친다. 값 자리는 `{이름}`이다. `@doc:` 줄, 주석, docstring, `migrate.py`, `migrations.py`의 옛 이전 단계 설명, 기억 검색의 한국어 처리(`memory.korean_stem`)는 그대로 둔다. M21-T3이 메시지로 남긴 것(문제 설명 안의 낱말, `rules candidates`의 후보 종류, 갱신 미리 보기의 동작 이름, 신호 열쇠의 자리표시 `<값>`·`<경로>`, `handoff`와 `status`의 출력, `board.py`가 역할 안내에 쓰는 글)도 한다. 메시지 안에서 낱말을 말할 때는 낱말 표의 값을 값으로 넣는다. (2) `help.COMMANDS`의 요약과 `UNGUIDED`의 이유, argparse의 설명과 인자 도움말, `projinit --help`(help.usage)와 없는 명령의 안내도 `t`를 거친다. argparse가 스스로 내는 영어(`usage:`, `options:`)는 그대로 둔다. (3) `lang/en.py`의 메시지 표에 모든 열쇠의 영어 글이 있다. 영어 글은 쉬운 낱말과 짧은 문장으로 쓰고, 낱말은 영어 낱말 표의 것을 쓴다. 규칙 문서의 절을 가리킬 때는 영어 문서 이름과 같은 절 번호를 쓴다(예: "task management rules 4.9"). 영어 문서 이름은 Language.md 4.3절의 끝 문단을 따른다. (4) 단위 테스트가 본다: 코드의 모든 `t` 첫 인자가 글자 그대로다(f-string이나 변수가 아니다), 모든 열쇠가 영어 표에 있고 두 글의 `{이름}`이 같다, 표에 코드가 쓰지 않는 열쇠가 없다, 영어 표에 한글이 없다, `src/projinit/*.py`의 한글 문자열 글자가 (1)에서 그대로 두기로 한 것과 `t`의 열쇠뿐이다. (5) 영어 프로젝트로 도는 테스트가 메시지가 영어인 것을 몇 곳에서 본다(검사기 하나의 문제 설명, 기록 명령의 오류, hook의 안내, `projinit --help`를 `PROJINIT_LANGUAGE=en`으로). (6) 개선 보고 링크(`feedback.issue_link`)가 영어 프로젝트에서는 `template=feedback-en.yml`을 쓴다(리드가 `.github/ISSUE_TEMPLATE/feedback-en.yml`을 더했다). (7) `uv run projinit check` 통과. 한국어 테스트는 기대 값을 바꾸지 않고 통과한다. 한국어 출력이 전과 같은지 HEAD의 코드와 견줘 몇 흐름을 확인한다. (8) Language.md 구현 절에 메시지 표의 모양과 쓰는 법, 새 메시지를 더할 때 할 일을 적었다.
- 참고: `knowledge/semantic/design/Language.md` 5.1절, 5.2절, 4.3절의 끝 문단, 6절, 9.7절. 결정 S17. M21-T5(english)가 같은 때에 `src/projinit/templates/en/**`와 `tests/unit/test_language_parity.py`를 쓴다. 겹치지 않게 그 둘은 건드리지 않는다. 전체 검사는 느리므로 끝에 한 번만 돌린다.
- 고칠 점: (english 보고 뒤 리드가 더함) 1. `tests/unit/test_lang.py`의 `test_a_language_without_templates_fails_and_writes_nothing`이 영어 폴더가 없다고 가정해 실패한다. 임시 `TEMPLATES_ROOT`에서 영어 폴더를 지우게 고친다. 2. 영어 메시지를 영어 VerificationTools의 출력 글(`parse failed`, `projinit.toml:<line>: settings error: <message>`, `PR #<n>:1: does not include PR #<n> (<branch>)`)과 맞춘다. 3. `template.RULE_DOCS_BUDGET`을 언어별 사전(`ko` 162_584, `en` 155_000)으로 하고 `test_template`의 예산 테스트가 언어마다 본다.

## 공유 요약

### 지금 상태
M20(처음 쓰는 경험과 도움말)을 닫고 0.14.0을 준비했다. 도움말 원본(`src/projinit/help/ko/`), `projinit help`·`status`, `guide` skill, 첫 작업의 설정 안내, 웹 시작 문장이 들어갔다. 설계는 `knowledge/semantic/design/Guide.md`, 릴리스 절차는 `knowledge/semantic/design/Package.md` 11절이다.

### 작업 순서
- 설계 문서를 먼저 고치고, 공개 심볼의 목업(`@stub: <작업 ID>`)을 만든 뒤 구현하고 표시를 지운다. 공개 심볼마다 자기 설계 문서의 절을 가리키는 `@doc:`을 두고, 그 문서가 심볼을 링크한다. 한국어 문서, 영어 docstring을 쓴다. 새 의존성은 넣지 않는다(S5).
- 두 작업이 같은 작업 트리에서 함께 돈다. 상대가 고치는 중인 파일 때문에 전체 검사가 실패하면 자기 파일의 문제인지 먼저 가린다. 테스트는 모듈을 네다섯 묶음으로 나눠 한 번에 동시에 돌린다.
- git 쓰기는 리드만 한다. 임시 저장소를 만드는 코드는 그 폴더가 저장소의 루트인지 확인한 뒤에만 커밋한다.
