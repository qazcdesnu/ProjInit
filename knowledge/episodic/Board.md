# blackboard

이 문서는 리드가 작업자에게 주는 지금의 작업 기억이다. 형식은 [팀 규칙](../procedural/TeamRule.md#3-blackboard)을 따르며 리드만 쓴다. 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.

## 맡긴 일

### I78 → core

- 목표: 설정 `projinit.agents`에 없는 에이전트로 일하면 그 에이전트가 명령 출력에서 알게 한다(사용자 결정 E357).
- 범위: 환경 변수로 지금 에이전트를 알아보는 함수를 둔다(`CLAUDECODE`가 있으면 claude, `CODEX_THREAD_ID`면 codex, `ANTIGRAVITY_CONVERSATION_ID`면 antigravity, 없으면 모름). 그 에이전트가 `agents`에 없으면 경고 한 줄을 낸다: 어느 에이전트가 빠졌는지와 더하는 명령(`init --refresh-common --agent ...`, 지금 목록에 그 에이전트를 더한 전체). 내는 곳: pre-commit과 commit-msg hook, `check`, `status`(사람용 줄과 `--json`에 새 키), 기록 명령(`task`, `event`, `issue`)의 출력. 종료 코드와 막음은 바꾸지 않는다. 같은 출력에 두 번 내지 않는다. 에이전트 hook 안(Stop, 세션 시작 등)에서는 그 에이전트가 이미 목록에 있으므로 따로 다룰 필요 없다. 메시지는 ko 원문과 `lang/en.py` 번역. 도움말 agents 주제(ko/en)와 설계 문서를 맞춘다. 규칙은 리드가 TaskRule 4.1의 6단계로 이미 넣었다(84bc61e).
- 완료 조건: (1) 세 환경 변수 각각과 없음, 목록에 있음·없음을 단위 테스트로 지킨다. (2) 목록에 없을 때 위 명령들의 출력에 경고 한 줄이 있고 종료 코드는 그대로다. (3) `python -m tests.compat`이 사라진 항목 없이 통과한다(새 json 키는 `--add`). (4) 단위·시나리오 테스트 전체가 통과한다. 테스트가 이 저장소를 돌리는 Claude Code의 `CLAUDECODE` 환경 변수에 흔들리지 않게 한다.
- 참고: M23-T2와 같은 파일을 건드리므로 M23-T2를 마친 뒤 한다. 리드가 실제 앱에서 확인했다: 에이전트가 돌린 명령의 환경에 `ANTIGRAVITY_AGENT=1`과 `ANTIGRAVITY_CONVERSATION_ID`가 있다. 둘 중 하나로 알아본다.

## 공유 요약

### 지금 상태
M21(한국어·영어)을 v0.15.0으로 냈고 M22(v1.0)를 시작했다. v1.0 완료 기준 점검 결과는 knowledge/semantic/vision/V1Readiness.md에 있다.

이전: M20(처음 쓰는 경험과 도움말)을 닫고 0.14.0을 준비했다. 도움말 원본(`src/projinit/help/ko/`), `projinit help`·`status`, `guide` skill, 첫 작업의 설정 안내, 웹 시작 문장이 들어갔다. 설계는 `knowledge/semantic/design/Guide.md`, 릴리스 절차는 `knowledge/semantic/design/Package.md` 11절이다.

### 작업 순서
- 설계 문서를 먼저 고치고, 공개 심볼의 목업(`@stub: <작업 ID>`)을 만든 뒤 구현하고 표시를 지운다. 공개 심볼마다 자기 설계 문서의 절을 가리키는 `@doc:`을 두고, 그 문서가 심볼을 링크한다. 한국어 문서, 영어 docstring을 쓴다. 새 의존성은 넣지 않는다(S5).
- 두 작업이 같은 작업 트리에서 함께 돈다. 상대가 고치는 중인 파일 때문에 전체 검사가 실패하면 자기 파일의 문제인지 먼저 가린다. 테스트는 모듈을 네다섯 묶음으로 나눠 한 번에 동시에 돌린다.
- git 쓰기는 리드만 한다. 임시 저장소를 만드는 코드는 그 폴더가 저장소의 루트인지 확인한 뒤에만 커밋한다.
