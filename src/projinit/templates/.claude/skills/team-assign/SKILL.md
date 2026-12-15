---
name: team-assign
description: 리드·작업자 팀에서 리드가 작업 하나를 역할에 맡긴다. blackboard에 맡긴 일을 쓰고 사건을 적은 뒤 작업자를 띄운다. 팀을 켠 프로젝트에서 리드가 일을 나눌 때, 사용자가 /team-assign으로 부를 때 쓴다.
---

리드가 작업 하나를 역할에 맡긴다. 규칙은 knowledge/procedural/TeamRule.md의 "3. blackboard"와 "1. 구성"이다.

1. 작업을 시작하는 절차(knowledge/procedural/TaskRule.md의 "4.1 시작")를 먼저 마친다. 맡길 역할은 `{{projinit}} team`으로 보고, 바꿀 파일이 그 역할의 `paths` 안에 있는지 확인한다. 맡길 역할이 없거나 범위가 맞지 않으면 `team-setup` skill로 리드가 구성을 바꾸고 사용자에게 알린 뒤 맡긴다. 범위가 겹치는 역할이 일하는 중이면 기다린다.
2. knowledge/episodic/Board.md가 없으면 TeamRule 3절의 형식으로 만들고 문서 인덱스의 blackboard 링크가 맞는지 본다.
3. `## 맡긴 일`에 `### <작업 ID> → <역할>` 절을 쓴다. 목표, 범위, 완료 조건(돌릴 검사 포함), 참고(설계 절, 지켜야 할 결정 `S<n>`)를 적는다. 작업자는 진행 중 문서와 다른 범위를 읽지 못하므로 필요한 것은 모두 이 절과 `## 공유 요약`에 적는다.
4. 사건 기록에 `맡김` 사건(`리드 → <역할>`)을 적는다(`events` skill).
5. Agent 도구로 그 역할의 칸(`subagent_type`은 역할의 `slot`, `{{projinit}} team`에 나온다)을 띄우고, 역할에 `model`이 있으면 그 모델을 넘긴다(이미 끝난 같은 역할이 있으면 `SendMessage`로 잇는다). 지시는 짧게 "blackboard의 `<작업 ID> → <역할>` 절을 하라"고만 하고, 범위가 안 겹치면 백그라운드로 띄운다.
6. 보고가 오면 `team-review` skill로 넘어간다.
