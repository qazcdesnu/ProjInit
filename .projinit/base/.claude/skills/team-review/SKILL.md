---
name: team-review
description: 리드·작업자 팀에서 리드가 작업자의 보고를 평가자에게 맡기고, 평가를 받아 수락하거나 반려한다. 작업자가 보고했을 때, 사용자가 /team-review로 부를 때 쓴다.
---

리드가 작업자의 보고를 받아들이거나 돌려보낸다. 규칙은 knowledge/procedural/TeamRule.md의 "5. 평가", "6. 수락과 반려", "7. 커밋과 검사"다. 혼자 할 때보다 비용이 약 2배 든다. 작고 순서가 정해진 일은 혼자가 낫다.

1. 보고의 `결과`가 `막힘`이면 평가자에게 맡기지 않는다. 리드가 정할 수 있으면 정해 blackboard의 그 맡긴 일에 적고 `SendMessage`로 그 작업자를 잇는다. 사용자가 정할 것이면 질문 시점(knowledge/procedural/TaskRule.md "4.10 결정 미루기")대로 묻거나 미룬다.
2. `완료`면 사건 기록에 작업자의 `보고` 사건(`<역할> → 리드`)을 적고(`events` skill), 평가자(`evaluator`)에게 맡긴다. 평가자가 이미 있으면 `SendMessage`로 잇고, 없으면 Agent 도구로 띄운다. 지시는 "blackboard의 `<작업 ID> → <역할>`에 대한 작업자 보고를 평가하라"와 보고 전문이다. 보고에 `자동 반려` 줄이 있으면 hook이 완료 조건 실패로 3번 되돌린 뒤 통과시킨 보고이므로 그 줄을 함께 넘긴다. `isolation`이 `worktree`면 작업자의 worktree 경로(`git worktree list`)도 함께 주고 그 worktree에서 보라고 한다.
3. 평가가 오면 평가자의 `보고` 사건(`evaluator → 리드`)을 적는다. 평가를 다시 하지 않고, `확인한 것`이 맡긴 일의 완료 조건을 덮는지만 본다. 덮지 않으면 평가자에게 더 보라고 한다. 완료 조건을 다 채우지 못했으면 수락 권고여도 수락하고 보완을 맡기지 않고 `완료 조건 미달`로 반려한다. `올릴 결정`이 있으면 수락하기 전에 질문 시점과 관계없이 사용자에게 묻는다.
4. 수락: `수락` 사건(`리드 → <역할>`)을 적고, blackboard에서 그 맡긴 일을 지운다(남길 결정은 작업 기록의 결정 사항과 `facts` skill로 옮긴다). `isolation`이 `worktree`면 먼저 작업자의 worktree에서 보고의 바꾼 파일을 주 작업 트리로 가져온다(`git -C <worktree> add -N -- <파일>…` 뒤 `git -C <worktree> diff --binary -- <파일>… | git apply`). 다음 일을 맡기기 전에 곧바로 보고의 바꾼 파일과 기록만 `git add`로 골라 커밋한다. worktree는 커밋 뒤 `git worktree unlock <worktree>`, `git worktree remove --force <worktree>`, `git branch -D <worktree 브랜치>`로 지운다. 다른 작업자가 일하는 중이면 pre-commit이 스테이징한 내용만 검사하므로 기다리지 않는다. 커밋 전에 확인하려면 `uv run projinit check --staged`를 쓴다. 별도 작업 폴더로 우회하지 않는다.
5. 반려: `반려` 사건(`리드 → <역할>`, 반려 기준, 고칠 점)을 적고, blackboard의 그 맡긴 일에 `- 고칠 점:` 줄을 더한 뒤 `SendMessage`로 같은 작업자에게 고치라고 한다. 평가 뒤 사용자의 새 결정으로 다시 할 때는 `반려`가 아니라 `맡김`으로 적는다. 같은 작업을 같은 반려 기준으로 두 번째 반려하는 것이면, 돌려보내기 전에 완료 조건이 판정할 수 있게 적혔는지 다시 보고 넓거나 모호하면 고친다(TeamRule "6. 수락과 반려").
6. 평가와 다르게 정하면 이유를 진행 중 기록의 결정 사항에 적는다.
