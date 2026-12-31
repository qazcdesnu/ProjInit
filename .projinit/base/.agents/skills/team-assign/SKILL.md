---
name: team-assign
description: 리드·작업자 팀에서 리드가 작업을 역할에 맡긴다. 서로 독립인 작업은 함께 맡겨 작업자를 병렬로 띄운다. blackboard에 맡긴 일을 쓰고 사건을 적은 뒤 작업자를 띄운다. 팀을 켠 프로젝트에서 리드가 일을 나눌 때, 사용자가 $team-assign(Codex) 또는 /team-assign(Antigravity)로 부를 때 쓴다.
---

리드가 작업을 역할에 맡긴다. 서로 독립인 작업은 함께 맡긴다. 규칙은 knowledge/procedural/TeamRule.md의 "3. blackboard"와 "1. 구성"이다. 혼자 할 때보다 비용이 약 2배 든다. 작고 순서가 정해진 일은 혼자가 낫다.

서브에이전트를 다루는 도구는 지금 쓰는 에이전트의 줄을 따른다.

| 에이전트 | 띄우기 | 끝난 작업자 잇기 | 기다리기 |
| --- | --- | --- | --- |
| Claude Code | Agent(`subagent_type`이 칸) | `SendMessage` | 끝나면 알림이 온다 |
| Codex | `spawn_agent`(`agent_type`이 칸) | `followup_task` | `wait_agent` |
| Antigravity | `invoke_subagent`(`TypeName`이 칸) | `send_message` | 보고가 메시지로 온다 |

1. 맡길 작업을 고른다. 로드맵과 이슈에서 지금 시작할 수 있는 작업 가운데 앞선 작업에 기대지 않고, 일하는 중이거나 함께 고른 작업의 역할과 쓰기 범위가 겹치지 않는 것을 모두 함께 고른다(TeamRule "1. 구성"의 함께 맡기기). 고른 작업마다 작업을 시작하는 절차(knowledge/procedural/TaskRule.md의 "4.1 시작")를 먼저 마친다. 함께 고른 작업은 마일스톤 브랜치에서 함께 진행한다. 맡길 역할은 `uv run projinit team`으로 보고, 바꿀 파일이 그 역할의 `paths` 안에 있는지 확인한다. 맡길 역할이 없거나 범위가 맞지 않으면 `team-setup` skill로 리드가 구성을 바꾸고 사용자에게 알린 뒤 맡긴다. 범위가 겹치는 역할이 일하는 중이면 기다린다. 사용자와 이야기하는 중인 질문에 걸린 작업은 답이 정해질 때까지 고르지 않는다(TeamRule "1. 구성"의 맡기는 시점).
2. knowledge/episodic/Board.md가 없으면 TeamRule 3절의 형식으로 만들고 문서 인덱스의 blackboard 링크가 맞는지 본다.
3. 고른 작업마다 `## 맡긴 일`에 `### <작업 ID> → <역할>` 절을 쓴다. 목표, 범위, 완료 조건(돌릴 검사 포함), 참고(설계 절, 지켜야 할 결정 `S<n>`)를 적는다. 범위는 그 역할의 쓰는 곳 안에서 할 일로 적고 고칠 파일은 예로만 적는다. 완료 조건은 평가자가 하나씩 대어 볼 수 있게 나눠 적는다. 문서 몇 줄처럼 동작이 바뀌지 않는 작은 변경이면 `- 평가: 간단`을 더한다. 작업자는 진행 중 문서와 다른 범위를 읽지 못하므로 필요한 것은 모두 이 절과 `## 공유 요약`에 적는다.
4. 고른 작업마다 사건 기록에 `맡김` 사건(`리드 → <역할>`)을 적는다(`events` skill).
5. `uv run projinit team`의 `isolation`이 `worktree`면 띄우기 전에 작업 시작 기록과 blackboard, 수락한 결과를 커밋한다. 평가자는 격리하지 않는다.
   - Claude Code: `.claude/settings.json`이나 `.claude/settings.local.json`에 `"worktree": {"baseRef": "head"}`가 있는지 보고(없으면 작업자가 기본 브랜치의 코드에서 일한다) Agent 도구에 `isolation: "worktree"`를 넘긴다.
   - Antigravity: `invoke_subagent`에 `Workspace: "branch"`를 넘긴다. `none`이면 `"inherit"`다.
   - Codex: 격리가 없다. 같은 작업 트리에서 일하게 한다.
6. 그 역할의 칸(`slot`, `uv run projinit team`에 나온다)을 띄운다. 이미 끝난 같은 역할이 있으면 잇는다. 일하는 중인 작업자에게는 다음 일을 보내지 않고 끝났다는 알림을 기다린다. 한 번 일하는 동안 보고는 하나만 전달되기 때문이다. 역할에 `model`이 있으면 Claude Code에서만 그 모델을 넘긴다. 지시는 짧게 "blackboard의 `<작업 ID> → <역할>` 절을 하라"고만 한다. 함께 고른 작업의 작업자는 한 응답에서 모두 띄운다(Claude Code는 백그라운드로).
7. 작업자가 `결과: 완료`로 끝내려 하면 hook이 맡은 작업의 완료 조건을 돌려 실패하면 리드를 거치지 않고 되돌린다(자동 반려, 3번까지). 리드는 기다린다.
8. 보고가 오면 `team-review` skill로 넘어간다.
