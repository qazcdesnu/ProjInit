---
name: projinit-init
description: 지금 폴더를 ProjInit 프로젝트로 초기화한다(규칙 문서, 작업 기록, 검사 hook, 절차 skill). 사용자가 "이 폴더를 ProjInit으로 초기화해 줘", "ProjInit으로 프로젝트 시작"처럼 말하거나 /projinit-init(Codex는 $projinit-init)로 부를 때 쓴다. 이미 projinit.toml이 있으면 projinit-upgrade를 쓴다.
---

# ProjInit 초기화

1. 지금 폴더가 맞는지 확인한다. `projinit.toml`이 이미 있으면 초기화하지 않고 `projinit-upgrade`를 안내한다.
2. 최신 릴리스 태그를 찾는다.
   ```sh
   git ls-remote --tags --refs https://github.com/qazcdesnu/ProjInit 'v*' | sed 's|.*refs/tags/||' | sort -V | tail -1
   ```
3. 사용자에게 한 번에 하나씩 묻는다.
   - 쓰는 에이전트: Claude Code, Codex, 둘 다(기본 Claude Code).
   - 원격 저장소 주소가 있는지(없으면 나중에 정해도 된다).
4. 실행할 명령을 보이고 확인을 받은 뒤 실행한다. `<태그>`는 2에서 찾은 값이다.
   ```sh
   uvx --from git+https://github.com/qazcdesnu/ProjInit@<태그> projinit init [--agent claude] [--agent codex] [--repository <주소>]
   ```
5. 만든 것을 짧게 알린다: `AGENTS.md`(진입 문서), `knowledge/`(규칙과 기록), 검사 hook, 절차 skill.
6. 첫 작업은 Claude Code에서 `/start`, Codex에서 `$start`로 시작한다고 알린다. 나중에 바꿀 수 있는 설정(PR 단위, 질문 시점, 갱신 PR, 팀)은 `projinit-help`로 볼 수 있다고 덧붙인다.
