# 에이전트 지원 설계

이 문서는 ProjInit으로 초기화한 프로젝트를 Claude Code 말고 다른 코딩 에이전트(먼저 Codex)에서도 같은 규칙 체계로 쓰게 하는 방법을 정한다(M8). 공통 파일의 구성은 [템플릿 구성 설계](Templates.md)에, 검사기 구현은 [검사기 설계](Checkers.md)에 있다. 전체 문서 목록은 [문서 인덱스](../../index.md)에서 확인한다.

## 1. 원칙

사용자는 호환성을 위해 일반화하다가 Claude와 Codex 모두에서 성능이 떨어지면 안 된다고 했다. 그래서 다음을 지킨다.

- **같은 것은 하나로**: 규칙 문서, git hook, CI, 검사기는 에이전트와 무관하다. 그대로 둔다.
- **다른 것은 에이전트별로**: 진입 파일, hook 설정, 시작 명령은 각 에이전트가 가장 잘 쓰는 고유 방식으로 만든다. 둘 다 쓸 수 있는 공통 형식으로 맞추지 않는다.
- **Claude Code는 그대로**: Claude용 파일과 hook 출력은 지금과 한 글자도 다르지 않다. Codex를 켜도 Claude 쪽은 바뀌지 않는다.
- **켠 에이전트의 파일만 만든다**: 쓰지 않는 에이전트의 파일로 저장소를 어지럽히지 않는다.

## 2. 무엇이 다른가

공식 문서로 확인한 차이다(2026-11-02). 실제 Codex CLI 0.174.0에서도 진입 파일, hook 신뢰, Stop 막기와 두 번째 허용, SessionStart 안내, 명시 호출 skill이 이대로 동작하는 것을 확인했다(2026-12-10, M8-T3).

| 장치 | Claude Code | Codex |
| --- | --- | --- |
| 진입 파일 | `CLAUDE.md` | `AGENTS.md`. 저장소 루트부터 작업 폴더까지 폴더마다 하나를 이어 붙이고, 합계 32KiB까지 읽는다. |
| hook 설정 | `.claude/settings.json`의 `hooks` | `.codex/hooks.json`의 `hooks`. 이벤트·matcher·`type: "command"` 구조와 필드 이름이 거의 같다. |
| hook 실행 위치 | `$CLAUDE_PROJECT_DIR`로 프로젝트 루트를 안다 | 세션의 작업 폴더에서 실행한다. 루트 변수가 없어 `git rev-parse --show-toplevel`로 찾는다. |
| Stop으로 막기 | 종료 코드 2와 표준 오류. 입력의 `stop_hook_active`로 두 번째 종료를 안다. | 같다(종료 코드 2와 표준 오류, `stop_hook_active`). 다만 종료 코드 0이면 표준 출력이 JSON이어야 한다. |
| SessionStart 안내 | 표준 출력이 맥락에 들어간다 | 같다. 일반 텍스트 표준 출력이 개발자 맥락에 들어간다. |
| hook 신뢰 | 별도 절차 없음 | 프로젝트 `.codex/` 층을 신뢰해야 하고, hook마다 `/hooks`에서 신뢰해야 돈다. 내용이 바뀌면 다시 신뢰해야 한다. |
| 시작 명령 | `.claude/commands/start.md`의 `/start` | 프로젝트 단위 사용자 명령이 없다. skill `.agents/skills/start/SKILL.md`를 `$start`로 부른다. |

## 3. 설정

- [설정](../../procedural/VerificationTools.md#11-설정)의 `projinit.agents`에 쓸 에이전트를 적는다. 값은 `claude`, `codex`, `antigravity`(M23, 8.6절)이며 기본은 `["claude"]`다. 이미 초기화한 프로젝트는 설정에 이 키가 없으므로 지금처럼 Claude만 쓴다.
- 새로 초기화할 때는 `projinit init --agent codex`처럼 `--agent`를 여러 번 줄 수 있다. 주지 않으면 `claude`다.
- 나중에 켜려면 설정의 `projinit.agents`를 고치고 `init --refresh-common`을 실행한다. 끈 에이전트의 파일은 지우지 않는다. 사용자가 고친 것일 수 있어서다. 대신 [템플릿 일치 검사기](../../procedural/VerificationTools.md#14-템플릿-일치-검사기)가 검사하지 않는다.
- `claude`를 빼는 것도 허용한다. `CLAUDE.md`는 에이전트와 상관없이 규칙 문서 체계의 루트([설정](../../procedural/VerificationTools.md#11-설정)의 `paths.entry`)이므로 언제나 만든다.

## 4. 에이전트별 공통 파일

[공통 파일](Templates.md#1-초기화가-만드는-것) 중 다음은 그 에이전트를 켰을 때만 만든다.

| 에이전트 | 파일 | 하는 일 |
| --- | --- | --- |
| claude | `.claude/settings.json`, `.claude/commands/start.md`, `.claude/commands/workflow.md`, `.claude/commands/review.md` | Stop·SessionStart hook, `/start`, [`/workflow`](LongRun.md#72-에이전트-명령), [`/review`](LongRun.md#44-모아서-검토하는-절차) |
| claude | `.claude/skills/facts/SKILL.md`, `.claude/skills/events/SKILL.md`, `.claude/skills/recall/SKILL.md`, `.claude/skills/feedback/SKILL.md`, `.claude/skills/guide/SKILL.md` | [절차 skill](../../procedural/TaskRule.md#416-절차-skill) `facts`, `events`, `recall`, `feedback`, `guide`. 에이전트가 스스로 부르고, 사용자는 `/facts`, `/events`, `/recall`, `/feedback`으로 부른다. |
| codex | `AGENTS.md` | Codex 진입 문서. 첫 줄 제목만 빼고 `CLAUDE.md`와 같다. |
| codex | `.codex/hooks.json` | Stop·SessionStart hook. 명령은 `git rev-parse --show-toplevel`로 루트에 간 뒤 실행한다. Stop은 `check --hook stop --agent codex`다. |
| codex | `.agents/skills/start/SKILL.md`, `.agents/skills/start/agents/openai.yaml` | `$start` skill. 명시적으로 부를 때만 쓴다(`allow_implicit_invocation: false`). 사용자가 다른 말을 할 때 첫 작업 절차가 끼어들지 않게 하기 위해서다. |
| codex | `.agents/skills/workflow/SKILL.md` | [`$workflow`](LongRun.md#72-에이전트-명령) skill. 암묵 호출도 허용한다. |
| codex | `.agents/skills/review/SKILL.md` | [`$review`](LongRun.md#44-모아서-검토하는-절차) skill. 암묵 호출도 허용한다. |
| codex | `.agents/skills/facts/SKILL.md`, `.agents/skills/events/SKILL.md`, `.agents/skills/recall/SKILL.md`, `.agents/skills/feedback/SKILL.md`, `.agents/skills/guide/SKILL.md` | 절차 skill `$facts`, `$events`, `$recall`, `$feedback`, `$guide`. 본문은 Claude Code skill과 같다. |

## 5. 진입 문서 `AGENTS.md`

- 본문은 `CLAUDE.md`와 같다. 규칙 문서로 가는 링크만 있으므로 에이전트와 무관하다. 둘을 다르게 두면 한쪽 규칙만 바뀌는 일이 생긴다. 템플릿 테스트가 두 템플릿의 본문이 같은지 확인한다.
- `CLAUDE.md`에서 `AGENTS.md`를 가져오게(`@AGENTS.md`) 하지 않는다. Claude Code의 읽기 방식을 바꾸지 않기 위해서다.
- [문서 링크 검사기](../../procedural/VerificationTools.md#3-문서-링크-검사기)는 `AGENTS.md`가 있으면 `CLAUDE.md`와 같은 진입 문서 검사(인덱스 링크, 형식)를 하고 고아 문서 판정에서 뺀다.

## 6. 시작 skill

- `SKILL.md`는 frontmatter의 `name: start`와 `description`, 본문으로 이뤄진다. 본문은 `/start` 명령과 같은 지시이되, 읽는 진입 문서 이름만 Codex가 읽는 `AGENTS.md`로 쓴다.
- `agents/openai.yaml`의 `policy.allow_implicit_invocation: false`로 명시 호출(`$start`)만 허용한다.
- 템플릿 테스트가 skill 본문과 `/start` 명령 본문이 진입 문서 이름만 빼고 같은지 확인한다.

## 7. 작업 범위

- M8-T1: 설정 `projinit.agents`, `init --agent`, 에이전트별 공통 파일, `AGENTS.md`, 시작 skill, 진입 문서 검사, 규칙 문서와 README의 에이전트 표현.
- M8-T2: Codex hook(`.codex/hooks.json`), `check --hook stop --agent codex`, 강제 장치 검사기의 Codex 검사, 시나리오 테스트.
- M8-T3: 실제 Codex CLI로 진입 문서, `$start`, hook 신뢰와 Stop 막기, 세션 시작 안내를 확인하고 `0.3.0`으로 올린다.

## 8. 두 에이전트 같은 수준 (M15)

[v1.0 비전 5.6절](../vision/VisionV1.md#56-두-에이전트-같은-수준)대로 Codex를 Claude Code와 같은 수준으로 올린다. 1~7절은 M8의 설계이고, 아래가 그것을 바꾼다. 확인한 사실은 공식 문서 기준이다(2026-12-17).

| 사실 | 출처 |
| --- | --- |
| Claude Code는 `CLAUDE.md` 안의 `@AGENTS.md` 줄을 import한다(상대 경로는 그 파일 기준, 4단계까지). `CLAUDE.md`가 있으면 `AGENTS.md`를 따로 읽지 않으므로 import를 권한다 | [Claude Code memory](https://code.claude.com/docs/en/memory) |
| Claude Code는 skill을 `.claude/skills/`에서만 찾는다. `.agents/skills/`는 읽지 않는다 | [Claude Code skills](https://code.claude.com/docs/en/skills) |
| Codex는 skill을 `.agents/skills/`에서 찾는다. `agents/openai.yaml`로 암묵 호출을 막는다 | [Codex skills](https://learn.chatgpt.com/docs/build-skills) |
| Agent Skills 표준: `name`(1~64자, `a-z0-9-`, 앞뒤 `-`와 `--` 없음, 폴더 이름과 같음), `description`(1~1024자)이 있어야 하고, 그 밖에는 `license`, `compatibility`, `metadata`, `allowed-tools`만 정의돼 있다. 공식 검증기 `skills-ref`는 데모용이며 패키지로 배포되지 않는다 | [명세](https://agentskills.io/specification), [skills-ref](https://github.com/agentskills/agentskills/tree/main/skills-ref) |
| Codex hook은 기본으로 켜져 있고 `SessionStart`, `PreToolUse`, `PostToolUse`, `Stop` 등을 지원한다. 편집 도구는 `apply_patch`(matcher `Edit`, `Write`로도 맞음)이며 입력에 파일 경로 필드가 없어 `tool_input.command`의 패치 글에서 읽는다. 막기는 종료 코드 2와 표준 오류다 | [Codex hooks](https://learn.chatgpt.com/docs/hooks) |
| Claude Code 플러그인은 프로젝트 설정에서 켜도 자동으로 설치되지 않는다(로컬 경로 마켓 제외). Codex 플러그인 hook은 데스크톱 앱에서 손으로 설치한 경우만 문서에 있다 | [plugins](https://code.claude.com/docs/en/plugins-reference), [Codex plugins](https://developers.openai.com/codex/plugins/build.md) |

### 8.1 진입 문서: `AGENTS.md`가 원본

- `AGENTS.md`를 언제나 만든다. 지금의 `CLAUDE.md` 본문(읽는 순서)이 여기로 온다. 설정 `paths.entry`의 기본값은 `AGENTS.md`다.
- Claude를 켜면 `CLAUDE.md`는 제목, 목적 한 줄, `@AGENTS.md` 한 줄만 둔다. 규칙은 한 곳(`AGENTS.md`)에만 있다.
- M8의 "`CLAUDE.md`에서 `AGENTS.md`를 가져오지 않는다"(5절)를 바꾼다. 그때는 Claude의 읽기 방식을 바꾸지 않으려 했지만, 지금은 Claude Code 문서가 import를 권하고, 두 파일을 같은 내용으로 두면 한쪽만 고치는 어긋남이 생기기 때문이다(v1.0 비전 결정 3, E38).
- 문서 링크 검사의 진입 문서 검사(인덱스 링크, 형식)는 `AGENTS.md`에 한다. `CLAUDE.md`는 `@AGENTS.md` 줄이 있는지만 본다.
- 이미 초기화한 프로젝트: 이전 항목 `agents-entry`(0.9.0)가 설정의 `entry = "CLAUDE.md"`를 `"AGENTS.md"`로 바꾼다. 파일 내용은 관리 파일 갱신이 다룬다. 사용자가 `CLAUDE.md`를 고쳤다면 3-way 병합이 충돌해 질문이 남고, 에이전트는 사용자에게 물어 그 수정을 `AGENTS.md`로 옮긴다([안전한 갱신 설계 원칙 1](Upgrade.md#2-원칙)).

### 8.2 skill: 원본 한 벌, 위치 둘

- skill 템플릿 원본은 `src/projinit/templates/<언어>/skills/<이름>/SKILL.md`로 언어마다 한 벌이다. frontmatter는 표준 필드(`name`, `description`)만 쓴다.
- 켠 에이전트마다 위치에 만든다: Claude는 `.claude/skills/<이름>/SKILL.md`, Codex는 `.agents/skills/<이름>/SKILL.md`. 본문은 같고, 에이전트 전용 설정만 다르다.
  - Claude Code: 명시 호출만 쓸 skill은 frontmatter에 `disable-model-invocation: true`를 더한다.
  - Codex: 같은 skill에 `agents/openai.yaml`(`policy.allow_implicit_invocation: false`)을 둔다.
- Claude의 사용자 명령 `/start`, `/workflow`, `/review`(`.claude/commands/`)도 skill로 옮긴다. Claude Code에서 skill은 `/<이름>`으로 부를 수 있으므로 사용자가 부르는 방법은 같다. 그래서 두 에이전트의 skill 목록이 같아진다(팀 skill도 v1.2.2부터 같다, [팀 운영 설계 18.3절](Team.md#183-구현-m28-t7)). 옛 명령 파일은 관리 파일에서 빠지므로 갱신이 지운다(고쳤으면 질문).
- 템플릿 일치 검사의 skill 검사에 표준의 필수 규칙을 넣는다: 이름 형식과 길이, 폴더 이름과 같음, 설명이 있고 1024자 이하. `skills-ref`에 기대지 않고 명세를 직접 검사한다. 표준에 없는 필드는 막지 않는다. Claude Code 전용 필드(`disable-model-invocation` 등)를 쓰는 프로젝트 skill이 많고, 표준은 그런 필드를 금지하지 않기 때문이다.
- 원본의 설명과 본문에서 부르는 방법은 `{{call}}`로 쓰고, Claude 위치에서는 `/`, Codex 위치에서는 `$`로 채운다.

### 8.3 hook: 정규 이벤트 하나, 어댑터 둘

hook을 에이전트와 무관한 목록([HOOK_SPECS](../../../src/projinit/check_hooks.py#HOOK_SPECS), 항목은 [HookSpec](../../../src/projinit/check_hooks.py#HookSpec))으로 한 번 정하고, [agent_hooks](../../../src/projinit/check_hooks.py#agent_hooks)가 에이전트별 형식으로 만든다. 이벤트 이름은 [HOOK_EVENTS](../../../src/projinit/check_hooks.py#HOOK_EVENTS), 루트로 가는 방법은 [HOOK_ROOTS](../../../src/projinit/check_hooks.py#HOOK_ROOTS), 명령 한 줄은 [agent_hook_command](../../../src/projinit/check_hooks.py#agent_hook_command)다. 검사 엔진(`projinit check`)은 하나다.

| 정규 이벤트 | 하는 일 | Claude Code | Codex | Antigravity |
| --- | --- | --- | --- | --- |
| `session_start` | 세션 시작 안내(`context`) | `SessionStart` | `SessionStart` | `SessionStart`(`context --agent antigravity`) |
| `post_edit` | 편집 뒤 빠른 검사(`check --hook post-edit`) | `PostToolUse`, matcher `Edit\|Write\|MultiEdit` | `PostToolUse`, matcher `apply_patch` | `PostToolUse`, matcher `edit_file\|write_file` |
| `stop` | 끝내기 전 일괄 검사(`check --hook stop`) | `Stop` | `Stop` | `Stop` |

- 루트로 가는 방법만 다르다: Claude는 `cd "$CLAUDE_PROJECT_DIR"`, Codex와 Antigravity는 `cd "$(git rev-parse --show-toplevel)"`. 명령에 `--agent codex`나 `--agent antigravity`를 붙여 출력 형식을 맞춘다(Antigravity는 8.6절).
- `post_edit`의 Codex 입력은 파일 경로 대신 패치 글이다([edited_paths](../../../src/projinit/run_checks.py#edited_paths)). 경로는 hook 입력의 `cwd` 기준이다. `*** Add File: `, `*** Update File: `, `*** Delete File: `, `*** Move to: ` 줄에서 경로를 읽는다.
- 팀 hook(`team-guard`, `team-board`, `team-report`)은 팀을 켠 프로젝트에서 켠 에이전트마다 붙는다([팀 운영 설계 18.3절](Team.md#183-구현-m28-t7)).
- 강제 장치 검사기는 켠 에이전트마다 정규 목록의 hook이 다 있는지 본다.

#### Codex hook 명령의 버전 (M25-T2)

Codex는 hook 정의의 해시로 승인을 기억하므로, 명령에 버전이 들어 있으면 ProjInit을 올릴 때마다 hook 셋을 `/hooks`에서 다시 승인해야 했다. 그래서 Codex의 `command`에는 버전을 적지 않고, 실행할 때 `projinit.toml`의 `[projinit] version`에서 읽는다.

```sh
sh -c 'cd "$(git rev-parse --show-toplevel)" && v=$(LC_ALL=C sed -n "/^\[projinit\]/,/^\[/s/^ *version *= *.\([0-9][0-9]*\.[0-9][0-9]*\.[0-9][0-9]*\)[^0-9A-Za-z.+-].*/\1/p" projinit.toml || :) && [ -n "$v" ] && uvx --from "<source>@v$v" projinit check --hook stop --agent codex'
```

- **승인은 사람이 한다.** 승인 기록(`hooks.state`)을 대신 쓰거나 `--dangerously-bypass-hook-trust`를 쓰지 않는다. 처음 한 번과 명령 자체가 바뀔 때만 승인이 필요하다.
- **승인한 것보다 넓게 실행하지 않는다.** 저장소의 스크립트 파일을 부르지 않고 읽는 방법까지 명령에 담는다. 그래서 승인 뒤에 저장소가 바꿀 수 있는 것은 uvx로 받는 ProjInit의 버전 숫자뿐이고(받은 ProjInit은 지금처럼 설정의 `check.commands`를 돌린다), 출처(`source`)를 바꾸면 명령이 달라져 다시 승인해야 한다. 버전을 읽지 못하면 아무것도 실행하지 않고 종료 코드 1로 끝난다. GNU sed의 `.`은 로캘에 맞지 않는 바이트에서 멈춰 뒤의 글을 남기므로 `LC_ALL=C`로 돌린다. 파일이 없을 때 GNU sed가 2로 끝나는 것도 `|| :`로 막는다. 2는 Codex에서 턴을 막는 뜻이라 쓰지 않는다(그래서 dash가 2로 끝내는 `${v:?}`를 쓰지 않는다).
- **셸:** Codex는 hook을 사용자의 `$SHELL -lc`로 돌린다. fish처럼 문법이 다른 셸에서도 돌게 전체를 `sh -c`의 작은따옴표 안에 둔다. 그래서 안에는 작은따옴표를 쓰지 않는다.
- **Windows:** `sed`가 있다고 볼 수 없어 `commandWindows`에 버전을 적은 옛 모양의 명령을 둔다. Windows에서는 지금처럼 버전을 올릴 때마다 승인한다. 이 칸이 바뀌어도 macOS와 Linux의 해시는 바뀌지 않는다.
- **버전을 적는 경우:** 설정에 실행 명령(`projinit.command`)이 있거나 버전이 `숫자.숫자.숫자` 꼴이 아니면 지금처럼 `command` 하나에 그대로 적는다.
- `init`, `init --refresh-common`, `upgrade`, `team on`, `team off`는 이 컴퓨터에서 쓰는 Codex 명령이 바뀌었을 때만 `/hooks`에서 승인하라고 알린다([codex_commands](../../../src/projinit/init.py#codex_commands), [codex_approval_notes](../../../src/projinit/init.py#codex_approval_notes)). 안내는 `Hooks need review` 화면에서 고를 것, 지나쳤을 때의 `/hooks`와 `t`, 승인하지 않으면 돌지 않는다는 것을 담는다. 1.2.0으로 올릴 때는 명령의 모양이 바뀌므로 한 번 더 승인해야 한다.
- 확인(Codex 0.175.0, macOS, `codex app-server`의 `hooks/list`): 옛 명령은 1.1.0과 1.2.0의 해시가 달랐고, 새 명령은 설정의 버전과 `commandWindows`를 바꿔도 해시가 같았다.

### 8.4 플러그인

비전 결정 4는 "공통 hook·skill을 플러그인으로도 낸다"였다. 확인해 보니 프로젝트 설정으로 켠 플러그인은 자동 설치되지 않고, 사용자가 끌 수 있으며, Codex CLI의 플러그인 hook은 문서에 없다. 그래서 강제 장치(hook)를 플러그인에 맡기면 검사가 빠질 수 있다. 그래서 플러그인의 범위를 다음으로 정했다(R5, E52).

- 프로젝트의 hook과 skill은 지금처럼 `init`·`upgrade`가 만든다. 강제는 프로젝트 파일과 CI가 한다.
- 플러그인은 **프로젝트 밖에서 ProjInit을 부르는 skill**만 담는다: `projinit-init`(지금 폴더를 초기화), `projinit-upgrade`(새 버전으로 갱신), `projinit-help`(설정과 명령 안내). 터미널 없이 말로 초기화·갱신하는 길이다([비전 5.9절](../vision/VisionV1.md#59-처음-쓰는-경험과-도움말)).
- ProjInit 저장소가 마켓이 된다. 파일은 다음과 같다.
  - `.claude-plugin/marketplace.json`: 마켓 `projinit`, 플러그인 하나 `projinit`(`source: ./plugins/projinit`). Codex도 이 위치의 마켓 파일을 읽는다(문서의 옛 위치 호환).
  - `plugins/projinit/.claude-plugin/plugin.json`과 `plugins/projinit/plugin.json`: 이름 `projinit`, 설명, 버전. 버전은 ProjInit 패키지 버전과 같게 두고 단위 테스트가 확인한다. Codex는 플러그인 뿌리의 `plugin.json`을 먼저 읽는다.
  - `plugins/projinit/skills/<이름>/SKILL.md`: `projinit-init`, `projinit-upgrade`, `projinit-help`. Agent Skills 표준 규칙을 지키고, 부르는 방법은 두 에이전트에 맞게 둘 다 적는다. 플러그인은 프로젝트 밖에 깔려 프로젝트의 언어를 모르므로 영어로 쓰고, 사용자가 쓰는 언어로 답하라고 적는다. 초기화 skill은 프로젝트의 언어를 묻는다([언어 선택 설계 5.4절](Language.md#54-도움말과-readme)).
- skill은 최신 릴리스 태그를 `git ls-remote --tags`로 찾아 `uvx --from git+https://github.com/qazcdesnu/ProjInit@<태그> projinit ...`을 실행한다. 프로젝트에 이미 설정이 있으면 `upgrade`, 없으면 `init`이다. 명령을 실행하기 전에 무엇을 할지 사용자에게 보이고 확인을 받는다.
- 테스트는 [tests/unit/test_plugin.py](../../../tests/unit/test_plugin.py)다. 마켓이 플러그인을 가리키는지, 두 매니페스트가 같고 버전이 패키지 버전과 같은지, skill이 표준 규칙을 지키는지 본다. 릴리스 때 버전을 올리면 매니페스트도 함께 올린다.
- 설치: Claude Code는 `/plugin marketplace add qazcdesnu/ProjInit` 뒤 `/plugin install projinit@projinit`, Codex는 `codex plugin marketplace add`와 `codex plugin add`다.

### 8.5 작업 나누기

| 작업 | 내용 |
| --- | --- |
| M15-T2 | 8.1: `AGENTS.md` 원본, `CLAUDE.md` import, `paths.entry` 기본값, 진입 문서 검사, 이전 항목 `agents-entry` |
| M15-T3 | 8.2: skill 원본 한 벌과 두 위치, 명령을 skill로, 표준 규칙 검사 |
| M15-T4 | 8.3: 정규 hook 목록과 두 어댑터, Codex `post_edit`, 강제 장치 검사, 실제 Codex에서 막는지 확인 |
| M15-T5 | 8.4: 플러그인(R5 결정 뒤) |
| M15-T6 | 같은 시나리오를 Claude Code와 Codex로 돌려 확인, 0.9.0 |

### 8.6 Antigravity (M23)

Antigravity(Google의 에이전트 앱)도 Claude Code, Codex와 같은 수준으로 진입 문서, skill, hook 세 가지를 갖는다. 설정 `projinit.agents`에 `antigravity`를 적거나 `init --agent antigravity`로 켠다. 실제 앱에서 확인한 사실(M23-T1, 2026-12-30)과 공식 문서([hooks](https://antigravity.google/docs/hooks))를 따른다.

| 사실 | 내용 |
| --- | --- |
| 진입 문서 | `AGENTS.md`를 읽는다. 따로 만드는 파일이 없다 |
| skill | `.agents/skills/<이름>/SKILL.md`를 `/<이름>`으로 부른다. Codex와 같은 폴더다 |
| hook 설정 | `.agents/hooks.json`([ANTIGRAVITY_HOOKS](../../../src/projinit/check_hooks.py#ANTIGRAVITY_HOOKS)). 맨 위가 이름 붙인 항목(ProjInit은 [ANTIGRAVITY_ENTRY](../../../src/projinit/check_hooks.py#ANTIGRAVITY_ENTRY) `projinit`)이고, 그 아래 이벤트마다 목록이다. `SessionStart`와 `Stop`은 핸들러 목록(`{"type": "command", "command": ..., "timeout": <초>}`), `PostToolUse`는 `{"matcher": <도구 이름 정규식>, "hooks": [핸들러]}` 목록이다 |
| hook 실행 위치 | `.agents/` 폴더에서 돈다. 루트 환경 변수가 없어 Codex처럼 `git rev-parse --show-toplevel`로 간다. 입력의 `cwd`, `workspacePaths`는 프로젝트 루트다 |
| 입력과 출력 | 입력은 camelCase JSON이다. 종료 코드 0과 표준 출력의 JSON만 따르고, 0이 아니거나 JSON이 아니면 기록만 하고 무시한다. 그래서 ProjInit의 Antigravity 출력은 언제나 종료 코드 0과 JSON이다 |
| 편집 도구 | 기존 파일 고치기 `edit_file`(`args.Path`, `Target`, `Replacement`), 새 파일 `write_file`(`args.Path`, `Content`, `Overwrite`). `Path`는 절대 경로다 |
| 폴더 신뢰 | 처음 열 때 폴더를 신뢰해야 프로젝트의 hook이 돈다. Codex의 `/hooks` 같은 hook마다의 승인은 없다(대화형 `agy`, M25-T1) |

hook마다 출력은 다음과 같다.

- 세션 시작(`context --agent antigravity`, [antigravity_context](../../../src/projinit/session_context.py#antigravity_context)): 안내 글을 `{"injectSteps": [{"systemMessage": {"systemMessage": <안내 글>}}]}`로 낸다. 안내할 것이 없으면 `{}`.
- 편집 뒤 검사(`check --hook post-edit --agent antigravity`, [post_edit_response](../../../src/projinit/run_checks.py#post_edit_response)): 입력 `toolCall.args.Path`의 파일을 본다. 문제가 있으면 `{"overwriteResult": <입력 result> + 빈 줄 + <문제>}`로 도구 결과에 덧붙여 에이전트에게 보인다. Antigravity의 PostToolUse는 막을 수 없고 도구 결과만 바꿀 수 있기 때문이다. 문제가 없으면 `{}`.
- 끝내기 전 검사(`check --hook stop --agent antigravity`): 막아야 하면(Claude의 종료 코드 2) `{"decision": "continue", "reason": <요약>}`으로 에이전트를 이어 일하게 한다. 아니면 `{}`. 입력의 `continuationActive`가 참이면 Claude의 `stop_hook_active`처럼 두 번째 멈춤으로 본다. 끝없이 이어지지 않게 하기 위해서다. 세션 ID는 입력의 `conversationId`(없으면 환경 변수 `ANTIGRAVITY_CONVERSATION_ID`)다. Claude에 사용자 알림(`systemMessage`)으로 내던 글은 Antigravity에 같은 자리가 없어 내지 않는다.
- 변환은 [antigravity_response](../../../src/projinit/run_checks.py#antigravity_response)가 한다. 검사 결과로 만든 Claude 형식 응답을 위 형식으로 바꾸므로 판정은 세 에이전트가 같다.

대화형 `agy`에서 M24 뒤의 코드로 다시 확인했다(M25-T1, 2026-12-30). 폴더를 신뢰하기 전에는 `hooks.json`을 읽지 않고 신뢰한 뒤에 읽는다. 세션 시작 안내가 첫 응답 전에 들어가고, `write_file`과 `edit_file` 뒤에는 원래 도구 결과(`Created file.` 등) 아래에 검사 실패가 붙으며, 끝내기 전 검사는 턴마다 한 번 막고 그다음에는 끝내게 둔다. 앱은 M23-T2에서 확인한 뒤 다시 돌리지 않았다.

나머지는 Codex와 같다.

- skill은 `.agents/skills/`에 한 벌이다. Codex와 Antigravity는 언제든 하나를 먼저 켜고 나중에 다른 하나를 더할 수 있으므로(E361), 이 폴더의 내용은 Codex만, Antigravity만, 둘 다 켠 경우에 바이트 단위로 같다. 그래서 나머지를 `init --refresh-common`으로 더해도 skill이 바뀌지 않는다.
  - 부르는 법(`{{call}}<이름>`)은 언제나 둘을 함께 적는다: 한국어 `$start(Codex) 또는 /start(Antigravity)`, 영어 `$start (Codex) or /start (Antigravity)`([shared_call](../../../src/projinit/template.py#shared_call), 글은 낱말 표의 `skill_shared_call`). 한국어에서 이름 뒤의 조사(`로`, `으로`)는 떼고 `Antigravity` 뒤에 맞는 `로`를 쓴다. `.claude/skills/`는 그대로 `/`만 쓴다.
  - Claude 전용 frontmatter(`disable-model-invocation`)는 `.claude/skills/`에만 붙인다. `start`의 `agents/openai.yaml`은 Codex 설정이지만 어느 쪽을 켰든 함께 만든다.
- 강제 장치 검사기는 Antigravity를 켜면 `.agents/hooks.json`에 세 hook 명령이 있는지 본다([check_antigravity_hooks](../../../src/projinit/check_hooks.py#check_antigravity_hooks)). 이름 붙인 항목 어느 것에 있어도 된다.
- 팀을 켜면 역할 정의(`.agents/agents/`)와 팀 hook이 붙는다([팀 운영 설계 18.3절](Team.md#183-구현-m28-t7)).
- 테스트는 [tests/unit/test_antigravity.py](../../../tests/unit/test_antigravity.py)다. [AntigravityFilesTest](../../../tests/unit/test_antigravity.py#AntigravityFilesTest)는 `init --agent antigravity`가 만드는 파일과 hook 표, hook을 지우거나 고치면 강제 장치 검사기가 알리는지, 세 에이전트를 함께 켜도 Claude Code·Codex 파일이 그대로인지 본다. [SharedSkillsTest](../../../tests/unit/test_antigravity.py#SharedSkillsTest)는 `.agents/skills/`가 Codex만, Antigravity만, 둘 다(ko, en)에서 바이트 단위로 같은지, 하나를 켠 프로젝트에 나머지를 `init --refresh-common`으로 더해도 바뀌지 않는지 본다. [AntigravityHookOutputTest](../../../tests/unit/test_antigravity.py#AntigravityHookOutputTest)는 Antigravity 입력 모양의 JSON으로 세 hook을 불러 위 출력(끝내기 전 실패·통과·`continuationActive`, 편집 뒤 문제 있음·없음, 세션 시작)을 본다.
- `init`은 끝에 Antigravity에서 시작하는 법(폴더를 열어 신뢰하고 `/start`, [antigravity_start_hint](../../../src/projinit/init.py#antigravity_start_hint))을 알린다.

### 8.7 목록에 없는 에이전트 알리기 (I78)

설정 `projinit.agents`에 없는 에이전트로 일하면 그 에이전트의 hook과 skill이 없어 검사와 안내가 자동으로 돌지 않는다. 그런데도 에이전트는 이를 모른 채 오래 일할 수 있었다(E357). 그래서 에이전트가 읽는 명령 출력에서 알린다. 규칙 쪽은 [작업 관리 규칙 4.1절](../../procedural/TaskRule.md#41-시작)의 6단계다.

- 지금 에이전트는 환경 변수로 안다([current_agent](../../../src/projinit/agent_env.py#current_agent), 표는 [AGENT_ENV](../../../src/projinit/agent_env.py#AGENT_ENV)). 에이전트마다 자기가 돌리는 명령에 남기는 변수다.

  | 에이전트 | 환경 변수 |
  | --- | --- |
  | Codex | `CODEX_THREAD_ID` |
  | Antigravity | `ANTIGRAVITY_AGENT`, `ANTIGRAVITY_CONVERSATION_ID` |
  | Claude Code | `CLAUDECODE` |

  여럿이 있으면 위 표의 순서로 고른다. Claude Code의 변수는 그 터미널에서 띄운 다른 에이전트에도 물려지기 쉬워 마지막에 본다. 아무것도 없으면 모른다(사람이 터미널에서 돌림)이고 알리지 않는다.
- 그 에이전트가 목록에 없으면 경고 한 줄([unlisted_agent_note](../../../src/projinit/agent_env.py#unlisted_agent_note))을 낸다. 어느 에이전트가 빠졌는지, 사용자에게 알리라는 것, 더하는 명령(`<projinit> init --refresh-common`에 지금 목록과 그 에이전트를 설정 `AGENTS`의 순서로 `--agent`로 붙인 것)이다. 이름 표는 [AGENT_NAMES](../../../src/projinit/agent_env.py#AGENT_NAMES), 판정은 [unlisted_agent](../../../src/projinit/agent_env.py#unlisted_agent)다.
- 내는 곳: `check`(pre-commit hook 포함), `commit-msg` hook, 기록 명령 `task`, `event`, `issue`. [cli.main](../../../src/projinit/cli.py#main)이 하위 명령을 마친 뒤 표준 오류에 한 번만 낸다. 표준 출력을 건드리지 않아 `--json` 출력이 그대로이고, 종료 코드와 막음도 바뀌지 않는다. `status`는 따로 `지금 에이전트` 줄과 `--json`의 `current_agent`로 보인다([도움말과 상태 보기 설계 3.3절](Guide.md#33-projinit-status)).
- 에이전트 hook(끝내기 전 검사, 편집 뒤 검사, 세션 시작) 안에서는 내지 않는다. 그 hook이 돌았다면 그 에이전트는 이미 목록에 있다.
- 테스트는 이 저장소를 돌리는 에이전트의 환경 변수에 흔들리지 않게, 테스트 패키지가 시작할 때 네 변수를 지운다. 단위 테스트는 [tests/unit/test_agent_env.py](../../../tests/unit/test_agent_env.py)다.

### 8.8 에이전트 어댑터 레지스트리 (M24-T4)

에이전트마다 다른 경로·hook 형식·실행 프로토콜·환경 변수를 한곳([src/projinit/agents.py](../../../src/projinit/agents.py))에 모은다. 이전에는 `check_hooks.py`, `template.py`, `check_rules.py`, `check_template.py`, `agent_env.py`, `run_checks.py`, `session_context.py`, `init.py`에 에이전트별 사전과 분기가 흩어져 있어 새 에이전트를 더할 때마다 여러 파일을 함께 고쳐야 했다.

- [AgentAdapter](../../../src/projinit/agents.py#AgentAdapter): 불변 dataclass로 한 에이전트의 설정과 도우미 메서드를 담는다.
  - 식별과 표시: `name`, `display_name`, `env_vars`, `supports_team`
  - 파일과 skill: `hook_file`, `skill_dir`, `skill_call`, `uses_shared_skills`, `extra_files`
  - hook 생성과 해석: `hook_root`, `post_edit_matcher`, `hook_top_key`, `hook_flat_unmatched`, `hook_supports_status`, `hook_agent_arg_events`
  - 실행 프로토콜: `json_on_ok`, `json_only_protocol`
  - 팀: `team_agent_file`(역할 정의의 경로), `team_hooks`([팀 hook](Checkers.md#23-팀-켜고-끄기) 목록), `team_hook_argument`(팀 hook 명령의 끝, 비면 `--agent <이름>`)
  - 메서드: `matcher_for`(이벤트별 matcher), `hook_command`(루트 이동과 `--agent` 인자를 붙인 명령 한 줄), `build_hooks`(정규 hook 목록에서 에이전트별 hook 표 생성), `wrap_hooks`(`hook_top_key`로 최상위 JSON 감싸기), `team_hook_group`(팀 hook 하나의 설정 항목), `extract_hook_commands`(hook JSON에서 이벤트별 명령 목록 추출), `common_files`(그 에이전트의 공통 파일 목록).
- [ADAPTERS](../../../src/projinit/agents.py#ADAPTERS): `claude`, `codex`, `antigravity` 순서로 등록한 레지스트리다(`config.AGENTS`와 같은 순서). 조회는 [get_adapter](../../../src/projinit/agents.py#get_adapter)가 한다.
- 공통 파생 함수: [adapter_files](../../../src/projinit/agents.py#adapter_files)(에이전트별 공통 파일 목록), [hook_files](../../../src/projinit/agents.py#hook_files)(hook 파일 경로 → 에이전트 이름), [skill_dirs](../../../src/projinit/agents.py#skill_dirs)(중복을 뺀 skill 폴더 → 기본 호출 접두사).
- 기존 모듈은 공개 이름과 출력 형식을 그대로 유지하면서 위 레지스트리에서 표와 분기를 유도한다.
  - `check_hooks.py`: `CLAUDE_SETTINGS`, `CODEX_HOOKS`, `ANTIGRAVITY_HOOKS`, `ANTIGRAVITY_ENTRY`, `HOOK_ROOTS`, `HOOK_SPECS`의 matcher, `agent_hook_command`, `agent_hooks`, `hook_commands`를 어댑터로 만들고, `main`은 [check_agent_hooks](../../../src/projinit/check_hooks.py#check_agent_hooks)로 켠 에이전트를 순회해 검사한다. `HookCommands.for_agent`는 에이전트별 기대 명령을 돌려준다.
  - `template.py`: `AGENT_FILES`, `HOOK_FILES`, `SKILL_DIRS`와 `render_common`의 hook 감싸기·공유 skill 판별·팀 hook 분기를 어댑터로 유도한다.
  - `check_rules.py`: `CHECK_CONFIG_GLOBS`의 hook 파일과 `_RULE_FOLDERS`의 skill 폴더를 `hook_files()`, `skill_dirs()`에서 유도한다.
  - `check_template.py`: skill 폴더 목록과 공유 skill 짝 검사를 `ADAPTERS`와 `skill_dirs()`에서 유도한다.
  - `agent_env.py`: `AGENT_ENV`(Claude Code는 상속 가능성이 높아 마지막)와 `AGENT_NAMES`를 `ADAPTERS`에서 유도한다.
  - `run_checks.py`, `session_context.py`, `init.py`: JSON 전용 프로토콜(`json_only_protocol`), 통과 시 JSON 출력(`json_on_ok`), 팀 지원 여부(`supports_team`, v1.2.2부터 셋 모두 참)를 어댑터 속성으로 판별한다. `apply_patch` 글의 경로는 [patch_paths](../../../src/projinit/team_events.py#patch_paths)가 뽑는다([8.3절](#83-hook-정규-이벤트-하나-어댑터-둘)).
- 단위 테스트는 [tests/unit/test_agents.py](../../../tests/unit/test_agents.py)다. [AgentAdapterRegistryTest](../../../tests/unit/test_agents.py#AgentAdapterRegistryTest)는 `ADAPTERS`가 `config.AGENTS`의 모든 에이전트를 순서대로 덮는지와 세 에이전트의 파일·skill 폴더·hook 명령·JSON 감싸기가 기존 기대와 같은지 보고, [MockAdapterTest](../../../tests/unit/test_agents.py#MockAdapterTest)는 가짜 어댑터를 등록했을 때 명령 생성·hook 표·파일 목록·hook 검사가 그대로 동작하는지 본다.
