---
name: team-setup
description: 리드·작업자 팀의 역할과 범위를 사용자와 정하고 팀을 켜거나 끈다. 사용자가 팀으로 일하자고 하거나 역할을 바꾸자고 할 때, 사용자가 /team-setup으로 부를 때 쓴다.
---

리드·작업자 팀의 역할과 범위를 사용자와 정한다. 규칙은 knowledge/procedural/TeamRule.md의 "1. 구성"과 "2. 설정과 범위"다.

1. `uv run projinit team`으로 지금 설정과 역할, 어느 역할에도 속하지 않는 파일 수를 본다. 팀은 Claude Code에서만 쓴다.
2. 시스템 구조 문서(knowledge/semantic/Architecture.md)와 로드맵을 읽고 역할 안을 낸다. 역할은 코드와 설계를 나누는 단위이고, 역할마다 쓰는 곳(`paths`, glob)을 정한다. 역할이 맡은 코드의 설계 문서(`knowledge/semantic/design/<이름>.md`)도 그 역할의 `paths`에 넣는다. 동시에 일할 역할끼리는 쓰는 곳이 겹치지 않게 한다. 평가자(`evaluator`)는 늘 있으므로 역할로 만들지 않는다.
3. 역할 안(이름, 설명, 쓰는 곳, 더 읽을 곳)을 사용자에게 보여 주고 정한다. 사용자 결정은 사건 기록에 적는다(`events` skill).
4. 정한 역할마다 `uv run projinit team role add <이름> --paths <glob>… --description <설명> [--read <glob>…]`을 실행한다. 지울 역할은 `team role remove <이름>`이다.
5. 팀을 켜려면 `uv run projinit team on`, 끄려면 `team off`를 실행한다. 역할 정의(`.claude/agents/`), 팀 hook, 팀 skill이 다시 만들어진다. 새 hook과 역할 정의는 Claude Code 세션을 다시 열어야 적용될 수 있음을 사용자에게 알린다.
6. `uv run projinit team`으로 어느 역할에도 속하지 않는 파일이 남았으면, 리드 범위에 넣을지(`uv run projinit team set --lead-paths <glob>…`, 기본값을 쓰던 경우 기본값의 glob도 함께 적는다) 역할에 맡길지 사용자와 정한다.
7. 바뀐 설정과 파일을 작업 ID로 커밋한다. 작업이 없으면 경량 이슈로 등록해 커밋한다.
