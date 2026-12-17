---
name: workflow
description: 작업 방식(PR 단위, 질문 시점)을 보거나 바꾼다. 사용자가 /workflow로 부르거나 PR 단위나 질문 시점을 바꾸자고 할 때 쓴다.
argument-hint: "[--pr-unit task|milestone] [--questions now|batch] [--upgrade-pr on|off]"
---

작업 방식 설정을 보거나 바꾼다. 사용자가 함께 준 값이 있으면 그것이 바꿀 값이다.

1. `uv run projinit workflow`로 지금 값을 확인한다.
2. 바꿀 값이 없으면 지금 값과 각 값의 뜻을 짧게 보여 주고, 무엇을 어떤 값으로 바꿀지 사용자에게 묻는다. 값의 뜻은 knowledge/procedural/TaskRule.md의 "4.10 결정 미루기", "4.11 자율 실행"과 knowledge/procedural/PullRequestRule.md의 "6. PR 단위"에 있다.
3. 바꿀 값이 정해지면 knowledge/procedural/TaskRule.md의 "4.12 작업 방식 바꾸기"를 따라 `uv run projinit workflow --pr-unit <값> --questions <값>`(바꾸는 것만)으로 바꾸고 커밋한다. projinit.toml을 직접 고치지 않는다.
