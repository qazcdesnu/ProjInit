# 팀

에이전트 여럿이 나눠 일하고 평가자가 검토한다. 비용이 약 2배다.

## 언제 쓰나

- 마일스톤이 크고, 서로 기대지 않는 작업으로 나눌 수 있을 때 쓴다.
- 혼자 할 때보다 비용이 약 2배 든다. 작고 순서가 정해진 일은 혼자가 낫다. 혼자 몇 분에 끝나는 과제로 견줬더니 품질은 같고 비용은 팀이 1.9~2.6배였다.
- Claude Code, Codex, Antigravity 가운데 켠 에이전트 모두에서 쓴다. 역할과 범위는 하나를 함께 쓴다.

팀은 이렇게 일한다.

- 리드: 사용자와 대화하는 세션이다. 일을 나눠 맡기고, 커밋한다.
- 작업자: 리드가 띄우는 에이전트다. 맡은 역할의 범위 안에서만 쓴다. 범위 밖을 고치면 hook이 막는다. 읽기까지 막는 것은 Claude Code뿐이다.
- 평가자: 작업자의 보고를 검토한다. 리드는 평가를 받아 수락하거나 반려한다.
- 리드는 맡긴 일을 blackboard(`knowledge/episodic/Board.md`)에 적는다.

## 기본값

- 꺼져 있다.
- 작업자 칸은 넷이다(`worker-1` ~ `worker-4`). 역할은 리드가 정해 칸에 배정한다.
- 작업자는 같은 작업 트리에서 일한다(`isolation`이 `none`).

## 바꾸는 법

- 명령: `<projinit> team on`, 끄려면 `<projinit> team off`
- 명령: `<projinit> team`은 지금 역할과 칸을 보여 준다.
- 명령: `<projinit> team role add <이름> --paths "<glob>" --description "<설명>"`, 지우려면 `<projinit> team role remove <이름>`
- 명령: `<projinit> team set --slots <수>`, `<projinit> team set --isolation worktree`
- 명령: 처음부터 켜고 초기화하려면 `<projinit> init --team`
- 말로: "팀으로 일하자"(`/team-setup`)
- 말로: "프론트엔드를 화면과 스타일 둘로 나눠"

## 더 알기

- 처음 켰을 때만 세션을 한 번 다시 연다. 작업자 칸과 팀 hook은 세션을 시작할 때 읽히기 때문이다. 칸 수를 늘린 것도 다음 세션부터 적용된다.
- 팀을 켜면 PR 단위가 `milestone`으로 바뀐다. 함께 시작한 작업이 브랜치 하나와 PR 하나에 들어간다.
- 역할과 범위는 리드가 정하고 바꾼다. 사용자에게 묻지 않고, 무엇을 왜 바꿨는지 알린다.
- 리드는 `team-assign` skill로 일을 맡기고 `team-review` skill로 보고를 평가자에게 넘긴다.
- Codex는 팀 hook을 `/hooks`에서 한 번 승인해야 돌린다.
- 역할에 적은 모델은 Claude Code에서만 쓴다. 다른 에이전트의 작업자는 리드와 같은 모델로 일한다.
- worktree 격리는 Claude Code와 Antigravity에서만 된다. Codex의 작업자는 같은 작업 트리에서 일한다.
- 팀 스펙은 `projinit.toml`의 `[team]`에 있다. 역할 정의와 팀 hook은 스펙에 맞춰 다시 만들어진다.
- Claude Code 웹에서는 저장소 하나로 연 세션에서만 쓴다.

규칙은 팀 규칙(`knowledge/procedural/TeamRule.md`)에 있다.
