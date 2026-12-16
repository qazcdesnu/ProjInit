# 조사: 멀티에이전트·작업 관리

이 문서는 [v1.0 비전 조사](../Survey.md)의 범주 "멀티에이전트·작업 관리"에 속한 오픈소스를 [비교 축](../Survey.md#3-비교-축)으로 정리한다. 전체 문서 목록은 [문서 인덱스](../../../index.md)에서 확인한다.

## 1. 한눈에 보기

조사한 날은 2026-12-16이다. 별 수와 날짜는 그날 GitHub API로 조회한 값이다.

| 프로젝트 | 형태 | 한 줄 소개 | 상태 | 깊게 봄 |
| --- | --- | --- | --- | --- |
| Claude Code 서브에이전트·에이전트 팀 | 코딩 에이전트 내장 기능 | 메인 세션이 서브에이전트나 팀원을 띄우고, 팀은 공유 작업 목록과 메일함으로 협업 | 독점 라이선스, 별 159k, v2.1.348(2026-12-15). 에이전트 팀은 실험 기능 | 예 |
| Beads | Go CLI + Dolt DB | 에이전트용 의존성 그래프 이슈 추적기. 해시 ID, `bd ready`, 원자적 claim | MIT, 별 29.7k, v1.4.0(2026-12-10) | 예 |
| Gas Town | Go CLI(tmux, worktree) | Mayor·polecat·Witness·Refinery 역할로 수십 개 에이전트를 돌리는 작업장 관리자 | MIT, 별 19.1k, v1.2.1(2026-06-06), 마지막 push 2026-11-14 | 예 |
| CCPM | Agent Skill(마크다운 + bash) | PRD → epic → 작업 파일 → GitHub 이슈, epic별 worktree에서 병렬 실행 | MIT, 별 8.5k, 릴리스 없음, 마지막 push 2026-11-04 | 아니오 |
| Agent Orchestrator | 데스크톱 앱 + `ao` CLI | 메인 에이전트가 일을 나눠 작업자마다 worktree·브랜치·PR을 주고 CI·리뷰 피드백을 되돌림 | Apache-2.0, 별 15.9k, v0.16.0(2026-12-12) | 아니오 |
| Claude Squad | Go TUI(tmux + worktree) | 여러 에이전트 세션을 worktree별로 띄우고 사람이 diff를 보고 push | AGPL-3.0, 별 9.0k, v1.0.20(2026-08-20) | 아니오 |
| Vibe Kanban | 로컬 웹 앱(Rust + TS) | 칸반 이슈마다 작업 공간을 만들어 에이전트를 돌리고 diff에 인라인 댓글 | Apache-2.0, 별 29.0k, 2026-12-05 릴리스. 회사 종료로 커뮤니티 관리 | 아니오 |
| Ruflo(옛 claude-flow) | npm CLI + MCP 서버 + 플러그인 | Claude Code·Codex용 "메타 하네스". 스웜, 벡터 메모리, hook, 자기학습을 주장 | MIT, 별 84.5k, v3.88.0(2026-12-14) | 아니오 |
| Codex 서브에이전트·클라우드 | 코딩 에이전트 내장 기능·서비스 | 사용자 정의 에이전트 TOML, 병렬 스레드, 클라우드 작업마다 별도 작업 공간 | Codex CLI Apache-2.0, 별 138.8k, rust-v0.178.0(2026-12-15). 클라우드는 상용 | 아니오 |
| OpenHands(Agent Canvas) | 자체 호스팅 웹 + Python SDK | 대화마다 Docker 컨테이너에서 에이전트를 돌리는 제어 센터 | MIT, 별 95.7k, v1.54.0(2026-12-12) | 아니오 |
| MetaGPT·ChatDev·CrewAI·AutoGen | Python 프레임워크 | 역할극 기반 멀티에이전트 프레임워크(배경) | 아래 13절 | 아니오 |

## 2. Claude Code 서브에이전트·에이전트 팀

Claude Code에는 두 가지 위임 방식이 있다. [서브에이전트](https://code.claude.com/docs/en/sub-agents)는 메인 세션이 띄워 결과를 돌려받는 도우미이고, [에이전트 팀](https://code.claude.com/docs/en/agent-teams)은 리드 세션이 별도 Claude Code 인스턴스(팀원)를 띄워 공유 작업 목록과 메시지로 협업하는 실험 기능이다. ProjInit 팀 기능은 앞의 것 위에 만들어졌다.

- 형태: Claude Code에 내장된다. 서브에이전트는 `.claude/agents/*.md`(YAML frontmatter + 본문)로 정의한다. 에이전트 팀은 `CLAUDE_CODE_EXPERIMENTAL_AGENT_TEAMS=1`로 켜야 하는 실험 기능이다([agent-teams](https://code.claude.com/docs/en/agent-teams)).
- 맥락 공급: 팀원은 일반 세션처럼 CLAUDE.md, MCP 서버, skill을 읽고, 리드의 대화 기록은 받지 않고 생성 프롬프트만 받는다. 문서는 생성 프롬프트에 작업별 맥락을 넣으라고 권한다([agent-teams](https://code.claude.com/docs/en/agent-teams)). 서브에이전트 정의의 `memory`를 켜면 `MEMORY.md`의 앞 200줄(25KB)이 시스템 프롬프트에 들어간다([sub-agents](https://code.claude.com/docs/en/sub-agents)).
- 강제: 서브에이전트는 `tools`, `disallowedTools`로 도구를 줄이고, frontmatter의 `hooks`로 그 에이전트에만 걸리는 PreToolUse 등을 단다. hook 입력의 `agent_type`으로 누가 불렀는지 안다([sub-agents](https://code.claude.com/docs/en/sub-agents)). 에이전트 팀은 `TeammateIdle`, `TaskCreated`, `TaskCompleted` hook이 종료 코드 2로 팀원을 계속 일하게 하거나 작업 생성·완료를 막는 품질 관문을 둔다([agent-teams](https://code.claude.com/docs/en/agent-teams)). 팀원별 권한 모드는 생성할 때 정할 수 없고 리드의 모드를 따른다.
- 명세·추적: 없다.
- 작업 관리: 에이전트 팀의 공유 작업 목록은 pending, in progress, completed 세 상태와 의존성을 갖고, 의존 작업이 끝나면 자동으로 풀린다. 팀원이 스스로 다음 작업을 claim하며, claim은 파일 잠금으로 경쟁을 막는다. 작업 목록은 `~/.claude/tasks/{team-name}/`에 남는다([agent-teams](https://code.claude.com/docs/en/agent-teams)). 저장소 안에 남는 기록은 아니다.
- 기억: 서브에이전트의 `memory` 범위는 `user`, `project`(`.claude/agent-memory/<이름>/`, 커밋 대상), `local` 세 가지다([sub-agents](https://code.claude.com/docs/en/sub-agents)).
- 자기개선: 없다. `memory`에 무엇을 적을지는 에이전트에게 맡긴다.
- 멀티에이전트: 서브에이전트는 `isolation: worktree`로 임시 git worktree에서 돌 수 있고, 기본은 메인 세션의 HEAD가 아니라 기본 브랜치에서 갈라진다. 바뀐 것이 없으면 worktree를 지운다. 중첩은 기본 세 단계까지다([sub-agents](https://code.claude.com/docs/en/sub-agents)). 에이전트 팀은 리드 고정, 팀 중첩 불가, 세션당 팀 하나이고, 같은 파일을 둘이 고치면 덮어쓰므로 팀원마다 다른 파일을 맡기라고 한다. 계획 승인은 리드가 계획 모드일 때 자동 승인되는 경우가 있다([agent-teams](https://code.claude.com/docs/en/agent-teams)).
- 초기화·갱신: 해당 없음. 팀 설정 파일은 세션이 자동으로 만들고, 프로젝트 수준의 팀 설정 파일은 없다([agent-teams](https://code.claude.com/docs/en/agent-teams)).
- 에이전트 지원: Claude Code 전용.
- 비용: 팀은 팀원 수에 비례해 토큰을 쓰고, 문서는 팀원 3~5명, 팀원당 작업 5~6개를 권한다. 순차 작업이나 같은 파일 편집에는 혼자나 서브에이전트가 낫다고 적는다([agent-teams](https://code.claude.com/docs/en/agent-teams)).
- 상태: 독점 라이선스(GitHub API가 라이선스를 돌려주지 않음), 별 159k, v2.1.348(2026-12-15)([anthropics/claude-code](https://github.com/anthropics/claude-code)). 에이전트 팀은 실험 기능이다.
- ProjInit에 주는 시사점:
  - 가져올 것: `TaskCompleted`처럼 완료 시점에 관문을 거는 방식은 ProjInit의 보고 검사(SubagentStop)와 같은 생각이다. 공식 문서가 "같은 파일 편집 금지, 파일 소유 분리, 순차 작업은 팀 쓰지 말 것"을 권하는 것은 ProjInit이 실측한 결과(독립 작업에서만 시간이 비슷, 비용 약 2배)와 맞는다. 작업자에 `isolation: worktree`를 선택지로 두면 동시 편집으로 리드 커밋이 막히던 문제를 근본에서 줄일 수 있다. 다만 기본 브랜치에서 갈라진다는 점과 병합을 리드가 해야 한다는 점을 설계해야 한다.
  - ProjInit이 이미 나은 것: 역할별 쓰기·읽기 범위를 hook으로 강제하고, 보고·평가 형식을 검사하고, 맡김·보고·수락·반려를 저장소 안 사건 기록에 남긴다. 공식 기능에는 경로 범위 강제와 저장소 안 기록이 없다.
  - 피할 것: 실험 기능인 에이전트 팀에 기대는 것. 세션 재개, 작업 상태 지연, 종료에 알려진 한계가 있다. 지금처럼 정식 서브에이전트 위에 두고, 팀 기능이 정식이 되면 작업 목록과 메일함을 blackboard 대신 쓸지 다시 본다.

## 3. Beads

[Beads](https://github.com/gastownhall/beads)(`bd`)는 Steve Yegge가 만든 "코딩 에이전트를 위한 영속적이고 구조화된 기억"이다. 마크다운 계획 대신 의존성 그래프로 된 이슈 추적기를 에이전트가 직접 쓰게 한다. 지금은 `gastownhall` 조직으로 옮겨졌다.

- 형태: Go CLI. `brew install beads`, `npm install -g @beads/bd`, `go install`로 설치한다. 저장소는 Dolt(버전 관리되는 SQL DB)이고 기본은 `.beads/embeddeddolt/`의 내장 모드(쓰는 쪽 하나), `bd init --server`는 여러 쓰는 쪽을 받는 서버 모드다. `.beads/issues.jsonl`은 내보내기일 뿐 정본이 아니다([README](https://github.com/gastownhall/beads)).
- 맥락 공급: `bd init`이 기본으로 `AGENTS.md`를 만들거나 고쳐 Beads 사용법을 넣는다. `bd prime`이 작업 절차와 저장한 사실을 출력하고, `bd onboard`는 지원하지 않는 에이전트용 붙여 넣을 조각을 준다([README](https://github.com/gastownhall/beads)).
- 강제: `bd setup claude`가 Claude Code hook과 설정을 깔고, Codex에는 skill·AGENTS.md 안내·hook을 깐다([README](https://github.com/gastownhall/beads)). hook이 무엇을 막는지는 README에서 확인 못 함. 규칙 강제보다 도구 사용 유도에 가깝다(추정).
- 명세·추적: 이슈 사이의 관계(blocks, parent-child, relates-to, duplicates, supersedes, replies-to)는 있으나 문서·코드 연결은 없다.
- 작업 관리: 핵심 기능이다. 해시 기반 ID(`bd-a1b2`)는 여러 에이전트와 브랜치가 동시에 이슈를 만들어도 병합 충돌이 나지 않게 하려는 것이고, epic은 `bd-a3f8.1.1`처럼 계층 ID를 쓴다. `bd ready`는 열린 막힘이 없는 작업을 보여 주고, `bd update <id> --claim`이 담당자와 진행 상태를 원자적으로 정하고, `bd close`가 막힘을 풀어 다음 작업을 ready로 만든다([README](https://github.com/gastownhall/beads)).
- 기억: 오래된 닫힌 작업을 요약해 맥락을 아끼는 "의미적 기억 감쇠(compaction)"가 있다. `bd remember`로 프로젝트 사실을 저장한다([README](https://github.com/gastownhall/beads)).
- 자기개선: 확인 못 함. `bd rules compact`가 `.claude/rules` 파일을 합치는 기능은 있다([README](https://github.com/gastownhall/beads)).
- 멀티에이전트: 직접 에이전트를 띄우지 않는다. 원자적 claim, 서버 모드의 동시 쓰기, 스레드를 갖는 Message 이슈 유형으로 여러 에이전트가 같은 작업 그래프를 나눠 쓴다([README](https://github.com/gastownhall/beads)). Gas Town이 이 위에 서 있다.
- 초기화·갱신: `bd init`(기본), `--stealth`(저장소에 아무것도 커밋하지 않음), `--contributor`(계획 이슈를 별도 저장소로)가 있다. 갱신 때 `bd hooks install`을 다시 부른다([README](https://github.com/gastownhall/beads)).
- 에이전트 지원: `bd setup`이 Codex CLI, Claude Code, Factory Droid, mux, Cursor를 지원하고 Copilot은 MCP로 붙는다([README](https://github.com/gastownhall/beads)).
- 비용: 외부 서비스는 필요 없지만 Dolt라는 새 DB와 CLI를 배워야 한다. 저장소 기록이 Dolt에 있어 git diff로 바로 읽히지 않는다(추정).
- 상태: MIT, 별 29.7k, v1.4.0(2026-12-10), 마지막 push 2026-12-16([gastownhall/beads](https://github.com/gastownhall/beads)).
- ProjInit에 주는 시사점:
  - 가져올 것: "지금 시작할 수 있는 작업" 질의(`bd ready`)와 원자적 claim. ProjInit의 리드는 함께 맡길 독립 작업을 손으로 고르는데(Team 설계 12절), 로드맵 작업에 의존성과 쓰기 범위를 적게 하면 검사기가 "함께 시작할 수 있는 작업"을 계산해 줄 수 있다. 해시 ID는 여러 브랜치가 동시에 이슈를 더할 때의 ID 충돌을 피하는 방법으로 참고한다.
  - ProjInit이 이미 나은 것: 작업 기록이 사람이 읽는 마크다운이고 git에 그대로 남아 리뷰와 PR에서 보인다. 결정과 사실이 작업과 분리된 사실·결정 목록에 있다.
  - 피할 것: 별도 DB를 정본으로 두는 것. ProjInit의 "기억은 문서" 원칙과 맞지 않고 의존성이 커진다.

## 4. Gas Town

[Gas Town](https://github.com/gastownhall/gastown)(`gt`)은 Beads 위에서 Claude Code 등 여러 코딩 에이전트를 수십 개까지 돌리는 작업장 관리자다. 역할에 이름을 붙인 위계 구조와 병합 대기열이 특징이다.

- 형태: Go CLI. tmux 3.0+, git 2.20+, Beads, Dolt, sqlite3가 필요하고 `brew install gastown` 또는 Docker Compose로 설치한다([README](https://github.com/gastownhall/gastown)).
- 맥락 공급: 작업 상태를 git worktree 기반 "hook"과 Beads 원장에 두어, 세션이 다시 시작해도 `gt prime`으로 맥락을 되찾는다. `gt seance`는 이전 세션의 `.events.jsonl`을 읽어 앞선 결정을 묻게 한다([README](https://raw.githubusercontent.com/gastownhall/gastown/main/README.md)).
- 강제: polecat은 main에 직접 push하지 못하고 Refinery의 검증 관문을 거친다. 검증 명령이 무엇인지는 README에서 확인 못 함([README](https://raw.githubusercontent.com/gastownhall/gastown/main/README.md)).
- 명세·추적: 없다. 작업은 Beads 이슈와 "molecule"(TOML formula로 정의한 작업 흐름을 단계로 펼친 것)로 추적한다.
- 작업 관리: 작업 단위는 bead(`gt-abc12` 같은 접두사 ID)이고 여러 bead를 convoy로 묶어 맡긴다. `gt sling <bead-id> <rig>`로 작업을 polecat의 hook에 건다. 막히면 `gt escalate -s <심각도>`로 Deacon → Mayor → Overseer(사람)로 올린다([README](https://raw.githubusercontent.com/gastownhall/gastown/main/README.md)).
- 기억: Beads 원장과 worktree hook, 세션 이벤트 로그.
- 자기개선: 확인 못 함.
- 멀티에이전트: 역할은 Mayor(조정자, 사용자의 출발점), Crew(사람의 작업 공간), Polecat(영속 정체성 + 일회성 세션의 작업자), Witness(rig마다 polecat을 감시하고 멈춘 에이전트를 찾아 재촉하거나 교대), Deacon(rig를 가로지르는 순찰), Dogs(정비 작업자), Refinery(병합 대기열)다. 격리는 hook마다 git worktree다. Refinery는 Bors 방식으로 MR을 묶어 검증하고, 실패하면 이분 탐색으로 문제 MR을 가려 나머지를 병합한다. 감시 사슬은 Daemon → Boot → Deacon → Witness·Refinery다([README](https://raw.githubusercontent.com/gastownhall/gastown/main/README.md)).
- 초기화·갱신: `gt install ~/gt --shell --git` 후 `gt up`. 프로젝트 저장소를 "rig"로 등록하는 방식이라 기존 저장소에 규칙을 까는 도구는 아니다(추정).
- 에이전트 지원: claude(기본), gemini, codex, kiro, cursor, auggie, amp, opencode, copilot 등 프리셋을 갖고 `gt sling --agent`로 바꾼다([README](https://github.com/gastownhall/gastown)).
- 비용: 매우 크다. 동시 polecat 수 상한은 기본으로 꺼져 있다(`max_polecats = -1`)([README](https://raw.githubusercontent.com/gastownhall/gastown/main/README.md)). 여러 평론은 Yegge 스스로 "Cash Guzzler"라 부르며 주말에 수백 달러를 쓴다고 전한다([Steve Klabnik](https://steveklabnik.com/writing/how-to-think-about-gas-town/), [Benn Stancil](https://benn.substack.com/p/gas-town)). 배우는 비용도 크다(고유 용어 다수).
- 상태: MIT, 별 19.1k, v1.2.1(2026-06-06), 마지막 push 2026-11-14([gastownhall/gastown](https://github.com/gastownhall/gastown)). 2026년 4월 SDK로 다시 쓴 "Gas City"가 발표되었다는 보도가 있다([O'Reilly](https://www.oreilly.com/radar/steve-yegge-wants-you-to-stop-looking-at-your-code/)). 확인은 못 했다.
- ProjInit에 주는 시사점:
  - 가져올 것: 병합 대기열이 검증 관문을 거쳐 main에 넣는 구조. ProjInit의 "리드만 커밋, 수락한 파일만 스테이징"과 같은 목적을, 작업자마다 브랜치(worktree)를 두고 리드가 검증 후 병합하는 방식으로 바꿀 수 있다. Witness처럼 멈춘 작업자를 찾는 감시(ProjInit은 한 시간 넘게 바뀌지 않은 실행 기록을 무시할 뿐이다)도 참고한다.
  - ProjInit이 이미 나은 것: 사람이 읽을 수 있는 규칙 문서와 기록, 작은 의존성, 평가자의 반려 기준. Gas Town은 처리량 위주라 결과 품질을 무엇이 판정하는지 문서에서 약하다.
  - 피할 것: 역할과 고유 용어를 늘려 배우는 비용과 토큰 비용을 키우는 것. ProjInit의 실측에서도 팀은 품질 이득 없이 비용이 약 2배였다.

## 5. CCPM

[CCPM](https://github.com/automazeio/ccpm)(Claude Code PM)은 GitHub Issues를 정본으로 삼아 PRD → epic → 작업 → 이슈 → 코드로 이어지는 명세 주도 작업 관리 skill이다. v1의 `/pm:*` 명령은 `v1` 브랜치에 남고, v2는 Agent Skills 형식이다.

- 형태: 마크다운 skill(`skill/ccpm/SKILL.md`)과 bash 스크립트 약 15개. 저장소를 클론해 `.claude/skills/ccpm`에 심볼릭 링크로 단다. `git`과 인증된 `gh`가 필요하다([README](https://raw.githubusercontent.com/automazeio/ccpm/main/README.md)).
- 맥락 공급: 상태를 `.claude/prds/`, `.claude/epics/<기능>/`의 마크다운에 두어 대화 기록이 아니라 파일에서 다시 시작한다. 명시적 명령 대신 자연어("break down the X epic")로 skill이 의도를 가려 참고 문서로 보낸다([README](https://raw.githubusercontent.com/automazeio/ccpm/main/README.md)).
- 강제: 형식과 git 규칙은 `references/conventions.md`에 있고, 상태·검색·검증은 결정적인 bash 스크립트가 한다. hook이나 CI 강제는 확인 못 함([README](https://raw.githubusercontent.com/automazeio/ccpm/main/README.md)).
- 명세·추적: "모든 코드 줄은 명세로 거슬러 올라가야 한다"가 핵심 규칙이다. 커밋 메시지 `Issue #N: 설명`으로 이슈와 코드를 잇는다([README](https://github.com/automazeio/ccpm)).
- 작업 관리: epic은 기본 최대 10개 작업으로 나누고, 작업 파일에 `depends_on`, `parallel`, `conflicts_with`를 둔다. GitHub에 epic 이슈와 하위 이슈(`gh-sub-issue` 확장)를 만들고 로컬 파일 이름을 이슈 번호로 바꾼다. 진행은 이슈 댓글로 남긴다([README](https://raw.githubusercontent.com/automazeio/ccpm/main/README.md)).
- 기억: 저장소 안 마크다운과 GitHub 이슈.
- 자기개선: 없다.
- 멀티에이전트: 이슈 하나를 DB, 서비스, API, UI, 테스트 같은 독립 흐름으로 나눠 `<N>-analysis.md`에 적고, 흐름마다 자기 파일 범위를 준다. epic마다 worktree(`../epic-<이름>/`) 하나를 두고 그 안에서 여러 에이전트가 git으로 조율한다. 같은 worktree의 에이전트는 DB를 공유한다는 주의가 있다([README](https://raw.githubusercontent.com/automazeio/ccpm/main/README.md)). 결과 검토 단계는 확인 못 함.
- 초기화·갱신: skill 심볼릭 링크. 갱신 절차는 확인 못 함.
- 에이전트 지원: Claude Code, Codex, OpenCode, Factory, Amp, Cursor 등 Agent Skills를 지원하는 하네스([README](https://github.com/automazeio/ccpm)).
- 비용: GitHub 저장소와 `gh`가 필수다. 생산성 수치(문맥 전환 89% 감소, 버그 75% 감소)와 자체 벤치마크(100% 대 27.7%, 검사 11개)는 자기 보고다([README](https://raw.githubusercontent.com/automazeio/ccpm/main/README.md)).
- 상태: MIT, 별 8.5k, 릴리스 없음, 마지막 push 2026-11-04([automazeio/ccpm](https://github.com/automazeio/ccpm)).
- ProjInit에 주는 시사점:
  - 가져올 것: 작업 파일의 `parallel`, `conflicts_with` 같은 기계가 읽는 필드. ProjInit의 맡긴 일에 쓰기 범위가 있으므로 충돌 여부를 검사기가 계산하게 할 수 있다. 결정적인 일은 스크립트로 해 토큰을 아낀다는 원칙은 ProjInit의 검사기와 같다.
  - ProjInit이 이미 나은 것: hook과 검사기로 강제하고, 평가자가 결과를 검토한다. CCPM은 병렬 흐름이 한 worktree를 나눠 쓰고 결과 검토가 약하다.
  - 피할 것: GitHub Issues를 정본으로 두는 것. 오프라인과 다른 호스트에서 쓸 수 없고 기록이 저장소 밖으로 나간다.

## 6. Agent Orchestrator

[Agent Orchestrator](https://github.com/OrchestratorInc/agent-orchestrator)는 ComposioHQ에서 시작해 지금은 Orchestrator.inc가 관리하는 병렬 에이전트 감독 도구다. 작업에서 병합된 PR까지 따라간다.

- 형태: 데스크톱 앱(macOS, Windows, Linux) + 모바일 앱 + 번들 `ao` CLI. 호스팅 작업자도 있다([README](https://github.com/OrchestratorInc/agent-orchestrator)).
- 맥락 공급: 확인 못 함.
- 강제: 작업자가 main에 직접 넣지 않고 PR로만 낸다. 실패한 CI, 리뷰 댓글, 병합 충돌을 그 브랜치의 작업자에게 되돌려 PR이 승인될 때까지 고치게 한다([README](https://github.com/OrchestratorInc/agent-orchestrator)). 예전 YAML 설정에는 `ci-failed` 반응에 재시도 2회, 30분 뒤 사람에게 올림 같은 규칙이 있었다([Mintlify 문서](https://www.mintlify.com/ComposioHQ/agent-orchestrator/concepts/workflows)). 지금 버전과 같은지는 확인 못 함.
- 명세·추적: 없다.
- 작업 관리: 칸반 레인(Working, Needs you, In review, Ready to merge)을 에이전트 상태, PR, CI, 리뷰로 자동으로 정한다([README](https://github.com/OrchestratorInc/agent-orchestrator)).
- 기억: 확인 못 함.
- 자기개선: 개발사 블로그가 "스스로 만든 자기개선 시스템"을 말하지만 그 고리가 제품 기능인지는 확인 못 함([Composio 블로그](https://composio.dev/blog/the-self-improving-ai-system-that-built-itself)).
- 멀티에이전트: 프로젝트의 메인 에이전트가 목표를 나눠 작업자를 띄우고, 작업마다 에이전트·브랜치·worktree를 따로 둔다. 리뷰어 에이전트가 사람보다 먼저 PR을 읽는다([README](https://github.com/OrchestratorInc/agent-orchestrator)).
- 초기화·갱신: 앱 설치와 `gh auth login`. 프로젝트 파일을 까는지는 확인 못 함.
- 에이전트 지원: Claude Code, Codex, Cursor, opencode, Aider, Copilot, Gemini CLI 등 35개 이상([README](https://github.com/OrchestratorInc/agent-orchestrator)).
- 비용: 데스크톱 앱과 데몬. 호스팅 작업자는 유료로 추정.
- 상태: Apache-2.0, 별 15.9k, v0.16.0(2026-12-12)([OrchestratorInc/agent-orchestrator](https://github.com/OrchestratorInc/agent-orchestrator)).
- ProjInit에 주는 시사점:
  - 가져올 것: CI·리뷰 실패를 그 작업자에게 자동으로 되돌리는 "반응" 고리. ProjInit의 반려도 같은 작업자에게 `SendMessage`로 가지만 리드가 손으로 한다. 검사기 실패를 반려 사유로 자동으로 묶어 주면 리드 판단 실수를 줄인다.
  - 피할 것: 별도 앱과 데몬. ProjInit은 에이전트 안에서 도는 규칙·hook으로 남는다.

## 7. Claude Squad

[Claude Squad](https://github.com/smtg-ai/claude-squad)(`cs`)는 여러 에이전트 세션을 tmux와 git worktree로 나눠 한 TUI에서 관리하는 도구다. worktree 실행기의 대표다.

- 형태: Go TUI. Homebrew나 설치 스크립트, tmux와 `gh` 필요([README](https://github.com/smtg-ai/claude-squad)).
- 맥락·강제·명세·작업 관리·기억·자기개선: 없다. 에이전트 자체의 설정을 그대로 쓴다.
- 멀티에이전트: 세션마다 tmux 세션과 worktree 브랜치를 준다. 사람이 미리보기·diff 탭에서 보고 `s`로 커밋·push, `c`로 체크아웃한다. 병합 단계와 에이전트 사이 통신은 없다([README](https://github.com/smtg-ai/claude-squad), [Augment 비교](https://www.augmentcode.com/tools/open-source-agent-orchestrators)).
- 에이전트 지원: Claude Code(기본), Codex, Gemini, Aider, OpenCode, Amp([README](https://github.com/smtg-ai/claude-squad)).
- 비용: 작다. 사람이 모든 검토를 한다.
- 상태: AGPL-3.0, 별 9.0k, v1.0.20(2026-08-20)([smtg-ai/claude-squad](https://github.com/smtg-ai/claude-squad)).
- ProjInit에 주는 시사점: worktree 격리는 이 범주의 공통 기반이 되었다. ProjInit은 실행기를 만들 필요가 없고, 이런 실행기와 함께 써도 규칙·검사가 각 worktree에서 똑같이 돌게 하면 된다.

## 8. Vibe Kanban

[Vibe Kanban](https://github.com/BloopAI/vibe-kanban)은 칸반 보드에서 이슈를 만들고 이슈마다 작업 공간(브랜치, 터미널, 개발 서버)을 만들어 에이전트를 돌리는 로컬 웹 앱이다.

- 형태: `npx vibe-kanban`으로 띄우는 로컬 웹 앱(Rust 백엔드, TypeScript 프런트엔드). Docker 자체 호스팅도 된다([README](https://github.com/BloopAI/vibe-kanban)).
- 작업 관리: 칸반 이슈의 생성, 우선순위, 배정. 엄격한 의존성은 없다는 평가가 있다([Augment 비교](https://www.augmentcode.com/tools/open-source-agent-orchestrators)).
- 멀티에이전트: 작업 공간마다 worktree를 두는 것으로 보인다(README의 worktree 정리 설정으로 추정). 검토는 diff에 인라인 댓글을 달아 에이전트에게 되돌리고, AI가 쓴 설명으로 PR을 연다([README](https://github.com/BloopAI/vibe-kanban)).
- 에이전트 지원: Claude Code, Codex, Gemini CLI, Copilot, Amp, Cursor, OpenCode, Droid, Qwen Code 등([README](https://github.com/BloopAI/vibe-kanban)).
- 맥락 공급, 강제, 명세·추적, 기억, 자기개선, 초기화·갱신: 확인 못 함.
- 비용: 무료 로컬 앱. 많은 worktree가 디스크를 차지한다는 평가가 있다([Augment 비교](https://www.augmentcode.com/tools/open-source-agent-orchestrators)).
- 상태: Apache-2.0, 별 29.0k, 마지막 릴리스 2026-12-05([BloopAI/vibe-kanban](https://github.com/BloopAI/vibe-kanban)). 개발사 Bloop가 2026-04-10 종료를 알렸고 오픈소스는 커뮤니티가 관리한다([공지](https://vibekanban.com/blog/shutdown)).
- ProjInit에 주는 시사점: diff에 단 댓글이 그대로 작업자에게 가는 검토 방식은 평가자의 `고칠 점`을 파일·줄 단위로 구조화하는 데 참고할 만하다. 회사 종료는 도구 의존의 위험을 보여 준다. ProjInit 기록이 평범한 마크다운이라는 점은 장점이다.

## 9. Ruflo(옛 claude-flow)

[Ruflo](https://github.com/ruvnet/ruflo)는 claude-flow에서 이름을 바꾼 Claude Code·Codex용 "에이전트 메타 하네스"다. 이 범주에서 별 수가 가장 많다.

- 형태: `npx ruflo@latest init`이 에이전트, hook, 메모리, MCP 서버를 프로젝트에 깐다. 파일을 더하지 않는 Claude Code 플러그인 경로도 있다([README](https://github.com/ruvnet/ruflo)).
- 맥락 공급: 에이전트 정의 100개 안팎(README 안에서 "100+"와 "98"이 섞임)과 플러그인 48개([README](https://github.com/ruvnet/ruflo)).
- 강제: hook 27개, 자동 작업자 12개, 콘솔의 권한 단계(read, write, manage, full)([README](https://github.com/ruvnet/ruflo)). 각 hook이 무엇을 막는지는 확인 못 함.
- 작업 관리: goals 플러그인이 목표를 계획으로 나누고 진행을 추적한다. 비용 추적기가 토큰 예산을 본다([README](https://github.com/ruvnet/ruflo)).
- 기억: HNSW 색인의 AgentDB 벡터 메모리. 작은 규모에서는 근사 검색이 이득이 없다고 README가 스스로 적는다([README](https://github.com/ruvnet/ruflo)).
- 자기개선: SONA, ReasoningBank, 궤적 학습을 내세우지만 효과는 "설정한 메모리, 학습 요소, 피드백 품질에 달렸다"고 단서를 단다([README](https://github.com/ruvnet/ruflo)).
- 멀티에이전트: 위계·메시·적응형 토폴로지와 합의(Raft, Byzantine, Gossip)를 말하지만 동작 방식은 README에서 설명하지 않는다([README](https://github.com/ruvnet/ruflo)). 격리 방식은 확인 못 함.
- 에이전트 지원: Claude Code, Codex, MCP 클라이언트.
- 비용: 의존성과 설치되는 파일이 많고 개념이 많다. 주장 다수가 근거 링크 없이 적혀 있다(추정, README의 수치 다수에 출처가 없음).
- 상태: MIT, 별 84.5k, v3.88.0(2026-12-14)([ruvnet/ruflo](https://github.com/ruvnet/ruflo)).
- ProjInit에 주는 시사점: 피할 것의 예다. 에이전트·hook·토폴로지 수를 늘리는 것은 검증 가능한 품질 이득으로 이어진다는 근거가 없다. ProjInit이 실측(Team 설계 11절)으로 팀의 비용과 효과를 잰 방식이 더 낫다. 플러그인 경로처럼 "프로젝트에 파일을 깔지 않는 설치"를 함께 두는 것은 참고할 만하다.

## 10. Codex 서브에이전트·클라우드

OpenAI Codex는 [서브에이전트](https://learn.chatgpt.com/docs/agent-configuration/subagents)와 [클라우드 작업](https://learn.chatgpt.com/docs/cloud)으로 병렬 작업을 지원한다. ProjInit은 지금 Codex에서 팀을 켜지 않는다.

- 형태: Codex CLI·앱·IDE 확장의 내장 기능. 클라우드는 상용 서비스.
- 맥락 공급: 사용자 정의 에이전트는 `.codex/agents/`(프로젝트)나 `~/.codex/agents/`의 TOML 파일 하나씩이고 `name`, `description`, `developer_instructions`가 필수다([subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents)).
- 강제: 서브에이전트는 부모의 샌드박스와 승인 정책을 그대로 받고, 에이전트 파일로 바꿀 수 없다. "편집하지 말라"는 지시는 읽기 전용 샌드박스를 만들지 않는다고 문서가 명시한다. 도구는 `features.shell_tool = false` 같은 기능 플래그로 줄인다([subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents)).
- 작업 관리: 없다.
- 멀티에이전트: 내장 에이전트는 `default`, `worker`, `explorer`이고, 동시 스레드 수는 `agents.max_concurrent_threads_per_session`으로 제한한다. 사용자가 요청할 때만 띄운다. worktree 격리는 문서에 없다([subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents)). 클라우드 작업은 작업마다 자기 작업 공간을 갖고 동시에 돌며, 결과 diff를 보고 커밋하거나 PR을 연다. 환경(저장소, 설치 스크립트, 네트워크 허용 범위)을 게시해 재사용한다([cloud](https://learn.chatgpt.com/docs/cloud)).
- 기억·자기개선·명세·추적: 해당 문서에서 확인 못 함.
- 초기화·갱신: 해당 없음.
- 에이전트 지원: Codex 전용.
- 비용: 서브에이전트마다 자기 모델·도구 호출을 해 토큰이 더 든다([subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents)).
- 상태: Codex CLI는 Apache-2.0, 별 138.8k, rust-v0.178.0(2026-12-15)([openai/codex](https://github.com/openai/codex)). 서브에이전트는 현재 기본으로 켜져 있다.
- ProjInit에 주는 시사점:
  - 가져올 것: Codex에도 프로젝트 범위 에이전트 파일이 생겨, ProjInit의 `[team]` 스펙에서 Claude Code 역할 정의와 Codex 에이전트 TOML을 함께 만들 수 있게 되었다. 다만 Codex 서브에이전트에는 에이전트별 샌드박스가 없으므로, 쓰기 범위 강제는 Codex hook이 그 정보를 주는지 확인한 뒤에 정한다(확인 못 함).
  - 피할 것: 지시문만으로 범위를 지키게 하는 것. Codex 문서 스스로 그것이 강제가 아니라고 말한다.

## 11. OpenHands(Agent Canvas)

[OpenHands](https://github.com/OpenHands/OpenHands)는 지금 "Agent Canvas"라는 자체 호스팅 제어 센터로 소개된다. 기본은 OpenHands 에이전트지만 Claude Code, Codex, Gemini, OpenCode 등 ACP 호환 에이전트도 돌린다.

- 형태: `@openhands/agent-canvas`(npm)로 띄우는 웹 UI, 별도 저장소의 Python Agent SDK, 예약·웹훅 실행을 위한 Automation Server([README](https://github.com/OpenHands/OpenHands)).
- 강제: `OH_CONVERSATION_RUNTIME=docker`로 대화마다 컨테이너와 Agent Server를 둔다. 샌드박스가 없으면 에이전트가 호스트 파일 시스템 전체에 접근한다고 README가 경고한다([README](https://github.com/OpenHands/OpenHands)).
- 멀티에이전트: 여러 에이전트를 별도 컨테이너에서 동시에 돌리고 여러 Agent Server를 오간다. 에이전트 사이 위임은 README에서 확인 못 함([README](https://github.com/OpenHands/OpenHands)).
- 맥락 공급: 저장소에 `.agents/skills`와 기여자용 `AGENTS.md`가 있다. 사용자 프로젝트에 어떻게 공급하는지는 확인 못 함.
- 작업 관리, 기억, 자기개선, 명세·추적, 초기화·갱신: 확인 못 함.
- 에이전트 지원: OpenHands, Claude Code, Codex, Gemini, Pi, OpenCode, ACP 호환 에이전트.
- 비용: 자체 호스팅 스택(Docker 권장). 클라우드·엔터프라이즈는 상용.
- 상태: MIT, 별 95.7k, v1.54.0(2026-12-12)([OpenHands/OpenHands](https://github.com/OpenHands/OpenHands)).
- ProjInit에 주는 시사점: 격리를 컨테이너로 하면 Bash로 범위 밖을 읽고 쓰는 문제(ProjInit hook이 막지 못하는 부분)가 사라진다. ProjInit이 그 수준까지 가지는 않더라도, "hook이 막지 못하는 것"을 문서에 명시하고 컨테이너·worktree 실행기와 함께 쓰는 방법을 안내할 수 있다.

## 12. 그 밖의 worktree 실행기

같은 모양의 도구가 많다. [Emdash](https://github.com/generalaction/emdash)(Apache-2.0, 별 6.4k, v1.2.19, 2026-12-10)는 worktree를 로컬이나 SSH로 두는 데스크톱 앱이고, [Bernstein](https://github.com/sipyourdrink-ltd/bernstein)(Apache-2.0, 별 1.2k, v4.0.4, 2026-12-05)은 worktree 뒤에 lint·타입·테스트를 돌리는 병합 관문과 선언적 규칙, 재생 가능한 기록을 내세운다. [Crystal](https://github.com/stravu/crystal)(MIT, 별 3.1k)은 2026-02에 Nimbalyst로 넘어갔다. 한 비교 글은 이들 모두가 worktree로 격리하지만 작업 정렬, 충돌 해결, 병합 결정은 대부분 사람에게 남긴다고 정리한다([Augment 비교](https://www.augmentcode.com/tools/open-source-agent-orchestrators), 판매사 글이라 자사 제품을 권한다).

- 상태: 위 괄호 안의 값(GitHub API, 2026-12-16).
- ProjInit에 주는 시사점: Bernstein의 "선언적 규칙 + 병합 관문 + 기록"은 ProjInit과 목적이 가장 가깝다. 다음 조사에서 깊게 볼 후보로 남긴다.

## 13. MetaGPT·ChatDev·CrewAI·AutoGen(배경)

이 넷은 코딩 에이전트를 조율하는 도구가 아니라 LLM 역할극으로 멀티에이전트를 만드는 프레임워크다. 배경으로만 본다.

- [MetaGPT](https://github.com/FoundationAgents/MetaGPT): "Code = SOP(Team)". 제품 관리자, 설계자, 프로젝트 관리자, 엔지니어 역할이 정해진 절차로 요구사항, 데이터 구조, API 문서를 만든다([README](https://github.com/FoundationAgents/MetaGPT)). MIT, 별 71.8k, 마지막 릴리스 v0.8.1(2024-04-22), 마지막 push 2026-01-21.
- [ChatDev](https://github.com/OpenBMB/ChatDev): 1.0은 "가상 소프트웨어 회사"였고, 2.0(DevAll)은 YAML 작업 흐름을 그리는 노코드 멀티에이전트 플랫폼이다([README](https://github.com/OpenBMB/ChatDev)). Apache-2.0, 별 35.0k, v2.2.0(2026-03-23).
- [CrewAI](https://github.com/crewAIInc/crewAI): 역할·작업 기반 에이전트 프레임워크. MIT, 별 61.9k, 1.15.52(2026-12-11).
- [AutoGen](https://github.com/microsoft/autogen): 저장소가 보관(archived) 상태다. 별 62.0k, 마지막 릴리스 python-v0.7.5(2025-09-30).
- ProjInit에 주는 시사점: 역할마다 산출 문서 형식을 정하는 SOP 생각은 ProjInit의 보고·평가 형식과 같다. 그러나 이 프레임워크들은 실제 저장소에서 일하는 코딩 에이전트의 범위 강제와 기록을 다루지 않아 직접 가져올 것은 적다.

## 14. 범주 요약

**공통 패턴.**

- 격리는 git worktree로 수렴했다. Claude Squad, Vibe Kanban, Agent Orchestrator, Gas Town, Emdash, Claude Code의 `isolation: worktree`가 모두 작업마다 worktree·브랜치를 준다. 컨테이너 격리는 OpenHands와 Codex 클라우드다.
- 결과는 대부분 PR이나 병합 대기열로 들어가고, 판정은 CI와 사람이 한다. 자동 리뷰어 에이전트(Agent Orchestrator)와 병합 관문(Gas Town Refinery, Bernstein)이 그 앞에 선다.
- 작업 추적은 세 갈래다. 외부 추적기(CCPM의 GitHub Issues), 전용 DB(Beads의 Dolt), 세션 안 목록(Claude Code 에이전트 팀). 저장소 안 사람이 읽는 문서로 추적하는 것은 CCPM의 로컬 마크다운 정도다.
- 일 나누기는 조정자 에이전트(Mayor, 메인 에이전트, 팀 리드)가 하고, 병렬 가능 여부는 의존성 그래프(Beads, Claude Code 작업 목록)나 작업 파일의 `parallel`·`conflicts_with`(CCPM)로 표시한다.

**가장 강한 생각.**

- "지금 시작할 수 있는 작업"을 그래프에서 계산하고 원자적으로 claim하는 것(Beads, Claude Code 작업 목록).
- 검증 관문을 거친 병합 대기열과 실패 MR의 이분 탐색(Gas Town Refinery).
- CI·리뷰 실패를 그 작업자에게 자동으로 되돌리는 반응 고리(Agent Orchestrator).
- 작업 완료 시점의 hook 관문(Claude Code `TaskCompleted`).

**풀리지 않은 문제.**

- 경로 단위 쓰기 범위 강제가 거의 없다. 대부분은 worktree로 물리적으로 나누고 충돌은 병합 때 사람이 푼다. 같은 worktree 안에서 역할별 범위를 hook으로 막는 것은 이 범주에서 ProjInit 말고는 찾지 못했다.
- 결과 품질의 판정 기준이 문서화되지 않았다. 대부분 CI 통과나 사람의 검토에 맡기고, 반려 기준을 명시한 곳은 찾지 못했다.
- 멀티에이전트가 품질을 높인다는 독립 측정이 없다. 수치는 대부분 자기 보고(CCPM)이거나 없다(Ruflo). Claude Code 공식 문서도 토큰 비용이 팀원 수에 비례한다고만 말한다.
- 조정자의 판단 오류를 잡는 장치가 없다. Gas Town의 Witness는 멈춘 작업자를 감시할 뿐 조정자(Mayor)의 분배 판단은 감시하지 않는다.

**ProjInit v1.0에 주는 가장 중요한 시사점.**

1. 팀 기능의 차별점은 "경로 범위 강제 + 반려 기준이 있는 평가자 + 저장소 안 사건 기록"이다. 이 셋은 다른 도구에 없으므로 v1.0에서 지키고, 병렬 실행기 자체는 만들지 않는다. worktree 실행기와 함께 써도 규칙·hook·검사가 각 worktree에서 똑같이 돌게 하는 데 집중한다.
2. 작업자 격리에 worktree를 선택지로 더한다. 동시 편집 때문에 리드 커밋이 막히던 문제(Team 설계 14절)를 스냅숏 검사로 우회하는 대신, 작업자마다 worktree 브랜치를 두고 리드가 수락 후 병합하면 근본에서 줄어든다. Claude Code `isolation: worktree`가 기본 브랜치에서 갈라지는 점과 병합 충돌 처리를 설계해야 한다.
3. 로드맵 작업에 의존성과 쓰기 범위를 기계가 읽는 필드로 두고, 검사기가 "지금 함께 시작할 수 있는 작업"을 계산한다(Beads `bd ready`, CCPM `conflicts_with`). 리드가 독립 작업을 손으로 고르다 생기는 판단 오류와 좁은 범위 문제를 줄인다.
4. 검사 실패를 반려로 자동으로 묶는다. 평가자 판정 전에 검사기·테스트 실패를 그 작업자에게 되돌리는 고리를 두고(Agent Orchestrator 반응, Claude Code `TaskCompleted`), 리드의 판단은 검사가 볼 수 없는 것에만 쓴다.
5. 팀은 기본으로 끄고 쓸 때를 좁게 안내한다. 실측과 공식 문서 모두 독립적이고 큰 작업에서만 이득이 있고 비용은 약 2배 이상이라 말한다. 역할·용어를 늘리는 쪽(Gas Town, Ruflo)은 피한다.

**확인하지 못한 것.** Beads·Gas Town hook이 실제로 무엇을 막는지, Gas Town Refinery의 검증 명령, CCPM의 결과 검토 단계, Agent Orchestrator의 현재 설정 형식, Codex hook이 에이전트 이름을 주는지, Vibe Kanban의 worktree 사용 여부는 문서에서 확인하지 못했다.
