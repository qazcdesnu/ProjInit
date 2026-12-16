# 조사: 명세·방법론 프레임워크

이 문서는 [v1.0 비전 조사](../Survey.md)의 범주 "명세·방법론 프레임워크"에 속한 오픈소스를 [비교 축](../Survey.md#3-비교-축)으로 정리한다. 전체 문서 목록은 [문서 인덱스](../../../index.md)에서 확인한다.

조사한 날은 2026-12-16이다. 별 수와 날짜는 GitHub API와 저장소 페이지에서 그날 읽은 값이고, 규모를 가늠하는 데만 쓴다. 출처에서 확인하지 못한 것은 `추정`이라고 적는다.

## 1. 한눈에 보기

| 프로젝트 | 형태 | 한 줄 소개 | 상태 | 깊게 봄 |
| --- | --- | --- | --- | --- |
| GitHub Spec Kit | Python CLI(`specify`, uv) + 에이전트별 명령·skill 템플릿 | 헌법 → 명세 → 계획 → 작업 → 구현 → 수렴 검사로 가는 명세 주도 개발 도구 모음 | MIT, 약 15.6만 별, v1.5.1(2026-12-15) | 예 |
| OpenSpec | Node CLI(`openspec`) + skill | 살아 있는 명세(`openspec/specs/`)에 변경 제안의 델타를 쌓고 보관 때 병합하는 명세 주도 개발 | MIT, 약 7.7만 별, v2.4.1(2026-12-12) | 예 |
| GSD(get-shit-done → GSD Core) | Node 설치기 + 명령·에이전트·hook 묶음 | 마일스톤·단계 루프와 새 맥락 하위 에이전트로 "맥락 부패"를 막는 메타 프롬프트 체계 | MIT, 원 저장소 약 6.4만 별(2026-06-26 보관), GSD Core 약 1.2만 별, v1.25.0(12월 12일) | 예 |
| BMAD Method | Node 설치기 + skill·에이전트 페르소나 묶음 | 분석가·PM·설계자·PO·개발자 페르소나와 티켓 트리로 굴리는 애자일식 AI 개발 방법론 | MIT(상표 별도), 약 5.7만 별, v7.2.1(2026-12-07) | 아니오 |
| cc-sdd | Node 설치기(`npx cc-sdd`) + skill | Kiro식 요구사항·설계·작업 명세를 여러 에이전트에 skill로 까는 도구 | MIT, 약 3.8천 별, v3.1.0(2026-09-23) | 아니오 |
| Agent OS | 셸 설치 스크립트 + 슬래시 명령 + 표준 문서 | 코드베이스에서 코딩 표준을 뽑아 문서화하고 필요할 때 주입하는 체계 | MIT, 약 5.7천 별, v3.0.0(2026-01-20), 마지막 push 2026-10-07 | 아니오 |
| Task Master | Node CLI + MCP 서버 | PRD를 의존성 있는 작업 목록(`tasks.json`)으로 쪼개고 다음 작업을 고르는 작업 관리기 | MIT + Commons Clause, 약 2.9만 별, `task-master-ai@0.43.1`(2026-03-31) | 아니오 |
| SuperClaude Framework | Python 설치기(pipx) + 명령·페르소나·MCP 묶음 | Claude Code에 `/sc:*` 명령 30개, 에이전트 20개, 행동 모드 7개를 더하는 설정 묶음 | MIT, 약 2.4만 별, v4.3.1(2026-11-27) | 아니오 |
| Kiro(상용, 참고) | 상용 IDE·CLI | steering 문서와 요구사항·설계·작업 명세를 IDE에 내장한 상용 제품. 비교용으로만 본다 | 상용, 소스 비공개 | 아니오 |

## 2. GitHub Spec Kit

GitHub이 만든 명세 주도 개발(SDD) 도구 모음이다. `uv tool install specify-cli`로 CLI를 깔고 `specify init`으로 프로젝트에 에이전트별 명령·skill과 `.specify/` 폴더를 만든다. 이후 작업은 에이전트 안에서 `/speckit-*` 명령으로 진행한다. 2026년 들어 버그 수정·아이디어 평가 확장, 프리셋, 워크플로, 번들, 카탈로그까지 갖춘 플랫폼으로 커졌다([README](https://github.com/github/spec-kit), [문서](https://github.github.io/spec-kit/)).

- 형태: Python 3.11+ CLI와 Markdown 명령 템플릿이다. Bash·PowerShell 스크립트를 함께 깐다([README](https://github.com/github/spec-kit)).
- 맥락 공급: 프로젝트마다 한 번 쓰는 헌법(`.specify/memory/constitution.md`)이 원칙의 정본이다. `plan`, `tasks`, `analyze`는 실행할 때 헌법을 읽는다. 현재 작업 중인 기능은 `.specify/feature.json`에 기록한다([업그레이드 안내](https://github.github.io/spec-kit/upgrade.html), [빠른 시작](https://github.github.io/spec-kit/quickstart.html)).
- 명세·추적: 기능마다 `spec.md` → `plan.md`(와 설계 산출물) → `tasks.md`를 만든다. 흐름은 다음과 같다([SDD 참조](https://github.github.io/spec-kit/reference/agentic-sdd.html)).
  1. `/speckit.constitution`: 원칙을 쓰고, 바뀌면 Sync Impact Report를 낸다.
  2. `/speckit.specify`: 무엇을 왜 만드는지 쓴다. `checklists/requirements.md` 품질 체크리스트를 만든다.
  3. `/speckit.clarify`: 모호한 곳에 질문을 최대 5개 하고 답을 `spec.md`에 적는다.
  4. `/speckit.plan`: 기술 스택과 제약으로 설계 산출물을 만든다.
  5. `/speckit.checklist`: 요구사항의 완전성·명료성을 검사하는 "요구사항의 단위 테스트"를 만든다.
  6. `/speckit.tasks`: 사용자 스토리 단위 단계와 병렬 표시가 붙은 `tasks.md`를 만든다.
  7. `/speckit.analyze`: `spec.md`·`plan.md`·`tasks.md` 사이의 충돌·빈틈을 읽기 전용으로 보고한다.
  8. `/speckit.implement`: 체크리스트에 미완 항목이 있으면 묻고 나서 작업을 의존 순서대로 실행한다.
  9. `/speckit.converge`: 명세·계획·작업과 코드를 비교해 빈틈을 `tasks.md` 끝의 Convergence 절에 작업으로 덧붙인다(추가만 한다). 빈틈이 없으면 "Converged"를 보고한다. `implement`와 `converge`를 수렴할 때까지 반복한다.
- 명세·추적의 한계: 문서와 코드를 잇는 것은 LLM이 읽고 판단하는 `analyze`·`converge`뿐이다. 코드 심볼 단위의 링크나 결정적 검사기는 확인 못 함([SDD 참조](https://github.github.io/spec-kit/reference/agentic-sdd.html)).
- 강제: 확장의 `before_<명령>`·`after_<명령>` hook과 에이전트 수명 주기 이벤트(세션 시작, 도구 사용 때 스크립트 실행)가 있다. 그러나 문서는 핵심 명령이나 에이전트 행동을 결정적으로 막는 장치를 설명하지 않고, 확장 끄기도 "실행 차단 장치가 아니"라고 적는다([확장 개요](https://github.github.io/spec-kit/extensions/overview.html)). 프리셋은 조직 표준을 템플릿에 넣는 방식이다([README](https://github.com/github/spec-kit)).
- 작업 관리: 기능 단위 폴더가 작업 단위다. 번호 붙은 기능 브랜치(`001-feature-name`)는 선택 git 확장이 만든다([빠른 시작](https://github.github.io/spec-kit/quickstart.html)). 진행 기록과 결정 기록은 `tasks.md` 체크박스와 명세 안의 답변이 전부다.
- 기억: 헌법과 기능별 명세 폴더가 기억이다. 별도의 사건 기록이나 검색 기능은 확인 못 함.
- 자기개선: 확인 못 함. 헌법은 사람이 고친다.
- 멀티에이전트: 하위 에이전트 역할 분담은 확인 못 함. `tasks.md`의 병렬 표시는 실행 순서 정보다.
- 초기화·갱신: 가장 정교한 축이다. `specify self upgrade`로 CLI를 올리고, `specify integration status`로 수정·누락된 관리 파일을 보고, `specify integration upgrade <key>`로 프로젝트를 올린다. `.specify/integration.json`이 관리 파일 사본을 기록해, 사용자가 고친 관리 파일이 있으면 `--force` 없이는 멈춘다. `specs/`, 소스, 헌법은 건드리지 않는다([업그레이드 안내](https://github.github.io/spec-kit/upgrade.html)). 2026-11부터 생성하는 skill마다 버전을 찍는다([README](https://github.com/github/spec-kit)).
- 에이전트 지원: Claude Code, Codex CLI, Gemini CLI, Cursor, Copilot, Kiro CLI 등 40개가 넘는 통합 키를 지원한다. 한 프로젝트에 여러 통합을 깔고 `specify integration use/switch`로 기본을 바꾼다. 팀은 `--integration none`으로 에이전트 중립 상태를 커밋하라고 권한다([통합 목록](https://github.github.io/spec-kit/integrations/index.html)).
- 비용: Python·uv가 필요하다. 기능 하나에 명령 6~9단계를 거치므로 작은 변경에는 무겁다(추정). 별도 유료 API는 없다.
- 상태: MIT, 약 155,800 별, v1.5.1(2026-12-15), 마지막 push 2026-12-15([GitHub API](https://api.github.com/repos/github/spec-kit), [릴리스](https://github.com/github/spec-kit/releases)).
- ProjInit에 주는 시사점:
  - 가져올 것: 관리 파일의 사본(또는 해시)을 기록해 두고 `upgrade` 때 "사용자가 고친 관리 파일"을 감지해 멈추는 방식. ProjInit `upgrade`의 덮어쓰기 판단을 같은 원리로 단단하게 할 수 있다.
  - 가져올 것: `converge`처럼 "명세와 코드의 빈틈을 작업으로만 덧붙이고 코드는 건드리지 않는" 검토 단계. ProjInit의 평가자 역할이나 완료 전 검증에 같은 계약(추가만, 판정은 Converged/작업 추가)을 줄 수 있다.
  - 가져올 것: `--integration none` 같은 에이전트 중립 커밋과 통합별 설치·전환 명령. Claude Code와 Codex를 함께 지원하는 ProjInit에 맞는 모델이다.
  - ProjInit이 앞선 것: 문서↔코드 심볼 양방향 포인터와 결정적 검사기, git hook·CI 강제, 추가만 하는 작업 기록. Spec Kit은 이 부분을 LLM 판단에 맡긴다.
  - 피할 것: 기능마다 단계가 많은 의식. 작은 일에 바로 가는 길(BMAD의 Fast Lane 같은)을 함께 두어야 한다.

## 3. OpenSpec

Fission AI가 만든 명세 주도 개발 도구다. 현재 동작을 적은 살아 있는 명세(`openspec/specs/`)와, 그 명세를 바꾸는 변경 제안(`openspec/changes/<이름>/`)을 나누는 것이 핵심이다. 변경이 끝나면 보관(archive)하면서 델타를 본 명세에 병합한다. "유동적이고 엄격하지 않음"을 원칙으로 내세운다([README](https://github.com/Fission-AI/OpenSpec), [개념](https://github.com/Fission-AI/OpenSpec/blob/main/docs/concepts.md)).

- 형태: Node.js 22.20+ CLI(`npm install -g @fission-ai/openspec`, Homebrew, 설치 스크립트)와 에이전트용 skill이다([README](https://github.com/Fission-AI/OpenSpec)).
- 맥락 공급: `openspec init`이 도구별 skill을 깔고, `openspec instructions`가 다음 산출물을 쓰는 데 필요한 지시를 JSON으로 돌려준다. 에이전트가 CLI에 물어 맥락을 받는 구조다([CLI](https://github.com/Fission-AI/OpenSpec/blob/main/docs/cli.md)).
- 명세·추적: 흐름은 다음과 같다([README](https://github.com/Fission-AI/OpenSpec), [CLI](https://github.com/Fission-AI/OpenSpec/blob/main/docs/cli.md)).
  1. `/openspec-explore`: 코드를 읽으며 계획을 다듬는다(약속 없음).
  2. `/openspec-propose <이름>`: 변경 폴더에 `proposal.md`(왜·무엇), `specs/`(델타), `design.md`, `tasks.md`를 만든다.
  3. `/openspec-apply-change`: 작업을 구현한다.
  4. `/openspec-archive-change` 또는 `openspec archive`: 변경을 검증하고 델타를 본 명세에 병합한 뒤 `changes/archive/YYYY-MM-DD-<이름>/`으로 옮긴다.
  - 델타는 `## ADDED Requirements`, `## MODIFIED Requirements`, `## REMOVED Requirements` 절과 `### Requirement:`, `#### Scenario:`(WHEN/THEN) 형식으로 쓴다([개념](https://github.com/Fission-AI/OpenSpec/blob/main/docs/concepts.md)).
  - 산출물 사이의 의존은 `schema.yaml`로 정의하고 팀이 스키마를 포크해 바꿀 수 있다([개념](https://github.com/Fission-AI/OpenSpec/blob/main/docs/concepts.md)).
  - 명세와 코드의 연결이나 어긋남 검사는 문서에 없다. 선택 명령 `verify`가 구현이 명세에 맞는지 LLM으로 본다([개념](https://github.com/Fission-AI/OpenSpec/blob/main/docs/concepts.md)).
- 강제: `openspec validate --strict`가 명세·변경의 구조를 결정적으로 검사하고, `--archived`는 보관된 변경의 작업이 모두 끝났는지 본다. 대부분 명령이 `--json`을 지원해 CI에 넣을 수 있다. 다만 hook이나 CI 설정을 직접 깔지는 않는다(확인한 범위)([CLI](https://github.com/Fission-AI/OpenSpec/blob/main/docs/cli.md)).
- 작업 관리: 변경 이름이 작업 ID 역할을 한다. 상태는 `openspec status`로 산출물 완성도를 본다. 보관 폴더가 날짜 붙은 완료 기록이 된다([CLI](https://github.com/Fission-AI/OpenSpec/blob/main/docs/cli.md)).
- 기억: 본 명세가 "지금 시스템이 어떻게 동작하는가"의 정본이고, 보관된 변경이 역사다. 별도 검색은 `list`·`show`뿐이다. 베타 기능 "Stores"로 기획을 별도 공유 저장소에 둘 수 있다([README](https://github.com/Fission-AI/OpenSpec), [CLI](https://github.com/Fission-AI/OpenSpec/blob/main/docs/cli.md)).
- 자기개선: 확인 못 함.
- 멀티에이전트: 확인 못 함.
- 초기화·갱신: `openspec update`가 CLI 업그레이드 뒤 지시 파일을 다시 만들고 `--dry-run --json`으로 미리 본다. 1.x(`/opsx:*`)에서 2.0(`/openspec-*`)으로 가는 이전 안내가 따로 있다([CLI](https://github.com/Fission-AI/OpenSpec/blob/main/docs/cli.md), [README](https://github.com/Fission-AI/OpenSpec)).
- 에이전트 지원: skill로 30개 넘는 도구를 지원한다. Codex는 `$openspec-propose`처럼 부른다([README](https://github.com/Fission-AI/OpenSpec)).
- 비용: Node 22 의존. 기본 프로필은 명령 4개라 가볍다. 익명 사용 통계를 기본으로 수집하고 끌 수 있다([README](https://github.com/Fission-AI/OpenSpec)).
- 상태: MIT, 약 77,200 별, v2.4.1(2026-12-12), 마지막 push 2026-12-15([GitHub API](https://api.github.com/repos/Fission-AI/OpenSpec), [릴리스](https://github.com/Fission-AI/OpenSpec/releases)).
- ProjInit에 주는 시사점:
  - 가져올 것: "현재 상태의 정본"과 "진행 중인 변경"을 폴더로 나누고, 완료 때 정본에 병합하는 구조. ProjInit의 semantic(현재 사실)과 episodic(진행·완료 기록)의 분리와 같은 생각이며, 완료 때 사실 문서에 반영하는 절차를 명시적인 병합 단계로 만들 수 있다.
  - 가져올 것: 구조 검사(`validate --strict`)와 모든 조회 명령의 `--json` 출력. ProjInit 검사기와 `memory search`도 기계가 읽는 출력을 두면 hook·CI·에이전트가 쓰기 쉽다.
  - 가져올 것: 에이전트가 CLI에 "다음에 무엇을 쓰라"를 묻는 `instructions` 패턴. 규칙 문서를 모두 읽히는 대신 필요한 부분만 돌려주는 방식으로 맥락을 줄일 수 있다.
  - ProjInit이 앞선 것: 코드 심볼과의 연결, hook·CI 강제, 장기 기억.
  - 피할 것: 기본 수집 통계. ProjInit은 의존성 없는 로컬 도구로 남는 편이 낫다.

## 4. GSD(get-shit-done, 지금은 GSD Core)

TÂCHES가 만든 "메타 프롬프트, 맥락 엔지니어링, 명세 주도 개발" 체계다. 2025~2026년에 Claude Code 사용자 사이에서 빠르게 퍼졌고, 원 저장소 `gsd-build/get-shit-done`은 2026-06-26에 보관되어 개발이 `open-gsd/gsd-core`로 옮겨 갔다([원 저장소](https://github.com/gsd-build/get-shit-done), [GSD Core](https://github.com/open-gsd/gsd-core)). 핵심 문제의식은 맥락 창이 찰수록 품질이 떨어지는 "맥락 부패"이고, 무거운 조사·계획·실행을 새 맥락의 하위 에이전트에서 돌려 주 세션을 가볍게 유지한다([GSD Core README](https://github.com/open-gsd/gsd-core/blob/next/README.md)).

- 형태: Node 설치기(`npx @opengsd/gsd-core@latest`)가 명령(`commands/gsd/*.md`), 워크플로(`gsd-core/workflows/*.md`), 에이전트, hook, CLI 도구(`gsd-tools.cjs`)를 런타임별로 변환해 깐다. 상태는 모두 `.planning/`의 Markdown·JSON이고 DB나 서버는 없다([아키텍처](https://github.com/open-gsd/gsd-core/blob/next/docs/ARCHITECTURE.md)).
- 맥락 공급: 워크플로는 "얇게" 맥락을 싣고 에이전트를 띄우고 결과를 모으는 일만 한다. 단계별 문서가 다음 에이전트의 입력이 된다. `CONTEXT.md`(사용자 선호) → 조사자·계획자·실행자, `RESEARCH.md` → 계획자, `PLAN.md` → 실행자, `SUMMARY.md` → 검증자 식이다([아키텍처](https://github.com/open-gsd/gsd-core/blob/next/docs/ARCHITECTURE.md)).
- 작업 관리: 마일스톤 안에 번호 붙은 단계(phase)가 있고, 단계마다 다음 루프를 돈다([README](https://github.com/open-gsd/gsd-core/blob/next/README.md), [사용자 안내](https://github.com/open-gsd/gsd-core/blob/next/docs/USER-GUIDE.md)).
  1. `/gsd-new-project`: 질문 → 병렬 조사자 4명(STACK, FEATURES, ARCHITECTURE, PITFALLS) → `REQUIREMENTS.md`, `ROADMAP.md`. 기존 코드에는 `/gsd-onboard`.
  2. `/gsd-discuss-phase N`: 구현 결정을 계획 전에 받아 적는다.
  3. `/gsd-plan-phase N`: 조사 → 계획 → 계획 검사자가 최대 3번 검사한다.
  4. `/gsd-execute-phase N`: 계획을 병렬 웨이브로 실행하고 실행자마다 새 맥락에서 작업별 원자 커밋을 만든다.
  5. `/gsd-verify-work N`: 검증자가 `VERIFICATION.md`를, 사용자 수용 테스트가 `UAT.md`를 만든다. 문제는 수정 계획으로 돌린다.
  6. `/gsd-ship N`: PR을 만들고 단계를 보관한다. `/gsd-complete-milestone`이 마일스톤을 태그하고 닫는다. `/gsd-audit-milestone`은 닫기 전에 요구사항 충족을 본다.
  - 끼어드는 일은 소수 번호(3.1), 백로그는 `999.x` 단계로 둔다. `/gsd-quick`은 가벼운 임시 작업이다.
- 기억: `STATE.md`가 결정·막힘·현재 위치를 담는 장기 기억이다. 본문이 정본이고 frontmatter는 쓸 때마다 본문에서 다시 만든다. 필드마다 보존 정책을 두고, 병렬 실행자는 잠금 파일로 쓰기를 직렬화한다. `/gsd-pause-work`와 `/gsd-resume-work`가 세션 사이를 잇는다([아키텍처](https://github.com/open-gsd/gsd-core/blob/next/docs/ARCHITECTURE.md), [사용자 안내](https://github.com/open-gsd/gsd-core/blob/next/docs/USER-GUIDE.md)).
- 강제: hook을 쓴다. 상태줄 hook, 맥락이 찰 때 경고하는 PostToolUse hook(`gsd-context-monitor.js`), SessionStart 업데이트 확인, 읽은 내용의 프롬프트 주입을 막는 hook이 있다. 강제 hook은 충돌 정책(ALLOW/DENY)을 명시하고 권고 hook은 조용히 실패한다. 병렬 웨이브 안에서는 pre-commit을 건너뛰고 웨이브마다 한 번 검사한다([아키텍처](https://github.com/open-gsd/gsd-core/blob/next/docs/ARCHITECTURE.md)). 규칙 준수 자체를 막는 hook(예: 파일 범위 제한)은 확인 못 함.
- 명세·추적: 요구사항 → 로드맵 → 단계 계획 → 요약 → 검증의 문서 사슬이 추적이다. 코드 심볼과의 연결은 없다. "drift gate"가 코드베이스 지도 에이전트를 부른다는 언급만 있다([아키텍처](https://github.com/open-gsd/gsd-core/blob/next/docs/ARCHITECTURE.md)).
- 자기개선: 확인 못 함.
- 멀티에이전트: 에이전트 33개(조사자, 로드맵 작성자, 계획자, 계획 검사자, 실행자, 검증자, 코드 검토자 등). 각 에이전트 frontmatter에 도구와 모델이 있고 `resolve-model`이 opus·sonnet·haiku를 고른다. 실행은 웨이브 단위 병렬이다([아키텍처](https://github.com/open-gsd/gsd-core/blob/next/docs/ARCHITECTURE.md)).
- 긴 자율 실행: `--chain`(논의·계획·실행 연속), `/gsd-progress --next`(다음 단계 자동), yolo 모드, v1.25.0의 autopause(맥락 임계에서 멈추고 인계 문서로 재개)가 있다([사용자 안내](https://github.com/open-gsd/gsd-core/blob/next/docs/USER-GUIDE.md), [릴리스](https://github.com/open-gsd/gsd-core/releases)).
- 초기화·갱신: 설치기가 `gsd-file-manifest.json`에 관리 파일의 SHA-256을 기록한다. 업데이트 때 버전 붙은 이전(migration)을 먼저 돌리고, 이전마다 디스크를 건드리지 않는 `plan` 단계가 있어 미리보기와 실제 적용이 같은 계획을 쓴다. 사용자가 고친 관리 파일은 백업·병합하고(`gsd-local-patches/`, `/gsd-update --reapply`), 모르는 파일은 증거 없이 지우지 않으며, 설정 파일은 자기 몫만 고친다. 적용한 이전은 `gsd-install-state.json`에 남는다([설치기 이전](https://github.com/open-gsd/gsd-core/blob/next/docs/installer-migrations.md), [아키텍처](https://github.com/open-gsd/gsd-core/blob/next/docs/ARCHITECTURE.md)).
- 에이전트 지원: Claude Code, Codex, OpenCode, Gemini CLI(원 저장소), Copilot, Cursor, Windsurf, Antigravity 등. 설치 때 런타임별로 경로와 명령 형식을 변환한다([GSD Core README](https://github.com/open-gsd/gsd-core/blob/next/README.md), [아키텍처](https://github.com/open-gsd/gsd-core/blob/next/docs/ARCHITECTURE.md)).
- 비용: Node 필요. 하위 에이전트를 많이 띄우므로 토큰이 많이 든다(추정). 모델 프로필(`--profile budget`)로 줄인다([사용자 안내](https://github.com/open-gsd/gsd-core/blob/next/docs/USER-GUIDE.md)).
- 상태: MIT. 원 저장소 약 64,000 별, 2026-06-26 보관. GSD Core 약 12,300 별, v1.25.0(2026-12-12)([원 저장소](https://github.com/gsd-build/get-shit-done), [GSD Core](https://github.com/open-gsd/gsd-core), [릴리스](https://github.com/open-gsd/gsd-core/releases)).
- ProjInit에 주는 시사점:
  - ProjInit과 가장 닮았다. 로드맵·마일스톤·작업 번호, 상태 문서, PR 단위 마감, SessionStart hook, Claude Code·Codex 동시 지원이 겹친다. v1.0 비전에서 차별점을 가장 분명히 해야 할 비교 대상이다.
  - 가져올 것: 설치 파일 해시 매니페스트 + 버전 붙은 이전 + 미리보기와 적용이 같은 계획 + 사용자 수정 백업. ProjInit `upgrade`의 다음 단계로 거의 그대로 쓸 수 있는 설계다.
  - 가져올 것: 맥락 사용량 감시 hook과 임계에서 인계 문서를 쓰고 재개하는 autopause. ProjInit의 긴 자율 실행에 직접 이어진다.
  - 가져올 것: 상태 문서를 CLI 명령(`state update`, `state advance-plan`)으로만 고치고, 바뀐 필드를 돌려주며, 병렬 쓰기를 잠금으로 막는 방식. ProjInit의 진행 기록을 에이전트가 손으로 고치는 대신 명령으로 쓰게 하면 형식 오류가 준다.
  - ProjInit이 앞선 것: 문서↔코드 양방향 포인터와 검사기, git hook·CI 강제, 역할별 파일 범위를 hook으로 막는 팀. GSD의 hook은 대부분 권고다.
  - 피할 것: 에이전트 33개와 명령 수십 개의 무게. 원 저장소가 보관되고 조직이 바뀐 것은 한 사람이 키운 도구의 유지 위험을 보여 준다.

## 5. BMAD Method

BMad Code가 만든 "애자일 AI 주도 개발" 방법론이다. 이름 붙은 페르소나 에이전트(Mary 분석가, John PM, Sally UX, Winston 설계자, Sofia PO, Amelia 개발자)와 이들을 조율하는 `bmad` 에이전트로 일을 나눈다. v7에서 skill 기반으로 다시 짰다([README](https://github.com/bmad-code-org/BMAD-METHOD), [문서](https://docs.bmad-method.org/)).

- 형태: `npx bmad-method install`로 까는 skill·에이전트 묶음. uv, Node 22+, Git이 필요하다. 모듈(Core Tools, BMad Method, Test Architect, BMad Loop 등)을 골라 깐다([README](https://github.com/bmad-code-org/BMAD-METHOD)).
- 작업 관리: 작은 변경은 Fast Lane으로 바로 `bmad-build`, 큰 일은 Clarify → Plan·Design → Slice → Build·verify → Learn and adjust 루프를 돈다([문서](https://docs.bmad-method.org/)). 티켓 트리는 program → initiative → epic → story·spike·bug이고, `tickets.toml`이 다시 쓰지 않는 정수 ID와 `next_id`를 관리한다(예: `2.1`). 상태는 `draft`부터 `done`, `dropped`까지이며 계획 frontmatter가 정본이다. `tickets.py next/status/trace`가 준비 상태, 어긋남, 의존 문제를 보고한다([티켓 트리](https://docs.bmad-method.org/reference/ticket-tree/)).
- 명세·추적: PRD, UX, 아키텍처, initiative·epic 명세가 `_bmad-output/` 아래 쌓인다. 요구사항·불변식에 `CAP-N`, `INV-N` 같은 라벨을 쓴다([티켓 트리](https://docs.bmad-method.org/reference/ticket-tree/)).
- 기억: 컨테이너마다 `.memlog.md`, 회고 문서가 있다. 범위 밖 문제는 `deferred-work.md`에 미뤄 두고 다음 epic 전에 사람이 검토한다([티켓 트리](https://docs.bmad-method.org/reference/ticket-tree/), [Learn and adjust](https://docs.bmad-method.org/learn/learn-and-adjust/)).
- 자기개선: `bmad-retrospective`가 판정과 조치 항목을 내지만 스스로 바꾸지는 않는다. 사람이 `bmad-project-context`로 관례와 반복 실수를 `AGENTS.md`에 적고, `bmad-customize`로 검토 기준을 더한다. 사람이 승인하는 반자동 고리다([Learn and adjust](https://docs.bmad-method.org/learn/learn-and-adjust/)).
- 멀티에이전트: 역할 페르소나가 문서 소유권을 나눈다(PRD는 John, 아키텍처는 Winston). 선택 모듈 BMad Loop가 무인 epic 빌드·검토·검증·커밋을 하는 결정적 조율기라고 한다([문서](https://docs.bmad-method.org/), [bmad-loop](https://github.com/bmad-code-org/bmad-loop)).
- 강제: hook 같은 결정적 강제 장치는 확인 못 함.
- 초기화·갱신: `npx bmad-method update` 뒤 `bmad setup`. v6에서 올릴 때는 `_bmad/`와 출력 폴더를 직접 백업하라고 한다([README](https://github.com/bmad-code-org/BMAD-METHOD)).
- 에이전트 지원: Claude Code, Codex, Cursor 등 skill 지원 도구와 Copilot CLI, Qwen Code, Antigravity 플러그인([README](https://github.com/bmad-code-org/BMAD-METHOD)).
- 비용: 페르소나와 용어가 많아 배우는 시간이 길다(추정).
- 상태: MIT, "BMad"는 상표(TRADEMARK.md). GitHub API는 라이선스를 NOASSERTION으로 표시한다. 약 56,800 별, v7.2.1(2026-12-07), 마지막 push 2026-12-16([GitHub API](https://api.github.com/repos/bmad-code-org/BMAD-METHOD), [README](https://github.com/bmad-code-org/BMAD-METHOD)).
- ProjInit에 주는 시사점:
  - 가져올 것: 다시 쓰지 않는 정수 ID와 `next_id`를 파일에 두는 방식, `trace`처럼 작업 트리의 어긋남을 보고하는 명령.
  - 가져올 것: 일의 크기에 따라 길이 갈리는 Fast Lane. ProjInit 절차의 무게를 줄이는 데 쓸 수 있다.
  - 같은 생각: `deferred-work.md`는 ProjInit의 검토 대기 목록과 같다. 회고 → 사람 승인 → `AGENTS.md` 반영은 ProjInit 자기개선 설계의 안전한 기준선이다.
  - 피할 것: 이름 붙은 페르소나 다수. ProjInit의 리드·작업자·평가자처럼 역할을 적게 두는 편이 비용이 낮다.

## 6. cc-sdd

gotalab이 만든 Kiro 호환 명세 주도 개발 도구다. 처음에는 Claude Code에서 Kiro의 흐름을 재현하는 명령 묶음(이전 이름 claude-code-spec)이었고, v3에서 "승인된 명세를 긴 자율 구현으로 바꾸는" skill 묶음이 되었다([저장소](https://github.com/gotalab/cc-sdd), [README](https://raw.githubusercontent.com/gotalab/cc-sdd/main/README.md)).

- 형태: `npx cc-sdd@latest`로 skill을 깐다. `--dry-run`, `--lang`(14개 언어), `--kiro-dir`가 있다([저장소](https://github.com/gotalab/cc-sdd)).
- 명세·추적: `kiro-discovery`가 일을 기존 명세 확장·바로 구현·새 명세·여러 명세 분해로 나누고 `brief.md`, `roadmap.md`를 쓴다. 이어 `kiro-spec-requirements`(EARS 형식), `kiro-spec-design`(파일 구조 계획 포함), `kiro-spec-tasks`(경계·의존 표시)를 거친다. 기존 시스템에는 `kiro-steering`과 `kiro-validate-gap`을 먼저 쓴다([저장소](https://github.com/gotalab/cc-sdd)).
- 멀티에이전트: `kiro-impl`은 하위 에이전트가 있으면 작업마다 새 구현자(TDD RED→GREEN), 독립 검토자, 막히면 자동 디버그를 붙인다. `kiro-spec-batch`는 로드맵을 의존 웨이브별 여러 명세로 바꾸고 명세 사이 검토를 한다([저장소](https://github.com/gotalab/cc-sdd)).
- 강제: 단계 사이에 사람이 승인하는 게이트가 있고, 검토가 경계 위반을 본다. 결정적 hook은 확인 못 함([저장소](https://github.com/gotalab/cc-sdd)).
- 에이전트 지원: Claude Code와 Codex는 안정, Cursor, Copilot, Devin, OpenCode, Gemini CLI, Antigravity는 베타. skill을 깔았다고 그 도구가 자율 루프를 다 돌릴 수 있는지는 보장하지 않는다고 밝힌다([저장소](https://github.com/gotalab/cc-sdd)).
- 상태: MIT, 약 3,800 별, v3.1.0(2026-09-23)([저장소](https://github.com/gotalab/cc-sdd), [릴리스](https://github.com/gotalab/cc-sdd/releases)). 마지막 커밋 날짜는 확인 못 함.
- ProjInit에 주는 시사점:
  - 가져올 것: 작업마다 새 구현자 + 독립 검토자 구성과, 하위 에이전트가 없는 도구에서는 같은 검토 규약을 한 세션 안에서 돌리는 대체 경로. ProjInit 팀 기능을 Codex처럼 하위 에이전트가 다른 도구에 옮길 때 참고가 된다.
  - 가져올 것: 지원 수준을 "안정/베타"로 나눠 밝히는 태도.

## 7. Agent OS

Builder Methods의 Brian Casel이 만든 체계다. v3는 명세 작성보다 "코딩 표준"에 집중해, 코드베이스에서 패턴을 뽑아 표준 문서로 만들고 필요할 때 주입한다([저장소](https://github.com/buildermethods/agent-os), [문서](https://buildermethods.com/agent-os)).

- 형태: 셸 설치 스크립트로 `~/agent-os/`(공용 명령, 프로필, `config.yml`)를 깔고 프로젝트에 `agent-os/`를 만든다([파일 구조](https://buildermethods.com/agent-os/file-structure)).
- 맥락 공급: `agent-os/standards/`에 영역별 표준을 두고, `agent-os/standards/index.yml`이 표준과 설명을 짝지어 빠르게 고르게 한다. `/discover-standards`와 `/index-standards`가 이 색인을 만든다. `/inject-standards`가 색인을 어떻게 쓰는지는 확인 못 함([파일 구조](https://buildermethods.com/agent-os/file-structure)).
- 명세·추적: `/shape-spec`이 Claude Code 계획 모드에서 질문해 명세를 `agent-os/specs/`의 날짜 붙은 폴더에 저장한다. `/plan-product`가 `product/`에 `mission.md`, `roadmap.md`, `tech-stack.md`를 쓴다([파일 구조](https://buildermethods.com/agent-os/file-structure), [문서](https://buildermethods.com/agent-os)).
- 강제: 확인 못 함.
- 초기화·갱신: 프로필 상속(`default`, `rails` 등)과 업데이트 안내 페이지가 있다. 내용은 확인 못 함([문서](https://buildermethods.com/agent-os)).
- 에이전트 지원: Claude Code 중심이고 결과가 Markdown이라 Cursor, Antigravity 등도 읽을 수 있다([문서](https://buildermethods.com/agent-os)).
- 상태: MIT, 약 5,700 별, v3.0.0(2026-01-20), 마지막 push 2026-10-07([GitHub API](https://api.github.com/repos/buildermethods/agent-os), [릴리스](https://github.com/buildermethods/agent-os/releases)).
- ProjInit에 주는 시사점:
  - 가져올 것: 기존 코드에서 관례를 뽑아 규칙 문서 초안을 만드는 단계. ProjInit을 이미 있는 프로젝트에 적용할 때 쓸모가 크다.
  - 같은 생각: 표준↔설명 색인은 ProjInit 문서 인덱스와 같은 역할이다. ProjInit 인덱스는 이미 진입 문서에서 연결되고 검사기가 본다.
  - 피할 것: 홈 디렉터리 공용 설치와 프로젝트 사본이 둘 다 있는 구조는 버전이 어긋나기 쉽다(추정).

## 8. Task Master

Eyal Toledano가 만든 AI용 작업 관리기다. PRD를 파싱해 의존성 있는 작업 목록을 만들고, 다음에 할 작업을 고르고, 복잡한 작업을 쪼갠다. 범주로는 작업 관리에 가깝지만 명세(PRD)에서 작업으로 가는 방법론을 담아 여기서 본다([저장소](https://github.com/eyaltoledano/claude-task-master)).

- 형태: npm CLI(`task-master`)와 MCP 서버(`task-master-ai`)([README](https://github.com/eyaltoledano/claude-task-master)).
- 작업 관리: `parse-prd`, `list`, `next`, `show`, `research`, `move`(태그 사이). MCP 도구로 `expand_task`, `analyze_project_complexity`, `set_task_status`가 있다. PRD는 `.taskmaster/docs/prd.txt`에 둔다([README](https://github.com/eyaltoledano/claude-task-master)). 작업은 `tasks.json`에 `id`, `status`, `dependencies`, `priority`, `details`, `testStrategy`, `subtasks`로 저장하고, 하위 작업은 `<작업>.<하위>` 번호다([작업 구조](https://docs.task-master.dev/capabilities/task-structure)).
- 기억: `tasks.json`과 작업별 파일이 전부다. `research` 명령이 외부 검색(Perplexity 등)으로 정보를 더한다([README](https://github.com/eyaltoledano/claude-task-master)).
- 강제: 확인 못 함.
- 에이전트 지원: Cursor, Windsurf, VS Code, Q Developer CLI, Claude Code. 모델 공급자로 Claude Code와 Codex CLI를 쓰면 API 키가 필요 없다([README](https://github.com/eyaltoledano/claude-task-master)).
- 비용: 기본은 LLM API 키가 필요하다(Anthropic, OpenAI, Perplexity 등). 도구 자체가 LLM을 부르므로 에이전트 토큰과 별도 비용이 든다([README](https://github.com/eyaltoledano/claude-task-master)).
- 상태: MIT + Commons Clause(판매·호스팅·경쟁 제품 금지), 약 28,600 별, 최신 릴리스 `task-master-ai@0.43.1`(2026-03-31), 마지막 push 2026-12-15([GitHub API](https://api.github.com/repos/eyaltoledano/claude-task-master), [릴리스](https://github.com/eyaltoledano/claude-task-master/releases)).
- ProjInit에 주는 시사점:
  - 가져올 것: 작업의 `testStrategy`(어떻게 확인할지) 필드. ProjInit 로드맵 작업에 완료 기준을 한 줄 두게 하면 평가자와 검증이 쉬워진다.
  - ProjInit이 앞선 것: 문서 기반이라 별도 LLM 호출과 API 키가 필요 없다.
  - 피할 것: JSON 작업 파일은 사람이 읽고 diff로 검토하기 어렵다. Commons Clause 같은 비표준 라이선스.

## 9. SuperClaude Framework

Claude Code에 명령·페르소나·행동 모드를 주입하는 설정 묶음이다. "Claude Code를 구조화된 개발 플랫폼으로 바꾼다"고 소개한다. 명세 방법론이라기보다 프롬프트 확장 모음이다([README](https://github.com/SuperClaude-Org/SuperClaude_Framework)).

- 형태: `pipx install superclaude` 뒤 `superclaude install`. `/sc:*` 명령 30개, 에이전트 20개, 모드 7개(브레인스토밍, 심층 조사, 토큰 절약 등), MCP 서버 9개 설치를 돕는다([README](https://github.com/SuperClaude-Org/SuperClaude_Framework)).
- 기억·자기개선: PM 에이전트가 "체계적 문서화로 지속 학습"을 한다고 하고, ReflexionMemory로 오류에서 배운다고 한다. 검증 방법은 확인 못 함([README](https://github.com/SuperClaude-Org/SuperClaude_Framework)).
- 강제: 문서에 hook이나 강제 장치 설명이 없다([README](https://github.com/SuperClaude-Org/SuperClaude_Framework)).
- 에이전트 지원: Claude Code 전용. TypeScript 플러그인 체계는 v5 계획이다([README](https://github.com/SuperClaude-Org/SuperClaude_Framework)).
- 비용: MCP 서버 여러 개와 외부 서비스(Tavily 등) 의존. 토큰 절감 수치(30~50%)를 내세우지만 근거는 문서에 없다([README](https://github.com/SuperClaude-Org/SuperClaude_Framework)).
- 상태: MIT, 약 24,000 별, v4.3.1(2026-11-27), 마지막 push 2026-12-03([GitHub API](https://api.github.com/repos/SuperClaude-Org/SuperClaude_Framework), [릴리스](https://github.com/SuperClaude-Org/SuperClaude_Framework/releases)).
- ProjInit에 주는 시사점:
  - 피할 것: 근거 없는 성능 주장과 명령·페르소나의 양적 확장. 많은 명령은 배우는 비용만 올린다.
  - 참고: 같은 기능을 Claude Code 공식 플러그인 체계로 옮기려는 흐름(v5 계획)은 ProjInit도 배포 형태를 정할 때 볼 만하다.

## 10. Kiro(상용 참고)

AWS의 상용 에이전트 IDE·CLI다. 소스가 공개되지 않아 비교에만 쓴다. 이 범주의 여러 오픈소스(cc-sdd, Spec Kit의 `kiro-cli` 통합)가 Kiro의 형식을 따르므로 기준점이 된다.

- 맥락 공급: `.kiro/steering/`의 `product.md`, `tech.md`, `structure.md`가 기본 steering 문서다. frontmatter로 포함 방식을 정한다. `always`(항상), `fileMatch`(파일 패턴), `manual`(`#이름`으로 부를 때), `auto`(요청이 설명과 맞을 때). `AGENTS.md`는 항상 포함한다([Kiro steering](https://kiro.dev/docs/steering/)).
- 명세·추적: 요구사항·설계·작업 세 문서의 명세 흐름. cc-sdd가 이를 따른다([cc-sdd](https://github.com/gotalab/cc-sdd)).
- 상태: 상용, 소스 비공개.
- ProjInit에 주는 시사점: 규칙 문서마다 "언제 읽는가"(항상, 특정 파일을 다룰 때, 부를 때)를 frontmatter로 적는 방식은 ProjInit 인덱스를 기계가 읽게 만드는 데 참고가 된다. 지금 ProjInit은 인덱스 문장으로 이를 사람과 에이전트에게 맡긴다.

## 11. 범주 요약

### 11.1 공통 패턴

- 모두 "단계별 Markdown 산출물이 다음 단계의 입력"이라는 같은 뼈대를 쓴다. 요구(명세·PRD) → 설계·계획 → 작업 목록 → 구현 → 검증 순이고, 차이는 단계 수와 이름이다.
- 2025년의 슬래시 명령 묶음에서 2026년에는 agent skill 묶음으로 옮겨 갔다(Spec Kit, OpenSpec 2.0, BMAD v7, cc-sdd v3). 설치기가 같은 원본을 에이전트별 형식으로 변환해 깔고, 30~40개 도구를 지원하는 것이 기본이 되었다.
- 강제는 대부분 프롬프트와 사람의 승인 게이트다. 결정적 장치는 OpenSpec의 구조 검사(`validate --strict`), GSD의 권고 위주 hook, Spec Kit의 확장 hook 정도다. 규칙 위반을 커밋·CI 단계에서 막는 프로젝트는 찾지 못했다.
- 명세와 코드의 일치는 LLM이 읽어서 판단한다(Spec Kit `analyze`·`converge`, OpenSpec `verify`, GSD 검증자, cc-sdd `validate-gap`). 코드 심볼과 문서를 잇는 결정적 링크는 아무도 하지 않는다.
- 가장 앞선 프로젝트들(GSD, cc-sdd, BMAD Loop)은 긴 자율 구현으로 간다. 공통 수단은 작업마다 새 맥락의 하위 에이전트, 독립 검토자, 웨이브 병렬, 인계 문서다.
- 갱신은 큰 프로젝트일수록 정교해졌다. Spec Kit과 GSD 모두 관리 파일의 사본·해시를 기록해 사용자 수정을 감지하고, 사용자 산출물(명세, 헌법, 상태)은 건드리지 않는다.

### 11.2 가장 강한 아이디어

- 현재 정본과 진행 중 변경의 분리, 완료 때 델타 병합(OpenSpec).
- 코드는 건드리지 않고 빈틈을 작업으로만 덧붙이는 수렴 검사(Spec Kit `converge`).
- 해시 매니페스트 + 버전 붙은 이전 + 같은 계획으로 미리보기와 적용 + 사용자 수정 백업(GSD).
- 맥락 사용량 감시와 임계에서 인계 후 재개(GSD autopause).
- 다시 쓰지 않는 ID와 작업 트리 어긋남 보고(BMAD `tickets.toml`, `trace`).
- 일의 크기에 따라 짧은 길과 긴 길을 나누기(BMAD Fast Lane, cc-sdd discovery 분기).

### 11.3 아무도 풀지 못한 것

- 문서와 코드 심볼 사이의 결정적 연결과 어긋남 검사. 모두 LLM 판단에 맡긴다.
- 규칙 준수의 결정적 강제(커밋·CI에서 막기, 역할별 파일 범위 제한).
- 검증된 자기개선. BMAD는 회고 → 사람 승인으로 반자동이고, SuperClaude는 학습을 주장하지만 검증 방법이 없다.
- 장기 기억의 검색과 대체. 상태 문서(GSD `STATE.md`)나 보관 폴더는 있지만 사실을 대체하고 찾는 체계는 없다.
- 절차의 무게. 단계와 명령이 늘수록 배우는 비용과 토큰이 늘고, 이를 재는 프로젝트는 없다.

### 11.4 ProjInit v1.0에 주는 시사점

1. 차별점을 "결정적 강제와 추적"으로 분명히 한다. 이 범주는 명세 흐름은 풍부하지만 문서↔코드 포인터 검사, git hook·CI 강제, hook으로 막는 역할별 범위를 갖춘 곳이 없다. ProjInit은 이 부분을 v1.0의 핵심 약속으로 삼을 만하다.
2. `upgrade`를 GSD·Spec Kit 수준으로 올린다. 관리 파일의 해시 매니페스트, 버전 붙은 이전, 미리보기(`--dry-run`)와 적용이 같은 계획, 사용자 수정 감지·백업, 사용자 문서(knowledge 아래 기록)는 절대 건드리지 않는다는 약속.
3. 완료 절차에 "정본 병합"과 "수렴 검사"를 넣는다. 작업이 끝나면 바뀐 사실을 semantic 문서에 병합하는 단계를 명시하고(OpenSpec), 평가자는 코드를 고치지 않고 빈틈을 작업·검토 대기로만 덧붙이게 한다(Spec Kit `converge`).
4. 긴 자율 실행에 맥락 관리를 더한다. 맥락 사용량 감시 hook, 임계에서 인계 문서를 쓰고 새 세션에서 재개, 작업마다 새 맥락의 작업자(GSD, cc-sdd). 상태 기록은 손 편집 대신 CLI 명령으로 쓰게 해 형식 오류와 병렬 충돌을 막는다.
5. 절차의 무게를 줄일 짧은 길을 둔다. 작은 일은 로드맵 작업 없이 바로 처리하고 기록만 남기는 경로(BMAD Fast Lane)와, 조회·검사 명령의 `--json` 출력처럼 에이전트가 필요한 맥락만 받는 장치(OpenSpec `instructions`)를 검토한다.
