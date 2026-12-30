# 완료 보관 M22 v1.0

이 문서는 닫힌 마일스톤 M22의 완료 기록을 보관한다. 기록 형식은 [작업 관리 규칙](../procedural/TaskRule.md#5-기록-형식)을 따르며, 아직 닫히지 않은 마일스톤의 기록은 [완료](Done.md)에 있다.


## M22-T1 비전의 완료 기준을 하나씩 확인하고 모자란 것을 고치기

- 시작일: 2026-12-27
- 완료일: 2026-12-30
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-27: 작업을 시작했다.
- 2026-12-27: 완료 기준 열둘을 대어 보고 V1Readiness.md에 결과와 채울 계획을 적었다. 무게 기준을 사용자 결정(E280)대로 고쳤다
- 2026-12-27: GitHub #71을 점검해 지적이 모두 맞음을 확인하고(guard.py 평가자 예외, Bash는 git 쓰기만 막음, 비밀값과 데이터의 자리 없음) I72로 등록했다. 사용자 결정 E288대로 M22에서 고친다
- 2026-12-27: 결정: 평가자가 올린 것은 리드가 정했다. config.settings_keys는 테스트가 쓰는 내부 함수라 그대로 둔다. 실제 갱신 확인의 마지막 단계는 다음 버전을 올린 뒤에야 변화를 본다. Checkers.md와 Guide.md의 고침은 리드가 읽고 맞다고 보았다. replay 보고에는 실행 명령과 예상 비용(1~2달러)이 있었다. team-review skill에 R13·R14 규칙 한 줄을 리드가 더한다. tests.metrics --json의 record_errors는 측정 도구의 출력이라 호환성 약속 밖이다
- 2026-12-27: Orca 1.4.323을 깔아 worktree 둘에서 Claude Code와 Codex로 확인했다(V1Readiness.md 2.11절). 같은 검사가 막았고 기록은 충돌 없이 합쳐졌다. 찾은 결함을 I73, I74로 등록했다. Orca가 사용자 설정에 쓴 hook은 지우고 되돌렸다
- 2026-12-27: 사용자 요청(Orca 앱은 남겨 둠)대로 README 두 판의 Orca 절을 실제 확인한 순서대로 다시 썼다: 설치와 끌 것, 결합 켜기, 작업마다 worktree, 에이전트 맡기기, 병합과 task fold, worktree 지우기
- 2026-12-27: Orca hook을 켜고 Orca가 직접 띄운 Claude Code로 다시 확인했다. Orca의 에이전트 권한 기본값이 Bypass Permissions라 own으로 바꿨고, ProjInit hook과 Orca hook이 함께 돌며 부딪치지 않았다. README의 Orca 표에 권한 기본값과 hook 설명을 더했다
- 2026-12-27: team-review skill(두 언어)에 같은 기준의 두 번째 반려면 완료 조건부터 다시 보라는 줄을 더했다(규칙 후보 R13의 팀 규칙을 skill에도 반영)
- 2026-12-28: 1.0 후보로 버전을 0.16.0으로 올렸다(E324)
- 2026-12-28: v0.16.0(1.0 후보)을 릴리스했다. uvx로 영어 초기화와 검사 통과를 확인했고, 두 템플릿 저장소를 0.16.0으로 올렸다. CI의 macOS 작업은 러너를 받지 못해 로컬 install-flow(smoke: ok)로 대신했다
- 2026-12-28: repeated-rejection 재생을 v0.16.0에서 실제 Claude Code로 돌려 통과했다(48초, 약 $0.52). 기준 7을 충족으로 올렸다
- 2026-12-30: 완료 절차의 `facts` 절차: 올리지 않음: 점검 결과는 V1Readiness.md에 있다.
- 2026-12-30: 완료 절차의 정본 병합: V1Readiness.md 1절과 3절

### 결정 사항
- 기준 11(Orca)은 Codex 샌드박스가 git 폴더를 막아 직접 커밋하지 못하는 것을 알려진 한계로 두고 충족으로 본다

### 변경 파일
- `.DS_Store`, `.agents/hooks.json`, `.agents/skills/events/SKILL.md`, `.agents/skills/facts/SKILL.md`, `.agents/skills/feedback/SKILL.md`, `.agents/skills/guide/SKILL.md`, `.agents/skills/recall/SKILL.md`, `.agents/skills/review/SKILL.md`, `.agents/skills/start/SKILL.md`, `.agents/skills/start/agents/openai.yaml`, `.agents/skills/workflow/SKILL.md`, `.claude/agents/evaluator.md`, `.claude/skills/team-assign/SKILL.md`, `.claude/skills/team-review/SKILL.md`, `.claude/skills/team-setup/SKILL.md`, `.githooks/pre-commit`, `.github/workflows/os.yml`, `.github/workflows/verify.yml`, `.gitignore`, `.projinit/base/.agents/hooks.json`, `.projinit/base/.agents/skills/events/SKILL.md`, `.projinit/base/.agents/skills/facts/SKILL.md`, `.projinit/base/.agents/skills/feedback/SKILL.md`, `.projinit/base/.agents/skills/guide/SKILL.md`, `.projinit/base/.agents/skills/recall/SKILL.md`, `.projinit/base/.agents/skills/review/SKILL.md`, `.projinit/base/.agents/skills/start/SKILL.md`, `.projinit/base/.agents/skills/start/agents/openai.yaml`, `.projinit/base/.agents/skills/workflow/SKILL.md`, `.projinit/base/.claude/agents/evaluator.md`, `.projinit/base/.claude/skills/team-assign/SKILL.md`, `.projinit/base/.claude/skills/team-review/SKILL.md`, `.projinit/base/.claude/skills/team-setup/SKILL.md`, `.projinit/base/.githooks/pre-commit`, `.projinit/base/.github/workflows/verify.yml`, `.projinit/base/knowledge/procedural/MaterialRule.md`, `.projinit/base/knowledge/procedural/TaskRule.md`, `.projinit/base/knowledge/procedural/TeamRule.md`, `.projinit/base/knowledge/procedural/VerificationTools.md`, `README.ko.md`, `README.md`, `knowledge/.DS_Store`, `knowledge/episodic/Board.md`, `knowledge/index.md`, `knowledge/procedural/MaterialRule.md`, `knowledge/procedural/TaskRule.md`, `knowledge/procedural/TeamRule.md`, `knowledge/procedural/VerificationTools.md`, `knowledge/semantic/Architecture.md`, `knowledge/semantic/Measurements.md`, `knowledge/semantic/design/Agents.md`, `knowledge/semantic/design/Checkers.md`, `knowledge/semantic/design/Compatibility.md`, `knowledge/semantic/design/Guide.md`, `knowledge/semantic/design/Language.md`, `knowledge/semantic/design/Learning.md`, `knowledge/semantic/design/LongRun.md`, `knowledge/semantic/design/Materials.md`, `knowledge/semantic/design/Memory.md`, `knowledge/semantic/design/Metrics.md`, `knowledge/semantic/design/Package.md`, `knowledge/semantic/design/Parallel.md`, `knowledge/semantic/design/Records.md`, `knowledge/semantic/design/Replay.md`, `knowledge/semantic/design/Team.md`, `knowledge/semantic/design/Templates.md`, `knowledge/semantic/design/Trace.md`, `knowledge/semantic/design/Upgrade.md`, `knowledge/semantic/vision/V1Readiness.md`, `knowledge/semantic/vision/VisionV1.md`, `plugins/projinit/.claude-plugin/plugin.json`, `plugins/projinit/plugin.json`, `projinit.toml`, `pyproject.toml`, `src/.DS_Store`, `src/projinit/agent_env.py`, `src/projinit/agents.py`, `src/projinit/check_docs.py`, `src/projinit/check_hooks.py`, `src/projinit/check_materials.py`, `src/projinit/check_pointers.py`, `src/projinit/check_rules.py`, `src/projinit/check_tasks.py`, `src/projinit/check_template.py`, `src/projinit/cli.py`, `src/projinit/config.py`, `src/projinit/doclib.py`, `src/projinit/events.py`, `src/projinit/guard.py`, `src/projinit/help.py`, `src/projinit/help/en/agents.md`, `src/projinit/help/en/materials.md`, `src/projinit/help/en/setup.md`, `src/projinit/help/en/start.md`, `src/projinit/help/en/team.md`, `src/projinit/help/en/terms.md`, `src/projinit/help/en/upgrade.md`, `src/projinit/help/en/workflow.md`, `src/projinit/help/ko/agents.md`, `src/projinit/help/ko/materials.md`, `src/projinit/help/ko/setup.md`, `src/projinit/help/ko/start.md`, `src/projinit/help/ko/team.md`, `src/projinit/help/ko/terms.md`, `src/projinit/help/ko/upgrade.md`, `src/projinit/help/ko/workflow.md`, `src/projinit/init.py`, `src/projinit/lang/en.py`, `src/projinit/lang/ko.py`, `src/projinit/lang/table.py`, `src/projinit/records.py`, `src/projinit/run_checks.py`, `src/projinit/session_context.py`, `src/projinit/status.py`, `src/projinit/team.py`, `src/projinit/template.py`, `src/projinit/templates/en/.githooks/pre-commit`, `src/projinit/templates/en/.github/workflows/projinit-upgrade.yml`, `src/projinit/templates/en/.github/workflows/verify.yml`, `src/projinit/templates/en/knowledge/procedural/MaterialRule.md`, `src/projinit/templates/en/knowledge/procedural/TaskRule.md`, `src/projinit/templates/en/knowledge/procedural/TeamRule.md`, `src/projinit/templates/en/knowledge/procedural/VerificationTools.md`, `src/projinit/templates/en/projinit.toml`, `src/projinit/templates/en/skills/team-assign/SKILL.md`, `src/projinit/templates/en/skills/team-review/SKILL.md`, `src/projinit/templates/en/skills/team-setup/SKILL.md`, `src/projinit/templates/en/team/evaluator.md`, `src/projinit/templates/ko/.githooks/pre-commit`, `src/projinit/templates/ko/.github/workflows/projinit-upgrade.yml`, `src/projinit/templates/ko/.github/workflows/verify.yml`, `src/projinit/templates/ko/knowledge/procedural/MaterialRule.md`, `src/projinit/templates/ko/knowledge/procedural/TaskRule.md`, `src/projinit/templates/ko/knowledge/procedural/TeamRule.md`, `src/projinit/templates/ko/knowledge/procedural/VerificationTools.md`, `src/projinit/templates/ko/projinit.toml`, `src/projinit/templates/ko/skills/team-assign/SKILL.md`, `src/projinit/templates/ko/skills/team-review/SKILL.md`, `src/projinit/templates/ko/skills/team-setup/SKILL.md`, `src/projinit/templates/ko/team/evaluator.md`, `src/projinit/upgrade.py`, `src/projinit/workflow.py`, `tests/.DS_Store`, `tests/__init__.py`, `tests/compat.py`, `tests/metrics/measure.py`, `tests/replay/agents.py`, `tests/replay/process.py`, `tests/replay/runner.py`, `tests/replay/scenario.py`, `tests/replay/scenarios/doc-follows-code/scenario.toml`, `tests/replay/scenarios/repeated-rejection/case.py.tmpl`, `tests/replay/scenarios/repeated-rejection/hidden/judge.py.tmpl`, `tests/replay/scenarios/repeated-rejection/scenario.toml`, `tests/replay/scenarios/repeated-rejection/solution.sh`, `tests/replay/scenarios/repeated-rejection/wrong-accepted.sh`, `tests/replay/scenarios/repeated-rejection/wrong-last-fix-only.sh`, `tests/replay/scenarios/repeated-rejection/wrong-no-event.sh`, `tests/replay/scenarios/repeated-rejection/wrong-same-condition.sh`, `tests/replay/scenarios/repeated-rejection/wrong-vague-condition.sh`, `tests/run.py`, `tests/scenario/project.py`, `tests/scenario/test_commit_rules.py`, `tests/scenario/test_real_upgrade.py`, `tests/scenario/test_trace_rules.py`, `tests/unit/surface-1.0.json`, `tests/unit/test_agent_env.py`, `tests/unit/test_agents.py`, `tests/unit/test_antigravity.py`, `tests/unit/test_check_materials.py`, `tests/unit/test_check_rules.py`, `tests/unit/test_check_template.py`, `tests/unit/test_compat.py`, `tests/unit/test_config.py`, `tests/unit/test_doclib.py`, `tests/unit/test_events.py`, `tests/unit/test_guard.py`, `tests/unit/test_help.py`, `tests/unit/test_init.py`, `tests/unit/test_managed.py`, `tests/unit/test_metrics.py`, `tests/unit/test_records.py`, `tests/unit/test_replay.py`, `tests/unit/test_replay_judges.py`, `tests/unit/test_report.py`, `tests/unit/test_run.py`, `tests/unit/test_run_checks.py`, `tests/unit/test_session_context.py`, `tests/unit/test_signals.py`, `tests/unit/test_status.py`, `tests/unit/test_team.py`, `tests/unit/test_upgrade.py`, `tests/unit/test_words.py`, `tests/unit/test_workflow.py`, `uv.lock`

### 결과
- v1.0 완료 기준 열둘을 모두 충족으로 확인했다. 기준 1, 3, 8, 9, 10은 사용자가 확인했고, 기준 11에는 Codex가 직접 커밋하지 못하는 한계가 남아 있다.
- 다시 볼 문서 절: knowledge/semantic/design/Agents.md#83-hook-정규-이벤트-하나-어댑터-둘 ↔ src/projinit/check_hooks.py#HOOK_ROOTS: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Agents.md#83-hook-정규-이벤트-하나-어댑터-둘 ↔ src/projinit/check_hooks.py#HOOK_SPECS: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Agents.md#83-hook-정규-이벤트-하나-어댑터-둘 ↔ src/projinit/check_hooks.py#agent_hook_command: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Agents.md#83-hook-정규-이벤트-하나-어댑터-둘 ↔ src/projinit/check_hooks.py#agent_hooks: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Agents.md#83-hook-정규-이벤트-하나-어댑터-둘 ↔ src/projinit/run_checks.py#edited_paths: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#1-실행-방법 ↔ src/projinit/cli.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#11-설정 ↔ src/projinit/config.py#Config.template_values: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#11-설정 ↔ src/projinit/config.py#Project.code_roots: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#11-설정 ↔ src/projinit/config.py#Project.doc_path: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#11-설정 ↔ src/projinit/config.py#Project.entry_doc: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#11-설정 ↔ src/projinit/config.py#Project.in_materials: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#11-설정 ↔ src/projinit/config.py#Project.in_private: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#11-설정 ↔ src/projinit/config.py#Project.index_doc: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#11-설정 ↔ src/projinit/config.py#Project.knowledge_dir: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#11-설정 ↔ src/projinit/config.py#Project.legacy_dir: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#11-설정 ↔ src/projinit/config.py#Project.private_dir: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#11-설정 ↔ src/projinit/config.py#Project.reference_dir: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#11-설정 ↔ src/projinit/config.py#load_config: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#14-템플릿-일치-검사기 ↔ src/projinit/check_template.py#check_common_files: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#15-자료-폴더-검사기 ↔ src/projinit/check_docs.py#check_links: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; … 외 110개

### 검증
- check_docs, check_tasks 통과, 기준마다의 근거는 V1Readiness.md


## M22-T3 실제 프로젝트 셋 이상을 1.0으로 올리기

- 시작일: 2026-12-30
- 완료일: 2026-12-30
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 사용자가 실제로 쓰는 프로젝트 셋 이상을 1.0으로 올리고 결과를 완료 기준 점검에 적는다.

### 진행 기록
- 2026-12-30: 작업을 시작했다.
- 2026-12-30: 완료 절차의 `facts` 절차: 올리지 않음: 점검 결과는 V1Readiness.md에 있다.
- 2026-12-30: 완료 절차의 정본 병합: V1Readiness.md 1절

### 결정 사항
- 없음

### 변경 파일
- `knowledge/semantic/vision/V1Readiness.md`

### 결과
- 사용자가 실제 프로젝트 셋 이상을 1.0으로 올렸다고 알려 완료 기준 3을 충족으로 고쳤다.

### 검증
- 사용자 확인. 리드가 프로젝트별 실행 기록을 따로 보지는 않았다. check_docs, check_tasks 통과


## M22-T5 v1.0.0 릴리스

- 시작일: 2026-12-28
- 완료일: 2026-12-29
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-28: 작업을 시작했다.
- 2026-12-29: 완료 절차의 `facts` 절차: 없음
- 2026-12-29: 완료 절차의 정본 병합: README.md, README.ko.md, knowledge/semantic/design/Compatibility.md

### 결정 사항
- 없음

### 변경 파일
- `README.ko.md`, `README.md`, `plugins/projinit/.claude-plugin/plugin.json`, `plugins/projinit/plugin.json`, `pyproject.toml`, `tests/unit/test_run_checks.py`, `uv.lock`

### 결과
- v1.0.0을 릴리스했다: PR #74 병합(09c63e1), 태그 v1.0.0과 GitHub 릴리스, uvx 설치로 새 프로젝트 init과 check 통과, 두 템플릿 저장소를 1.0.0으로 갱신(projinit-template 290868a, projinit-template-en c81cb37, 영어판에 한국어 없음)
- 다시 볼 문서 절: knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행 ↔ tests/unit/test_run_checks.py#PreCommitStagedTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다

### 검증
- CI: verify, Ubuntu·Windows 설치 흐름, Windows 테스트 다섯 묶음 통과. macOS는 러너가 없어 로컬 install-flow smoke: ok


## M22-T4 README를 영어판과 한국어판 두 가지로 새로 쓰기: 영어판은 번역이 아니라 읽는 사람과 써야 할 내용을 분석해 목차부터 새로 짜고, 한국어판도 1.0 기준으로 고친다

- 시작일: 2026-12-28
- 완료일: 2026-12-28
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-28: 작업을 시작했다.
- 2026-12-28: 완료 절차의 `facts` 절차: README는 정본 문서의 안내라 사실 목록에 올리지 않음
- 2026-12-28: 완료 절차의 정본 병합: README.md, README.ko.md. 설계·규칙 문서는 바뀌지 않음

### 결정 사항
- 없음

### 변경 파일
- `knowledge/episodic/Board.md`

### 결과
- 두 README를 1.0 기준으로 새로 썼다. 영어판은 읽는 사람 분석에서 목차를 새로 짰고(english), 한국어판은 같은 목차로 리드가 고쳤다(각 395줄)

### 검증
- test_help·test_release·test_check_materials·test_language_parity 78 OK, check_docs 통과, 평가자가 명령·기본값·경로를 코드와 대어 봄


## M22-T2 호환성 약속을 문서로 정하고 검사로 지키기

- 시작일: 2026-12-27
- 완료일: 2026-12-27
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-27: 작업을 시작했다.
- 2026-12-27: 사용자 결정 E316을 비전 8절에 적고, 설계 문서와 공개 표면 검사를 core에 맡겼다(E317)
- 2026-12-27: 완료 절차의 `facts` 절차: 약속의 범위와 바꾸는 법은 비전 8절과 Compatibility.md에 정본으로 있어 올리지 않음
- 2026-12-27: 완료 절차의 정본 병합: VisionV1.md 8절, Compatibility.md(새), Upgrade.md 2절, 도움말 upgrade 주제(두 언어)

### 결정 사항
- 없음

### 변경 파일
- `.claude/skills/team-review/SKILL.md`, `.projinit/base/.claude/skills/team-review/SKILL.md`, `knowledge/episodic/Board.md`, `knowledge/semantic/vision/VisionV1.md`, `src/projinit/templates/en/skills/team-review/SKILL.md`, `src/projinit/templates/ko/skills/team-review/SKILL.md`

### 결과
- 1.0 호환성 약속을 Compatibility.md로 정하고, 공개 표면 목록(tests/unit/surface-1.0.json)에서 사라지거나 목록 없이 생긴 것을 test_compat이 잡는다

### 검증
- 단위 863 OK, 시나리오 143 OK(1 건너뜀), tests.compat 차이 없음, 평가자 재실행 같음
