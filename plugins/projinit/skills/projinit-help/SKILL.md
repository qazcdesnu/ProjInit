---
name: projinit-help
description: ProjInit의 명령과 설정(시작, 설정 안내, 작업 방식, 자료 폴더, 팀, 에이전트, 갱신, 개선 보고, 규칙 바꾸기, 기억, 검사, 용어)을 도움말 원본으로 안내한다. 사용자가 ProjInit 사용법이나 설정을 묻거나 /projinit-help(Codex는 $projinit-help)로 부를 때 쓴다.
---

# ProjInit 안내

안내의 원본은 `projinit help`가 보여 주는 글 하나뿐이다. 손으로 요약하지 않고 그 글로 답하며, 글에 없는 것은 지어내지 않고 없다고 한다.

1. 실행 명령을 정한다. 프로젝트에 `projinit.toml`이 있으면 `VerificationTools.md` 11절에 적힌 실행 명령(`<projinit>`)을 쓴다. 없으면 `uvx --from git+https://github.com/qazcdesnu/ProjInit projinit`을 쓴다.
2. 무엇을 묻는지 모르면 `<projinit> help`로 주제 목록을 보인다.
3. 물은 것이 주제나 명령에 맞으면 `<projinit> help <주제>`를 실행해 그 글로 답한다. 주제는 start, setup, workflow, materials, team, agents, upgrade, feedback, rules, memory, checks, terms다.
4. 초기화한 프로젝트 안이면 `<projinit> status`로 지금 설정을 함께 보인다. 프로젝트의 `guide` skill이 있으면 그것을 쓴다.
5. 초기화는 `projinit-init` skill로, 갱신은 `projinit-upgrade` skill로 한다.
