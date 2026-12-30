# 지원 에이전트

Claude Code, Codex, Antigravity 가운데 무엇을 쓸지 정한다. 나중에 더하거나 뺄 수 있다.

## 언제 쓰나

- Claude Code만 쓰면 기본값 그대로 둔다.
- Codex나 Antigravity도 쓰려면 켠다. 켠 에이전트가 모두 같은 규칙 문서(`AGENTS.md`)를 읽고 같은 검사를 받는다.

## 기본값

- Claude Code만 켜져 있다(`projinit.agents`가 `claude`).

## 바꾸는 법

- 명령: 초기화할 때 `<projinit> init --agent claude --agent codex`
- 명령: 나중에 `<projinit> init --refresh-common --agent claude --agent codex`
- 명령: Antigravity는 `--agent antigravity`를 붙인다.
- 말로: "Codex도 같이 쓰게 해 줘"

## 더 알기

- Claude Code를 켜면 `CLAUDE.md`, `.claude/settings.json`(hook), `.claude/skills/`가 생긴다. skill은 `/<이름>`으로 부른다.
- Codex를 켜면 `.codex/hooks.json`(hook)과 `.agents/skills/`가 생긴다. skill은 `$<이름>`으로 부른다.
- Codex는 사용자가 승인한 hook만 돌린다. 폴더를 신뢰한 뒤 'Hooks need review' 화면이 나오면 'Trust all and continue'를 고른다(ProjInit의 hook은 3개다. 남이 만든 저장소이거나 수가 다르면 'Review hooks'에서 명령을 먼저 본다). 화면을 지나쳤으면 `/hooks`를 입력하고 `t`를 누른다. 승인하지 않은 hook은 돌지 않는다. hook 명령이 바뀌면 다시 승인해야 한다. macOS와 Linux의 명령은 버전을 `projinit.toml`에서 읽으므로 버전을 올려도 바뀌지 않고, Windows에서는 버전을 올릴 때마다 바뀐다. 신뢰하지 않아도 git hook과 CI는 검사한다.
- Antigravity를 켜면 `.agents/hooks.json`(hook)과 `.agents/skills/`가 생긴다. skill 폴더는 Codex와 같아 둘을 함께 켜도 한 벌이다. skill은 `/<이름>`으로 부른다(Codex도 켰으면 skill 설명에는 `$<이름>`으로 적힌다).
- Antigravity는 처음 열 때 폴더를 신뢰해야 hook을 실행한다. 신뢰하지 않아도 git hook과 CI는 검사한다.
- 목록에 없는 에이전트로 일하면 그 에이전트의 hook과 skill이 없어 검사와 안내가 자동으로 돌지 않는다. 그래서 `check`, git hook, `task`·`event`·`issue` 명령이 경고 한 줄과 더하는 명령을 알리고, `<projinit> status`의 `지금 에이전트` 줄에도 보인다. 에이전트는 환경 변수로 알아본다(Claude Code `CLAUDECODE`, Codex `CODEX_THREAD_ID`, Antigravity `ANTIGRAVITY_AGENT`).
- 팀은 Claude Code에서만 쓴다. 그래서 팀을 켜려면 Claude Code가 켜져 있어야 한다.
