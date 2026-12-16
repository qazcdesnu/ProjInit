# 조사: 하네스·hook·skill

이 문서는 [v1.0 비전 조사](../Survey.md)의 범주 "하네스·hook·skill"에 속한 오픈소스를 [비교 축](../Survey.md#3-비교-축)으로 정리한다. 전체 문서 목록은 [문서 인덱스](../../../index.md)에서 확인한다.

조사한 날은 2026-12-16이다. 별 수, 라이선스, 마지막 커밋(push) 날짜, 마지막 릴리스는 같은 날 GitHub API(`repos/<owner>/<repo>`, `releases/latest`)로 확인했다. 출처에서 확인하지 못한 내용은 "추정"이라고 적는다.

## 1. 한눈에 보기

| 프로젝트 | 형태 | 한 줄 소개 | 상태 | 깊게 봄 |
| --- | --- | --- | --- | --- |
| Superpowers | skill 묶음 + SessionStart hook, 여러 에이전트용 플러그인 | 브레인스토밍→계획→서브에이전트 실행·검토→TDD→마무리까지를 강제 절차 skill로 묶은 개발 방법론 | MIT, 약 33.9만 별, v7.1.0(2026-12-12), 마지막 push 2026-12-15 | 예 |
| Anthropic 공식 플러그인 마켓(`claude-plugins-official`) | Claude Code 플러그인 마켓 | Anthropic이 관리하는 플러그인 모음. `ralph-loop`(Stop hook 반복), `hookify`(문서로 쓰는 hook 규칙) 등 | Apache-2.0, 약 5.0만 별, 릴리스 없음, 마지막 push 2026-12-16 | 예 |
| Probity(옛 TDD Guard) | npm CLI + 에이전트별 hook 어댑터 | 파일 쓰기·셸 명령을 실행 전에 규칙(결정적 패턴 또는 AI 판정)으로 검사해 막는 가드레일 | MIT, 264 별, v1.10.1(2026-09-15), 마지막 push 2026-12-06. TDD Guard는 MIT, 약 2,400 별, v1.7.0(2026-06-23) | 예 |
| Agent Skills 표준 + `anthropics/skills` | 명세 + 예제 skill 저장소 | `SKILL.md` 폴더 형식과 점진적 공개(progressive disclosure)를 정한 공개 표준 | 명세 저장소 Apache-2.0, 약 2.8만 별, 마지막 push 2026-11-04. 예제 저장소 약 20.9만 별, 저장소 단위 라이선스 없음(skill별 Apache-2.0), 마지막 push 2026-12-04 | 아니오 |
| Claude Code·Codex hook과 skill 플랫폼 | 에이전트 자체 기능 | 두 에이전트가 제공하는 hook 이벤트, 차단 의미, skill 탐색 경로. 이 범주 모든 도구의 바닥 | 해당 없음(상용 제품 문서) | 아니오 |
| ECC(옛 everything-claude-code) | 대형 플러그인 + 설치 스크립트 | 에이전트·skill·hook·규칙·기억·보안 검사를 한데 묶은 "하네스 최적화 시스템" | MIT, 약 32.4만 별, v2.2.3(2026-10-01), 마지막 push 2026-12-16 | 아니오 |
| wshobson/agents | 플러그인 마켓(Markdown 원본 + 에이전트별 생성기) | 94개 플러그인, 199개 서브에이전트, 186개 skill을 한 번 쓰고 여러 에이전트 형식으로 변환 | MIT, 약 4.4만 별, 릴리스 없음, 마지막 push 2026-12-14 | 아니오 |
| claude-code-hooks-mastery | 예제·학습 저장소 | Claude Code hook 이벤트 전부를 uv 단일 파일 Python 스크립트로 보여 주는 데모 | 라이선스 파일 없음, 약 4,000 별, 마지막 push 2026-03-04 | 아니오 |
| cchooks | Python SDK | Claude Code hook 입력 파싱과 응답(차단·허용)을 타입 있는 API로 감싼 라이브러리 | MIT, 131 별, v0.1.5(2025-11-12), 마지막 push 2026-04-08 | 아니오 |
| 하네스 엔지니어링 글(OpenAI, Anthropic) | 공개 글(코드 없음) | 짧은 진입 문서를 지도로 쓰고, 문서 신선도를 기계로 검사하고, 긴 작업을 상태 파일로 잇는 방법 | 2025-11-26(Anthropic), 2026-02-11(OpenAI) 공개 | 아니오 |

## 2. Superpowers

[obra/superpowers](https://github.com/obra/superpowers)는 Jesse Vincent가 만든 "코딩 에이전트용 개발 방법론"이다. 15개 skill(TDD, 체계적 디버깅, 완료 전 검증, 브레인스토밍, 계획 작성·실행, 서브에이전트 주도 개발, 코드 리뷰 요청·수용, git worktree, 브랜치 마무리, skill 작성법 등)과 세션 시작 hook 하나로 되어 있다. README는 이 절차를 "제안이 아니라 의무 워크플로"라고 부른다([README](https://github.com/obra/superpowers)). 이 범주에서 사용자가 가장 많고, 릴리스가 잦다([RELEASE-NOTES](https://raw.githubusercontent.com/obra/superpowers/main/RELEASE-NOTES.md)).

- 형태: skill 폴더(`skills/`) + `hooks/` + 에이전트별 매니페스트(`.claude-plugin`, `.codex-plugin`, `.cursor-plugin`, `.opencode`, `.pi/extensions` 등)를 한 저장소에 둔 플러그인이다. Claude Code는 `/plugin install superpowers@claude-plugins-official`로 설치한다([README](https://github.com/obra/superpowers)).
- 맥락 공급: `SessionStart` hook(`startup|clear|compact` 매처)이 `using-superpowers` 부트스트랩을 넣어, 모든 작업 전에 맞는 skill이 있는지 먼저 보게 한다([hooks.json](https://raw.githubusercontent.com/obra/superpowers/main/hooks/hooks.json)). 나머지 skill은 description으로만 노출되고 필요할 때 읽힌다. compact 뒤에도 다시 넣으려고 매처에 `compact`를 넣었다. 긴 skill을 줄여 compaction에서 살아남게 한 릴리스도 있다(v7.0.1, [RELEASE-NOTES](https://raw.githubusercontent.com/obra/superpowers/main/RELEASE-NOTES.md)).
- 강제: 거의 전부 프롬프트(skill 본문)로 강제한다. 결정적 검사기나 Stop hook 차단은 없다(hook은 SessionStart 하나뿐, [hooks.json](https://raw.githubusercontent.com/obra/superpowers/main/hooks/hooks.json)). 대신 문구를 세게 쓴다. `verification-before-completion`의 철칙은 "NO COMPLETION CLAIMS WITHOUT FRESH VERIFICATION EVIDENCE"이고, 테스트 0 실패 출력, 빌드 종료 코드 0, 회귀 테스트의 red-green 확인, 에이전트 보고가 아닌 VCS diff를 증거로 요구한다([SKILL.md](https://raw.githubusercontent.com/obra/superpowers/main/skills/verification-before-completion/SKILL.md)). 에이전트가 내놓는 핑계와 반박을 표로 둔 "rationalization table"을 쓴다([writing-skills](https://raw.githubusercontent.com/obra/superpowers/main/skills/writing-skills/SKILL.md)).
- 명세·추적: 브레인스토밍이 설계 문서를, `writing-plans`가 정확한 파일 경로와 검증 단계를 가진 작은 작업 계획을 만든다. 계획과 명세가 충돌하면 명세가 이긴다([README](https://github.com/obra/superpowers), [subagent-driven-development](https://raw.githubusercontent.com/obra/superpowers/main/skills/subagent-driven-development/SKILL.md)). 문서와 코드를 잇는 포인터나 어긋남 검사는 없다.
- 작업 관리: 계획마다 "ledger" 파일에 진행과 완료(커밋 범위)를 적는다. 이유는 "대화 기억은 compaction에서 살아남지 못하기 때문"이다. 사용자에게 묻지 않고 내린 결정은 ledger에 "ruling"으로 남기고 계속 진행한다([subagent-driven-development](https://raw.githubusercontent.com/obra/superpowers/main/skills/subagent-driven-development/SKILL.md)). 작업 ID 체계는 없다.
- 기억: 별도 장기 기억은 없다. 계획·ledger·git 이력이 사실상 기억이다(추정).
- 자기개선: `writing-skills`가 "skill 작성은 문서에 적용한 TDD"라는 원칙으로, skill 없이 서브에이전트에게 압박 시나리오를 주어 위반을 관찰(RED)하고, skill을 써서 준수를 확인(GREEN)하고, 빈틈을 막는다(REFACTOR). 에이전트가 새 skill을 쓸 수 있고, 그 검증은 서브에이전트 압박 테스트다([writing-skills](https://raw.githubusercontent.com/obra/superpowers/main/skills/writing-skills/SKILL.md)). 저장소 차원에서는 v6.0.0에서 skill 행동 평가를 `evals/` 하네스로 분리했다([RELEASE-NOTES](https://raw.githubusercontent.com/obra/superpowers/main/RELEASE-NOTES.md)).
- 멀티에이전트: 계획의 작업마다 새 구현 서브에이전트를 띄우고(병렬 금지, 하위 위임 금지), 작업 범위만 담은 brief 파일을 준다. 구현자는 DONE / DONE_WITH_CONCERNS / NEEDS_CONTEXT / BLOCKED 가운데 하나로 보고하고, 리뷰어가 명세 준수와 코드 품질 두 판정을 모두 내려야 완료다. 수정 루프에는 횟수 상한이 있고, 끝에 가장 강한 모델로 브랜치 전체 리뷰를 한 번 한다. 작업 난이도에 따라 모델을 고른다([subagent-driven-development](https://raw.githubusercontent.com/obra/superpowers/main/skills/subagent-driven-development/SKILL.md)). 격리는 git worktree로 한다.
- 초기화·갱신: 프로젝트에 파일을 깔지 않는다. 플러그인 갱신이 곧 갱신이다. 프로젝트별 규칙은 사용자의 `CLAUDE.md`에 맡긴다(추정).
- 에이전트 지원: Claude Code, Codex(App·CLI), Cursor, Gemini CLI, Copilot CLI, OpenCode, Pi 등 16개다. 에이전트마다 설치 방법과 부트스트랩 주입 방식이 다르다. Hermes는 compaction 뒤 hook이 없어 긴 세션에서 부트스트랩을 잃을 수 있다고 README가 밝힌다([README](https://github.com/obra/superpowers)). Codex용 SessionStart hook은 v6.0.0에 넣었다가 v6.1.0에서 뺐다([RELEASE-NOTES](https://raw.githubusercontent.com/obra/superpowers/main/RELEASE-NOTES.md)).
- 비용: 의존성은 거의 없다(bash 스크립트, `package.json`은 일부 에이전트용). 절차가 무거워 작은 수정에도 질문이 많다는 피드백이 있었는지, 최근 릴리스(v7.0.1~v7.1.0)는 브레인스토밍 질문을 줄이고 작은 수정은 설계 문서를 건너뛰게 했다([RELEASE-NOTES](https://raw.githubusercontent.com/obra/superpowers/main/RELEASE-NOTES.md)). 서브에이전트마다 리뷰를 붙이므로 토큰 비용이 크다(추정). 원격 측정(telemetry)이 있고 환경 변수로 끌 수 있다([README](https://github.com/obra/superpowers)).
- 상태: MIT, 338,970 별, 최신 릴리스 v7.1.0(2026-12-12), 마지막 push 2026-12-15.
- ProjInit에 주는 시사점:
  - 가져올 것: skill을 "문서용 TDD"로 쓰고 검증하는 방법(압박 시나리오로 기준 위반을 먼저 보고, rationalization table로 막는 것)을 ProjInit의 규칙 문서와 skill 변경 검증에 쓴다. 지금 ProjInit은 규칙 문서를 고칠 때 행동 변화를 시험하지 않는다.
  - 가져올 것: 서브에이전트 보고의 네 가지 상태값, 리뷰 수정 루프의 횟수 상한과 "상한에서 판정을 기록하고 넘어감", 난이도별 모델 선택을 팀 규칙에 반영한다.
  - 가져올 것: SessionStart 매처에 `compact`를 넣어 compaction 뒤에도 핵심 맥락을 다시 넣는다. ProjInit의 SessionStart hook은 매처가 없어 모든 시작 원인에 돌지만, 무엇을 다시 넣을지는 점검할 만하다.
  - ProjInit이 이미 나은 것: 완료 검증을 프롬프트가 아니라 Stop hook 검사기, git hook, CI로 결정적으로 강제한다. 작업 ID, 사건 기록, 장기 기억, 문서-코드 포인터가 있다.
  - 피할 것: 절차가 무거우면 사용자가 우회한다. Superpowers도 질문 수와 설계 문서를 줄이는 쪽으로 가고 있다. ProjInit도 작은 변경의 경로를 가볍게 해야 한다.

## 3. Anthropic 공식 플러그인 마켓

[anthropics/claude-plugins-official](https://github.com/anthropics/claude-plugins-official)은 Anthropic이 관리하는 Claude Code 플러그인 마켓이다. `/plugins`에는 Anthropic이 만든 플러그인 43개(코드 리뷰, feature-dev, hookify, ralph-loop, security-guidance, skill-creator, plugin-dev, 언어별 LSP 등)가, `/external_plugins`에는 예전 외부 플러그인이 있다([plugins 목록](https://github.com/anthropics/claude-plugins-official/tree/main/plugins)). 외부 플러그인 제출은 claude.ai 디렉터리로 옮겨 갔다([README](https://github.com/anthropics/claude-plugins-official)). 이 절은 ProjInit과 가장 가까운 두 플러그인, `ralph-loop`과 `hookify`를 깊게 본다.

- 형태: 플러그인은 `.claude-plugin/plugin.json`, `commands/`, `agents/`, `skills/`, `.mcp.json`, (플러그인 hook은) `hooks/hooks.json`으로 된다([README](https://github.com/anthropics/claude-plugins-official), [hooks 문서](https://code.claude.com/docs/en/hooks)). 플러그인 이름은 바꿀 수 없고, 바꾸면 설치가 깨진다([README](https://github.com/anthropics/claude-plugins-official)).
- 강제(`hookify`): 사용자가 `.claude/hookify.<이름>.local.md` 파일에 YAML 앞부분(`event: bash|file|stop|prompt|all`, `pattern` 정규식 또는 `conditions` 목록, `action: warn|block`)과 본문(에이전트에게 보일 메시지)을 쓰면 hook 규칙이 된다. `hooks.json`을 고칠 필요가 없고 재시작 없이 다음 도구 호출부터 적용된다. Python 표준 라이브러리만 쓴다([hookify](https://github.com/anthropics/claude-plugins-official/tree/main/plugins/hookify)).
- 자기개선(`hookify`): 인자 없이 `/hookify`를 부르면 최근 대화에서 사용자가 고쳐 준 행동이나 불만을 찾아 규칙을 제안한다. 경험을 hook 규칙으로 바꾸는 고리다. 제안된 규칙의 효과를 검증하는 장치는 문서에 없다([hookify](https://github.com/anthropics/claude-plugins-official/tree/main/plugins/hookify)).
- 작업 관리·긴 실행(`ralph-loop`): `/ralph-loop "<프롬프트>" --completion-promise "<문구>" --max-iterations <n>`으로 시작하면 Stop hook(`hooks/stop-hook.sh`)이 종료를 막고 같은 프롬프트를 다시 넣는다. 에이전트가 `<promise>문구</promise>`를 정확히 출력하거나 반복 상한에 닿으면 멈춘다. 각 반복은 이전 반복이 남긴 파일과 git 이력을 본다. 완료 신호는 하나뿐이라 "성공"과 "막힘"을 구분하지 못하므로 반복 상한이 실제 안전장치다([ralph-loop](https://github.com/anthropics/claude-plugins-official/tree/main/plugins/ralph-loop)). 상태는 `.claude/ralph-loop.local.md`에 둔다는 2차 자료가 있다([DeepWiki 요약](https://deepwiki.com/anthropics/claude-plugins-official/6.2-ralph-loop-(iterative-development))).
- 명세·추적: 해당 없음.
- 기억: 해당 없음.
- 멀티에이전트: `feature-dev`, `pr-review-toolkit`, `code-review` 같은 플러그인이 서브에이전트를 쓴다(목록에서 확인, 세부 구조는 확인 못 함).
- 초기화·갱신: 플러그인 단위로 설치·갱신한다. `claude-code-setup`, `claude-md-management`라는 플러그인이 있다([plugins 목록](https://github.com/anthropics/claude-plugins-official/tree/main/plugins)). 내용은 확인 못 함.
- 에이전트 지원: Claude Code 전용이다.
- 비용: 플러그인마다 다르다. `ralph-loop`은 상한이 없으면 반복이 끝없이 토큰을 쓴다고 경고한다([ralph-loop](https://github.com/anthropics/claude-plugins-official/tree/main/plugins/ralph-loop)). Anthropic은 플러그인 안의 MCP 서버나 파일을 검증하지 않는다고 밝힌다([README](https://github.com/anthropics/claude-plugins-official)).
- 상태: Apache-2.0, 49,996 별, 릴리스 없음, 마지막 push 2026-12-16.
- ProjInit에 주는 시사점:
  - 가져올 것: `hookify`처럼 규칙을 "문서 한 장(앞부분 + 메시지)"으로 쓰면 hook이 되는 형식. ProjInit의 문서 우선 원칙과 잘 맞는다. 규칙 문서에 기계 검사 가능한 패턴을 함께 적고 검사기가 그것을 읽게 하면, 규칙과 강제가 한 곳에 있게 된다.
  - 가져올 것: "대화에서 사용자가 고쳐 준 것 → 규칙 제안"이라는 고리를 사실·결정 기록(`facts`)이나 회고에 붙인다.
  - ProjInit이 이미 나은 것: ProjInit의 긴 실행은 프롬프트 반복이 아니라 범위(마일스톤의 남은 작업)를 기준으로 Stop hook이 판정한다. 완료 문구 하나에 기대는 `ralph-loop`보다 끝나는 조건이 분명하다. 다만 ProjInit에도 반복 상한이나 진전 없음 감지가 있는지 확인해야 한다.
  - 가져올 것: 배포 단위로 Claude Code 플러그인 형식을 검토한다. 지금 ProjInit은 파일을 프로젝트에 복사하는데, 공통 hook·skill은 플러그인으로, 프로젝트 고유 문서는 `init`으로 나누면 `upgrade` 부담이 준다(추정).

## 4. Probity(옛 TDD Guard)

[Probity](https://github.com/nizos/probity)는 [TDD Guard](https://github.com/nizos/tdd-guard)를 만든 사람이 그것을 일반화한 가드레일이다. 에이전트의 `PreToolUse` hook에 붙어, 파일 쓰기와 셸 명령이 실행되기 전에 규칙을 검사하고 위반이면 이유와 다음 행동을 돌려주며 막는다. TDD Guard README는 새 프로젝트는 Probity로 시작하라고 안내한다([TDD Guard](https://github.com/nizos/tdd-guard)). 이 범주에서 "결정적 규칙 + AI 판정 규칙을 하나의 설정으로 여러 에이전트에 강제"하는 거의 유일한 예다.

- 형태: npm 패키지 `@nizos/probity`(TypeScript, Node). 설정은 프로젝트 루트의 `probity.config.ts`(`defineConfig`)이고, `files` 글롭과 `rules` 배열로 경로별 규칙을 묶는다. 설정 파일이 없으면 "fail closed"로 막는다([configuration.md](https://github.com/nizos/probity/blob/main/docs/configuration.md)).
- 강제: 내장 규칙은 `enforceTdd`, `forbidCommandPattern`, `requireCommand`, `forbidContentPattern`, `enforceFilenameCasing` 다섯 개다. 사용자 규칙은 `(action, ctx) => {kind:'pass'} | {kind:'violation', reason}` 함수 몇 줄로 쓴다. `ctx.history()`로 최근 세션 사건(프롬프트, 명령, 쓰기)을, `ctx.agent.reason()`으로 AI 판정을 쓸 수 있다([configuration.md](https://github.com/nizos/probity/blob/main/docs/configuration.md), [rules.md](https://github.com/nizos/probity/blob/main/docs/rules.md)). `enforceTdd`는 최근 기록에 "실패하는 테스트를 관찰했는가", 지금 쓰기가 "그 테스트를 통과시키는 최소한인가"를 AI가 판정하고, 리팩터 단계도 강제한다. 사용자가 세션에서 허락하면 다음 시도 한 번만 통과시키는 일시 예외가 있다([rules.md](https://github.com/nizos/probity/blob/main/docs/rules.md)).
- 명세·추적: 해당 없음.
- 작업 관리: 해당 없음.
- 기억: 해당 없음. 판정에 세션 기록 최근 10건(`maxEvents`)만 쓴다([rules.md](https://github.com/nizos/probity/blob/main/docs/rules.md)).
- 자기개선: 없다. 규칙 문구는 `instructions` 옵션으로 사람이 바꾼다.
- 멀티에이전트: 해당 없음.
- 초기화·갱신: Claude Code는 `/plugin marketplace add nizos/probity` 뒤 `/plugin install probity@probity`로 `PreToolUse`(매처 `Bash|Write|Edit|NotebookEdit`) hook을 단다. Codex는 `~/.codex/hooks.json`의 `PreToolUse`(매처 `^(Bash|apply_patch|Edit|Write)$`), Copilot CLI는 `.github/hooks/probity.json`에 같은 명령을 `--agent` 값만 바꿔 넣는다([setup.md](https://github.com/nizos/probity/blob/main/docs/setup.md)). TDD Guard에서 옮기는 안내 문서가 있다([README](https://github.com/nizos/probity)).
- 에이전트 지원: Claude Code, Codex, GitHub Copilot CLI. 호스트 에이전트는 설정이 아니라 `--agent` 플래그로 고르므로 같은 설정 파일을 여러 에이전트에서 쓴다([configuration.md](https://github.com/nizos/probity/blob/main/docs/configuration.md)).
- 비용: Node 런타임이 필요하다. AI 판정은 에이전트의 공식 SDK로 사용자가 이미 로그인한 세션을 빌려 써서 별도 API 키가 없다. 다만 쓰기마다 AI 호출이 생기므로 `files`로 범위를 좁히라고 권한다. 테스트 하나만 더하는 쓰기는 ast-grep 기반 "fast-path"로 AI를 건너뛸 수 있다([rules.md](https://github.com/nizos/probity/blob/main/docs/rules.md), [configuration.md](https://github.com/nizos/probity/blob/main/docs/configuration.md)).
- 상태: Probity MIT, 264 별, v1.10.1(2026-09-15), 마지막 push 2026-12-06. TDD Guard MIT, 2,407 별, v1.7.0(2026-06-23), 마지막 push 2026-12-06.
- ProjInit에 주는 시사점:
  - 가져올 것: 차단 메시지에 "왜 막았는지 + 대신 할 일"을 넣는 형식. ProjInit 검사기의 실패 메시지를 같은 기준으로 다듬는다. OpenAI 글도 같은 점(린트 오류 메시지에 고치는 법을 넣음)을 강조한다(11절).
  - 가져올 것: 에이전트 어댑터 구조(공통 규칙 엔진 + `--agent` 플래그로 입출력만 바꿈). ProjInit의 Claude Code·Codex hook 명령도 한 엔진에 어댑터를 붙이는 형태로 정리하면 세 번째 에이전트를 더하기 쉽다.
  - 가져올 것: 결정적 검사로 판정할 수 없는 규칙(예: "작업 기록에 결정을 남겼는가", "보고가 완료 조건을 채웠는가")에만 AI 판정을 쓰고, 기록 길이와 범위를 제한해 비용을 묶는 방식.
  - ProjInit이 이미 나은 것: ProjInit은 도구 호출 시점뿐 아니라 턴 끝(Stop), 커밋, PR에서도 검사한다. Probity는 `PreToolUse` 하나에만 붙는다.
  - 피할 것: 쓰기마다 AI 판정을 거는 것은 느리고 비싸다. 기본값은 결정적 검사로 두고 AI 판정은 선택으로 둔다.

## 5. Agent Skills 표준

[Agent Skills](https://agentskills.io)는 Anthropic이 처음 만들어 공개 표준으로 내놓은 skill 형식이다. skill은 `SKILL.md` 하나와 선택 폴더(`scripts/`, `references/`, `assets/`)로 된 폴더다([개요](https://agentskills.io), [명세](https://agentskills.io/specification.md)). 예제는 [anthropics/skills](https://github.com/anthropics/skills)에 있다.

- 형태: 명세 문서 + 검증 도구 `skills-ref validate`([명세](https://agentskills.io/specification.md)). 명세 저장소는 [agentskills/agentskills](https://github.com/agentskills/agentskills)다.
- 맥락 공급: 점진적 공개 3단계다. 시작할 때 모든 skill의 `name`·`description`(약 100 토큰)만, 활성화하면 본문(5,000 토큰 이하, 500줄 이하 권장)을, 필요할 때 참조 파일을 읽는다. 참조는 `SKILL.md`에서 한 단계 깊이까지만 두라고 권한다([명세](https://agentskills.io/specification.md)).
- 강제: 없다. `allowed-tools`(실험적) 필드로 미리 허용할 도구를 적을 수 있다([명세](https://agentskills.io/specification.md)).
- 초기화·갱신: `name`은 소문자·숫자·하이픈 64자 이하이고 폴더 이름과 같아야 한다. `description`은 1,024자 이하로 "무엇을 하고 언제 쓰는지"를 적는다. 선택 필드는 `license`, `compatibility`, `metadata`다([명세](https://agentskills.io/specification.md)).
- 에이전트 지원: Codex는 저장소의 `.agents/skills`(현재 폴더부터 저장소 루트까지)와 `$HOME/.agents/skills`에서 skill을 찾고, 시작할 때 이름·설명·경로만 읽는다([Codex skills](https://developers.openai.com/codex/skills)). Claude Code는 `.claude/skills`를 쓴다. 지원 제품 목록 페이지는 내용을 읽지 못했다([Client Showcase](https://agentskills.io/clients.md), 확인 못 함).
- 비용: 의존성 없음. skill 수가 늘어도 상시 비용은 설명문 길이뿐이다.
- 상태: 명세 저장소 Apache-2.0, 28,192 별, 릴리스 없음, 마지막 push 2026-11-04. 예제 저장소 208,605 별, 저장소 단위 라이선스 없음(대부분 skill이 Apache-2.0), 마지막 push 2026-12-04([anthropics/skills](https://github.com/anthropics/skills)).
- ProjInit에 주는 시사점:
  - 가져올 것: ProjInit이 까는 skill(`facts`, `events`, `recall`, `team-setup`)을 이 명세에 맞춰 `skills-ref validate`를 검사기에 넣는다. 그러면 Claude Code(`.claude/skills`)와 Codex(`.agents/skills`)에 같은 본문을 둔다는 지금 방식이 표준으로 보장된다.
  - 가져올 것: 점진적 공개는 ProjInit의 "진입 문서 → 인덱스 → 규칙 문서"와 같은 원리다. 규칙 문서에도 "본문 500줄 이하, 참조는 한 단계"처럼 크기 상한을 검사로 둘 수 있다.
  - ProjInit이 이미 나은 것: skill은 절차를 담을 뿐 강제가 없다. ProjInit은 skill이 쓴 결과(사건 기록, 사실 목록)를 검사기로 확인한다.

## 6. Claude Code·Codex hook과 skill 플랫폼

이 범주의 모든 도구는 두 에이전트가 제공하는 hook에 기댄다. 상용 제품이지만 ProjInit의 강제 장치가 서는 바닥이라 짧게 정리한다.

- 형태: Claude Code는 34개 이벤트와 다섯 hook 형식(`command`, `http`, `mcp_tool`, `prompt`, `agent`)을 제공한다. 설정은 사용자·프로젝트·로컬·관리 정책 settings, 플러그인 `hooks/hooks.json`, skill 앞부분, 서브에이전트 앞부분에 둘 수 있다([Claude Code hooks](https://code.claude.com/docs/en/hooks)). Codex는 `SessionStart`, `PreToolUse`, `PermissionRequest`, `PostToolUse`, `PreCompact`, `PostCompact`, `UserPromptSubmit`, `SubagentStart`, `SubagentStop`, `Stop`, `SessionEnd`, `Interrupt`, `PreModelRequest`, `PostModelRequest`를 제공하고, 설정은 `/etc/codex/hooks.json`, `~/.codex/hooks.json`, 신뢰한 프로젝트의 `.codex/hooks.json` 또는 `config.toml`의 `[hooks]`에 둔다([Codex hooks](https://learn.chatgpt.com/docs/hooks)).
- 강제: 두 에이전트 모두 `Stop` hook이 `{"decision":"block","reason":...}` 또는 종료 코드 2로 종료를 막고 이유를 다음 지시로 넣는다. `continue:false`가 이를 이긴다([Claude Code hooks](https://code.claude.com/docs/en/hooks), [Codex hooks](https://learn.chatgpt.com/docs/hooks)). Claude Code는 `TaskCompleted`, `TeammateIdle`, `SubagentStop`, `PreCompact`도 막을 수 있고, `if` 조건(권한 규칙 문법), `async`, `asyncRewake`, 실패 시 차단(`onFailure: "block"`)을 더했다. Stop·SubagentStop 등에서 스크립트 파일이 없으면 차단이 아닌 비차단 오류로 본다([Claude Code hooks](https://code.claude.com/docs/en/hooks)). Codex는 관리되지 않는 hook을 `/hooks`에서 검토·신뢰해야 돌고, 바뀌면 다시 검토해야 한다([Codex hooks](https://learn.chatgpt.com/docs/hooks)).
- 맥락 공급: 두 에이전트 모두 `SessionStart`에 시작 원인(`startup`, `resume`, `clear`, `compact` 등) 매처가 있다. Claude Code에는 `InstructionsLoaded`, `PostCompact`도 있다([Claude Code hooks](https://code.claude.com/docs/en/hooks), [Codex hooks](https://learn.chatgpt.com/docs/hooks)).
- 초기화·갱신: 두 에이전트 모두 플러그인이 hook·skill을 묶어 배포한다. Codex는 skill을 작성 형식, 플러그인을 배포 단위로 부른다([Codex skills](https://developers.openai.com/codex/skills), [Codex hooks](https://learn.chatgpt.com/docs/hooks)).
- 에이전트 지원: hook 이벤트 이름과 Stop 의미는 두 에이전트가 거의 같아졌다. 매처 문법(Codex는 정규식), 도구 이름(Codex의 쓰기는 `apply_patch`)이 다르다([setup.md](https://github.com/nizos/probity/blob/main/docs/setup.md)).
- 상태: 상용 제품 문서라 라이선스·별 수는 해당 없음. 문서는 2026-12-16에 읽었다.
- ProjInit에 주는 시사점:
  - 가져올 것: Claude Code의 `TaskCompleted`·`SubagentStop`·`TeammateIdle` 차단을 팀 보고 검사에 쓰고, `if` 조건으로 hook 호출 횟수를 줄인다. `PostCompact`나 `SessionStart`의 `compact` 매처로 compaction 뒤 규칙 맥락을 다시 넣는다.
  - 가져올 것: Codex hook은 사용자가 `/hooks`에서 신뢰해야 돈다. `init`과 `upgrade`가 이 단계를 안내하고, 검사기가 "hook이 신뢰되지 않아 돌지 않음"을 알아챌 방법을 찾아야 한다(추정: 지금은 파일 존재만 검사한다).
  - 피할 것: Stop hook 스크립트가 없을 때 비차단으로 넘어가는 동작이 있어, 설치가 깨지면 강제가 조용히 사라진다. CI 검사를 마지막 방어선으로 유지한다.
  - ProjInit이 이미 나은 것: 이미 두 에이전트에 Stop·SessionStart hook을 깐다(`.codex/hooks.json` 검사 포함).

## 7. ECC

[ECC](https://github.com/affaan-m/ECC)(옛 이름 everything-claude-code)는 "에이전트 하네스 성능 최적화 시스템"을 내세운 대형 묶음이다. 72개 에이전트, 328개 skill, 99개 옛 명령 shim, hook, 기억, 언어별 규칙, 보안 검사(AgentShield)를 담는다([README](https://github.com/affaan-m/ECC)).

- 형태: Claude Code 플러그인(`/plugin install ecc@ecc`), `npx ecc-universal setup` 안내 설치(Node 18+), 에이전트별 `install.sh --profile --target`이 있다. 설치 경로를 하나만 고르라고 권한다(중복 설정 방지)([README](https://github.com/affaan-m/ECC)).
- 맥락 공급: 세션 시작·종료 hook이 맥락을 불러오고 저장한다. 언어·프로젝트별 규칙은 선택해서 켠다([README](https://github.com/affaan-m/ECC)).
- 강제: "context gate"가 있으나 기본은 권고(advisory)다([README](https://github.com/affaan-m/ECC)). 세부 hook 목록은 확인 못 함.
- 기억: 세션 종료 시 저장하는 세션 기억과, compact 시점을 제안하는 "strategic compaction"이 있다([README](https://github.com/affaan-m/ECC)).
- 자기개선: `continuous-learning-v2` skill이 `PreToolUse`·`PostToolUse` hook으로 세션을 관찰해 신뢰도 점수가 붙은 작은 "instinct"를 만들고, `/evolve`로 묶어 skill·명령·에이전트로 키운다. v2.1부터 instinct를 프로젝트 단위로 나눠 다른 프로젝트로 새지 않게 했다([skills.sh 요약](https://www.skills.sh/affaan-m/everything-claude-code/continuous-learning-v2), [Tessl 레지스트리](https://tessl.io/registry/skills/github/affaan-m/everything-claude-code/continuous-learning-v2)). 만들어진 skill을 무엇으로 검증하는지는 확인 못 함.
- 에이전트 지원: Claude Code가 주 대상이고, Codex와 Qoder는 기본 플러그인, Cursor·OpenCode·Copilot은 베타·제한 어댑터, 그 밖의 다수는 실험적이다([README](https://github.com/affaan-m/ECC)).
- 비용: 구성 요소가 매우 많아 배우는 시간과 맥락 비용이 크다(추정).
- 상태: MIT, 323,757 별, v2.2.3(2026-10-01), 마지막 push 2026-12-16.
- ProjInit에 주는 시사점:
  - 가져올 것: 관찰 기록에서 반복 패턴을 뽑아 "신뢰도"를 붙인 후보로 두고, 사람이 승인하면 규칙·skill로 올리는 단계 구분. ProjInit의 사실·결정 목록과 검토 대기 목록에 그대로 맞는다.
  - 가져올 것: 학습 결과를 프로젝트 단위로 가두는 것(교차 오염 방지).
  - 피할 것: 수백 개 구성 요소를 한꺼번에 까는 방식. ProjInit은 작고 검사 가능한 핵심을 유지한다.

## 8. wshobson/agents

[wshobson/agents](https://github.com/wshobson/agents)는 Claude Code 플러그인 형식의 Markdown으로 한 번 쓰고, 생성기가 각 에이전트 형식으로 바꾸는 대형 플러그인 마켓이다. 94개 플러그인, 199개 에이전트, 186개 skill, 103개 명령을 담는다([README](https://github.com/wshobson/agents)).

- 형태: `plugins/<이름>/` 아래 에이전트·skill·명령. Claude Code·Codex CLI·Cursor는 마켓 명령으로, OpenCode·Antigravity·Copilot·Pi는 `make install-<도구>`로, 개별 skill은 `gh skill install`이나 `npx skills add`로 설치한다([README](https://github.com/wshobson/agents)).
- 강제: 없다(전문 서브에이전트와 skill 묶음).
- 멀티에이전트: 전문 서브에이전트에게 위임한다. 원본 에이전트는 모델 별칭(`opus`, `sonnet`, `haiku`, `inherit` 등)을 쓰고, 어댑터가 각 하네스의 모델 설정으로 바꾼다([README](https://github.com/wshobson/agents)). 분배 방식의 세부는 확인 못 함.
- 에이전트 지원: Claude Code, Codex CLI, Cursor, OpenCode, Antigravity CLI, GitHub Copilot, Pi. 변환 결과는 "검증과 평가(evals)"를 거친다고 밝힌다([README](https://github.com/wshobson/agents)).
- 비용: 필요한 플러그인만 골라 설치하므로 상시 비용은 작다(추정).
- 상태: MIT, 43,801 별, 릴리스 없음, 마지막 push 2026-12-14.
- ProjInit에 주는 시사점:
  - 가져올 것: "원본 한 벌 + 에이전트별 생성기 + 생성 결과 검증" 구조. ProjInit은 지금 Claude Code와 Codex에 같은 본문을 복사한다. 원본을 하나로 두고 생성·검증하면 에이전트를 늘려도 어긋나지 않는다.
  - 피할 것: 범용 전문가 에이전트를 많이 까는 것은 ProjInit의 목적(프로젝트 규칙 체계)과 다르다.

## 9. claude-code-hooks-mastery

[disler/claude-code-hooks-mastery](https://github.com/disler/claude-code-hooks-mastery)는 Claude Code hook 이벤트를 하나씩 보여 주는 학습용 저장소다. 각 hook은 `.claude/hooks/`의 uv 단일 파일 Python 스크립트이고 의존성을 파일 안에 적는다([README](https://github.com/disler/claude-code-hooks-mastery)).

- 형태: 예제 저장소. 설정은 `.claude/settings.json`.
- 강제: `PreToolUse`에서 `rm -rf`와 `.env` 접근을 종료 코드 2로 막고, `PostToolUse`에서 Ruff와 ty로 Python 편집을 검사한다([README](https://github.com/disler/claude-code-hooks-mastery)).
- 멀티에이전트: `/plan_w_team` 명령이 모든 도구를 가진 builder와 읽기 전용 validator 에이전트로 계획을 만들고 작업 시스템으로 조정한다([README](https://github.com/disler/claude-code-hooks-mastery)).
- 에이전트 지원: Claude Code 전용.
- 비용: uv만 있으면 된다. TTS 같은 부가 기능은 외부 API(ElevenLabs, OpenAI)를 쓸 수 있다([README](https://github.com/disler/claude-code-hooks-mastery)).
- 상태: 라이선스 파일 없음(GitHub API 기준), 4,009 별, 릴리스 없음, 마지막 push 2026-03-04.
- ProjInit에 주는 시사점:
  - 가져올 것: 편집 직후(`PostToolUse`) 린터를 돌려 오류를 바로 에이전트에게 돌려주는 짧은 고리. ProjInit은 턴 끝(Stop)에 모아 검사하므로, 빠른 검사 일부를 앞당기면 고치는 비용이 준다.
  - 가져올 것: builder와 읽기 전용 validator를 나누는 것은 ProjInit의 작업자·평가자 구조와 같다. ProjInit이 범위 강제(`PreToolUse` 스코프 가드)까지 있어 더 엄격하다.

## 10. cchooks

[GowayLee/cchooks](https://github.com/GowayLee/cchooks)는 Claude Code hook을 Python으로 쓰기 쉽게 하는 작은 SDK다. `create_context()`로 이벤트별 타입 있는 문맥을 받고 `exit_block`, `deny`, `block`, `halt` 같은 메서드로 답한다([README](https://github.com/GowayLee/cchooks)).

- 형태: PyPI 패키지(`pip install cchooks`, `uv add cchooks`).
- 강제: 직접 규칙은 없고, 차단·허용 응답 형식을 감싼다. 지원 이벤트는 9개(PreToolUse, PostToolUse, Notification, Stop, SubagentStop, UserPromptSubmit, PreCompact, SessionStart, SessionEnd)로 지금 Claude Code의 34개보다 적다([README](https://github.com/GowayLee/cchooks), [Claude Code hooks](https://code.claude.com/docs/en/hooks)).
- 에이전트 지원: Claude Code 전용.
- 상태: MIT, 131 별, v0.1.5(2025-11-12), 마지막 push 2026-04-08.
- ProjInit에 주는 시사점:
  - ProjInit이 이미 나은 것: ProjInit은 hook 입출력을 자기 CLI(`projinit check --hook stop` 등) 안에서 처리하므로 외부 SDK가 필요 없다.
  - 피할 것: 플랫폼 이벤트가 빠르게 늘어 얇은 SDK는 금방 뒤처진다. ProjInit은 hook 입출력 처리를 에이전트 어댑터 한 곳에 모아 두고 따라간다.

## 11. 하네스 엔지니어링 글

코드는 아니지만 이 범주의 원리를 가장 분명하게 적은 공개 글 둘이다. OpenAI의 [Harness engineering](https://openai.com/index/harness-engineering/)(2026-02-11)은 Codex로 사람이 코드를 한 줄도 쓰지 않고 다섯 달 동안 제품을 만든 경험을 정리한다. Anthropic의 [Effective harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)(2025-11-26)는 여러 세션에 걸친 긴 작업을 잇는 방법을 정리한다.

- 맥락 공급: 큰 AGENTS.md 하나는 맥락을 밀어내고 빨리 낡아 실패했다. 약 100줄짜리 AGENTS.md를 "목차"로 두고, 구조화한 `docs/`를 기록의 원천(system of record)으로 삼았다([OpenAI](https://openai.com/index/harness-engineering/)).
- 강제: 지식 저장소가 최신이고 서로 링크되고 구조가 맞는지 전용 린터와 CI 작업이 검사한다. 사용자 정의 린트 오류 메시지에 고치는 방법을 넣어 에이전트 맥락으로 돌려준다([OpenAI](https://openai.com/index/harness-engineering/)).
- 명세·추적: 설계 문서에 검증 상태를 달고, 도메인·계층별 품질 등급(QUALITY_SCORE)을 문서로 두고 시간에 따라 추적한다. 주기적으로 도는 "doc-gardening" 에이전트가 코드와 어긋난 문서를 찾아 수정 PR을 연다([OpenAI](https://openai.com/index/harness-engineering/)).
- 작업 관리: 작은 변경은 가벼운 계획, 복잡한 작업은 진행과 결정 기록을 가진 실행 계획을 저장소에 둔다. 진행 중 계획, 끝난 계획, 기술 부채 추적표를 버전 관리한다([OpenAI](https://openai.com/index/harness-engineering/)). Anthropic 글은 첫 세션의 initializer 에이전트가 `init.sh`, 진행 기록(`claude-progress.txt`), 첫 커밋, 200개가 넘는 기능 목록 JSON(모두 `passes: false`)을 만들고, 이후 세션은 한 번에 기능 하나만 하고 `passes`만 바꿀 수 있게 한다. JSON을 쓴 이유는 모델이 Markdown보다 덜 함부로 고치기 때문이다([Anthropic](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)).
- 자기개선: "황금 원칙"을 적어 두고 배경 작업이 어긋남을 찾아 품질 등급을 갱신하고 작은 리팩터링 PR을 연다. 기술 부채를 조금씩 계속 갚는 "garbage collection"이다([OpenAI](https://openai.com/index/harness-engineering/)).
- 멀티에이전트: 에이전트가 자기 변경을 검토하고, 로컬과 클라우드의 다른 에이전트 검토를 받아 만족할 때까지 고친다. 사람 검토는 선택이다([OpenAI](https://openai.com/index/harness-engineering/)).
- 강제(검증): Anthropic 글은 세션 시작마다 기본 end-to-end 검사를 먼저 돌려 깨진 상태를 잡고, 브라우저 자동화로 "사람처럼" 시험하게 하자 결과가 크게 좋아졌다고 보고한다. 해결한 실패는 "너무 일찍 승리 선언", "버그 있는 상태로 끝내기", "기능을 너무 일찍 완료 표시"다([Anthropic](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)).
- 상태: 공개 글, 라이선스 해당 없음.
- ProjInit에 주는 시사점:
  - ProjInit이 이미 나은 것: 짧은 진입 문서 → 인덱스 → 규칙 문서, 문서 구조 검사기, 진행·완료 기록, 결정 기록은 OpenAI 글의 핵심 실천과 같고, ProjInit은 이것을 `init` 한 번으로 깐다. 두 글 모두 이것을 제품으로 배포하지 않는다.
  - 가져올 것: 문서-코드 어긋남을 주기적으로 찾아 수정 PR을 여는 "doc-gardening" 작업과, 도메인별 품질 등급 문서. ProjInit의 포인터 검사는 연결이 끊긴 것만 잡고 내용이 낡은 것은 잡지 못한다.
  - 가져올 것: 긴 실행에서 "완료 표시는 검증 뒤에만, 목록 자체는 고치지 못하게"라는 장치. ProjInit의 자율 실행 범위 기록에도 작업별 완료 조건과 검증 결과를 기계가 읽는 형식으로 두면 Stop hook이 "남은 작업 있음"뿐 아니라 "완료라 주장했지만 검증 없음"도 잡을 수 있다.
  - 가져올 것: 세션 시작 시 기본 상태 검사(테스트 한 번)를 돌려, 이전 세션이 깨뜨린 것을 먼저 고치게 한다.

## 12. 범주 요약

- 패턴: 이 범주는 "skill로 절차를 주고, hook으로 막고, 루프로 계속하게 한다"는 세 층으로 수렴했다. skill은 Agent Skills 표준(`SKILL.md`, 점진적 공개)으로 사실상 통일됐고 Codex도 같은 형식을 읽는다([명세](https://agentskills.io/specification.md), [Codex skills](https://developers.openai.com/codex/skills)). hook은 Claude Code와 Codex가 이벤트 이름과 Stop 차단 의미까지 거의 맞췄다([Claude Code hooks](https://code.claude.com/docs/en/hooks), [Codex hooks](https://learn.chatgpt.com/docs/hooks)). 배포는 플러그인 마켓이 표준이 됐고, 큰 묶음(Superpowers, ECC, wshobson/agents)은 원본 하나를 여러 에이전트 형식으로 내보낸다.
- 가장 강한 아이디어: (1) skill을 "문서용 TDD"로 쓰고 압박 테스트로 검증하는 Superpowers의 방법, (2) 결정적 규칙과 AI 판정 규칙을 한 설정으로 여러 에이전트에 거는 Probity의 어댑터 구조, (3) 규칙 문서 한 장이 곧 hook이 되는 hookify 형식과 대화에서 규칙을 제안하는 고리, (4) 짧은 진입 문서를 지도로 쓰고 문서 신선도를 CI로 검사하며 어긋남을 주기적으로 고치는 OpenAI의 하네스 엔지니어링.
- 풀리지 않은 것: 큰 묶음의 강제는 대부분 프롬프트다. Superpowers의 hook은 SessionStart 하나뿐이고, ECC의 게이트는 기본이 권고다. 완료 검증을 기계로 강제하는 도구는 드물다. 자기개선(hookify 제안, ECC instinct, Superpowers의 skill 작성)은 있지만, 바뀐 규칙이 실제로 행동을 낫게 했는지 자동으로 검증하는 곳은 Superpowers의 evals 정도다. 문서와 코드의 내용 어긋남을 잡는 공개 도구는 이 범주에 없다(OpenAI 글은 내부 도구). 여러 에이전트 지원은 매니페스트를 여럿 두는 수준이고, 에이전트마다 compaction 뒤 맥락 유지가 다르다(Superpowers README의 Hermes 사례).
- ProjInit v1.0에 주는 시사점:
  1. 강제를 계속 차별점으로 삼는다. ProjInit은 Stop hook, git hook, CI의 3중 결정적 검사를 이미 갖춘 드문 도구다. 실패 메시지에 "이유 + 고치는 법"을 넣고(Probity, OpenAI), 빠른 검사는 `PostToolUse`로 앞당긴다(claude-code-hooks-mastery).
  2. skill과 규칙 문서를 Agent Skills 표준에 맞추고 검증한다. `skills-ref validate`를 검사기에 넣고, 원본 한 벌에서 `.claude/skills`와 `.agents/skills`를 생성하게 해(wshobson/agents) 세 번째 에이전트를 더하기 쉽게 한다. hook도 Probity처럼 공통 엔진 + 에이전트 어댑터로 정리한다.
  3. 규칙 변경의 검증 고리를 만든다. 규칙 문서나 skill을 고칠 때 압박 시나리오로 행동 변화를 시험하는 절차(Superpowers `writing-skills`)와, 대화에서 사용자가 고친 것을 규칙 후보로 올리는 절차(hookify, ECC instinct)를 자기개선 구조로 묶고, 후보는 검토 대기 목록을 거쳐 사람이 승인한다.
  4. 긴 실행의 완료 판정을 강화한다. 범위 기준 Stop hook은 `ralph-loop`보다 낫지만, 작업별 완료 조건과 검증 결과를 기계가 읽는 형식으로 두고(Anthropic 글의 기능 목록 JSON), 반복 상한과 세션 시작 기본 검사를 더한다.
  5. 배포를 나눈다. 공통 hook·skill은 Claude Code·Codex 플러그인으로 내고 프로젝트 고유 문서만 `init`·`upgrade`가 다루면 갱신 부담이 준다. 다만 Codex hook은 사용자가 신뢰해야 돌고 Claude Code Stop hook은 스크립트가 없으면 조용히 비차단이 되므로, CI 검사를 마지막 방어선으로 남긴다.
