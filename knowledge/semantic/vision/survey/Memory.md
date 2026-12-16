# 조사: 기억·LLM 위키

이 문서는 [v1.0 비전 조사](../Survey.md)의 범주 "기억·LLM 위키"에 속한 오픈소스를 [비교 축](../Survey.md#3-비교-축)으로 정리한다. 전체 문서 목록은 [문서 인덱스](../../../index.md)에서 확인한다.

## 1. 한눈에 보기

별 수, 라이선스, 날짜는 2026-12-16에 GitHub API로 조회한 값이다. 별 수는 규모를 가늠하는 데만 쓴다.

| 프로젝트 | 형태 | 한 줄 소개 | 상태 | 깊게 봄 |
| --- | --- | --- | --- | --- |
| LLM 위키 패턴(Karpathy)과 karpathy-llm-wiki | 아이디어 문서(gist) + Agent Skills skill | 에이전트가 원자료를 읽어 마크다운 위키를 쌓고 고치며 lint한다 | gist 2026-04-04 공개, 라이선스 확인 못 함. 구현체 MIT, 별 2,931, 마지막 커밋 2026-07-23 | 예 |
| Serena 메모리 | MCP 도구 모음의 한 기능(Python) | 프로젝트 안 `.serena/memories/`의 마크다운 기억, 이름 목록과 참조로 읽는다 | GPL-3.0-or-later(SolidLSP는 MIT), 별 32,293, v2.1.0 2026-10-19 | 예 |
| claude-mem | Claude Code 플러그인 + 로컬 워커(Node/Bun) | hook으로 모든 도구 호출을 받아 관찰자 LLM이 요약하고 다음 세션에 넣는다 | Apache-2.0, 별 123,088, v17.11.0 2026-12-15 | 예 |
| Basic Memory | MCP 서버 + CLI(Python, uv) + 클라우드 | 사람과 LLM이 함께 쓰는 마크다운 지식 그래프, SQLite 색인 | AGPL-3.0, 별 4,970, v1.1.0 2026-12-06 | 아니오 |
| Cline Memory Bank | 사용자 지시문(규칙 파일) | 정해진 문서 6개를 매 작업 시작에 모두 읽고 명령으로 갱신한다 | Cline 저장소 Apache-2.0, 별 72,203, v4.1.28 2026-11-26 | 아니오 |
| Letta Code(MemGPT)와 MemFS | 에이전트 하네스(npm, uv) + 클라우드 | 메모리 블록을 git 저장소의 마크다운 파일로 두고 에이전트가 스스로 고친다 | Apache-2.0, 별 4,016(옛 letta 저장소 25,746), v0.34.103 2026-12-16 | 아니오 |
| mem0 | 라이브러리·CLI·플랫폼(Python, TS) | LLM이 대화에서 기억을 뽑아 벡터·키워드·엔티티로 찾는 메모리 계층 | Apache-2.0, 별 70,575, v2.2.1 2026-09-25 | 아니오 |
| Graphiti(Zep) | 라이브러리(Python) + MCP 서버 | 사실에 유효 기간을 두는 시간 지식 그래프 | Apache-2.0, 별 33,601, mcp-v1.1.5 2026-11-24 | 아니오 |
| cognee | 라이브러리·CLI(Python) | 문서·대화·코드를 지식 그래프와 벡터로 바꾸는 에이전트 메모리 SDK | Apache-2.0, 별 34,039, v1.6.14 2026-12-16 | 아니오 |
| DeepWiki-Open | 웹 앱(Python + Next.js), Docker·Helm | 저장소를 분석해 다이어그램이 있는 위키를 만든다 | MIT, 별 18,621, 릴리스 없음, 마지막 커밋 2026-11-26 | 아니오 |

함께 언급하는 도구: [QMD](https://github.com/tobi/qmd)는 마크다운용 로컬 검색 엔진(BM25 + 벡터 + LLM 재순위, MIT, 별 32,087, v2.9.0 2026-11-18)으로, LLM 위키 gist와 Letta MemFS가 큰 규모의 검색 도구로 권한다. 상용인 Cognition의 DeepWiki와 Claude Code 자체 자동 메모리는 소스가 공개되지 않아 비교에서 뺀다.

## 2. LLM 위키 패턴(Karpathy)과 karpathy-llm-wiki

Andrej Karpathy가 2026-04-04에 올린 [LLM Wiki gist](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)는 코드가 아닌 "아이디어 파일"이다. 에이전트에게 붙여 넣어 각자 구현하게 한다. RAG가 질문마다 원자료에서 지식을 다시 찾는 것과 달리, LLM이 원자료를 읽어 서로 링크된 마크다운 위키를 한 번 "컴파일"하고 계속 고친다. 가장 많이 쓰이는 구현은 [Astro-Han/karpathy-llm-wiki](https://github.com/Astro-Han/karpathy-llm-wiki)이고, 이 절의 구체적 규칙은 그 [SKILL.md](https://github.com/Astro-Han/karpathy-llm-wiki/blob/main/SKILL.md)에서 확인했다. 다른 구현으로 [MehmetGoekce/llm-wiki](https://github.com/MehmetGoekce/llm-wiki)(Claude Code 자동 메모리를 L1, 위키를 L2로 나눈다), [GitHub 주제 karpathy-llm-wiki](https://github.com/topics/karpathy-llm-wiki)의 여러 skill이 있다.

- 형태: gist는 문서 하나다. 구현체는 Agent Skills 표준 skill 하나(`SKILL.md`, `references/` 템플릿, `scripts/check_evidence.py`)이고 `npx add-skill`로 깐다([README](https://github.com/Astro-Han/karpathy-llm-wiki)).
- 맥락 공급: 세 층이다. 고치지 않는 원자료(`raw/`), LLM이 소유하는 위키(`wiki/`), 구조와 절차를 정하는 스키마 문서(`CLAUDE.md`나 `AGENTS.md`). 질문하면 `wiki/index.md`를 먼저 읽고 필요한 문서를 연다. gist는 원자료 약 100개, 문서 수백 개까지는 인덱스만으로 충분하다고 한다([gist](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)).
- 강제: 프롬프트(skill)와 lint다. 구현체의 lint는 인덱스와 실제 파일의 일치, 내부 링크, 원자료 참조를 기계적으로 검사하고, 위키의 숫자·날짜·인용이 연결된 원자료에 글자 그대로 있는지를 스크립트로 grep한다. 사실은 자동으로 고치지 않고 보고만 한다([SKILL.md](https://github.com/Astro-Han/karpathy-llm-wiki/blob/main/SKILL.md)). hook과 정기 실행은 "하네스의 일"이라 일부러 넣지 않았다([README의 Design Boundaries](https://github.com/Astro-Han/karpathy-llm-wiki#design-boundaries)).
- 명세·추적: 위키 문서마다 `Raw` 필드로 근거 원자료를 잇고, lint가 그 연결을 검사한다. 코드와의 연결은 없다.
- 작업 관리: 해당 없음. `wiki/log.md`가 수집·질의·lint를 덧붙이기만 하는 기록으로 남는다. 항목 머리를 일정하게 써서 `grep`과 `tail`로 읽게 한다([gist](https://gist.github.com/karpathy/442a6bf555914893e9891c11519de94f)).
- 기억: 마크다운 문서와 git이다. 새 원자료가 옛 주장과 어긋나면 옛 주장을 지우지 않고 `Outdated`(새것이 대체) 또는 `Disputed`(자료끼리 충돌) 상태 블록을 붙인다. "역사를 조용히 고쳐 쓰지 않는다"가 규칙이다. 새 원자료가 아무것도 더하지 않으면 원자료만 남기고 기록에 "No material"로 적는다([SKILL.md](https://github.com/Astro-Han/karpathy-llm-wiki/blob/main/SKILL.md)). 질문 답 가운데 좋은 것은 위키 문서로 다시 넣어 지식이 쌓이게 한다(gist).
- 검색: 인덱스를 먼저 읽고, 핵심어와 그 동의어로 전문 검색한다. 둘 다 비어야만 "없다"고 말하고, 찾았다는 사실도 밝힌다(SKILL.md). 구현체는 벡터·그래프 검색을 일부러 넣지 않았다. 정리된 위키 5만~10만 토큰 규모에서는 grep과 읽기가 더 믿을 만하고, 회수율이 측정 가능하게 떨어질 때만 검색 도구를 더한다는 이유다([README](https://github.com/Astro-Han/karpathy-llm-wiki#design-boundaries)). gist는 더 커지면 QMD를 권한다.
- 자기개선: 스키마 문서를 사용자와 LLM이 함께 다듬는다(gist). lint가 새로 물을 질문과 채울 자료를 제안한다. 검증 장치는 lint뿐이다.
- 멀티에이전트: 검색은 병렬로 해도 되지만 컴파일은 한 번에 원자료 하나씩만 한다. `index.md`, `log.md`, 연쇄 갱신이 공유 상태이기 때문이다(SKILL.md).
- 초기화·갱신: 첫 수집이 `raw/`, `wiki/index.md`, `wiki/log.md`를 만든다. 질의나 lint가 구조를 못 찾으면 자동으로 만들지 않고 수집부터 하라고 알린다(SKILL.md). skill 갱신은 다시 까는 것 외에 확인 못 함.
- 에이전트 지원: Claude Code, Cursor, Codex(`.agents/skills/`에 복사), OpenCode 등 Agent Skills 표준을 따르는 도구([README](https://github.com/Astro-Han/karpathy-llm-wiki#tool-compatibility)).
- 비용: 의존성은 Python 표준 라이브러리 스크립트 하나(추정, 파일 이름만 확인). 위키 정리에 드는 토큰은 작업하는 에이전트가 쓴다. 원자료 하나가 문서 10~15개를 고칠 수 있어 수집 한 번의 토큰이 크다(gist).
- 상태: gist는 2026-04-04 공개, 라이선스 확인 못 함. 구현체는 MIT, 별 2,931, 릴리스 없음, 마지막 커밋 2026-07-23([저장소](https://github.com/Astro-Han/karpathy-llm-wiki)). README는 2026년 4월부터 매일 관리한 실제 위키(문서 94개, 원자료 99개)를 근거로 든다.
- ProjInit에 주는 시사점:
  - 가져올 것: 위키의 lint 항목(모순, 대체된 주장이 상태 표시 없이 남음, 고아 문서, 빠진 교차 참조)을 semantic 문서 검사로 옮길 만하다. ProjInit은 고아 문서와 링크는 이미 검사하지만 "새 결정과 어긋나는 옛 설계 문장"은 검사하지 않는다. 근거 문자열이 원자료에 글자 그대로 있는지 grep으로 검사하는 방식은 사실·결정 항목과 사건 기록의 근거 검사에 싸게 쓸 수 있다.
  - 가져올 것: "검색 도구는 회수율이 측정 가능하게 떨어질 때만 더한다", "인덱스와 전문 검색이 모두 비어야만 없다고 말한다"는 규칙은 `recall` skill에 그대로 맞는다.
  - ProjInit이 이미 나은 것: 사실·결정 항목의 `대체됨: S<m>`은 `Outdated`보다 구조가 있고 검사기가 강제한다. 기억 종류별 폴더와 덧붙이기만 하는 기록의 검사도 패턴에 없는 장치다.
  - 피할 것: 원자료 하나가 문서 여러 개를 연쇄로 고치는 방식은 리뷰하기 어렵다. ProjInit은 지금처럼 정본 문서 하나만 고치고 나머지는 링크로 잇는 편이 낫다.

## 3. Serena 메모리

[Serena](https://github.com/oraios/serena)는 언어 서버 기반의 의미 단위 코드 검색·편집 도구를 MCP로 주는 도구 모음이고, 그 안에 일부러 작게 만든 메모리 기능이 있다. 설계 근거가 [Memories & Onboarding 문서](https://github.com/oraios/serena/blob/main/docs/02-usage/045_memories.md)에 명시되어 있어 ProjInit의 선택과 직접 비교된다.

- 형태: Python 패키지와 MCP 서버. 메모리는 프로젝트의 `.serena/memories/`(프로젝트 기억, 코드와 함께 커밋)와 `~/.serena/memories/global/`(모든 프로젝트 공통)의 마크다운 파일이다([문서](https://github.com/oraios/serena/blob/main/docs/02-usage/045_memories.md)).
- 맥락 공급: 프로젝트를 켜면 기억의 이름 목록만 준다. 내용은 에이전트가 이름을 보고 골라 읽는다. 입구 기억(`mem:core`)이 주제별 기억을 가리키고, 기억끼리 `` `mem:이름` `` 표기로 참조한다. 하네스가 내용을 대신 넣지 않는다("deliberate reads"를 triggers보다 선호)([문서](https://github.com/oraios/serena/blob/main/docs/02-usage/045_memories.md)).
- 강제: 설정의 정규식으로 기억 일부를 읽기 전용으로 두거나 숨긴다(`read_only_memory_patterns`, `ignored_memory_patterns`). `serena memories check`가 가리키는 대상이 없는 `mem:` 참조를 보고하고 비슷한 이름을 후보로 낸다. 이 검사는 사람이 부르는 CLI이고 MCP 도구에는 없다(같은 문서).
- 명세·추적: 해당 없음. 기억과 코드의 연결 검사는 없다.
- 작업 관리: 해당 없음.
- 기억: 파일 이름의 `/`로 주제 폴더를 만든다. 이름을 바꾸면 모든 `mem:` 참조를 함께 고친다. 대체나 이력 표시 규칙은 없고, 덧붙임·갱신 기준은 `memory_maintenance` 기억에 문장으로 둔다. 보관할 기억은 `_archive/` 같은 폴더로 옮기고 숨긴다(같은 문서).
- 검색: 의도적으로 하지 않는다. 문서는 "잘 짜인 참조가 있으면 검색은 필요 없고, 어떤 검색이든 거짓 양성과 거짓 음성을 낸다"며 이름 기반 참조를 우선하고, 보조로 정규식·grep을 둔다. 같은 이유로 DB 기반 메모리, `AGENTS.md` 같은 단일 파일 규약, hook 주입 메모리를 배제했다고 밝힌다(같은 문서).
- 자기개선: 확인 못 함. 기억을 언제 고칠지는 사용자가 지시하라고 한다.
- 멀티에이전트: 확인 못 함.
- 초기화·갱신: 프로젝트에 기억이 없으면 온보딩을 돌려 구조, 빌드, 테스트를 읽고 기억으로 쓴다. 쓰기 전에 패키지 템플릿에서 `memory_maintenance` 기억(문체, 참조 규약, 덧붙임·갱신 기준, 이름 바꾸기·지우기·나누기)을 프로젝트에 깔고, 이미 있으면 덮어쓰지 않는다. 템플릿을 다시 받으려면 지우고 다시 온보딩한다(같은 문서).
- 에이전트 지원: MCP를 쓰는 모든 클라이언트(Claude Code, Codex, Cursor 등)([README](https://github.com/oraios/serena)).
- 비용: Python과 언어 서버. 메모리 자체는 추가 의존성과 유료 API가 없다. 온보딩은 맥락 창을 많이 채워 끝나면 새 대화로 넘어가라고 한다(같은 문서).
- 상태: GPL-3.0-or-later(애플리케이션), MIT(SolidLSP 구성요소)([LICENSE](https://github.com/oraios/serena/blob/main/LICENSE)), 별 32,293, v2.1.0 2026-10-19, 마지막 push 2026-12-14.
- ProjInit에 주는 시사점:
  - 가져올 것: 기억 참조의 무결성 검사와, 이름을 바꿀 때 참조를 함께 고치는 도구. ProjInit의 링크 검사가 이미 비슷하지만 문서를 옮길 때 링크를 함께 고치는 명령은 `upgrade` 밖에는 없다.
  - 가져올 것: 메모리 관리 규칙을 프로젝트 안 문서로 깔고 사용자가 고칠 수 있게 하되 덮어쓰지 않는 방식. ProjInit의 공통 규칙은 템플릿에서만 고치므로, 프로젝트별로 바꿔도 되는 기억 규칙과 바꾸면 안 되는 규칙의 경계를 정할 근거가 된다.
  - ProjInit이 이미 나은 것: 기억 종류의 구분, 덧붙이기만 하는 기록의 검사, 대체 이력. Serena는 이 셋이 없다.
  - 생각할 것: Serena는 검색을 빼고 참조만 믿는다. ProjInit은 인덱스와 `memory search`를 함께 둔다. 사건·결정이 수백 개로 늘면 참조만으로는 찾기 어렵다(추정). 두 방식을 함께 쓰는 지금 선택이 맞아 보인다.

## 4. claude-mem

[claude-mem](https://github.com/thedotmack/claude-mem)은 이 범주에서 가장 많이 쓰이는 Claude Code 메모리 플러그인이다. 사람이 적는 문서가 아니라 hook이 모든 활동을 잡고 두 번째 에이전트가 요약하는 자동 방식이라 ProjInit과 반대편에 있다.

- 형태: Claude Code 플러그인 + 로컬 HTTP 워커(Bun) + SQLite. `npx claude-mem install`이나 플러그인 마켓으로 깐다. 웹 화면(My Work, 메모리 뷰어)이 있다([README](https://github.com/thedotmack/claude-mem)).
- 맥락 공급: 세션을 시작할 때 이 프로젝트의 관찰 기록 색인을 짧게 넣고, 자세한 내용은 필요할 때 연다. 검색은 `search`(결과당 약 50~100 토큰의 색인) → `timeline`(앞뒤 맥락) → `get_observations`(결과당 약 500~1,000 토큰의 전문) 세 단계다. README는 이 비율이 측정한 회수율이나 전체 절감이 아니라고 스스로 밝힌다([README](https://github.com/thedotmack/claude-mem#mcp-search-tools)).
- 강제: Claude Code의 Setup, SessionStart, UserPromptSubmit, PreToolUse, PostToolUse, Stop, SubagentStop, SessionEnd hook으로 기록한다. 규칙 강제 장치는 아니다([README](https://github.com/thedotmack/claude-mem#how-it-fits-together)).
- 명세·추적: 해당 없음. 관찰마다 ID가 있어 인용할 수 있다.
- 작업 관리: My Work 화면이 요청을 "사용자 차례, 진행 중, 쉼, 완료"로 나누고 초점 영역으로 묶는다(README).
- 기억: SQLite의 세션·관찰·요약, FTS5 전문 검색과 선택적인 로컬 임베딩 색인([README](https://github.com/thedotmack/claude-mem#how-it-fits-together), [Architecture](https://docs.claude-mem.ai/architecture/overview)). 오래되거나 어긋난 관찰을 대체·삭제·감쇠하는 방식은 문서에서 확인 못 함. `<private>` 블록은 저장 전에 지운다.
- 자기개선: "My Rules"가 일하는 방식에서 규칙을 제안하고, 사용자가 승인한 것만 `MY-RULES.md`에 넣어 에이전트가 따르게 한다(README).
- 멀티에이전트: 선택적인 팀 공유 공간(TeamBrain, 유료 서비스)(README).
- 초기화·갱신: 설치 뒤 두 번째 세션부터 기억이 들어간다. `/learn-codebase`로 저장소를 미리 읽힐 수 있다(약 5분)(README).
- 에이전트 지원: Claude Code, Codex, Cursor, OpenCode 등 15개 이상. 일부(Copilot CLI, Goose 등)는 검색만 된다. 에이전트마다 hook 어댑터를 둔다(README).
- 비용: Node.js, Bun, 상주 워커. 관찰자가 Claude Agent SDK(또는 Gemini, OpenRouter)로 매 도구 호출을 요약하므로 토큰이 계속 든다([Architecture](https://docs.claude-mem.ai/architecture/overview)). 구독으로 내는지 API 키로 내는지는 확인 못 함. 익명 사용 통계가 기본으로 켜져 있고, 클라우드 동기화는 월 12달러다(README).
- 상태: Apache-2.0, 별 123,088, v17.11.0 2026-12-15, 마지막 push 2026-12-16([저장소](https://github.com/thedotmack/claude-mem)). 릴리스가 매우 잦다.
- ProjInit에 주는 시사점:
  - 가져올 것: 검색 결과를 "짧은 색인 → 앞뒤 맥락 → 원문" 단계로 주는 형식. `memory search`가 이미 파일·줄·ID·한 줄을 주므로, 사건 ID 앞뒤를 보여 주는 `--around` 같은 선택지 정도가 남는다.
  - 가져올 것: 경험에서 규칙을 제안하되 사용자가 승인해야 규칙이 되는 고리. ProjInit의 검토 대기 목록에 "규칙 제안" 항목을 두는 것과 같은 모양이다.
  - ProjInit이 이미 나은 것: 기억이 git의 문서라 사람이 리뷰하고 되돌릴 수 있고, 관찰자 LLM 비용과 상주 프로세스가 없다.
  - 피할 것: 모든 도구 호출의 자동 기록. 양은 많지만 결정과 그 근거가 구분되지 않고, 어긋난 관찰을 정리하는 장치가 보이지 않는다.

## 5. Basic Memory

[Basic Memory](https://github.com/basicmachines-co/basic-memory)는 사람과 LLM이 같은 마크다운 파일을 읽고 쓰는 로컬 우선 지식 저장소를 MCP로 준다.

- 형태: Python 패키지(`uv tool install basic-memory`), MCP 서버, CLI, Claude Code 플러그인, 유료 클라우드(월 19~249달러)([README](https://github.com/basicmachines-co/basic-memory)).
- 맥락 공급: Claude Code 플러그인이 세션 시작 요약과 압축 전 체크포인트를 넣는다. 에이전트는 `bm_context`로 링크를 따라 그래프를 건넌다(README).
- 강제: 스키마 추론·검증·비교 도구(`bm_schema_validate` 등), 읽기 전용 모드, `doctor`(파일과 DB의 일치 검사)(README).
- 기억: 파일 하나가 엔티티다. frontmatter, `[분류]`가 붙은 관찰 목록, `관계 [[대상]]` 목록이 문법의 전부다. 파일이 정본이고 SQLite(또는 Postgres) 색인이 따라간다. 사람이 직접 고친 내용도 동기화된다(README). 대체·이력 규칙은 확인 못 함.
- 검색: 전문 검색 + FastEmbed 임베딩 하이브리드, 선택적 재순위(README).
- 에이전트 지원: Claude Desktop, Claude Code, Codex, Cursor, VS Code, ChatGPT, Obsidian(README).
- 비용: Python, 로컬 임베딩 모델 다운로드. 유료 API는 없어도 된다. 하루마다 자동 갱신이 기본으로 켜진다(README).
- 상태: AGPL-3.0, 별 4,970, v1.1.0 2026-12-06([저장소](https://github.com/basicmachines-co/basic-memory)).
- ProjInit에 주는 시사점: 관찰 한 줄에 `[분류]`를 앞에 붙이는 가벼운 문법은 사실·결정 항목의 종류 표시와 같은 생각이다. 파일이 정본이고 색인은 다시 만들 수 있다는 원칙은 ProjInit과 같다. 임베딩 검색은 ProjInit의 "돈과 무거운 의존성을 피한다" 원칙과 맞지 않아 가져오지 않는다.

## 6. Cline Memory Bank

[Cline Memory Bank](https://docs.cline.bot/features/memory-bank)는 기능이 아니라 문서 방법론이다. Cline 규칙 파일(`.clinerules/memory-bank.md`)에 넣는 지시문으로 동작하고, 많은 "메모리 뱅크" 변형의 원형이다.

- 형태: 지시문 문서(규칙 파일)([문서](https://docs.cline.bot/features/memory-bank)).
- 맥락 공급: 매 작업 시작에 `projectbrief.md`, `productContext.md`, `activeContext.md`, `systemPatterns.md`, `techContext.md`, `progress.md`를 모두 읽는다. `projectbrief.md`가 기반이고 나머지가 그 위에 선다(같은 문서).
- 강제: 지시문뿐이다. "update memory bank" 명령이 모든 파일의 전면 검토를 시킨다(같은 문서).
- 작업 관리: `activeContext.md`(지금 초점과 다음 단계)와 `progress.md`(상태, 남은 일, 알려진 문제)(같은 문서).
- 기억: 마크다운 파일 6개를 고쳐 쓴다. 이력·대체 규칙은 없다(같은 문서).
- 검색: 없다. 전부 읽는다.
- 에이전트 지원: Cline. 다른 에이전트용 변형이 많다(추정).
- 비용: 의존성 없음. 매 작업마다 파일 전부를 읽는 토큰이 든다.
- 상태: Cline 저장소 Apache-2.0, 별 72,203, v4.1.28 2026-11-26([저장소](https://github.com/cline/cline)). Memory Bank 문서에 중단 표시는 없다.
- ProjInit에 주는 시사점: 제품 맥락·구조·진행을 문서로 나누는 생각은 ProjInit의 semantic·prospective 문서와 같다. ProjInit은 다 읽지 않고 인덱스로 필요한 것만 읽고, 진행 상태를 덮어쓰지 않고 기록으로 남기므로 이미 한 단계 더 나아갔다. 전부 읽기는 프로젝트가 커지면 깨지는 방식이라 피한다.

## 7. Letta Code(MemGPT)와 MemFS

Letta(옛 MemGPT)는 기억을 스스로 고치는 상태형 에이전트의 원조다. 지금 소스는 [letta-ai/letta-code](https://github.com/letta-ai/letta-code)에 있고 옛 [letta](https://github.com/letta-ai/letta) 저장소는 안내만 남았다. 메모리 블록을 git 저장소의 마크다운 파일로 두는 [MemFS](https://docs.letta.com/letta-code/memfs)가 ProjInit과 가깝다.

- 형태: 에이전트 하네스(npm, uv, pipx). 기본 백엔드는 Letta 클라우드이고 로컬도 고를 수 있다([README](https://github.com/letta-ai/letta-code)).
- 맥락 공급: 기억 루트의 파일은 매 턴 시스템 프롬프트에 들어가고, 자기 `MEMORY.md` 인덱스가 있는 하위 폴더는 필요할 때만 읽는다([MemFS](https://docs.letta.com/letta-code/memfs)).
- 기억: 기억 하나가 frontmatter가 있는 마크다운 파일이다. 고칠 때마다 git에 커밋한다. 충돌 해결 방법은 문서에서 확인 못 함([MemFS](https://docs.letta.com/letta-code/memfs)).
- 검색: 기본은 일반 파일 검색 도구다. 선택 기능(MemFS Search mod)이 의존성 없는 키워드 검색을 주고, 뜻 검색은 QMD를 써야 한다([MemFS](https://docs.letta.com/letta-code/memfs)).
- 자기개선: 에이전트가 메모리 블록, skill, 프롬프트, 하네스까지 스스로 고친다. `/sleeptime`으로 주기적 "꿈꾸기"를, `/doctor`로 행동 진단을 한다([README](https://github.com/letta-ai/letta-code)). 고친 내용을 무엇이 검증하는지는 확인 못 함.
- 멀티에이전트: 꿈꾸기·메모리 진단 서브에이전트가 git worktree에서 메인 에이전트를 막지 않고 기억을 고친다([MemFS](https://docs.letta.com/letta-code/memfs)).
- 에이전트 지원: 자기 하네스. 다른 코딩 에이전트에 붙는 방식이 아니다. 모델은 여러 공급자를 고른다(README).
- 비용: 자기 API 키나 Letta 계정. 꿈꾸기는 백그라운드 토큰을 쓴다(추정).
- 상태: Apache-2.0, 별 4,016(letta-code), 옛 letta 저장소 별 25,746, v0.34.103 2026-12-16([저장소](https://github.com/letta-ai/letta-code)).
- ProjInit에 주는 시사점: "늘 읽는 기억과 인덱스로 필요할 때 읽는 기억"의 두 층, 기억 변경을 git 커밋으로 남기는 방식은 ProjInit과 같은 결론이다. 배경 서브에이전트가 worktree에서 기억을 정리하는 방식은 ProjInit 리드·작업자 팀에서 "기억 정리 작업자"로 빌릴 수 있지만, 사람이 검토하지 않는 자기 수정은 피한다.

## 8. mem0

[mem0](https://github.com/mem0ai/mem0)는 에이전트와 앱에 붙이는 메모리 계층이다. ProjInit이 처음 계획했다가 바꾼 대상이다.

- 형태: Python·TS 라이브러리, CLI, 관리형 플랫폼. 코딩 에이전트용 skill도 준다([README](https://github.com/mem0ai/mem0)).
- 기억: LLM이 대화에서 사실을 뽑아 저장한다. 2026년 4월 새 알고리즘은 한 번의 LLM 호출로 덧붙이기만 하고(UPDATE·DELETE 없음, 덮어쓰지 않음) 시간을 고려해 지금 상태에 맞는 날짜의 기억을 올린다(README).
- 검색: 벡터, BM25, 엔티티 일치를 함께 점수 매겨 합친다(README).
- 비용: LLM이 있어야 동작하고 기본은 OpenAI 모델이다. 벡터 저장소가 필요하다. 벤치마크 수치는 관리형 플랫폼 기준이라 오픈소스는 같지 않다고 밝힌다(README).
- 상태: Apache-2.0, 별 70,575, Python v2.2.1 2026-09-25, 마지막 push 2026-12-16([저장소](https://github.com/mem0ai/mem0)).
- ProjInit에 주는 시사점: 큰 메모리 프레임워크도 "고쳐 쓰지 않고 덧붙이며, 지금 참인 것은 시간으로 가린다"로 옮겨 왔다. ProjInit의 덧붙이기만 하는 기록과 대체 항목이 같은 방향임을 뒷받침한다. LLM 추출과 벡터 저장소는 비용 원칙에 맞지 않는다.

## 9. Graphiti(Zep)

[Graphiti](https://github.com/getzep/graphiti)는 사실에 유효 기간을 두는 시간 지식 그래프 프레임워크다. 상용 Zep의 오픈소스 핵심이다.

- 기억: 엔티티, 유효 기간이 있는 사실(관계), 사실을 만든 원자료(에피소드)의 그래프다. 정보가 바뀌면 옛 사실을 지우지 않고 무효로 표시해, 지금 참인 것과 과거 어느 때 참이던 것을 모두 묻는다. 모든 사실이 에피소드로 거슬러 간다([README](https://github.com/getzep/graphiti)).
- 검색: 임베딩, BM25, 그래프 탐색의 하이브리드(README).
- 비용: 그래프 DB(Neo4j, FalkorDB 등), LLM, 임베더를 사용자가 마련한다(README).
- 상태: Apache-2.0, 별 33,601, mcp-v1.1.5 2026-11-24([저장소](https://github.com/getzep/graphiti)). 논문은 [arXiv 2501.13956](https://arxiv.org/abs/2501.13956).
- ProjInit에 주는 시사점: "유효 기간 + 원자료 추적"은 사실·결정 항목의 등록일·대체됨·근거와 같은 구조다. ProjInit은 이를 그래프 DB 없이 문서와 검사기로 한다. 빌릴 만한 것은 "언제부터 언제까지 참이었나"를 묻는 질의, 곧 `memory search --all`의 결과에 대체 시점을 함께 보이는 정도다.

## 10. cognee

[cognee](https://github.com/topoteretes/cognee)는 문서·대화·코드를 지식 그래프와 벡터로 바꾸는 에이전트 메모리 SDK다.

- 형태: Python 라이브러리와 CLI. `remember`, `recall`, `forget`, `improve` 네 연산이다([README](https://github.com/topoteretes/cognee)).
- 기억: 세션 기억(빠른 캐시)과 영구 그래프. 세션의 교훈을 다른 세션이 찾는 지식으로 증류한다고 한다(README).
- 비용: 기본은 OpenAI LLM API 키. 키 없이 CPU용 작은 모델로도 돈다(README).
- 상태: Apache-2.0, 별 34,039, v1.6.14 2026-12-16([저장소](https://github.com/topoteretes/cognee)).
- ProjInit에 주는 시사점: "결정을 그 논의와 구현에 잇는다"는 목표는 ProjInit의 사건 ID와 `@doc:` 포인터가 문서로 이미 한다. 그래프 생성에 LLM을 쓰는 방식은 가져오지 않는다.

## 11. DeepWiki-Open

[DeepWiki-Open](https://github.com/AsyncFuncAI/deepwiki-open)은 Cognition의 상용 DeepWiki를 따라 만든 코드베이스 위키 생성기다.

- 형태: 웹 앱. Docker, Helm 차트로 띄운다. 2.0은 이름을 Grok-Wiki로 바꿨다([README](https://github.com/AsyncFuncAI/deepwiki-open)).
- 맥락 공급: 저장소 구조를 분석해 문서, 다이어그램, 코드 둘러보기(codemap)를 만든다(README).
- 명세·추적: 코드에서 문서를 만들 뿐, 코드가 바뀌었을 때 어긋남을 찾는 장치는 확인 못 함.
- 비용: Google, OpenAI 등 LLM API 키가 필요하다(README의 Helm 예시).
- 상태: MIT, 별 18,621, 릴리스 없음, 마지막 커밋 2026-11-26([저장소](https://github.com/AsyncFuncAI/deepwiki-open)).
- ProjInit에 주는 시사점: 생성한 위키는 코드의 스냅샷이라 곧 낡는다. ProjInit은 설계 문서를 정본으로 두고 코드가 `@doc:` 포인터로 문서를 가리키게 하므로 방향이 반대이고, 그쪽이 낡음을 검사할 수 있다. 기존 프로젝트에 ProjInit을 적용할 때 초기 설계 문서 초안을 만드는 데에만 이런 생성을 쓸 만하다(추정).

## 12. 범주 요약

### 12.1 패턴

- 두 갈래로 나뉜다. 하나는 마크다운 파일이 정본인 쪽(LLM 위키, Serena, Basic Memory, Cline Memory Bank, Letta MemFS)이고, 다른 하나는 DB·그래프가 정본이고 LLM이 추출하는 쪽(mem0, Graphiti, cognee, claude-mem)이다. 코딩 에이전트용 도구는 2026년에 파일 쪽으로 모였다. Letta도 메모리 블록을 git의 마크다운으로 옮겼다.
- 맥락은 "늘 읽는 작은 입구 + 필요할 때 여는 나머지"로 준다. 위키의 `index.md`, Serena의 이름 목록과 `mem:core`, Letta의 루트 파일과 `MEMORY.md`, claude-mem의 색인 → 원문 단계가 모두 같다.
- 바뀐 사실은 지우지 않는다. 위키의 `Outdated`·`Disputed`, Graphiti의 유효 기간과 무효 표시, mem0의 덧붙이기만 하는 추출이 그렇다.
- 검색을 줄이는 쪽이 늘었다. Serena는 참조로 대신하고, karpathy-llm-wiki는 회수율이 떨어질 때까지 grep으로 버틴다. 뜻 검색이 필요하면 QMD 같은 로컬 도구를 붙인다.

### 12.2 가장 강한 아이디어

- karpathy-llm-wiki의 근거 검사: 위키의 숫자·날짜·인용이 연결된 원자료에 글자 그대로 있는지를 스크립트가 grep한다. LLM 없이 사실의 근거를 기계적으로 확인한다.
- LLM 위키의 lint 항목: 모순, 상태 표시 없이 남은 옛 주장, 고아 문서, 빠진 교차 참조, 채울 공백.
- Serena의 참조 무결성 검사와 이름 바꾸기 시 참조 자동 수정, 덮어쓰지 않는 메모리 관리 규칙 문서.
- Graphiti의 "지금 참인 것과 그때 참이던 것"을 함께 묻는 시간 모델.
- claude-mem의 승인해야만 규칙이 되는 규칙 제안.

### 12.3 풀리지 않은 문제

- 모순 찾기는 어느 프로젝트도 기계적으로 하지 못한다. 모두 LLM의 lint나 추출에 맡긴다.
- 기억과 코드의 어긋남(설계 문서는 그대로인데 코드가 바뀐 것)을 찾는 기억 도구는 없다. 코드베이스 위키는 다시 만들 뿐이다.
- 검색 품질을 측정하는 프로젝트가 드물다. claude-mem은 절감 비율이 측정값이 아니라고 밝히고, karpathy-llm-wiki도 "회수율이 떨어지면"을 말하지만 측정 방법은 없다.
- 자동 기록(claude-mem)은 양이 많고 정리가 없고, 수동 기록(Memory Bank, Serena)은 에이전트가 갱신을 잊는다.

### 12.4 ProjInit v1.0에 주는 시사점

1. 지금의 기억 설계(git의 마크다운이 정본, 다시 만들 수 있는 색인, 덧붙이기와 대체, 임베딩 없음)는 2026년의 흐름과 맞다. v1.0에서 바꿀 이유가 없고, 원칙으로 못 박을 만하다. 뜻 검색이 필요해지면 QMD 같은 로컬 도구를 선택 기능으로 붙이는 길만 열어 둔다.
2. semantic 문서의 lint를 더한다. LLM 위키의 lint 항목 가운데 기계로 되는 것(대체된 결정을 아직 인용하는 문서, 근거 문자열이 근거 문서에 있는지)은 검사기로, 되지 않는 것(설계 문서끼리의 모순)은 정기 점검 skill로 둔다.
3. 검색은 단계형 결과와 "없다고 말하는 규칙"을 다듬는다. 인덱스와 `memory search`가 모두 비어야 "없다"고 말하고 찾은 검색어를 밝히게 `recall` skill에 적는다. 사건 앞뒤를 보는 선택지를 검토한다.
4. 회수율을 재는 작은 평가를 둔다. 실제 질문과 정답 위치 몇십 개로 `memory search`를 재면, 검색 도구를 바꿀지 판단할 근거가 생긴다. 이 범주에서 아무도 하지 않는 일이라 차별점도 된다.
5. 경험에서 규칙으로 가는 고리는 "제안 → 사용자 승인"으로만 연다(claude-mem의 My Rules). 자기 수정하는 기억(Letta의 꿈꾸기)은 검토 대기 목록을 거치게 하고, 직접 고치게 하지 않는다.
