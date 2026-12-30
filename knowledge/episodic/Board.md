# blackboard

이 문서는 리드가 작업자에게 주는 지금의 작업 기억이다. 형식은 [팀 규칙](../procedural/TeamRule.md#3-blackboard)을 따르며 리드만 쓴다. 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.

## 맡긴 일

### M23-T2 → core

- 목표: 설정 `projinit.agents`에 `antigravity`를 더해, Antigravity로 일하는 프로젝트도 Claude Code, Codex와 같은 수준으로 진입 문서, skill, hook 세 가지(세션 시작, 편집 뒤 검사, 끝내기 전 검사)를 갖게 한다.
- 범위: `config.AGENTS`에 `antigravity`를 더한다. skill은 Codex와 같은 `.agents/skills/`를 쓴다(두 에이전트를 함께 켜도 한 벌). hook은 `.agents/hooks.json`을 만든다. 형식은 맨 위가 이름 붙인 항목 `{"projinit": {...}}`이고, `SessionStart`와 `Stop`은 핸들러 목록(`[{"type": "command", "command": ..., "timeout": ...}]`), `PostToolUse`는 `[{"matcher": "edit_file|write_file", "hooks": [핸들러]}]`이다. hook은 `.agents/`에서 돌므로 명령은 `cd "$(git rev-parse --show-toplevel)"`로 루트에 간다(Codex와 같다). `check`와 `context`에 `--agent antigravity` 출력 형식을 더한다. 종료 코드는 언제나 0이고 stdout에 JSON을 낸다(0이 아니면 Antigravity는 무시하고 넘어간다). 세션 시작은 `{"injectSteps": [{"systemMessage": {"systemMessage": <안내 글>}}]}`. 끝내기 전 검사가 실패하면 `{"decision": "continue", "reason": <요약>}`, 통과하면 `{}`. 입력의 `continuationActive`가 true면 Claude의 `stop_hook_active`처럼 다룬다. 편집 뒤 검사는 입력 `toolCall.args.Path`(절대 경로)에서 파일을 읽고, 문제가 있으면 `{"overwriteResult": <입력 result> + 빈 줄 + <문제>}`로 에이전트에 보이게 하며 없으면 `{}`. 입력은 camelCase JSON(`cwd`, `workspacePaths`, `toolCall`, `result`, `continuationActive`). 강제 장치 검사(`check_hooks`), 템플릿(`HOOK_FILES` 등), `init --agent antigravity`, 갱신, 도움말(ko/en), 설계 문서(Agents.md 8절 표에 Antigravity 열, 처음 열 때 폴더를 신뢰해야 hook이 돈다는 점), 호환성 목록(`--add`로 새 값만 더함)을 맞춘다. 팀은 Claude Code만이라는 제약은 그대로 둔다. README는 리드가 고친다.
- 완료 조건: (1) `init --agent antigravity`로 만든 프로젝트에 `.agents/hooks.json`과 `.agents/skills/`가 생기고 `check`가 통과한다. hook 파일을 지우거나 고치면 `check_hooks`가 알린다. (2) 세 hook 명령을 Antigravity 입력 모양의 JSON으로 불러 위 출력이 나오는 것을 단위 테스트로 지킨다(끝내기 전 실패·통과·`continuationActive`, 편집 뒤 문제 있음·없음, 세션 시작). (3) `--agent claude`, `--agent codex`를 함께 쓴 경우가 깨지지 않는다. (4) 단위·시나리오 테스트 전체, `sh .github/install-flow.sh "$PWD"`, `python -m tests.compat`(사라진 항목 없음)가 통과한다.
- 참고: 실제 앱에서 확인한 입력 예는 M23-T1 완료 기록(knowledge/episodic/Done.md)과 사실 목록에 있다. 편집 도구 입력 예: `{"toolCall": {"name": "edit_file", "args": {"Path": "/abs/hello.txt", "Target": "hello", "Replacement": "hello antigravity"}}, "result": "Made 1 replacement ...", "cwd": "/abs", "workspacePaths": ["/abs"]}`. 끝내기 전 입력 예: `{"hookEventName": "Stop", "executionNum": 1, "terminationReason": "NO_TOOL_CALL", "fullyIdle": true, "continuationActive": true, "cwd": "/abs"}`. 설계: Agents.md 8.3절. 호환성: Compatibility.md(값 더하기만).

## 공유 요약

### 지금 상태
M21(한국어·영어)을 v0.15.0으로 냈고 M22(v1.0)를 시작했다. v1.0 완료 기준 점검 결과는 knowledge/semantic/vision/V1Readiness.md에 있다.

이전: M20(처음 쓰는 경험과 도움말)을 닫고 0.14.0을 준비했다. 도움말 원본(`src/projinit/help/ko/`), `projinit help`·`status`, `guide` skill, 첫 작업의 설정 안내, 웹 시작 문장이 들어갔다. 설계는 `knowledge/semantic/design/Guide.md`, 릴리스 절차는 `knowledge/semantic/design/Package.md` 11절이다.

### 작업 순서
- 설계 문서를 먼저 고치고, 공개 심볼의 목업(`@stub: <작업 ID>`)을 만든 뒤 구현하고 표시를 지운다. 공개 심볼마다 자기 설계 문서의 절을 가리키는 `@doc:`을 두고, 그 문서가 심볼을 링크한다. 한국어 문서, 영어 docstring을 쓴다. 새 의존성은 넣지 않는다(S5).
- 두 작업이 같은 작업 트리에서 함께 돈다. 상대가 고치는 중인 파일 때문에 전체 검사가 실패하면 자기 파일의 문제인지 먼저 가린다. 테스트는 모듈을 네다섯 묶음으로 나눠 한 번에 동시에 돌린다.
- git 쓰기는 리드만 한다. 임시 저장소를 만드는 코드는 그 폴더가 저장소의 루트인지 확인한 뒤에만 커밋한다.
