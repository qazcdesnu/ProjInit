# 시작

폴더를 초기화하고 첫 작업을 시작한다.

## 언제 쓰나

- 새 프로젝트를 시작할 때 한 번 한다.
- 초기화는 폴더에 규칙 문서와 자동 검사 장치를 만든다. 그 뒤 에이전트(Claude Code나 Codex)가 그 규칙대로 일한다.
- 초기화한 뒤 Claude Code에서 `/start`(Codex는 `$start`)를 입력하면 첫 작업이 시작된다. 에이전트가 무엇을 만들고 싶은지 한 가지만 묻고, 대화하며 제품 비전과 첫 로드맵을 쓴 뒤 첫 커밋을 한다.
- `reference/`, `legacy/`, `private/`에 자료를 미리 넣어 두면 첫 작업에서 에이전트가 먼저 읽는다(`<projinit> help materials`).

## 기본값

- 에이전트는 Claude Code만 쓴다. 팀과 개선 보고는 꺼져 있다.
- 작업 방식은 작업마다 PR 하나이고, 정할 것이 생기면 바로 묻는다.
- 만들 파일이 하나라도 이미 있으면 초기화는 아무것도 쓰지 않는다.

## 바꾸는 법

- 명령: `<projinit> init --root <폴더>`
- 명령: Codex도 쓰려면 `--agent claude --agent codex`(Antigravity는 `--agent antigravity`), 팀을 켜고 시작하려면 `--team`, 원격 저장소가 있으면 `--repository <주소>`를 붙인다.
- 명령: 설정을 고친 뒤 공통 파일을 다시 만들려면 `<projinit> init --refresh-common`
- 말로: "이 폴더를 ProjInit으로 초기화해 줘"
- 말로: 초기화한 뒤에는 `/start`

## 더 알기

### 터미널에서 시작

ProjInit을 설치하지 않고 `uvx`로 바로 실행한다. uv와 git이 있어야 한다.

```sh
uvx --from git+https://github.com/qazcdesnu/ProjInit@v<버전> projinit init --root ~/my-project
cd ~/my-project
claude
```

### 웹에서 시작

터미널이 없으면 Claude Code 웹에서 저장소를 열고 이 문장을 붙여 넣는다.

> 이 저장소를 ProjInit으로 초기화해 줘. `uvx --from git+https://github.com/qazcdesnu/ProjInit@v<버전> projinit init`을 실행하고, 끝나면 AGENTS.md를 읽고 첫 작업(/start)을 시작해 줘.

### 초기화가 만드는 것

| 구분 | 파일 |
| --- | --- |
| 진입 문서 | `AGENTS.md`, Claude Code가 그것을 가져오는 `CLAUDE.md` |
| 규칙 문서 | `knowledge/procedural/` |
| 작업 관리 문서 | `knowledge/index.md`, 로드맵, 이슈, 진행 중 기록, 완료 기록 |
| 설정 | `projinit.toml` |
| 자동 검사 장치 | `.claude/settings.json`의 hook, `.githooks/`, `.github/workflows/verify.yml` |
| skill | `.claude/skills/`(Codex는 `.agents/skills/`)의 `start`, `guide`, `workflow`, `review`, `facts`, `events`, `recall`, `feedback`, `team-setup` |

제품 비전이나 설계 같은 프로젝트 고유 문서는 만들지 않는다. 첫 작업에서 사용자와 함께 쓴다.

### 다음에 볼 것

- 지금 설정과 할 일은 `<projinit> status`로 본다. 말로는 "지금 설정 보여 줘"라고 한다.
- 도움말을 말로 물으려면 `/guide`(Codex는 `$guide`)를 쓴다.
- 첫 마일스톤 전에 에이전트가 설정을 안내한다: `<projinit> help setup`
- 낯선 낱말은 `<projinit> help terms`
