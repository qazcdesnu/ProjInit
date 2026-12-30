---
name: review
description: 미뤄 둔 결정(knowledge/prospective/ReviewQueue.md의 검토 대기 항목)을 사용자와 하나씩 검토한다. 사용자가 $review(Codex) 또는 /review(Antigravity)로 부르거나 미룬 결정을 검토하자고 할 때 쓴다.
---

모아 둔 검토 대기 항목을 사용자와 검토한다.

1. knowledge/prospective/ReviewQueue.md에서 `[ ]` 항목을 찾는다. 없으면 검토할 것이 없다고 알리고 끝낸다.
2. knowledge/procedural/TaskRule.md의 "4.13 모아서 검토"를 따른다. 항목을 하나씩, `멈춤` 항목부터 보이고, 작업과 잠정 결정(또는 멈춘 이유), 다른 선택지를 짧게 설명한 뒤 고르게 한다. 질문 목록을 한꺼번에 내밀지 않는다.
3. 결과를 knowledge/procedural/TaskRule.md의 "6.8 검토 대기 목록" 형식으로 적고, 다른 안을 고른 항목은 고치는 일을 이슈로 등록한다. 모두 마치면 검토 결과를 커밋하고, 등록한 이슈를 바로 처리할지 묻는다.
