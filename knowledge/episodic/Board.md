# blackboard

이 문서는 리드가 작업자에게 주는 지금의 작업 기억이다. 형식은 [팀 규칙](../procedural/TeamRule.md#3-blackboard)을 따르며 리드만 쓴다. 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.

## 맡긴 일

### M18-T6 → replay
- 목표: 팀 실행이 `claude -p`의 백그라운드 대기 상한에 끊기지 않게 하고(I62), `first-reply`에 `second_agent = "codex"`를 켠 팀 변형을 더한다.
- 범위: `tests/replay/**`, `tests/unit/test_replay*.py`, `knowledge/semantic/design/Replay.md`.
- 완료 조건: 아래를 모두 채운다.
  - Claude 어댑터가 `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0`을 넘겨 백그라운드 작업자를 상한 없이 기다린다. 시나리오의 `timeout`이 전체 상한으로 남는다. Replay.md에 까닭(I62, 기본 상한 10분)을 적는다.
  - `first-reply`의 `timeout`을 3600으로 늘린다(팀이 26~29분 걸렸다).
  - `first-reply`에 변형 `team-second`를 더한다. `team`과 같고(예산 13달러) 프로젝트 준비에서 `"$PROJINIT" team set --second-agent codex`를 더 돌린다. 변형마다 준비 명령을 더할 수 없으면 그렇게 할 수 있게 한다. 이 명령은 core가 만드는 중이라 그 전에는 실패할 수 있다.
  - 실행기가 `codex`를 찾을 수 있게 `PATH`를 그대로 넘기는지 확인한다.
  - `M18-T5`를 닫을 때 `Replay.md` 7절이 가리키는 `runner.py#plan_jobs`, `scenario.py#ProjectOptions`, `Scenario`, `load_scenario`가 바뀌었다는 알림이 나왔다. 7절이 지금 코드와 맞는지 보고 고친다.
  - `python -m tests.replay verify first-reply`와 재생 단위 테스트가 통과한다.
- 참고: [재생 시나리오 설계](../semantic/design/Replay.md), I62(`knowledge/prospective/Issue.md`), https://code.claude.com/docs/en/env-vars

## 공유 요약

### 지금 상태
M18-T5를 닫았다. 판정 과제 `first-reply`에서 혼자는 숨긴 짝의 20%, 팀은 16.7%를 틀렸고, 평가자가 작업자와 같은 사각지대를 가져 팀이 크게 낫지 않았다. M18-T6에서 평가를 고친 뒤 팀을 다시 재어 오답률을 혼자와 견준다. `first-reply`가 든 커밋은 측정이 끝날 때까지 push하지 않는다. PR #65는 초안이고 병합과 릴리스는 미뤘다.

### 작업 순서
- 설계 문서를 먼저 고치고, 공개 심볼의 목업(`@stub: <작업 ID>`)을 만든 뒤 구현하고 표시를 지운다. 공개 심볼마다 자기 설계 문서의 절을 가리키는 `@doc:`을 두고, 그 문서가 심볼을 링크한다. 한국어 문서, 영어 docstring을 쓴다. 새 의존성은 넣지 않는다(S5).
- 두 작업이 같은 작업 트리에서 함께 돈다. 상대가 고치는 중인 파일 때문에 전체 검사가 실패하면 자기 파일의 문제인지 먼저 가린다. 테스트는 모듈을 네다섯 묶음으로 나눠 한 번에 동시에 돌린다.
- git 쓰기는 리드만 한다. 임시 저장소를 만드는 코드는 그 폴더가 저장소의 루트인지 확인한 뒤에만 커밋한다.
