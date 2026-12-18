# 오케스트레이터 결합 선정

이 문서는 ProjInit과 함께 쓸 오픈소스 멀티에이전트 오케스트레이터를 비교해 하나를 고르고, 그것과 결합해 시너지를 내는 방법을 정한다(M12-T6, E37). 범주 전체의 조사는 [멀티에이전트·작업 관리 조사](survey/Orchestration.md)에 있고, 결과는 [v1.0 비전 초안](VisionV1.md)에 반영한다. 전체 문서 목록은 [문서 인덱스](../../index.md)에서 확인한다.

조사한 날은 2026-12-16이다. 별 수, 라이선스, 릴리스 날짜는 그날 GitHub API(`gh api repos/<저장소>`, `releases/latest`)로 조회한 값이다. 실행하거나 클론한 도구는 없고, 공식 문서·README·소스 파일을 읽기만 했다. 확인하지 못한 것은 `확인 못 함`, 근거에서 미룬 것은 `추정`으로 적는다.

## 1. 후보

### 1.1 "Orca"가 가리키는 것

이 범주에서 "Orca"는 사실상 [stablyai/orca](https://github.com/stablyai/orca) 하나다. Stably AI(법인명 Lovecast Inc.)가 만든 "에이전트 개발 환경(ADE)"이고, Claude Code·Codex 등 CLI 에이전트를 각자의 git worktree에서 나란히 돌리는 데스크톱 앱이다([llms.txt](https://orca.dev/llms.txt)). MIT, 별 188.0k, 포크 12.1k, 기여자 약 1,140명, 최신 릴리스 v1.4.312(2026-12-16), 저장소 생성 2026-03-17이다([stablyai/orca](https://github.com/stablyai/orca)). 2026년 12월에만 릴리스가 30개 넘게 나왔다(GitHub releases API). 아홉 달 만에 별 18만은 이례적이라 별 수만으로 공동체 크기를 판단하지 않는다(추정).

이름이 같은 다른 프로젝트는 후보로 보지 않는다.

| 저장소 | 무엇 | 제외 이유 |
| --- | --- | --- |
| [weill-labs/orca](https://github.com/weill-labs/orca) | amux용 에이전트 작업 수명 관리 | MIT, 별 1, 마지막 push 2026-06-02 |
| [SoFriendly/orca](https://github.com/SoFriendly/orca) | 에이전트 변경을 추적하는 바이브 코딩 작업 공간 | MIT, 별 81 |
| [echoVic/risso](https://github.com/echoVic/risso) | "Orca Agent", DeepSeek 전용 터미널 코딩 에이전트 | 오케스트레이터가 아니라 에이전트 |
| [DueGin/orca-ensemble](https://github.com/DueGin/orca-ensemble) | stablyai/orca 위의 리드·멤버 팀 플러그인 | 별 126, 라이선스 표기 없음. Orca 생태계의 예로만 본다 |

### 1.2 짧은 목록

[멀티에이전트·작업 관리 조사](survey/Orchestration.md)의 후보 가운데 실제로 에이전트를 띄우는 실행기만 남기고(Beads, CCPM, Ruflo, 내장 기능은 실행기가 아니거나 범위가 달라 뺀다), 그 조사에 없던 Orca와 Paradev를 더했다. Paradev는 옛 Superset이다(`superset-sh/superset` 조회가 `ParadevAI/Paradev`로 이어지고, README가 옛 Homebrew 이름 `superset`을 안내한다).

| 프로젝트 | 형태 | 한 줄 소개 | 지원 에이전트 | 격리 | 확장 지점 | 상태 |
| --- | --- | --- | --- | --- | --- | --- |
| [Orca](https://github.com/stablyai/orca) | 데스크톱 앱 + `orca` CLI + 모바일 앱 | 에이전트마다 worktree를 주고, 큰 일을 코디네이터가 나눠 작업자에게 맡기는 ADE | Claude Code, Codex 등 30개 이상과 임의 CLI 에이전트([README](https://github.com/stablyai/orca)) | 저장소의 실제 `git worktree`([worktrees](https://orca.dev/docs/model/worktrees)) | `orca.yaml`(setup·archive 스크립트), `.worktreeinclude`, `--json` CLI, 작업·디스패치·결정 관문을 갖는 orchestration CLI, skill, 플러그인([orca.yaml](https://orca.dev/docs/model/orca-yaml), [orchestration](https://orca.dev/docs/cli/orchestration)) | MIT, 별 188.0k, v1.4.312(2026-12-16) |
| [Paradev(옛 Superset)](https://github.com/ParadevAI/Paradev) | 데스크톱 앱 + `paradev` CLI + SDK + MCP 서버 | 작업마다 worktree·브랜치·터미널을 주는 Conductor·Codex 앱 대안 | Claude Code, Codex, OpenCode, Gemini, Cursor 등과 임의 CLI 에이전트 | worktree, 프로세스 샌드박스는 아님([README](https://github.com/ParadevAI/Paradev)) | CLI, TypeScript SDK, MCP, setup·teardown 스크립트, 플러그인. 자동화·원격·Linear·Slack은 Pro 요금제([README](https://github.com/ParadevAI/Paradev)) | MIT, 별 17.5k, desktop-v2.0.19(2026-12-16) |
| [Agent Orchestrator](https://github.com/OrchestratorInc/agent-orchestrator) | 데스크톱 앱 + 데몬 + `ao` CLI + 모바일 앱 | 메인 에이전트가 일을 나눠 작업자마다 worktree·PR을 주고 CI·리뷰를 되돌림 | Claude Code, Codex 등 35개 이상 | 작업마다 worktree([README](https://github.com/OrchestratorInc/agent-orchestrator)) | `ao` CLI(`ao setup --json`, `ao task start`). 다시 쓴 판에서 예전 YAML 플러그인 설정은 쓰이지 않고, 작업 공급은 GitHub·GitLab 이슈뿐([plugins](https://docs.orchestrator.inc/plugins)) | Apache-2.0, 별 15.9k, v0.16.0(2026-12-12) |
| [Vibe Kanban](https://github.com/BloopAI/vibe-kanban) | 로컬 웹 앱(Rust + TS) | 칸반 이슈마다 작업 공간을 만들어 에이전트를 돌림 | Claude Code, Codex 등 10개 이상 | worktree(정리 설정으로 추정, [README](https://github.com/BloopAI/vibe-kanban)) | 로컬 API와 MCP 서버(`MCP_HOST`, `MCP_PORT` 설정이 있음). MCP로 작업을 만드는지는 확인 못 함 | Apache-2.0, 별 29.0k, 2026-12-05 릴리스. 개발사 종료, 커뮤니티 관리([공지](https://vibekanban.com/blog/shutdown)) |
| [Emdash Classic](https://github.com/generalaction/emdash) | 데스크톱 앱 | worktree를 로컬이나 SSH로 두고 diff 검토와 PR까지 | Claude Code, Codex, OpenCode 등 | worktree([README](https://github.com/generalaction/emdash)) | 에이전트 사용자 설정에 상태용 hook을 단다. 외부 도구용 CLI·API는 확인 못 함 | Apache-2.0, 별 6.4k, v1.2.19(2026-12-10). 이름의 "Classic"은 후속 제품이 있다는 뜻으로 추정 |
| [Claude Squad](https://github.com/smtg-ai/claude-squad) | Go TUI(tmux) | 세션마다 tmux와 worktree를 주고 사람이 diff를 보고 push | Claude Code, Codex, Gemini, Aider 등 | worktree | 없음(TUI만) | AGPL-3.0, 별 9.0k, v1.0.20(2026-08-20) |
| [Gas Town](https://github.com/gastownhall/gastown) | Go CLI(tmux, Beads, Dolt) | Mayor·polecat·Refinery 역할로 수십 개 에이전트와 병합 대기열을 돌림 | claude, codex, gemini 등 프리셋 | hook마다 worktree, 저장소를 "rig"로 등록 | `gt` CLI, Beads 원장 | MIT, 별 19.1k, v1.2.1(2026-06-06), 마지막 push 2026-11-14 |

[Xum(옛 coder/mux)](https://github.com/coder/xum)(AGPL-3.0, 별 2.1k)은 자체 에이전트 런타임이 중심이라 Claude Code·Codex 세션을 그대로 돌리는 후보에서 뺐다(추정).

## 2. 선정 기준

점수는 기준마다 1~5점이고, 가중치를 곱해 100점 만점으로 환산한다(가중치 × 점수 ÷ 5의 합).

| 기준 | 가중치 | 5점의 모습 |
| --- | --- | --- |
| 확장 지점 | 20 | 외부 도구가 작업을 넣고(작업·의존성·명세), 결과를 기계가 읽는 형식으로 받고, worktree 생성 시점에 스크립트를 걸 수 있다 |
| 같은 저장소의 worktree | 15 | 실제 `git worktree`라서 추적되는 `.claude/settings.json`, `core.hooksPath`의 `.githooks`, CI가 그대로 돈다. 저장소 구조를 바꾸지 않는다 |
| 유지·공동체 | 15 | 최근 릴리스, 많은 기여자, 활발한 이슈 |
| 라이선스 | 10 | MIT·Apache-2.0 같은 허용형. AGPL은 감점 |
| Claude Code·Codex 지원 | 10 | 둘 다 기본 지원하고 hook 통합이 있다 |
| 검토·PR 흐름 | 10 | diff 검토, PR 생성, CI·리뷰 실패를 같은 작업자에게 되돌림. 사람이 병합 |
| 로컬 우선·무료 | 10 | 유료 서비스나 계정 없이 핵심 기능이 돈다. 원격 전송이 끌 수 있다 |
| 비터미널 사용자 | 5 | 데스크톱·웹 UI |
| 위험 | 5 | 높을수록 위험이 작다. 한 회사 의존, 실험 기능 의존, 이름·라이선스 변경, 방치 |

가중치는 [v1.0 비전 초안](VisionV1.md)의 "실행기를 만들지 않고 규칙·hook·검사가 각 worktree에서 똑같이 돌게 한다"는 방향에서 정했다. 그래서 확장 지점과 worktree 호환을 가장 무겁게 본다.

## 3. 비교

| 프로젝트 | 확장(20) | worktree(15) | 유지(15) | 라이선스(10) | CC·Codex(10) | PR(10) | 로컬(10) | UI(5) | 위험(5) | 합계 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Orca | 4 | 5 | 5 | 5 | 5 | 4 | 4 | 5 | 3 | **90** |
| Paradev | 4 | 5 | 5 | 5 | 5 | 4 | 3 | 5 | 3 | **88** |
| Agent Orchestrator | 3 | 4 | 4 | 5 | 5 | 5 | 3 | 5 | 3 | **80** |
| Emdash Classic | 2 | 5 | 3 | 5 | 5 | 4 | 5 | 5 | 2 | **77** |
| Vibe Kanban | 3 | 4 | 2 | 5 | 5 | 4 | 5 | 5 | 1 | **74** |
| Gas Town | 3 | 3 | 3 | 5 | 5 | 3 | 4 | 1 | 2 | **67** |
| Claude Squad | 1 | 5 | 3 | 2 | 5 | 2 | 5 | 1 | 3 | **60** |

점수의 근거는 다음과 같다.

- **Orca.** 확장: `orca.yaml`의 `scripts.setup`(새 worktree에서 실행, `ORCA_ROOT_PATH`·`ORCA_WORKTREE_PATH`·`ORCA_WORKSPACE_NAME` 제공), `scripts.archive`, `setupAgentStartupPolicy: wait-for-setup`, `.worktreeinclude`가 있다([orca.yaml](https://orca.dev/docs/model/orca-yaml)). orchestration CLI는 작업(상태 `pending`·`ready`·`dispatched`·`completed`·`failed`·`blocked`), 디스패치, `worker_done`(`--outcome`, `--files-modified`), 질문, 결정 관문(`gate-create`, `gate-resolve`)을 갖고 `--json`으로 `{"ok":true,"result":{...}}`를 낸다([orchestration](https://orca.dev/docs/cli/orchestration)). 다만 orchestration은 Settings → Experimental에서 켜는 실험 기능이고, `task-create`의 의존성 플래그와 파일로 작업을 넣는 방법은 문서에서 확인 못 함이라 4점이다. worktree: 모든 작업 공간이 실제 `git worktree`이고 저장소의 pre-commit hook이 평소대로 돈다([worktrees](https://orca.dev/docs/model/worktrees), [commit-push](https://orca.dev/docs/review/commit-push)). PR: diff 줄에 메모를 달아 에이전트에게 되돌리고, 실패한 검사와 PR 리뷰 댓글을 에이전트에게 보낸다고 README가 말하지만 그 방식은 확인 못 함이라 4점([README](https://github.com/stablyai/orca)). 로컬: 핵심은 자기 구독으로 로컬에서 돌지만 제품 텔레메트리(PostHog)가 있고 끌 수 있으며(`ORCA_TELEMETRY_DISABLED=1`, `DO_NOT_TRACK=1`), 모바일 중계·클라우드 VM·봇은 호스팅 기능이다([telemetry](https://orca.dev/docs/telemetry)). 위험: 한 회사가 주도하고, 매일 릴리스가 나와 표면이 자주 바뀌며, orchestration이 실험 기능이다.
- **Paradev.** CLI·SDK·MCP로 앱 전체를 몰 수 있고 setup·teardown 스크립트가 있어 확장은 Orca와 비슷하다. 작업 의존성이나 `worker_done` 같은 결과 회수 모델은 README에서 확인 못 함. 자동화, 원격 접근, Linear·Slack 연동이 Pro 요금제라 로컬 3점이다([README](https://github.com/ParadevAI/Paradev)). 최근 이름을 바꿨다.
- **Agent Orchestrator.** CI 실패·리뷰 댓글·충돌을 작업자에게 되돌리는 고리가 가장 강해 PR 5점이다([README](https://github.com/OrchestratorInc/agent-orchestrator)). 다시 쓴 판에서 플러그인 설정이 쓰이지 않고 작업 공급이 GitHub·GitLab 이슈로 한정되며([plugins](https://docs.orchestrator.inc/plugins)), `gh auth login`이 필요하고 텔레메트리에 GitHub 사용자 이름이 들어간다([README](https://github.com/OrchestratorInc/agent-orchestrator)). 관리 주체가 ComposioHQ에서 Orchestrator.inc로 바뀌었고 아직 0.x다.
- **Emdash Classic, Vibe Kanban.** 실행기로는 충분하지만 외부 도구용 표면이 약하거나 확인 못 함이다. Vibe Kanban은 개발사가 종료해 위험 1점이다.
- **Gas Town, Claude Squad.** Gas Town은 자체 역할·원장(Beads, Dolt)을 들여와 ProjInit의 기록과 겹치고 UI가 없다. Claude Squad는 확장 지점이 없고 AGPL이다.

## 4. 선정: Orca

**Orca(stablyai/orca)를 고른다.**

- **결과 회수 모델이 ProjInit 팀과 같은 모양이다.** Orca의 작업·디스패치·`worker_done`·질문·결정 관문은 ProjInit 팀의 맡김·보고·평가·사용자에게 올림과 거의 일대일로 대응한다(5.6절). 다른 후보는 작업자를 띄우는 데서 멈추거나(Emdash, Claude Squad), 결과가 PR로만 돌아온다(Agent Orchestrator).
- **worktree 생성 시점에 ProjInit이 끼어들 자리가 문서화되어 있다.** `orca.yaml`의 setup 스크립트와 `wait-for-setup`으로 에이전트가 시작하기 전에 ProjInit이 worktree를 점검할 수 있다. 저장소에 커밋하는 설정이라 ProjInit이 만들어 줄 수 있다.
- **ProjInit의 hook을 건드리지 않는다.** Orca는 상태 추적용 hook을 사용자 수준 `~/.claude/settings.json`에 단다([hook-settings.ts](https://github.com/stablyai/orca/blob/main/src/main/claude/hooks/hook-settings.ts), [claude-managed-hook-events.ts](https://github.com/stablyai/orca/blob/main/src/main/claude/hooks/claude-managed-hook-events.ts)). ProjInit의 hook은 프로젝트 수준 `.claude/settings.json`이므로 둘이 함께 돈다. Codex hook도 따로 관리한다(소스의 `src/main/codex/hooks` 폴더).
- **두 에이전트를 같은 수준으로 돌린다.** ProjInit은 지금 Codex에서 팀을 켜지 못한다. Orca의 작업자는 Claude Code든 Codex든 같은 CLI로 띄우므로, ProjInit 비전의 "두 에이전트 같은 수준"을 팀까지 넓힐 길이 생긴다. Orca skill 자체가 "Codex에게 이 변경을 검토시켜 보고받기"를 작업자 사용 예로 든다([orchestration skill](https://github.com/stablyai/orca/blob/main/skills/orchestration/SKILL.md)).
- **비터미널 사용자와 모바일.** ProjInit이 갖지 않을 UI(diff 검토, 작업 공간 전환, 휴대폰 알림)를 Orca가 준다. 사용자가 요청한 "Orca 같은" 경험 그 자체다.
- **가장 큰 공동체와 허용형 라이선스.** MIT이고 기여자가 천 명이 넘는다.

**차점자 Paradev를 고르지 않은 이유.** 점수 차는 2점이라 기능은 대등하다. 갈린 것은 셋이다. 첫째, Orca에는 작업·결과·결정 관문이 CLI의 1급 개념으로 있어 ProjInit 팀 모델에 바로 맞는다. Paradev는 작업 공간과 에이전트를 몰 수 있지만 결과 회수 모델은 확인 못 함이다. 둘째, Paradev는 자동화·원격·연동을 Pro 요금제로 두어 "유료 서비스 없이"라는 원칙과 더 자주 부딪친다. 셋째, 공동체 규모와 사용자의 요청(Orca)이다. Paradev는 어댑터를 갈아 끼울 첫 대안으로 남긴다(7절).

## 5. 결합 설계

### 5.1 역할 나눔

원칙은 "Orca는 실행과 화면, ProjInit은 규칙과 판정과 기록"이다. Orca가 가진 상태(실행, 작업, 메시지)는 캐시로 보고, 정본은 저장소의 문서다.

| 일 | 맡는 쪽 | 근거 |
| --- | --- | --- |
| 할 일의 정의(로드맵·이슈, 의존성, 쓰기 범위, 완료 조건) | ProjInit | 문서가 정본이다(비전 원칙 1) |
| "지금 시작할 수 있는 작업" 계산, 쓰기 범위 충돌 판정 | ProjInit | Orca의 의존성 플래그는 확인 못 함. 결정적 검사로 해야 한다 |
| worktree·브랜치 생성, 에이전트 실행, 터미널, 원격·모바일 | Orca | ProjInit은 실행기를 만들지 않는다 |
| 규칙 공급과 강제(hook, git hook, CI) | ProjInit | 각 worktree에서 그대로 돈다(5.4절) |
| 완료 판정(검사 통과, 범위 준수, 보고 형식) | ProjInit | 판정은 기계가 한다(비전 원칙 2) |
| diff 검토 화면, 줄 단위 메모, PR 초안 | Orca | ProjInit에 없는 UI |
| 평가자의 반려 기준 | ProjInit | 평가자 정의와 기준 문서는 ProjInit이 만든다 |
| 작업 기록, 사건 기록, 사실·결정 목록 | ProjInit | 저장소 안 기록이 ProjInit의 차별점이다 |
| 병합 | 사람 | 두 도구 모두 자동 병합하지 않는다 |

### 5.2 ProjInit이 만드는 파일

`projinit.toml`에 선택 표를 둔다. 기본은 꺼져 있다.

```toml
[integrations.orca]
enabled = false
agent = "claude"          # 작업자 기본 에이전트(claude | codex)
evaluator_agent = "codex" # 평가자로 띄울 에이전트. 비우면 agent와 같다
```

켜면 `projinit init`·`upgrade`가 다음을 만든다. 모두 관리 파일 해시 매니페스트(비전 5.5절)에 올려, 사용자가 고친 것은 덮어쓰지 않고 충돌로 알린다.

| 파일 | 내용 |
| --- | --- |
| `orca.yaml` | `scripts.setup`에 `projinit worktree setup`, `scripts.archive`에 `projinit worktree archive \|\| true`, `setupAgentStartupPolicy: wait-for-setup`. 이미 있으면 만들지 않고 넣을 줄만 안내한다 |
| `.worktreeinclude` | 새 worktree에 복사할 무시 파일 목록. 기본은 비운다. `private/`는 저장소 밖 경로로 복사되므로 사용자가 고를 때만 넣는다 |
| Orca용 skill | 코디네이터가 ProjInit 작업을 Orca 작업으로 맡기는 절차(5.5절). Agent Skills 형식으로 Claude Code와 Codex에 함께 깐다 |

`orca.yaml`은 Orca 쪽에서도 명령 승인 흐름을 거치므로([orca.yaml](https://orca.dev/docs/model/orca-yaml)), 사용자가 처음 한 번 승인해야 setup이 돈다.

### 5.3 작업 공급: `projinit tasks --ready --json`

비전 5.7절의 "의존성과 쓰기 범위를 기계가 읽는 필드로" 위에 질의 명령을 둔다. 어느 실행기에도 묶이지 않는 출력이다.

```json
{
  "ok": true,
  "tasks": [
    {
      "id": "M13-T2",
      "title": "결제 API 오류 처리",
      "milestone": "M13",
      "depends_on": ["M13-T1"],
      "write_scope": ["src/api/**", "tests/api/**", "knowledge/semantic/design/Api.md"],
      "done_criteria": ["projinit check", "pytest tests/api"],
      "branch": "m13-t2-payment-errors",
      "conflicts_with": [],
      "spec": "작업 설명과 읽을 문서 목록"
    }
  ]
}
```

- 실제 출력은 목록 키가 `tasks`가 아니라 `result`이고 `unknown_scopes`가 더해졌다(M17-T2, E74). 자세한 모양은 [긴 실행과 병렬 작업 설계 2절](../design/Parallel.md#2-작업-필드-m17-t2)에 있다.
- `--ready`는 의존 작업이 모두 끝났고 진행 중인 작업과 `write_scope`가 겹치지 않는 작업만 낸다. 함께 맡겨도 되는 묶음은 `--batch`로 따로 낸다.
- `branch`는 ProjInit 커밋·PR 규칙의 브랜치 이름이다. Orca에는 `orca worktree create --branch`로 넘겨 Orca의 브랜치 접두사를 쓰지 않게 한다([CLI reference](https://orca.dev/docs/cli/reference)).
- `spec`은 작업자 프롬프트의 본문이다. 작업 ID, 쓰기 범위, 완료 조건, 끝낼 때 부를 명령(5.6절)을 담는다.

### 5.4 worktree에서 hook이 그대로 도는 조건

| 장치 | worktree에서 | 근거 |
| --- | --- | --- |
| Claude Code 프로젝트 hook | `.claude/settings.json`은 추적 파일이라 worktree에 있고, `$CLAUDE_PROJECT_DIR`은 그 worktree다. Orca의 사용자 수준 hook과 함께 돈다 | [Claude Code hooks](https://code.claude.com/docs/en/hooks), [hook-settings.ts](https://github.com/stablyai/orca/blob/main/src/main/claude/hooks/hook-settings.ts) |
| git hook | `core.hooksPath`는 저장소 공통 설정이라 모든 worktree가 함께 쓰고, 상대 경로 `.githooks`는 hook이 도는 worktree 루트 기준이다 | [git-config `core.hooksPath`](https://git-scm.com/docs/git-config#Documentation/git-config.txt-corehooksPath) |
| Orca의 커밋 | 저장소의 pre-commit이 평소대로 돌고, 실패하면 출력을 보여 주고 "Fix with AI"는 hook 우회를 지시하지 않는다. commit-msg hook과 `--no-verify` 사용 여부는 확인 못 함 | [commit-push](https://orca.dev/docs/review/commit-push) |
| CI | 브랜치를 push하면 평소대로 돈다. 마지막 방어선 | |

`projinit worktree setup`(Orca setup 스크립트가 부름)은 다음만 하고 실패하면 종료 코드로 알린다. `set -e`라 실패가 Orca 화면에 보인다.

1. `git config core.hooksPath`가 `.githooks`인지, `.claude/settings.json`의 hook이 ProjInit 원본과 같은지 본다.
2. ProjInit 버전 고정과 실행 환경(`uv`, 캐시)을 확인하고, 필요하면 `uv sync` 같은 준비를 한다.
3. `ORCA_WORKSPACE_NAME`의 브랜치가 진행 중인 작업 ID와 이어지는지 본다. 작업 없이 만든 worktree면 경고만 한다.

`projinit worktree archive`는 지우기 전에 끝내지 않은 기록(시작했지만 `done`하지 않은 작업)이 있는지 알린다. 지우기는 막지 않는다.

### 5.5 작업을 맡기는 흐름

두 가지 길을 둔다. 둘 다 Orca의 공개 CLI만 쓴다.

**손으로(1.0).** 사용자가 Orca 화면에서 작업 공간을 만들 때 ProjInit 작업 ID가 든 브랜치 이름을 쓰고, 에이전트가 첫 턴에 `projinit task start <ID>`를 부른다. ProjInit은 위 setup 점검과 규칙만 제공한다.

**코디네이터가(1.x).** 메인 checkout에서 Orca 코디네이터 세션(ProjInit 리드 규칙을 따름)이 다음을 한다. 어댑터 명령 `projinit orca dispatch <ID>...`가 이 순서를 감싼다.

1. `projinit tasks --ready --json`으로 맡길 작업을 고른다.
2. `orca orchestration run-create --objective "<마일스톤 목표>"`로 실행을 만든다.
3. 작업마다 `orca orchestration task-create --task-title "<ID> <제목>" --spec "<spec>"`.
4. `orca orchestration worker-start --task <taskId> --worktree new-child --agent <claude|codex> --setup run`으로 작업자를 띄운다. 브랜치 이름을 이 명령으로 정할 수 있는지는 확인 못 함이라, 안 되면 `orca worktree create --branch <branch> --setup run --json`으로 먼저 만들고 `--worktree current`로 붙인다(추정).
5. `projinit`이 작업 ID와 Orca의 `taskId`·`dispatchId`·worktree 경로를 로컬 캐시(`.projinit/orca-map.json`, 커밋하지 않음, 다시 만들 수 있음)에 적고, 맡김을 사건 기록에 남긴다.

| ProjInit | Orca |
| --- | --- |
| 작업 ID와 제목 | task 제목 `"<ID> <제목>"`, worktree 댓글(`orca worktree set --comment`) |
| 작업 브랜치 | worktree 브랜치 |
| 맡김(사건) | `task-create` + `worker-start` |
| 보고 | `worker_done`의 `--body`, `--files-modified` |
| 사용자에게 올림 | `gate-create`(미루면 안 되는 결정), `ask`(작업자 질문) |
| 미룬 결정 | 검토 대기 목록. Orca 관문으로 올리지 않는다 |
| 커밋 제목·PR 제목 | ProjInit 규칙(`<ID>: ...`)을 commit-msg hook과 CI가 판정 |

### 5.6 완료, 평가자, 반려

작업자는 끝낼 때 Orca 명령을 직접 부르지 않고 `projinit orca report <ID>`를 부른다(작업자 프롬프트의 `spec`에 적힘). 이 명령이 판정을 하고 결과를 Orca에 보낸다.

1. `projinit check`와 작업의 `done_criteria`를 돌린다.
2. **사후 범위 검사**: `git diff --name-only <base>...HEAD`가 `write_scope` 안인지 본다. 같은 작업 트리에서는 PreToolUse hook으로 막던 범위를 worktree에서는 diff로 판정하므로, Bash로 쓴 파일도 잡힌다. 이것은 지금 팀 기능의 구멍(hook이 Bash 쓰기를 막지 못함)을 메운다.
3. ProjInit 보고 형식으로 보고를 만들어 보고 검사를 통과시킨다.
4. 통과하면 `orca orchestration send --type worker_done --task-id <taskId> --dispatch-id <dispatchId> --outcome succeeded --body <보고> --files-modified <목록>`, 실패하면 `--outcome failed`와 검사 출력을 보낸다. 검사 실패는 리드 판단 없이 같은 작업자에게 되돌아가는 **자동 반려**가 된다(비전 5.7절).

평가자는 Orca 작업자 하나로 띄운다. 기본 에이전트를 작업자와 다르게(예: Claude Code가 만든 것을 Codex가) 둘 수 있다. 평가자는 작업자 worktree를 읽고 ProjInit 반려 기준으로 수락 권고·반려 권고를 `worker_done`으로 낸다. Orca 작업자에는 ProjInit 서브에이전트의 역할별 hook이 걸리지 않으므로, 평가자가 아무것도 쓰지 않았는지는 끝난 뒤 `git status`가 깨끗한지로 판정한다. 코디네이터(리드)는 평가 결과로 수락·반려를 정하고 사건 기록에 남긴다. 반려는 `orca orchestration send --to dispatch:<id>`로 같은 작업자에게 고칠 점을 보내거나 `worker-start --retry-of <dispatchId>`로 다시 띄운다([orchestration](https://orca.dev/docs/cli/orchestration)).

사람의 검토는 Orca diff 화면에서 한다. 사람이 줄에 단 메모는 Orca가 작업자에게 보내고, 그 결과는 다시 `projinit orca report`를 거친다.

### 5.7 기록과 병합 충돌

여러 worktree가 동시에 `Ongoing.md`, `Done.md`, 사건 기록 같은 한 파일에 덧붙이면 병합 때 충돌한다. 그래서 worktree에서 일할 때 기록은 작업별 조각으로 쓴다.

- 작업자 쪽 `projinit task start|done`은 작업 하나의 조각 파일(예: `knowledge/episodic/tasks/<ID>.md`, 이름은 정하지 않음)만 쓴다. 비전 5.1절의 "기록을 명령이 쓴다"가 있어야 가능하다.
- 사건 기록(맡김, 보고, 수락, 반려)은 메인 checkout의 리드만 쓴다. Orca 메시지는 `projinit orca sync`가 `orca orchestration check --run <runId> --json`으로 읽어 사건 기록에 옮긴다. Orca의 메시지함은 정본이 아니다.
- PR이 병합된 뒤 `projinit records fold`(가칭)가 조각을 진행 중·완료 기록에 합친다. 조각 형식은 1.0 호환성 약속의 기록 형식에 넣는다.

### 5.8 팀 기능과의 관계

대체가 아니라 **다리**다. `[team]`에 실행 방식을 하나 더한다.

| 실행 방식 | 작업자 | 범위 강제 | 쓸 때 |
| --- | --- | --- | --- |
| `subagent`(기본, 지금 방식) | 같은 세션의 Claude Code 서브에이전트, 같은 작업 트리 | PreToolUse hook(사전) | 작고 짧은 묶음, Orca가 없을 때 |
| `orca` | Orca 작업자, 작업마다 worktree | diff 사후 검사 + 자동 반려 | 독립적이고 큰 작업, Codex 작업자·평가자, UI·모바일로 지켜볼 때 |

역할 정의(`[team.roles.*]`의 `paths`)는 두 방식에서 같은 원본이다. `paths`가 `write_scope`가 되고, 리드 규칙·평가자 기준·보고 형식은 그대로 쓴다. 팀 기능은 기본으로 끄고 실험 기능으로 둔다는 비전 10절 6번 권장안을 따른다.

### 5.9 어댑터 경계

- Orca를 부르는 코드는 어댑터 모듈 하나에만 둔다. 공통 인터페이스는 `dispatch(task)`, `status(task)`, `collect(run)`, `report(task, result)`다.
- 공통 출력은 실행기 중립인 `projinit tasks --json`과 보고 형식이다. 다른 실행기(Paradev, Agent Orchestrator, Claude Code `isolation: worktree`)는 어댑터만 더하면 된다.
- 어댑터는 시작할 때 `orca status --json`으로 앱이 도는지와 버전을 보고, 시험한 범위 밖이면 경고하고 손으로 쓰는 흐름(5.5절)으로 물러난다.
- `projinit check`와 CI는 Orca가 없어도 같은 결과를 낸다. Orca는 판정 경로에 들어가지 않는다.

## 6. 단계

| 단계 | 범위 | 완료 기준 |
| --- | --- | --- |
| 1.0 최소 결합 | `projinit tasks --ready --json`, `[integrations.orca]`로 `orca.yaml`·`.worktreeinclude` 만들기, `projinit worktree setup`·`archive`, 작업별 기록 조각, "Orca와 함께 쓰기" 안내, 손으로 맡기는 흐름 | Orca로 만든 worktree 둘에서 Claude Code와 Codex가 각각 작업을 끝내고, Stop hook·pre-commit·commit-msg·CI가 메인 checkout과 같은 것을 막고, 두 PR이 기록 충돌 없이 병합된다 |
| 1.x 코디네이터 | `projinit orca dispatch`·`report`·`sync`, diff 사후 범위 검사와 자동 반려, `[team] runner = "orca"` | 마일스톤 하나를 Orca 작업자 셋과 평가자 하나로 끝내고, 사건 기록이 Orca 메시지와 맞는다. 혼자·`subagent`·`orca`를 같은 재생 시나리오로 비교한다(비전 5.8절) |
| 그 뒤 | 결정 관문과 검토 대기 목록의 연결, Orca 플러그인으로 ProjInit 작업 목록·검사 결과 패널, 다른 실행기 어댑터 | 사용자 요청과 실측으로 정한다 |

1.0에서는 Orca의 실험 기능(orchestration)에 기대지 않고, 문서화된 안정 표면(`orca.yaml`, `.worktreeinclude`, `worktree create`)만 쓴다. Orca 결합은 1.0 호환성 약속에 넣지 않는다.

## 7. 위험과 대안

| 위험 | 대응 |
| --- | --- |
| orchestration이 실험 기능이고 명령이 바뀐다. 예전 `orchestration run` 등은 이미 아무것도 하지 않는다([orchestration](https://orca.dev/docs/cli/orchestration)) | 1.0은 안정 표면만 쓴다. 어댑터가 버전을 확인하고, Orca의 `skills get orchestration`이 주는 버전별 안내를 코디네이터 skill이 따르게 한다 |
| 한 회사(Stably AI) 주도, 매일 릴리스 | 어댑터 경계(5.9절). 첫 대안은 Paradev, 그다음은 Claude Code `isolation: worktree`나 `git worktree add`만 쓰는 손 흐름 |
| 텔레메트리와 호스팅 기능(모바일 중계, 봇, 클라우드 VM)이 비전 원칙 3과 부딪친다([telemetry](https://orca.dev/docs/telemetry)) | Orca는 선택 도구로 두고, 안내 문서에 끄는 법(`ORCA_TELEMETRY_DISABLED=1`)과 호스팅 기능이 코드를 밖으로 보낸다는 점을 적는다. ProjInit은 그 기능을 쓰지 않는다 |
| Orca가 사용자 수준 Claude Code 설정에 hook·상태 줄을 단다 | 프로젝트 hook과 함께 도는지 1.0 완료 기준의 시나리오로 확인한다. 부딪치면 프로젝트 hook만으로 판정이 끝나게 둔다 |
| worktree가 저장소 밖 작업 공간 폴더에 생긴다(소스의 `workspaceDir`·`nestWorkspaces` 설정, [worktree-logic.ts](https://github.com/stablyai/orca/blob/main/src/main/ipc/worktrees/paths/worktree-logic.ts), 기본 경로는 확인 못 함) | 검사기가 저장소 루트를 절대 경로로 가정하지 않게 하고, `.worktreeinclude`에 `private/`를 기본으로 넣지 않는다 |
| Orca의 AI 커밋 메시지·PR 초안이 ProjInit 규칙을 어긴다 | commit-msg hook과 CI가 막는다. commit-msg가 Orca 커밋에서 도는지는 1.0 시나리오로 확인한다 |
| 여러 worktree의 기록 충돌 | 작업별 기록 조각과 병합 뒤 접기(5.7절). 조각이 없으면 Orca 결합을 켜지 못하게 한다 |
| 별 수가 공동체 크기를 과장할 수 있다 | 기여자 수와 릴리스 빈도를 함께 보고, 1.x 전에 다시 조사한다 |

**확인하지 못한 것.** Orca `task-create`의 의존성 플래그, `worker-start`로 브랜치 이름을 정하는 법, Orca 커밋에서 commit-msg hook 실행과 `--no-verify` 사용 여부, CI 실패·리뷰 댓글을 작업자에게 되돌리는 구체 방식, 텔레메트리 기본값, 작업 공간 기본 경로, Paradev의 결과 회수 모델, Vibe Kanban MCP의 작업 생성, Emdash의 외부 API. 모두 공식 문서와 README에서 찾지 못했고 실행해 보지 않았다.
