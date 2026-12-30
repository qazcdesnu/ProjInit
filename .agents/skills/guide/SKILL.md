---
name: guide
description: ProjInit의 설정과 명령을 도움말 원본으로 안내하고, 지금 설정을 보여 주고, 설정 안내를 다시 한다. 사용자가 ProjInit 사용법이나 설정을 물을 때, "지금 설정 보여 줘"나 "설정 안내 다시 보여 줘"라고 할 때, 사용자가 $guide(Codex) 또는 /guide(Antigravity)로 부를 때 쓴다.
---

ProjInit의 도움말로 답한다. 안내의 원본은 `uv run projinit help`가 보여 주는 글 하나뿐이다. 글에 없는 것은 지어내지 않고 없다고 한다.

1. 주제 없이 불렸으면 `uv run projinit help`와 `uv run projinit status`를 실행해 주제 목록과 지금 상태를 짧게 보인다.
2. 물은 것이 주제나 명령에 맞으면 `uv run projinit help <주제>`를 실행해 그 글로 답한다. 주제는 start, setup, workflow, materials, team, agents, upgrade, feedback, rules, memory, checks, terms다. 낯선 낱말은 `uv run projinit help terms`로 푼다.
3. "설정 안내"를 보여 달라고 하면 `uv run projinit help setup`을 실행해 그 표와 절차를 따른다. 먼저 모두 기본으로 둘지 골라서 볼지 한 가지만 묻고, 고른 설정만 한 번에 하나씩 묻는다.
4. 설정을 바꿔 달라고 하면 그 주제의 "바꾸는 법"에 있는 명령으로 바꾼다. 설정 파일을 직접 고치지 않는다. 바꾼 값은 사건 기록에 `사용자 결정`으로 적는다(`events` skill).
5. 끝에 나중에 바꾸는 법을 명령과 말 두 가지로 알려 준다.
