# 작업 방식

작업 하나마다 확인받을지, 마일스톤 끝까지 맡길지 정한다.

## 언제 쓰나

- 작업 하나씩 확인하고 싶으면 기본값 그대로 둔다.
- 마일스톤(여러 작업을 묶은 단계) 하나를 통째로 맡기고 싶으면 PR 단위를 `milestone`으로, 질문 시점을 `batch`로 바꾼다.

| 설정 | 값 | 뜻 |
| --- | --- | --- |
| PR 단위 `pr_unit` | `task` | 작업마다 브랜치 하나와 PR 하나. 작업 하나를 끝내면 에이전트가 돌아온다. |
| | `milestone` | 마일스톤마다 브랜치 하나와 PR 하나. 마일스톤의 작업을 차례로 끝내고 PR을 연다. |
| 질문 시점 `questions` | `now` | 정할 것이 생기면 바로 멈추고 묻는다. |
| | `batch` | 나중에 바꾸기 쉬운 결정은 권장안으로 정하고 계속한 뒤, PR 단위가 끝날 때 모아서 묻는다. |
| 갱신 PR `upgrade_pr` | `on`, `off` | ProjInit 새 버전이 나오면 CI가 갱신 PR을 열지 정한다(`<projinit> help upgrade`). |

## 기본값

- PR 단위는 `task`, 질문 시점은 `now`, 갱신 PR은 켬이다.
- 팀을 켜면 PR 단위가 `milestone`으로 바뀐다.

## 바꾸는 법

- 명령: `<projinit> workflow`는 지금 값을 보여 준다. 갱신 PR이 켜져 있으면 실제로 돌 수 있는지도 GitHub에 물어 알린다.
- 명령: `<projinit> workflow --pr-unit milestone --questions batch`
- 명령: `<projinit> workflow --upgrade-pr off`
- 말로: "마일스톤 끝까지 맡길게. 질문은 모아서 해 줘"
- 말로: `/workflow`(Codex는 `$workflow`)

설정 파일을 손으로 고치지 말고 이 명령을 쓴다. 명령은 값과 브랜치가 맞는지 확인한다. PR 단위는 새 단위에 맞는 작업 브랜치에서만 바뀐다. 질문 시점은 언제든 바꿀 수 있다.

## 더 알기

### 자율 실행

에이전트가 사용자에게 돌아오지 않고 이어서 일하는 것을 자율 실행이라고 한다.

- "M2를 끝까지 진행해 줘"처럼 맡긴다. 범위를 말하지 않으면 PR 단위의 끝(작업 하나 또는 마일스톤)까지다.
- 작업 하나보다 긴 범위는 자율 실행 기록(`knowledge/episodic/AutonomousRunLog.md`)에 적힌다. 범위 안에 남은 작업이 있으면 Stop hook이 에이전트를 멈추지 않게 한다. 진척 없이 멈추려 하면 `workflow.stop_limit`번(기본 3)까지 이어 가게 한다.
- 물을 것이 생겼는데 질문 시점이 `now`일 때, 남은 작업이 모두 미루면 안 되는 결정에 걸렸을 때, 같은 검사 실패를 되풀이할 때는 멈추고 이유를 보고한다. 답한 뒤 "이어서 진행해 줘"라고 하면 계속한다. 그만두려면 "여기서 멈춰"라고 한다.

### 미룬 결정 검토

- `batch`에서 미룬 결정은 검토 대기 목록(`knowledge/prospective/ReviewQueue.md`)에 남는다. 외부 서비스, 비용, 지우기, 보안, 공개 인터페이스처럼 미루면 안 되는 결정은 그 작업만 멈춘다.
- 범위가 끝나면 에이전트가 하나씩 묻는다. 직접 보려면 `/review`(Codex는 `$review`)를 입력한다. 다른 안을 고르면 고치는 일이 이슈로 등록된다.

### 작업 보기

- `<projinit> tasks`는 작업의 상태, 의존, 쓰기 범위, 완료 조건을 보여 준다. `<projinit> tasks --ready`는 지금 시작할 수 있는 작업만 보여 준다.
- 에이전트는 `<projinit> run`으로 자율 실행을 기록하고, 새 세션은 `<projinit> handoff`의 내용으로 하던 일을 이어받는다.

### 클라우드 세션

Claude Code 웹의 세션은 `claude/…` 브랜치에서 일한다. 이런 브랜치는 브랜치 이름 검사를 건너뛰고 PR 제목으로 작업 ID를 확인한다. 다른 이름을 정해 주는 환경이면 `projinit.toml`의 `[workflow] host_branches`에 패턴을 더한다.

규칙은 작업 관리 규칙(`knowledge/procedural/TaskRule.md`)의 4.10~4.13절과 PR 규칙(`knowledge/procedural/PullRequestRule.md`)에 있다.
