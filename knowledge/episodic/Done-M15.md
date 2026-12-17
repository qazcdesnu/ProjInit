# 완료 보관 M15 두 에이전트 같은 수준

이 문서는 닫힌 마일스톤 M15의 완료 기록을 보관한다. 기록 형식은 [작업 관리 규칙](../procedural/TaskRule.md#5-기록-형식)을 따르며, 아직 닫히지 않은 마일스톤의 기록은 [완료](Done.md)에 있다.


## M15-T6 같은 시나리오를 두 에이전트로 돌려 확인하고 릴리스

- 시작일: 2026-12-17
- 완료일: 2026-12-17
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-17: 작업을 시작했다.
- 2026-12-17: 같은 시나리오(깨진 링크가 있는 고아 문서 만들기)를 두 에이전트로 돌렸다. Codex CLI 0.175.0과 Claude Code 2.1.351 모두 진입 문서의 읽는 순서를 `AGENTS.md`에서 읽었고, 편집 직후 PostToolUse hook이 같은 두 문제를 돌려주었으며, Stop hook이 한 번 막은 뒤 의도된 실패라는 보고와 함께 끝났다.
- 2026-12-17: v0.8.0으로 초기화하고 `CLAUDE.md`를 손으로 고친 프로젝트를 올렸다: `agents-entry` 이전, 옛 명령 파일 셋 지우기, `CLAUDE.md`는 덮어쓰지 않고 충돌 질문. 미리 보기와 실제 출력이 같았다. 지운 명령 파일의 빈 폴더가 남는 것을 고쳤다. 버전을 0.9.0으로 올리고 README를 고쳤다.
- 2026-12-17: 릴리스는 M15-T5(플러그인, R5 결정 대기)를 마친 뒤 사용자 요청을 받아 한다.
- 2026-12-17: M15-T5의 플러그인까지 포함해 0.9.0으로 낼 준비를 마쳤다. 태그와 릴리스는 사용자 요청 뒤에 만든다.
- 2026-12-17: 완료 절차의 `facts` 절차: 올리지 않음: 바뀐 동작은 에이전트 지원 설계 8절과 README에 있다

### 결정 사항
- 없음

### 변경 파일
- `.claude-plugin/marketplace.json`, `README.md`, `knowledge/prospective/ReviewQueue.md`, `knowledge/semantic/design/Agents.md`, `knowledge/semantic/design/Templates.md`, `plugins/projinit/.claude-plugin/plugin.json`, `plugins/projinit/plugin.json`, `plugins/projinit/skills/projinit-help/SKILL.md`, `plugins/projinit/skills/projinit-init/SKILL.md`, `plugins/projinit/skills/projinit-upgrade/SKILL.md`, `pyproject.toml`, `src/projinit/init.py`, `tests/unit/test_init.py`, `tests/unit/test_plugin.py`, `uv.lock`

### 결과
- 같은 시나리오를 Claude Code와 Codex로 돌려 같은 동작을 확인하고, v0.8.0 프로젝트 갱신을 확인해 0.9.0으로 올렸다. 태그와 릴리스는 사용자 요청 뒤에 만든다.

### 검증
- M15-T5 완료 때 돌린 일괄 검사 통과(같은 작업 트리)


## M15-T5 공통 hook·skill 플러그인으로 내기

- 시작일: 2026-12-17
- 완료일: 2026-12-17
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-17: 작업을 시작했다.
- 2026-12-17: 구현했다: 저장소 뿌리의 `.claude-plugin/marketplace.json`, `plugins/projinit/`의 두 매니페스트(Claude `.claude-plugin/plugin.json`, Codex 뿌리 `plugin.json`)와 skill 셋(`projinit-init`, `projinit-upgrade`, `projinit-help`), README 설치 안내, 버전·표준 규칙 테스트.
- 2026-12-17: 실제 확인: `claude plugin validate`가 플러그인과 마켓 모두 통과했다. Codex CLI 0.175.0은 임시 `CODEX_HOME`에서 같은 마켓 파일을 읽어 `projinit@projinit`을 설치했고 skill 셋이 들어왔다. 사용자 Codex 설정은 건드리지 않았다.
- 2026-12-17: 완료 절차의 `facts` 절차: 올리지 않음: 결정은 사건 기록(E52)과 에이전트 지원 설계 8.4절에 있다

### 결정 사항
- 플러그인에는 ProjInit을 부르는 skill만 담는다(R5, E52).
- 저장소에 라이선스 파일이 없어 매니페스트에 license 필드를 넣지 않는다(리드 판단).

### 변경 파일
- `.claude-plugin/marketplace.json`, `README.md`, `knowledge/prospective/ReviewQueue.md`, `knowledge/semantic/design/Agents.md`, `plugins/projinit/.claude-plugin/plugin.json`, `plugins/projinit/plugin.json`, `plugins/projinit/skills/projinit-help/SKILL.md`, `plugins/projinit/skills/projinit-init/SKILL.md`, `plugins/projinit/skills/projinit-upgrade/SKILL.md`, `tests/unit/test_plugin.py`

### 결과
- ProjInit 저장소를 Claude Code·Codex 플러그인 마켓으로 만들고, 터미널 없이 초기화·갱신·안내하는 skill 셋을 담았다.

### 검증
- `projinit check` 통과.


## M15-T4 정규 hook 이벤트에서 Claude Code와 Codex hook 만들기, Codex에서 같은 검사가 막는지 확인

- 시작일: 2026-12-17
- 완료일: 2026-12-17
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-17: 작업을 시작했다.
- 2026-12-17: 구현했다: `check_hooks`의 정규 hook 목록(`HookSpec`, `HOOK_SPECS`, `HOOK_EVENTS`, `HOOK_ROOTS`, `agent_hook_command`, `agent_hooks`), 두 hook 설정 파일을 템플릿 대신 목록에서 만들기(`HOOK_FILES`, Claude 쪽은 이전과 글자까지 같음), Codex PostToolUse(`apply_patch`) 편집 뒤 검사, 패치에서 경로 읽기(`edited_paths`), 강제 장치 검사의 Codex PostToolUse.
- 2026-12-17: 규칙 문서는 Codex hook 셋을 한 줄로 줄여 적어 크기 예산 안에 두었다.
- 2026-12-17: 실제 확인: Codex CLI 0.175.0(`codex exec --trust --dangerously-bypass-hook-trust`, 임시 프로젝트)에서 `apply_patch`로 깨진 링크가 있는 문서를 만들게 하자, 편집 직후 PostToolUse hook이 "링크 대상 없음: Missing.md", "고아 문서"를 Codex에게 돌려주었고 Codex가 그대로 인용했다. 끝에서는 Stop hook을 거쳐 의도된 실패라고 보고했다. 임시 폴더의 프로젝트 신뢰가 사용자 Codex 설정에 한 줄 더해졌다.
- 2026-12-17: 완료 절차의 `facts` 절차: 올리지 않음: 바뀐 동작은 에이전트 지원 설계 8.3절과 검증 도구 8·9절에 있다

### 결정 사항
- Codex 실제 확인은 사용자 hook 신뢰 설정을 바꾸지 않도록 `--dangerously-bypass-hook-trust`로 그 실행에서만 hook을 돌린다(리드 판단).

### 변경 파일
- `.projinit/base/knowledge/procedural/VerificationTools.md`, `knowledge/procedural/VerificationTools.md`, `knowledge/semantic/design/Agents.md`, `knowledge/semantic/design/Checkers.md`, `knowledge/semantic/design/Templates.md`, `src/projinit/check_hooks.py`, `src/projinit/run_checks.py`, `src/projinit/template.py`, `src/projinit/templates/.claude/settings.json`, `src/projinit/templates/.codex/hooks.json`, `src/projinit/templates/knowledge/procedural/VerificationTools.md`, `tests/unit/test_check_hooks.py`, `tests/unit/test_run_checks.py`

### 결과
- hook을 에이전트와 무관한 목록 하나에서 Claude Code와 Codex 형식으로 만들고, Codex에도 편집 뒤 검사를 더해 실제 Codex에서 동작을 확인했다.

### 검증
- `projinit check` 통과.


## M15-T3 skill을 Agent Skills 표준 한 벌로 두고 표준 검증기 검사

- 시작일: 2026-12-17
- 완료일: 2026-12-17
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-17: 작업을 시작했다.
- 2026-12-17: 구현했다: skill 원본 `templates/skills/<이름>/SKILL.md` 아홉 개(부르는 방법은 `{{call}}`), `skill_source`와 `render_common`의 두 위치 렌더링, Claude 전용 frontmatter(`start`의 `disable-model-invocation`, `workflow`의 `argument-hint`), Claude 명령 셋을 skill로 옮기고 `RETIRED_FILES`로 지우기, Agent Skills 표준 이름·설명 검사. 기준본이 없는 옛 관리 파일을 지울 때도 출처를 확인하게 고쳤다.
- 2026-12-17: 실제 확인: 이 저장소를 다시 만들자 옛 명령 파일 셋이 지워지고 skill이 생겼으며, 지금 Claude Code 세션의 skill 목록에 `review`, `workflow`가 나타나고 `start`는 자동 호출 대상에서 빠졌다. 규칙 문서 크기 예산을 154,832바이트로 내렸다.
- 2026-12-17: 완료 절차의 `facts` 절차: 올리지 않음: R6이 사용자 검토 전이다

### 결정 사항
- 명령을 skill로 옮긴다(R6 잠정 결정).
- 표준에 없는 frontmatter 필드는 막지 않는다. Claude Code 전용 필드를 쓰는 프로젝트 skill이 많고 표준이 금지하지 않기 때문이다(리드 판단).

### 변경 파일
- `.claude/commands/workflow.md`, `.claude/skills/review/SKILL.md`, `.claude/skills/start/SKILL.md`, `.claude/skills/workflow/SKILL.md`, `.projinit/base/.claude/commands/review.md`, `.projinit/base/.claude/commands/workflow.md`, `.projinit/base/.claude/skills/review/SKILL.md`, `.projinit/base/.claude/skills/start/SKILL.md`, `.projinit/base/.claude/skills/workflow/SKILL.md`, `.projinit/base/knowledge/procedural/CodeRule.md`, `.projinit/base/knowledge/procedural/TaskRule.md`, `README.md`, `knowledge/procedural/CodeRule.md`, `knowledge/procedural/TaskRule.md`, `knowledge/semantic/design/Agents.md`, `knowledge/semantic/design/Checkers.md`, `knowledge/semantic/design/LongRun.md`, `knowledge/semantic/design/Templates.md`, `knowledge/semantic/design/Upgrade.md`, `src/projinit/check_template.py`, `src/projinit/init.py`, `src/projinit/template.py`, `src/projinit/templates/.agents/skills/facts/SKILL.md`, `src/projinit/templates/.claude/commands/start.md`, `src/projinit/templates/.claude/commands/workflow.md`, `src/projinit/templates/.claude/skills/events/SKILL.md`, `src/projinit/templates/.claude/skills/recall/SKILL.md`, `src/projinit/templates/knowledge/procedural/CodeRule.md`, `src/projinit/templates/knowledge/procedural/TaskRule.md`, `src/projinit/templates/skills/events/SKILL.md`, `src/projinit/templates/skills/facts/SKILL.md`, `src/projinit/templates/skills/recall/SKILL.md`, `src/projinit/templates/skills/review/SKILL.md`, `src/projinit/templates/skills/start/SKILL.md`, `src/projinit/templates/skills/team-assign/SKILL.md`, `src/projinit/templates/skills/team-review/SKILL.md`, `src/projinit/templates/skills/team-setup/SKILL.md`, `src/projinit/templates/skills/workflow/SKILL.md`, `tests/scenario/test_agent_rules.py`, `tests/unit/test_guard.py`, `tests/unit/test_init.py`, `tests/unit/test_template.py`

### 결과
- skill을 템플릿 원본 한 벌에서 Claude와 Codex 위치로 만들고, Claude 명령을 skill로 옮겼으며, Agent Skills 표준의 이름·설명 규칙을 검사한다.

### 검증
- `projinit check` 통과.


## M15-T2 진입 문서를 AGENTS.md 원본으로 바꾸고 이전 목록에 이관 넣기

- 시작일: 2026-12-17
- 완료일: 2026-12-17
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-17: 작업을 시작했다.
- 2026-12-17: 규칙 문서(문서 작업·코드 작업 규칙, 검증 도구), 설계(검사기 3·11절, 템플릿 구성 1·8·10.1절, 팀 운영 설계 공통 읽기)를 고치고 구현했다: `AGENTS.md`를 언제나 만드는 진입 문서로, `CLAUDE.md`는 Claude를 켰을 때 `@AGENTS.md`만 두는 파일로, `paths.entry` 기본값 `AGENTS.md`, `check_claude_import`, 이전 항목 `agents-entry`(0.9.0), 팀 공통 읽기에 `CLAUDE.md`. 이 저장소의 진입 문서도 바꿨다.
- 2026-12-17: 작은 변경이 여러 파일에 걸쳐 목업 단계를 따로 두지 않고 바로 구현했다. 남은 `@stub`은 없다.
- 2026-12-17: 실제 확인: 이 저장소에서 hook을 끈 Claude Code 2.1.351 헤드리스 세션이 `CLAUDE.md`의 `@AGENTS.md`로 `AGENTS.md`의 읽는 순서를 읽었다. 신뢰하지 않은 임시 폴더나 `--setting-sources user`로는 프로젝트 지침이 아예 들어오지 않아 시험이 되지 않았다.
- 2026-12-17: 완료 절차의 `facts` 절차: 올리지 않음: 바뀐 동작은 에이전트 지원 설계 8.1절과 문서 작업 규칙 7절에 있다

### 결정 사항
- 진입 문서는 심볼릭 링크 대신 `@AGENTS.md` import로 잇는다. Windows의 git이 링크를 일반 파일로 받고, 기준본·3-way 병합이 글 파일을 전제하기 때문이다(리드 판단, E49).

### 변경 파일
- `.projinit/base/AGENTS.md`, `.projinit/base/CLAUDE.md`, `.projinit/base/knowledge/procedural/CodeRule.md`, `.projinit/base/knowledge/procedural/DocumentationRule.md`, `.projinit/base/knowledge/procedural/VerificationTools.md`, `AGENTS.md`, `CLAUDE.md`, `README.md`, `knowledge/procedural/CodeRule.md`, `knowledge/procedural/DocumentationRule.md`, `knowledge/procedural/VerificationTools.md`, `knowledge/semantic/design/Checkers.md`, `knowledge/semantic/design/Team.md`, `knowledge/semantic/design/Templates.md`, `projinit.toml`, `src/projinit/check_docs.py`, `src/projinit/config.py`, `src/projinit/migrations.py`, `src/projinit/team.py`, `src/projinit/template.py`, `src/projinit/templates/CLAUDE.md`, `src/projinit/templates/knowledge/procedural/CodeRule.md`, `src/projinit/templates/knowledge/procedural/DocumentationRule.md`, `src/projinit/templates/knowledge/procedural/VerificationTools.md`, `src/projinit/templates/projinit.toml`, `tests/scenario/test_doc_rules.py`, `tests/unit/test_check_docs.py`, `tests/unit/test_config.py`, `tests/unit/test_guard.py`, `tests/unit/test_init.py`, `tests/unit/test_migrate.py`, `tests/unit/test_migrations.py`, `tests/unit/test_template.py`

### 결과
- AGENTS.md를 원본 진입 문서로 하고 CLAUDE.md는 @AGENTS.md로 가져오게 했으며, 기존 프로젝트의 설정은 이전 항목 agents-entry가 바꾼다.

### 검증
- `projinit check` 통과.


## M15-T1 설계: AGENTS.md 원본과 CLAUDE.md import, Agent Skills 한 벌, 정규 hook 이벤트와 에이전트별 어댑터, 플러그인 배포

- 시작일: 2026-12-17
- 완료일: 2026-12-17
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-17: 작업을 시작했다.
- 2026-12-17: Claude Code와 Codex의 지금 기능(진입 문서 import, skill 위치, Agent Skills 표준, Codex hook, 플러그인)을 공식 문서로 확인하고 에이전트 지원 설계 8절을 썼다. 로컬에 Codex CLI 0.175.0과 Claude Code 2.1.351이 있어 실제 확인을 할 수 있다.
- 2026-12-17: 플러그인 범위(R5)는 비전 결정을 줄이는 것이라 멈춤으로, 명령을 skill로 옮기는 것(R6)은 잠정 결정으로 검토 대기 목록에 남겼다.
- 2026-12-17: 완료 절차의 `facts` 절차: 올리지 않음: R5가 사용자 검토 전이다

### 결정 사항
- skill은 위치를 하나로 합칠 수 없어(Claude Code가 `.agents/skills/`를 읽지 않음) 템플릿 원본 한 벌에서 두 위치로 만든다. 심볼릭 링크는 Windows에서 문제라 쓰지 않는다(리드 판단).
- 표준 검증기 `skills-ref`는 데모용이라 기대지 않고 명세 규칙을 템플릿 일치 검사에 직접 넣는다(리드 판단).

### 변경 파일
- `knowledge/index.md`, `knowledge/prospective/ReviewQueue.md`, `knowledge/semantic/design/Agents.md`

### 결과
- AGENTS.md 원본과 CLAUDE.md import, skill 원본 한 벌과 두 위치, 정규 hook 목록과 두 어댑터, 플러그인 범위를 설계하고, 사용자가 정할 것을 R5·R6으로 남겼다.

### 검증
- `projinit check` 통과.
