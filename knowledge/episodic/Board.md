# blackboard

이 문서는 리드가 작업자에게 주는 지금의 작업 기억이다. 형식은 [팀 규칙](../procedural/TeamRule.md#3-blackboard)을 따르며 리드만 쓴다. 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.

## 맡긴 일

### M23-T3 → replay

- 목표: 재생 시나리오를 Antigravity CLI(`agy`)로도 돌릴 수 있게 하고, 시나리오 하나를 실제로 돌려 결과를 기록한다.
- 범위: `tests/replay/agents.py`에 `AntigravityAdapter`(program `agy`)를 더하고 `ADAPTERS`와 에이전트 선택(명령줄 옵션, 시나리오 기본 프로젝트의 `--agent antigravity` 초기화)을 맞춘다. 실행은 `agy -p <프롬프트> --output-format json --print-timeout <시간>`이고, 작업 폴더는 시나리오의 임시 프로젝트다. 권한은 `--dangerously-skip-permissions`를 쓰지 않는다(사용자 원칙: 에이전트의 권한 우회 모드를 받아들이지 않는다). 대신 `--mode accept-edits`와 `--sandbox`, 그리고 이번 실행에만 쓰는 `--settings`(JSON, `permissions.allow`에 `command(git)`, `command(uv)`, `command(uvx)` 등 시나리오에 필요한 명령)를 쓴다. 승인이 필요한 동작은 막혀도 실행은 0으로 끝나고 stderr에 알림이 남으므로, 그 알림을 `notes`에 옮긴다. 출력 JSON은 `status`(SUCCESS가 아니면 돌지 못함), `response`(답), `usage`(input_tokens, output_tokens, thinking_tokens, cache_read_tokens, total_tokens)이고 비용 필드는 없다. hook은 `agy -p`에서도 돈다(리드가 확인함). skill 프롬프트의 `/이름`은 Antigravity에서 그대로 쓴다. 설계 문서 Replay.md를 맞춘다.
- 완료 조건: (1) 어댑터의 명령 인자와 출력 읽기(성공, status 실패, JSON 아님)를 단위 테스트로 지킨다. (2) Antigravity로 시나리오 하나(가볍고 hook을 쓰는 것, 예: `first-reply`나 `doc-follows-code` 가운데 알맞은 것)를 실제로 돌려 결과를 `private/replay/`에 남기고, 통과 여부와 걸린 시간, 토큰을 보고한다. 실패하면 원인(에이전트 행동인지 어댑터인지)을 가려 보고한다. (3) 단위 테스트 `tests/unit/test_replay*.py`가 통과한다.
- 참고: 리드가 `agy -p`로 확인한 결과는 M23-T3 진행 기록(Ongoing.md)에 있다. agy는 `~/.local/bin/agy`(1.6.5)에 있고 로그인되어 있다. 사용자의 전역 Antigravity 설정 파일(`~/.gemini/...`)은 고치지 않는다(`--settings`는 저장되지 않는다). 실제 실행은 사용자의 Antigravity 사용량을 쓰므로 시나리오 하나, 반복 1회만 돌린다.

## 공유 요약

### 지금 상태
M21(한국어·영어)을 v0.15.0으로 냈고 M22(v1.0)를 시작했다. v1.0 완료 기준 점검 결과는 knowledge/semantic/vision/V1Readiness.md에 있다.

이전: M20(처음 쓰는 경험과 도움말)을 닫고 0.14.0을 준비했다. 도움말 원본(`src/projinit/help/ko/`), `projinit help`·`status`, `guide` skill, 첫 작업의 설정 안내, 웹 시작 문장이 들어갔다. 설계는 `knowledge/semantic/design/Guide.md`, 릴리스 절차는 `knowledge/semantic/design/Package.md` 11절이다.

### 작업 순서
- 설계 문서를 먼저 고치고, 공개 심볼의 목업(`@stub: <작업 ID>`)을 만든 뒤 구현하고 표시를 지운다. 공개 심볼마다 자기 설계 문서의 절을 가리키는 `@doc:`을 두고, 그 문서가 심볼을 링크한다. 한국어 문서, 영어 docstring을 쓴다. 새 의존성은 넣지 않는다(S5).
- 두 작업이 같은 작업 트리에서 함께 돈다. 상대가 고치는 중인 파일 때문에 전체 검사가 실패하면 자기 파일의 문제인지 먼저 가린다. 테스트는 모듈을 네다섯 묶음으로 나눠 한 번에 동시에 돌린다.
- git 쓰기는 리드만 한다. 임시 저장소를 만드는 코드는 그 폴더가 저장소의 루트인지 확인한 뒤에만 커밋한다.
