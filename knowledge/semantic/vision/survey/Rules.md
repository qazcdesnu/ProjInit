# 조사: 규칙 파일·초기화

이 문서는 [v1.0 비전 조사](../Survey.md)의 범주 "규칙 파일·초기화"에 속한 오픈소스를 [비교 축](../Survey.md#3-비교-축)으로 정리한다. 전체 문서 목록은 [문서 인덱스](../../../index.md)에서 확인한다.

조사한 날은 2026-12-16이다. 별 수와 릴리스 날짜는 그날 GitHub API로 확인했다. Spec Kit처럼 초기화 명령을 가진 방법론 도구는 명세·방법론 범주에서 다룬다.

## 1. 한눈에 보기

| 프로젝트 | 형태 | 한 줄 소개 | 상태 | 깊게 봄 |
| --- | --- | --- | --- | --- |
| AGENTS.md | 문서 형식 표준 | 에이전트용 README라는 형식 없는 Markdown 규칙 파일 표준 | MIT, 별 약 26.1k, 마지막 커밋 2026-09-10 | 아니오 |
| Claude Code `/init`·CLAUDE.md 로딩 | 상용 도구의 공식 동작 | CLAUDE.md 계층, `.claude/rules/`, AGENTS.md 읽기, `/init` | 비공개 소스, 공식 문서 기준 | 아니오 |
| Codex AGENTS.md·`/init` | 오픈소스 에이전트의 공식 동작 | AGENTS.md 탐색·병합 규칙과 `/init` 뼈대 생성 | Apache-2.0, 별 약 138.8k, 릴리스 rust-v0.178.0(2026-12-15) | 아니오 |
| Ruler | CLI(npm) | `.ruler/` 한 곳의 규칙을 30여 개 에이전트 파일로 배포 | MIT, 별 약 3.0k, 릴리스 v0.3.46(2026-10-22) | 예 |
| rulesync | CLI(npm) | 규칙·명령·subagent·skill·hook·MCP·권한을 100개 가까운 도구 형식으로 생성 | MIT, 별 약 1.7k, 릴리스 v50.0.0(2026-12-15) | 예 |
| Exuno(agent_sync) | CLI(Rust 단일 바이너리) | 15개 도구 파일 생성, 쓴 파일의 해시로 손으로 고친 것을 잡음 | GPL-3.0, 별 21, 릴리스 0.54.0(2026-12-15) | 아니오 |
| AgentSync(dallay) | CLI(Rust, npm 래퍼) | `.agents/`를 원본으로 두고 symlink로 각 도구 위치에 연결 | MIT, 별 91, 릴리스 v1.55.0(2026-12-14) | 아니오 |
| ai-rules(Block) | CLI(Rust) | `ai-rules/*.md`에서 11개 에이전트 파일 생성과 동기화 상태 확인 | Apache-2.0, 별 148, 릴리스 v1.7.0(2026-05-11) | 아니오 |
| claude-code-templates | CLI(npx)·웹 목록 | Claude Code 구성 요소 약 2천 개를 골라 설치하는 레지스트리 | MIT, 별 약 35.0k, 릴리스 v1.29.7(2026-10-09) | 아니오 |
| awesome-cursorrules | 규칙 모음 | Cursor `.mdc` 규칙 약 210개를 복사해 쓰는 목록 | CC0-1.0, 별 약 41.2k, 마지막 커밋 2026-05-30 | 아니오 |
| Copier | 라이브러리·CLI(Python) | 템플릿으로 프로젝트를 만들고 템플릿 새 버전을 병합해 올리는 도구 | MIT, 별 약 3.8k, 릴리스 v9.19.1(2026-10-13) | 예 |
| Cookiecutter·cruft | CLI(Python) | 템플릿 생성의 원조와, 그 위에 갱신을 얹은 cruft | Cookiecutter BSD-3-Clause, 별 약 25.2k, v2.7.1(2026-03-04) / cruft MIT, 별 약 1.6k, v2.16.0(2024-12-25) | 아니오 |

## 2. AGENTS.md

[AGENTS.md](https://agents.md/)는 코딩 에이전트에게 프로젝트 맥락과 지시를 주는 Markdown 파일의 이름과 위치만 정한 표준이다. 사이트는 이를 "README for agents"라 부르고, 6만 개가 넘는 오픈소스 프로젝트가 쓴다고 밝힌다. Codex, Amp, Jules, Cursor, Factory가 함께 만들었고 지금은 Linux Foundation 아래 Agentic AI Foundation이 관리한다([agents.md](https://agents.md/), [GitHub](https://github.com/agentsmd/agents.md)).

- 형태: 문서 형식 표준이다. 필수 필드나 제목이 없는 일반 Markdown이다([agents.md](https://agents.md/)).
- 맥락 공급: 저장소 루트에 하나를 두고, 모노레포는 하위 프로젝트마다 둘 수 있다. 에이전트는 가장 가까운 파일을 읽고, 사용자의 채팅 지시가 모든 파일보다 앞선다. 권장 내용은 개요, 빌드·테스트 명령, 코드 스타일, 테스트 방법, 보안 주의, 커밋·PR 지침이다([agents.md](https://agents.md/)).
- 강제: 없다. 따를지는 각 에이전트에 맡긴다.
- 에이전트 지원: Codex, Jules, Factory, Aider, goose, opencode, Zed, Warp, VS Code, Devin, Junie, Amp, Cursor, Gemini CLI, Copilot 코딩 에이전트, Windsurf 등이 읽는다. Aider와 Gemini CLI는 설정 한 줄이 필요하다([agents.md](https://agents.md/)). Claude Code도 v2.1.277부터 CLAUDE.md가 없을 때 AGENTS.md를 읽는다([Claude Code 문서](https://code.claude.com/docs/en/memory)).
- 초기화·갱신: 기존 문서를 AGENTS.md로 이름을 바꾸고 옛 이름으로 symlink를 거는 이전 방법을 권한다([agents.md](https://agents.md/)).
- 비용: 파일 하나뿐이라 거의 없다.
- 상태: MIT, 별 약 26.1k, 릴리스 없음, 마지막 커밋 2026-09-10([GitHub](https://github.com/agentsmd/agents.md)).
- ProjInit에 주는 시사점:
  - 진입 문서의 사실상 표준이 AGENTS.md로 모였다. ProjInit은 이미 Codex에 AGENTS.md를 만든다. v1.0에서는 AGENTS.md를 공통 진입 문서로 두고 CLAUDE.md는 그것을 import하거나 같은 내용을 담는 방식을 기본으로 검토할 만하다.
  - 표준은 형식이 없어서 "진입 문서 → 인덱스 → 규칙 문서"라는 ProjInit의 계층과 충돌하지 않는다. 진입 문서를 짧게 두고 인덱스로 넘기는 ProjInit 방식은 표준 안에서 그대로 쓸 수 있다.
  - 하위 폴더별 AGENTS.md(가까운 파일 우선)는 ProjInit이 아직 다루지 않는다. 모노레포 지원을 넣을 때 이 규칙에 맞춰야 한다.

## 3. Claude Code의 `/init`과 CLAUDE.md 로딩

Claude Code는 공개 소스가 아니지만 규칙 파일을 읽는 방식이 이 범주의 기준선이라 공식 문서로 정리한다([How Claude remembers your project](https://code.claude.com/docs/en/memory)).

- 형태: 상용 CLI의 내장 기능이다.
- 맥락 공급: 관리 정책(조직), 사용자(`~/.claude/CLAUDE.md`), 프로젝트(`./CLAUDE.md` 또는 `./.claude/CLAUDE.md`), 로컬(`CLAUDE.local.md`) 계층이 있다. `@path` import는 최대 4단계까지 재귀하고, import한 파일은 함께 로드되므로 맥락 비용을 줄이지 못한다. `.claude/rules/*.md`는 주제별 규칙 파일이고 `paths` frontmatter가 있으면 맞는 파일을 다룰 때만 읽는다. 문서는 CLAUDE.md 하나를 200줄 아래로 권한다([Claude Code 문서](https://code.claude.com/docs/en/memory)).
- 강제: CLAUDE.md는 행동 지침일 뿐이고, 기술적 강제는 관리 설정의 `permissions.deny`나 sandbox로 하라고 문서가 직접 구분한다([Claude Code 문서](https://code.claude.com/docs/en/memory)).
- 자기개선: 사용자의 교정을 Claude가 직접 적는 auto memory가 따로 있다. `/doctor prompt-audit`가 CLAUDE.md, AGENTS.md, rules, skills, 명령, subagent에서 모순과 낡은 지시를 찾는다([Claude Code 문서](https://code.claude.com/docs/en/memory)).
- 초기화·갱신: `/init`은 코드베이스를 분석해 빌드 명령, 테스트 방법, 관례를 담은 CLAUDE.md를 만든다. 이미 있으면 덮어쓰지 않고 개선을 제안한다. `CLAUDE_CODE_NEW_INIT=1`이면 CLAUDE.md, skill, hook 가운데 무엇을 만들지 묻고, subagent로 탐색한 뒤 질문으로 빈 곳을 채우고, 쓰기 전에 검토할 제안을 보여 준다([Claude Code 문서](https://code.claude.com/docs/en/memory)). 도구가 새 버전이 되어 생성한 파일을 올리는 기능은 없다.
- 에이전트 지원: AGENTS.md만 있으면 그것을 읽고, CLAUDE.md가 함께 있으면 CLAUDE.md만 읽는다. 둘 다 쓰려면 CLAUDE.md에서 AGENTS.md를 import한다(v2.1.277 이상)([Claude Code 문서](https://code.claude.com/docs/en/memory)).
- 비용: 추가 설치는 없다. `/init`은 한 번의 탐색 토큰을 쓴다.
- 상태: 비공개 소스, 라이선스 해당 없음, 별 수 해당 없음. 문서는 조사일 기준 최신이다.
- ProjInit에 주는 시사점:
  - `/init`은 "코드에서 발견한 사실"을 쓰고, ProjInit은 "일하는 규칙"을 깐다. 둘은 겹치지 않는다. ProjInit의 `/start`가 새 `/init` 흐름처럼 질문으로 빈 곳을 채우고 쓰기 전에 제안을 보여 주는 구조는 이미 비슷하다.
  - 경로 범위 규칙(`.claude/rules/` + `paths`)은 ProjInit의 "인덱스를 보고 필요한 문서를 읽는다"보다 맥락 비용 면에서 확실하다. 코드 작업 규칙처럼 특정 파일에만 걸리는 규칙은 이 장치로 옮기는 것을 검토할 만하다. 다만 Codex에는 같은 장치가 없다는 점을 함께 따져야 한다.
  - 공식 문서가 "지침은 CLAUDE.md, 강제는 설정·hook"이라고 나눈 것은 ProjInit의 문서 + hook·검사기 이중 구조와 같은 방향이다.
  - `/doctor prompt-audit`가 규칙 모순을 찾는다. ProjInit의 검사기는 구조(링크, 포인터, ID)만 보므로, 규칙 내용의 모순 검사는 이 내장 기능에 맡기라고 안내하는 편이 싸다.

## 4. Codex의 AGENTS.md 탐색과 `/init`

[Codex](https://github.com/openai/codex)는 AGENTS.md 표준을 만든 쪽의 구현이라 탐색 규칙이 표준의 실제 의미를 정한다.

- 형태: 오픈소스 CLI(Rust)와 앱이다.
- 맥락 공급: 먼저 `~/.codex`(또는 `CODEX_HOME`)에서 `AGENTS.override.md`, 없으면 `AGENTS.md` 하나를 읽는다. 그다음 프로젝트 루트(보통 git 루트)에서 현재 폴더까지 내려가며 폴더마다 `AGENTS.override.md`, `AGENTS.md`, `project_doc_fallback_filenames` 순으로 최대 하나를 고른다. 루트부터 이어 붙이므로 가까운 파일이 뒤에 와서 앞선다. 합친 크기가 `project_doc_max_bytes`(기본 32 KiB)에 이르면 더 붙이지 않는다([AGENTS.md 문서](https://learn.chatgpt.com/docs/agent-configuration/agents-md)).
- 초기화·갱신: `/init`은 "현재 폴더에 AGENTS.md 뼈대를 만든다"고만 적혀 있다([Codex 명령 문서](https://learn.chatgpt.com/docs/developer-commands?surface=cli)). 무엇을 쓰는지, 기존 파일을 덮는지는 확인 못 함.
- 강제: 확인 못 함(규칙 파일 자체에는 없다).
- 비용: 32 KiB 상한이 있어 큰 규칙 파일은 잘린다.
- 상태: Apache-2.0, 별 약 138.8k, 릴리스 rust-v0.178.0(2026-12-15)([GitHub](https://github.com/openai/codex)).
- ProjInit에 주는 시사점:
  - Codex는 AGENTS.md에서 다른 파일을 자동으로 읽어 오는 import가 없다(문서에 없음). 그래서 ProjInit처럼 인덱스와 규칙 문서를 링크로 두면 Codex는 에이전트가 스스로 링크를 따라 읽어야 한다. 이 차이가 Codex에서 규칙 준수가 약해지는 원인이 될 수 있다(추정). Codex용 진입 문서에 꼭 지킬 규칙의 요약을 직접 넣는 것을 검토할 만하다.
  - 32 KiB 상한은 진입 문서를 짧게 두는 ProjInit 방식에 유리하다. 검사기가 진입 문서 크기를 이 상한 아래로 확인하면 싸게 지킬 수 있다.

## 5. Ruler

[Ruler](https://github.com/intellectronica/ruler)는 `.ruler/` 폴더 한 곳에 규칙을 두고 `ruler apply`로 각 에이전트의 규칙 파일, MCP 설정, skill, subagent를 만들어 주는 npm CLI다. "모든 AI 에이전트 지시의 단일 원본"을 내세우며, 이 범주에서 가장 먼저 널리 퍼진 동기화 도구다([README](https://github.com/intellectronica/ruler)).

- 형태: TypeScript CLI, `npm i -g @intellectronica/ruler` 또는 npx로 쓴다([README](https://github.com/intellectronica/ruler)).
- 맥락 공급: `ruler init`이 `.ruler/AGENTS.md`와 `.ruler/ruler.toml`을 만든다. `apply`는 루트 AGENTS.md(가장 앞), `.ruler/AGENTS.md`, 나머지 `.ruler/*.md`(이름 순)를 이어 붙이고 파일마다 `<!-- Source: <경로> -->` 표시를 넣어 대상 파일을 만든다. 실험 기능 `nested = true`이면 하위 폴더의 `.ruler/`마다 따로 만든다([README](https://raw.githubusercontent.com/intellectronica/ruler/main/README.md)).
- 강제: 규칙 준수 강제는 없다. 동기화 확인용 별도 명령도 없고, README의 GitHub Actions 예는 `apply` 뒤 `git status`에 차이가 있으면 "Committed agent files are out of sync with .ruler/"로 실패시킨다. `--dry-run`으로 미리 본다([README](https://raw.githubusercontent.com/intellectronica/ruler/main/README.md)).
- 명세·추적: 없다. 출처 표시 주석이 생성 파일과 원본 파일을 잇는 유일한 추적이다.
- 작업 관리·기억·자기개선·멀티에이전트: 없다. subagent는 파일을 `.claude/agents/`로 옮겨 줄 뿐이고 기본으로 꺼져 있다([README](https://raw.githubusercontent.com/intellectronica/ruler/main/README.md)).
- 초기화·갱신: 기존 비 Ruler 파일은 덮기 전에 `.bak`으로 백업하고 `ruler revert`로 되돌린다. 생성 파일은 `.gitignore`의 `# START Ruler Generated Files` ~ `# END` 관리 블록에 넣는다(끄거나 `.git/info/exclude`로 보낼 수 있다). `ruler init --global`은 `~/.config/ruler`를 만들고, 로컬 `.ruler/`가 없을 때 쓴다. 도구 자체의 새 버전이 기존 프로젝트를 바꾸는 이전 장치는 확인 못 함([README](https://github.com/intellectronica/ruler)).
- 에이전트 지원: Claude Code(CLAUDE.md), Codex·Copilot·Gemini CLI(AGENTS.md), Cursor, Windsurf, Cline, Aider, Kiro, Zed, JetBrains AI 등 33개 식별자. MCP는 `ruler.toml`의 `[mcp_servers.<이름>]`에서 `merge`(기본) 또는 `overwrite`로 각 도구 설정에 반영한다. skill은 `.ruler/skills/`에서 `.claude/skills/` 등으로 기본 배포한다([README](https://github.com/intellectronica/ruler)).
- 비용: Node.js가 필요하다. 개념은 폴더 하나와 TOML 하나로 적다. 규칙을 모두 이어 붙이므로 큰 규칙 묶음은 매 세션 맥락을 모두 차지한다(추정, 이어 붙이기 방식에서 나옴).
- 상태: MIT, 별 약 3.0k, 릴리스 v0.3.46(2026-10-22), 마지막 push 2026-12-09([GitHub](https://github.com/intellectronica/ruler)).
- ProjInit에 주는 시사점:
  - 빌릴 것: `.gitignore` 관리 블록(START/END 표시 안만 도구가 고친다)은 ProjInit이 `.gitignore`, `.claude/settings.json`처럼 사용자와 함께 쓰는 파일을 고칠 때 그대로 쓸 만하다. 덮기 전 `.bak` 백업과 `revert`도 `upgrade`의 안전장치로 쓸 수 있다.
  - 빌릴 것: 생성 파일에 원본 경로를 적는 주석은 공통 규칙 문서가 어느 템플릿 버전에서 왔는지 남기는 방법으로 쓸 수 있다.
  - ProjInit이 이미 나은 점: Ruler는 규칙을 한 파일로 이어 붙여 모두 읽게 하고, ProjInit은 인덱스로 필요한 문서만 읽게 한다. 규칙이 많아지면 ProjInit 쪽이 맥락을 덜 쓴다. 또 Ruler는 규칙 준수를 강제하지 않는다.
  - 피할 것: 규칙 원본(`.ruler/`)과 생성 파일이 따로 있으면, 에이전트가 생성 파일을 직접 고치는 실수가 생긴다. Ruler는 이를 CI의 `git status` 비교로만 잡는다. ProjInit이 여러 에이전트 파일을 만들게 되면 생성 파일을 고친 것을 검사기가 바로 알려야 한다.

## 6. rulesync

[rulesync](https://github.com/dyoshikawa/rulesync)는 `.rulesync/` 아래의 통합 원본에서 규칙뿐 아니라 명령, subagent, skill, hook, MCP, 권한, 리뷰 check까지 각 도구의 고유 형식으로 만들어 주는 npm CLI다. 지원 도구 수와 기능 범위가 이 범주에서 가장 넓고, 2026-12-15에 v50.0.0을 낼 만큼 빠르게 바뀐다([README](https://github.com/dyoshikawa/rulesync), [문서 사이트](http://rulesync.dyoshikawa.com/)).

- 형태: TypeScript CLI, npm으로 설치한다. 설정은 `rulesync.jsonc`다([README](https://github.com/dyoshikawa/rulesync)).
- 맥락 공급: `.rulesync/rules/*.md`의 frontmatter가 출력 위치를 정한다. `root: true`인 규칙이 각 도구의 주 파일(CLAUDE.md, AGENTS.md 등)이 되고, 같은 도구에 root가 둘이면 실패한다. `root: false`는 세부 규칙으로 `.agents/memories/*.md` 같은 곳에 놓인다. `targets`로 도구를 고르고, `globs`와 도구별 절(예: `cursor.alwaysApply`, `copilot.excludeAgent`)로 도구마다 다르게 쓴다. `localRoot: true`는 CLAUDE.local.md 같은 개인 파일이 된다. `agentsmd.subprojectPath`로 모노레포의 하위 AGENTS.md를 만든다([파일 형식 문서](https://github.com/dyoshikawa/rulesync/blob/main/docs/reference/file-formats.md)).
- 강제: `.rulesync/hooks.jsonc`에 `sessionStart`, `preToolUse`, `postToolUse`, `stop` 같은 정규 이벤트 이름으로 hook을 한 번 적으면 Claude Code, Codex CLI, Copilot, Cursor, OpenCode 등 각 도구의 hook 형식으로 옮긴다. 도구마다 지원 이벤트가 다르고 문서에 이벤트 × 도구 표가 있다. 권한은 `permissions` 기능으로 옮긴다(ignore는 이것으로 대체 중)([파일 형식 문서](https://github.com/dyoshikawa/rulesync/blob/main/docs/reference/file-formats.md), [README](https://github.com/dyoshikawa/rulesync)).
- 명세·추적: `.rulesync/checks/*.md`는 코드 리뷰 때 에이전트가 돌릴 점검 지시(이름, 심각도, 쓸 도구)를 파일 하나씩 둔다. Claude Code, Codex CLI, Cursor(Bugbot) 등에 배포한다. 문서-코드 연결은 없다([파일 형식 문서](https://github.com/dyoshikawa/rulesync/blob/main/docs/reference/file-formats.md)).
- 작업 관리·기억: 없다. `workflows` 기능이 Claude Code 등에 표시되어 있으나 내용은 확인 못 함([README](https://github.com/dyoshikawa/rulesync)).
- 자기개선: 없다.
- 멀티에이전트: subagent 정의를 각 도구 형식으로 옮긴다. native subagent가 없는 도구(Cursor, Codex CLI 등)에는 `--simulate-subagents`, `--simulate-commands`, `--simulate-skills`로 루트 규칙 파일 안의 텍스트로 흉내 낸다([모의 기능 문서](https://github.com/dyoshikawa/rulesync/blob/main/docs/guide/simulated-features.md)).
- 초기화·갱신: `init`은 폴더, 예제 규칙, 설정을 만든다. `import --targets claudecode`는 기존 도구 설정을 `.rulesync/`로 거꾸로 가져오고, `convert --from cursor --to copilot,claudecode`는 원본 없이 바로 옮긴다([README](https://github.com/dyoshikawa/rulesync)). `generate --check`는 dry run을 하고 생성 파일이 최신이 아니면 1로 끝나 CI에 쓴다. 쓰기를 거부한 파일(예: 표시가 깨진 관리 구역)도 최신이 아닌 것으로 센다([dry run 문서](https://github.com/dyoshikawa/rulesync/blob/main/docs/guide/dry-run.md)). `preserveUnmanagedRuleContent`는 루트 파일 안에 관리 구역 표시를 두고 그 밖의 손글씨는 보존한다(같은 문서). `sources`와 `rulesync install`·`add`는 다른 저장소의 규칙·skill을 가져오고 lockfile로 고정한다([선언적 원본 문서](https://github.com/dyoshikawa/rulesync/blob/main/docs/guide/declarative-sources.md)). rulesync 자신이 새 버전이 될 때 기존 프로젝트를 옮기는 장치는 따로 없고, 원본에서 다시 생성하는 것이 곧 갱신이다(추정).
- 에이전트 지원: 플러그인 변형을 포함해 약 100개 항목(Claude Code, Codex CLI, Cursor, Copilot, Gemini 계열, Kiro, OpenCode, Cline 등)과 AGENTS.md, Agent Skills 표준([README](https://github.com/dyoshikawa/rulesync)).
- 비용: Node.js가 필요하다. 기능 × 도구 조합이 커서 배울 것이 많고, 주 버전이 자주 올라가 깨지는 변경이 잦다(v44에서 도구 제거 등)([README](https://github.com/dyoshikawa/rulesync)).
- 상태: MIT, 별 약 1.7k, 릴리스 v50.0.0(2026-12-15), 마지막 push 2026-12-16([GitHub](https://github.com/dyoshikawa/rulesync)).
- ProjInit에 주는 시사점:
  - 빌릴 것: hook을 정규 이벤트 이름(`sessionStart`, `stop`, `preToolUse`)으로 한 번 적고 도구별로 옮기는 방식은 ProjInit의 Claude Code hook(Stop, SessionStart, 역할 범위 hook)을 Codex로 넓힐 때의 설계 본보기다. rulesync 표에 Codex CLI도 `sessionStart`, `stop`, `preToolUse`를 지원한다고 나온다. 그러면 ProjInit의 강제 장치 대부분을 Codex에도 걸 수 있다.
  - 빌릴 것: `generate --check`를 CI에 두는 구조와 "쓰기 거부도 최신 아님으로 센다"는 규칙은 ProjInit 검사기의 템플릿 어긋남 검사와 같은 생각이다. 관리 구역 표시 안만 고치고 밖은 보존하는 방식은 CLAUDE.md처럼 사용자가 덧붙이는 진입 문서에 맞다.
  - 빌릴 것: `import`로 기존 도구 설정을 원본으로 가져오는 기능. ProjInit은 이미 CLAUDE.md나 AGENTS.md가 있는 프로젝트에 적용할 때 그 내용을 어디에 옮길지 정하지 않았다면 이 흐름을 참고한다.
  - ProjInit이 이미 나은 점: rulesync는 규칙을 "어디에 놓을지"만 다루고 규칙의 내용(작업 ID, 기록, 커밋 규칙)은 사용자 몫이다. ProjInit은 일하는 방식 자체를 내용으로 준다. 둘은 경쟁보다 층이 다르다. ProjInit의 공통 규칙을 rulesync 원본 형식으로도 내보내면 다른 도구 사용자가 받아 쓸 수 있다(추정, 검토 대상).
  - 피할 것: 100개 도구 × 10개 기능을 모두 맞추려다 문서와 설정이 매우 커졌다. ProjInit은 Claude Code와 Codex 두 축에 집중하는 편이 유지 비용 면에서 낫다.

## 7. Exuno(agent_sync)

[Exuno](https://github.com/yelmuratoff/agent_sync)는 `.ai/src/` 한 폴더를 원본으로 15개 도구 파일을 만드는 Rust 단일 바이너리다. 이 범주에서 드물게 "생성 파일을 손으로 고친 것"을 정면으로 다룬다([README](https://github.com/yelmuratoff/agent_sync)).

- 형태: Rust CLI, 단일 정적 바이너리. Node, Python, `jq`가 필요 없다. 0.37까지는 Bash였다([README](https://github.com/yelmuratoff/agent_sync)).
- 강제: `exuno check`가 생성 파일이 원본과 다르면 1로 끝나 CI에 쓰고, `exuno setup-hooks`가 pre-commit hook을 깐다([README](https://github.com/yelmuratoff/agent_sync)).
- 초기화·갱신: 쓴 파일마다 해시를 `.ai/.sync-manifest`에 남긴다. 생성 파일을 손으로 고쳤으면 sync가 멈추고 알리며, `exuno adopt <파일>`이 그 수정을 원본으로 되가져온다. `init`은 기존 설정을 지키고 `.claude/`, `.cursor/` 같은 폴더로 쓰는 도구를 알아내며 여러 번 돌려도 안전하다. `import`와 `rollback`도 있다([README](https://github.com/yelmuratoff/agent_sync)).
- 에이전트 지원: Claude Code, Copilot, Cursor, Gemini CLI, Codex, OpenCode, Windsurf, Junie, Cline, Kiro, Amazon Q, Zed, Antigravity 등 15개([README](https://github.com/yelmuratoff/agent_sync)).
- 비용: 바이너리 하나. GPL-3.0이라 함께 배포하는 쪽에는 제약이 있다.
- 상태: GPL-3.0-only, 별 21, 릴리스 0.54.0(2026-12-15)([GitHub](https://github.com/yelmuratoff/agent_sync)).
- ProjInit에 주는 시사점:
  - 빌릴 것: "쓴 파일의 해시를 매니페스트에 남겨 두고, 다음 갱신 때 사용자가 고쳤는지 구별한다"는 방식은 ProjInit `upgrade`가 공통 규칙 문서를 다시 만들 때 사용자 수정을 덮어쓰는 문제를 싸게 푼다. 고친 파일은 멈추고 알리고, 수정을 템플릿 쪽 제안으로 되돌리는 `adopt` 같은 길을 주면 된다.
  - 의존성 없는 단일 실행 파일과 "다시 돌려도 안전한 init"은 ProjInit의 `uvx` 실행과 같은 목표다.

## 8. AgentSync

[AgentSync](https://github.com/dallay/agentsync)는 `.agents/`를 원본으로 두고 파일을 복사하지 않고 symlink로 각 도구 위치에 연결하는 Rust CLI다([README](https://github.com/dallay/agentsync)).

- 형태: Rust CLI, npm 래퍼. 설정은 `.agents/agentsync.toml`이다.
- 맥락 공급: 대상 유형이 `symlink`, `symlink-contents`, `nested-glob`, `module-map`으로 나뉜다. 원본을 고치면 링크라서 바로 모든 도구에 반영된다([README](https://github.com/dallay/agentsync)).
- 강제: `status`가 관리 대상을 확인해 문제가 있으면 1로 끝나 CI에 쓰고, `doctor`가 진단한다([README](https://github.com/dallay/agentsync)).
- 초기화·갱신: `init`이 기본 설정을 만들고, `init --wizard`는 기존 에이전트 파일을 찾아 무엇을 옮길지 묻고 백업한 뒤 바꾼다. `apply`, `clean`, `revert`가 있다. `.gitignore` 관리가 기본이다. skill 목록에서 `skill suggest`가 프로젝트 기술을 보고 skill을 권한다([README](https://github.com/dallay/agentsync)).
- 에이전트 지원: Claude Code, Copilot, Gemini CLI, Cursor, Codex, OpenCode, Kiro 등 기본 지원과 설정으로 32개 이상. MCP는 한 번 정의해 도구별로 만든다([README](https://github.com/dallay/agentsync)).
- 비용: 바이너리 하나. Windows에서 symlink는 권한 문제가 있을 수 있다(추정).
- 상태: MIT, 별 91, 릴리스 v1.55.0(2026-12-14)([GitHub](https://github.com/dallay/agentsync)).
- ProjInit에 주는 시사점:
  - symlink 방식은 "생성 파일을 고쳐 원본과 어긋남" 문제를 아예 없앤다. ProjInit이 CLAUDE.md와 AGENTS.md를 모두 둘 때 하나를 다른 하나의 symlink로 두는 것이 가장 싼 선택지다. 다만 두 에이전트에 다른 내용을 줘야 하면 쓸 수 없다.
  - 기존 파일을 찾아 무엇을 옮길지 묻는 `--wizard`는 ProjInit을 기존 프로젝트에 적용하는 흐름에 참고할 만하다.

## 9. ai-rules(Block)

[ai-rules](https://github.com/block/ai-rules)는 Block이 공개한 Rust CLI로, `ai-rules/*.md`에서 11개 에이전트의 규칙 파일을 만든다([README](https://github.com/block/ai-rules)).

- 형태: Rust CLI, 설치 스크립트로 `~/.local/bin`에 둔다.
- 강제: `ai-rules status`가 동기화 상태를 보여 준다. `clean`이 생성 파일을 지운다([README](https://github.com/block/ai-rules)).
- 초기화·갱신: `init`이 예제 규칙을 만들고, `generate --nested-depth 2`로 하위 폴더까지 처리한다. `--gitignore`로 생성 파일을 무시 목록에 넣는다([README](https://github.com/block/ai-rules)).
- 에이전트 지원: AMP, Claude, Cline, Codex, Copilot, Cursor, Firebender, Gemini, Goose, Kilocode, Roo. MCP 설정도 만든다([README](https://github.com/block/ai-rules)).
- 상태: Apache-2.0, 별 148, 릴리스 v1.7.0(2026-05-11), 마지막 push 2026-12-10([GitHub](https://github.com/block/ai-rules)).
- ProjInit에 주는 시사점:
  - 큰 회사가 내부용으로 같은 도구를 따로 만들었다는 점은 "여러 에이전트에 같은 규칙 배포"가 이미 흔한 요구라는 신호다. 기능은 Ruler와 거의 같아 새로 빌릴 것은 적다.

## 10. claude-code-templates

[claude-code-templates](https://github.com/davila7/claude-code-templates)는 Claude Code의 agent, 명령, skill, hook, MCP, 설정을 하나씩 골라 설치하는 레지스트리와 CLI이고, 웹 목록 [aitmpl.com](https://aitmpl.com)이 함께 있다([README](https://github.com/davila7/claude-code-templates)).

- 형태: `npx claude-code-templates@latest --agent <경로>`처럼 쓰는 Node CLI와 웹 목록. 구성 요소 약 1,980개(skill 918, agent 422, 명령 288, MCP 119, 설정 80, hook 63 등)([README](https://github.com/davila7/claude-code-templates)).
- 맥락 공급: 프로젝트 규칙 체계는 없다. 구성 요소를 맞는 위치에 쓰고 기존 설정은 덮지 않고 병합한다고 밝힌다([README](https://github.com/davila7/claude-code-templates)).
- 강제: hook 구성 요소를 설치할 수 있을 뿐 체계는 없다. `--health-check`가 Claude Code 설치와 프로젝트 설정을 진단한다([README](https://github.com/davila7/claude-code-templates)).
- 기억: `--chats`로 대화 기록을 로컬에서 검색하고, `--analytics`로 세션 사용량을 본다([README](https://github.com/davila7/claude-code-templates)).
- 초기화·갱신: 설치는 있지만 설치한 구성 요소를 새 버전으로 올리는 방법은 README에 없다. `--update-agent` 같은 옛 관리 옵션은 1.31.0에서 없어졌다고 적혀 있다(GitHub 릴리스 목록의 최신은 v1.29.7이라 npm 버전과 차이가 있다. 이유는 확인 못 함)([README](https://github.com/davila7/claude-code-templates)).
- 에이전트 지원: Claude Code만.
- 비용: Node.js. 구성 요소 품질은 제각각이다(추정, 공개 기여 모음).
- 상태: MIT, 별 약 35.0k, 릴리스 v1.29.7(2026-10-09), 마지막 push 2026-12-16([GitHub](https://github.com/davila7/claude-code-templates)).
- ProjInit에 주는 시사점:
  - 별 수가 보여 주듯 사용자는 "골라서 하나씩 설치"를 좋아한다. ProjInit은 일하는 방식 전체를 한 번에 깔므로 성격이 다르다. 팀 기능이나 장기 기억처럼 켜고 끄는 부분을 Claude Code 플러그인 단위로도 내놓으면 이 사용자층에 닿을 수 있다(추정).
  - 설치만 있고 갱신이 없으면 시간이 지나 설치본이 낡는다. ProjInit의 `upgrade`와 템플릿 어긋남 검사는 이 점에서 이미 앞선다.

## 11. awesome-cursorrules

[awesome-cursorrules](https://github.com/PatrickJS/awesome-cursorrules)는 Cursor 규칙 파일을 언어·프레임워크별로 모은 목록이다([README](https://github.com/PatrickJS/awesome-cursorrules)).

- 형태: 문서 모음. 지금은 `.mdc` 형식(`description`, `globs`, `alwaysApply` frontmatter)으로 약 210개, 13개 분류다([README](https://github.com/PatrickJS/awesome-cursorrules)).
- 맥락 공급: 맞는 파일을 골라 `.cursor/rules/`에 복사하고 고쳐 쓴다([README](https://github.com/PatrickJS/awesome-cursorrules)).
- 초기화·갱신: 복사가 전부라 갱신이 없다.
- 에이전트 지원: Cursor만.
- 상태: CC0-1.0, 별 약 41.2k, 릴리스 없음, 마지막 커밋 2026-05-30([GitHub](https://github.com/PatrickJS/awesome-cursorrules)).
- ProjInit에 주는 시사점:
  - 규칙 모음은 대부분 "이 기술은 이렇게 쓴다"는 코드 스타일 규칙이다. ProjInit의 규칙은 "작업을 어떻게 시작·기록·끝내는가"로 겹치지 않는다. 기술별 규칙은 ProjInit이 만들지 말고 사용자가 이런 모음에서 가져와 규칙 문서로 넣는 자리만 마련하면 된다.
  - 마지막 커밋이 반년 전이고 형식이 바뀌어 온 것은, 도구 고유 형식에 묶인 모음이 쉽게 낡는다는 예다.

## 12. Copier

[Copier](https://github.com/copier-org/copier)는 Jinja 템플릿으로 프로젝트를 만들고, 템플릿이 새 버전이 되면 이미 만든 프로젝트를 병합으로 올리는 Python 도구다. AI 전용은 아니지만 ProjInit `upgrade`가 푸는 문제를 가장 오래, 가장 정교하게 풀어 왔다([문서](https://copier.readthedocs.io/en/stable/)).

- 형태: Python 라이브러리와 CLI(`pipx`·`uv tool`로 설치)다. 템플릿은 `copier.yml`(질문과 설정)과 Jinja 파일 묶음이다([설정 문서](https://copier.readthedocs.io/en/stable/configuring/)).
- 맥락 공급·강제·기억·멀티에이전트: 해당 없음.
- 초기화·갱신(핵심):
  - 답 파일: 생성할 때 질문의 답과 템플릿 버전을 `.copier-answers.yml`에 남긴다. `_commit`(예: `v1.0.0`)이 자동으로 들어간다. 이 파일을 손으로 고치면 Copier가 그 답으로 지금 프로젝트가 만들어졌다고 믿으므로 고치지 말라고 한다([설정 문서](https://copier.readthedocs.io/en/stable/configuring/), [갱신 문서](https://copier.readthedocs.io/en/stable/updating/)).
  - 버전 고르기: 템플릿의 git 태그를 PEP 440으로 비교해 가장 새 것을 쓴다. `--vcs-ref`로 다른 ref를 고르고, `--vcs-ref=:current:`는 버전은 두고 답만 바꾼다([갱신 문서](https://copier.readthedocs.io/en/stable/updating/)).
  - 병합 순서: (1) 기록된 옛 버전과 옛 답으로 새 프로젝트를 다시 만든다. (2) 그것과 지금 프로젝트의 차이(= 사용자가 한 수정)를 구한다. (3) 사전 migration을 돌린다. (4) 새 템플릿으로 덮어쓴다(답은 이전 값을 기본으로 다시 묻는다). (5) 저장한 사용자 수정을 다시 적용한다. (6) 사후 migration을 돌린다. 사실상 3-way 병합이다([갱신 문서](https://copier.readthedocs.io/en/stable/updating/)).
  - 충돌: 기본 `--conflict inline`은 git 같은 충돌 표시를 파일 안에 넣고, `rej`는 파일마다 `.rej`를 만든다. 충돌 표시나 `.rej`가 커밋되지 않게 pre-commit hook(`check-merge-conflict --assume-in-merge`, `.rej` 금지)을 권한다([갱신 문서](https://copier.readthedocs.io/en/stable/updating/)).
  - migration: `_migrations` 항목마다 `command`, `version`, `when`을 둔다. "새 버전 ≥ 선언 버전 > 옛 버전"일 때만 돈다. 갱신에서만 돌고 첫 생성에서는 돌지 않는다([설정 문서](https://copier.readthedocs.io/en/stable/configuring/)).
  - 지운 파일: 사용자가 지운 템플릿 파일은 다음 갱신에서도 되살리지 않는다. `_skip_if_exists`에 든 파일은 있으면 건드리지 않고 없으면 다시 만든다. `copier recopy`는 병합 없이 처음처럼 다시 만들어 망가진 갱신에서 빠져나온다([갱신 문서](https://copier.readthedocs.io/en/stable/updating/)).
  - 전제: 템플릿이 git 태그로 버전을 갖고, 대상 프로젝트도 git이며 `git status`가 깨끗해야 한다([갱신 문서](https://copier.readthedocs.io/en/stable/updating/)).
- 에이전트 지원: 해당 없음. AI 규칙 파일을 담은 Copier 템플릿이 있으면 그것을 같은 방식으로 올릴 수 있다.
- 비용: Python과 git. 템플릿 작성자는 Jinja와 `copier.yml`을 배워야 한다. 갱신 충돌은 사람이 풀어야 한다.
- 상태: MIT, 별 약 3.8k, 릴리스 v9.19.1(2026-10-13), 마지막 push 2026-12-16([GitHub](https://github.com/copier-org/copier)).
- ProjInit에 주는 시사점:
  - ProjInit `upgrade`는 지금 "설정의 버전을 바꾸고 공통 규칙 문서와 검사 장치를 새 버전으로 다시 만든다". 즉 Copier의 `recopy`에 가깝다. 공통 규칙 문서를 사용자가 고쳤다면 그 수정은 사라지거나 검사기의 어긋남 경고로만 남는다. Copier의 "옛 버전 다시 만들기 → 사용자 수정 diff → 새 버전 → diff 다시 적용"은 ProjInit이 이미 가진 것(템플릿이 패키지 안에 있고, 설정에 버전이 있고, 깨끗한 작업 트리를 요구함)만으로 구현할 수 있다. 옛 버전 템플릿은 `uvx --from ...@v<옛 버전>`으로 얻을 수 있다(추정).
  - 버전 조건이 붙은 migration 목록은 ProjInit이 버전마다 코드로 처리하는 이전 작업(예: 팀 역할 파일을 작업자 칸으로 바꾸기)을 선언적으로 모아 두는 틀로 쓸 수 있다.
  - "사용자가 지운 파일은 되살리지 않는다"와 `_skip_if_exists`는 ProjInit에서 사용자가 일부러 뺀 규칙 문서를 `upgrade`가 되살리는지 정할 때 그대로 기준이 된다.
  - 충돌 표시가 커밋되지 않게 pre-commit에서 막는 것은 ProjInit의 pre-commit에 한 줄로 더할 수 있다.
  - ProjInit이 이미 나은 점: Copier는 갱신 뒤 "무엇이 왜 바뀌었는지"를 사람에게 설명하지 않는다. ProjInit은 갱신을 작업으로 등록하고 Claude가 바뀐 규칙을 알려 주며 커밋한다. 병합 충돌 풀이도 에이전트에게 맡길 수 있다.

## 13. Cookiecutter와 cruft

[Cookiecutter](https://github.com/cookiecutter/cookiecutter)는 템플릿으로 프로젝트를 만드는 도구의 원조다. 생성만 하고 갱신은 없다. [cruft](https://github.com/cruft/cruft)는 Cookiecutter 템플릿 위에서 템플릿 버전을 기록하고 `cruft check`·`cruft update`로 갱신을 더한 도구다([cruft README](https://github.com/cruft/cruft)).

- 형태: 둘 다 Python CLI.
- 초기화·갱신: Cookiecutter는 생성만 한다. cruft는 생성 때 `.cruft.json`에 템플릿 위치와 커밋을 남기고, `check`로 템플릿보다 뒤처졌는지 알리며 `update`로 diff를 적용한다([cruft README](https://github.com/cruft/cruft)). 세부 병합 방식은 확인 못 함.
- 에이전트 지원: 해당 없음.
- 상태: Cookiecutter BSD-3-Clause, 별 약 25.2k, 릴리스 v2.7.1(2026-03-04). cruft MIT, 별 약 1.6k, 릴리스 v2.16.0(2024-12-25)이고 그 뒤로 push가 없다([Cookiecutter](https://github.com/cookiecutter/cookiecutter), [cruft](https://github.com/cruft/cruft)).
- ProjInit에 주는 시사점:
  - 원조 생성기가 갱신을 넣지 않아 별도 도구(cruft)가 생겼고 그 도구는 지금 멈췄다. 갱신은 처음부터 생성기에 들어 있어야 살아남는다는 예다. ProjInit은 `init`과 `upgrade`를 한 도구에 둔 점에서 맞는 방향이다.
  - `cruft check`처럼 "이 프로젝트가 최신 템플릿보다 뒤처졌는가"를 CI에서 알리는 기능은 ProjInit의 세션 시작 hook 안내에 더할 만하다.

## 14. 범주 요약

### 14.1 범주 전체의 흐름

- 진입 문서는 AGENTS.md로 모였다. Codex, Cursor, Copilot, Gemini CLI가 읽고 Claude Code도 CLAUDE.md가 없으면 읽는다. 표준은 형식을 정하지 않으므로 내용의 구조는 여전히 각자 정한다.
- 동기화 도구(Ruler, rulesync, Exuno, AgentSync, ai-rules)는 모두 "원본 폴더 하나 → 도구별 파일 생성" 구조다. 차이는 범위(규칙만 → hook·권한·skill·MCP까지), 쓰는 방식(복사·이어 붙이기 → symlink), 어긋남을 잡는 방식(CI의 `git status` → `--check` → 해시 매니페스트)이다.
- 규칙 모음(awesome-cursorrules)과 구성 요소 레지스트리(claude-code-templates)는 별 수가 가장 많지만 설치·복사만 있고 갱신이 없다.
- 도구 자신의 새 버전으로 기존 프로젝트를 올리는 문제는 AI 도구들이 거의 다루지 않는다. 일반 템플릿 쪽의 Copier만 답 파일, 3-way 병합, 버전 조건 migration으로 제대로 푼다.

### 14.2 가장 강한 아이디어

- rulesync의 정규 hook 이벤트(`sessionStart`, `stop`, `preToolUse`)와 도구별 변환. 강제 장치를 여러 에이전트에 옮기는 유일한 체계적 방법이다.
- Exuno의 해시 매니페스트와 `adopt`. 생성 파일의 손 수정을 구별하고 원본으로 되돌린다.
- Copier의 "옛 버전 다시 만들기 → 사용자 diff → 새 버전에 다시 적용"과 버전 조건 migration.
- Ruler·rulesync의 관리 구역 표시(`.gitignore` 블록, 루트 파일의 관리 구역). 사용자와 도구가 한 파일을 나눠 쓴다.
- Claude Code의 경로 범위 규칙과, 지침(문서)과 강제(설정)를 나눈 공식 지침.

### 14.3 아무도 풀지 않는 빈 곳

- 규칙의 내용이 실제로 지켜졌는지 확인하는 도구가 이 범주에는 없다. 모두 "파일이 제자리에 최신으로 있는가"까지만 본다. rulesync의 check는 리뷰 지시를 배포할 뿐이다.
- 일하는 방식(작업 ID, 진행·완료 기록, 커밋·PR 규칙, 기억)을 규칙으로 주는 도구가 없다. 모두 코드 스타일과 빌드 명령 수준이다.
- 규칙 파일의 버전 이전(템플릿이 바뀐 이유를 사람과 에이전트에게 설명하고 사용자 수정을 지키며 올리기)을 AI 규칙에 적용한 도구가 없다.
- 진입 문서에서 다른 문서로 넘기는 링크를 Codex가 따라 읽는지 보장하는 방법이 없다. Claude Code만 import가 있다.

### 14.4 ProjInit v1.0에 주는 가장 중요한 시사점

1. `upgrade`를 Copier식 3-way 병합으로 바꾼다. 설정에 있는 옛 버전으로 공통 규칙 문서를 다시 만들어 사용자 수정을 diff로 구하고, 새 버전에 다시 적용한다. 충돌은 표시로 남기고 pre-commit이 막는다. 간단한 첫 단계로 Exuno처럼 쓴 파일의 해시를 기록해 사용자가 고친 공통 문서를 구별하는 것부터 할 수 있다.
2. 버전마다 흩어진 이전 코드를 "버전 조건이 붙은 migration 목록"으로 모은다. 사용자가 지운 공통 문서를 되살리지 않는 규칙도 함께 정한다.
3. 강제 장치를 Codex로 넓힐 때 rulesync처럼 정규 hook 이벤트 하나에서 Claude Code·Codex 형식을 만드는 층을 둔다. 지금의 Stop·SessionStart hook과 역할 범위 hook이 대상이다.
4. 진입 문서는 AGENTS.md를 공통 원본으로 두고 CLAUDE.md는 import나 symlink로 잇는 방식을 기본으로 검토한다. Codex에는 import가 없으므로 꼭 지킬 규칙의 요약을 진입 문서에 직접 두고, 크기는 32 KiB 상한 아래로 검사한다.
5. ProjInit의 차별점은 동기화가 아니라 "일하는 방식 + 강제 + 갱신"이다. 다중 도구 배포는 rulesync·Ruler 같은 도구와 겨루지 말고, 필요하면 그 원본 형식으로 내보내는 정도로 둔다.
