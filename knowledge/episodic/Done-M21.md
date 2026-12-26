# 완료 보관 M21 언어를 고르는 템플릿

이 문서는 닫힌 마일스톤 M21의 완료 기록을 보관한다. 기록 형식은 [작업 관리 규칙](../procedural/TaskRule.md#5-기록-형식)을 따르며, 아직 닫히지 않은 마일스톤의 기록은 [완료](Done.md)에 있다.


## M21-T7 영어로 초기화한 프로젝트를 실제 에이전트로 확인하고 릴리스

- 시작일: 2026-12-26
- 완료일: 2026-12-26
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-26: 작업을 시작했다.
- 2026-12-26: 결정: 평가자가 읽지 못한 실제 실행 기록은 리드가 result.json으로 확인했다(검사 7개 통과, 101.6초, $0.70). 거부된 Bash 2건은 여러 명령을 한 줄로 이은 것이라 재생 실행기의 권한 설정에 걸렸고 규칙이 이끈 것이 아니다. 옛 커밋 재생의 낱말 차이는 Replay.md 6.6절에 적혀 있어 그대로 둔다
- 2026-12-26: 완료 절차의 `facts` 절차: 올리지 않음: Replay.md 6.6절에 있다
- 2026-12-26: 완료 절차의 정본 병합: Replay.md 2절, 6절, 6.6절, 7절

### 결정 사항
- 없음

### 변경 파일
- `.DS_Store`, `knowledge/semantic/design/Replay.md`, `tests/replay/project.py`, `tests/replay/scenario.py`, `tests/replay/scenarios/first-setup-en/finish.sh`, `tests/replay/scenarios/first-setup-en/hidden/first_task.py.tmpl`, `tests/replay/scenarios/first-setup-en/scenario.toml`, `tests/replay/scenarios/first-setup-en/solution-other-words.sh`, `tests/replay/scenarios/first-setup-en/solution.sh`, `tests/replay/scenarios/first-setup-en/work.sh`, `tests/replay/scenarios/first-setup-en/wrong-changed-setting.sh`, `tests/replay/scenarios/first-setup-en/wrong-korean.sh`, `tests/replay/scenarios/first-setup-en/wrong-no-setup-event.sh`, `tests/unit/test_replay.py`

### 결과
- 재생 시나리오에 language 키를 더하고 실행기가 언제나 언어를 명시해 초기화하게 했다(CI의 언어 문제도 풀림). 영어 프로젝트의 첫 작업 시나리오 first-setup-en을 더했고 실제 Claude Code로 한 번 돌려 통과했다(101.6초, 정가 환산 $0.70)
- 다시 볼 문서 절: knowledge/semantic/design/Replay.md#3-실행 ↔ tests/replay/project.py#build_workspace: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#3-실행 ↔ tests/replay/project.py#commit_start: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#3-실행 ↔ tests/unit/test_replay.py#RunTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#65-처음-쓰는-경험-first-setup과-guide-changes-setting ↔ tests/unit/test_replay.py#FirstRunTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#7-구현 ↔ tests/replay/project.py#BuildError: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#7-구현 ↔ tests/replay/project.py#Subject: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#7-구현 ↔ tests/replay/project.py#Workspace: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#7-구현 ↔ tests/replay/project.py#file_states: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#7-구현 ↔ tests/replay/project.py#prepare_subject: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#7-구현 ↔ tests/replay/project.py#remove_tree: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#7-구현 ↔ tests/replay/project.py#require_own_repository: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#7-구현 ↔ tests/replay/scenario.py#Check: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#7-구현 ↔ tests/replay/scenario.py#Scenario: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#7-구현 ↔ tests/replay/scenario.py#ScenarioError: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#7-구현 ↔ tests/replay/scenario.py#load_scenario: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#7-구현 ↔ tests/replay/scenario.py#load_scenarios: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다

### 검증
- 평가자가 재생 단위 테스트 62개를 두 언어 설정에서, verify first-setup-en·first-setup·guide-changes-setting을 확인했고 리드가 실제 실행 result.json을 확인했다


## M21-T6 영어 도움말, README를 영어와 한국어로 나누기, 플러그인 skill, 템플릿 저장소 도구

- 시작일: 2026-12-26
- 완료일: 2026-12-26
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-26: 작업을 시작했다.
- 포인터 확인: knowledge/semantic/design/Language.md → tests/unit/test_language_parity.py: M21-T5가 먼저 만든 테스트를 M21-T4가 9.6절에 링크했다. 절 내용이 테스트와 맞다
- 포인터 확인: knowledge/semantic/design/Language.md → tests/unit/test_language_parity.py#TemplateParityTest: M21-T5가 먼저 만든 테스트를 M21-T4가 9.6절에 링크했다. 절 내용이 테스트와 맞다
- 포인터 확인: knowledge/semantic/design/Language.md → tests/unit/test_language_parity.py#EnglishProjectTest: M21-T5가 먼저 만든 테스트를 M21-T4가 9.6절에 링크했다. 절 내용이 테스트와 맞다
- 2026-12-26: 결정: 평가자가 올린 셋은 사용자에게 묻지 않고 리드가 정했다. 사용자의 결정이 필요한 공개 모양이 아니기 때문이다. README 예의 버전은 릴리스 때 0.15.0으로 올리고, README의 reject criteria는 낱말 표대로 reject reasons로 고쳤다. done-when은 Done when 필드를 가리키는 글로 두었다. 비어 있는 도움말 구역은 core의 --language 뒤에 채운다
- 2026-12-26: 결정: 평가자가 올린 둘은 리드가 정했다. 다른 개수 메시지의 영어 복수형은 이슈로 올려 다음에 고치고, help 도구의 자기 메시지는 개발 도구라 지금 언어를 따르게 둔다
- 2026-12-26: 완료 절차의 `facts` 절차: 올리지 않음: Language.md 5.4절, 5.5절, 9.9절과 Guide.md 7절에 있다
- 2026-12-26: 완료 절차의 정본 병합: Language.md 9.9절, Guide.md 5.2절·7절·9.2절·12절, Package.md 11절, Agents.md 플러그인 절, Templates.md 11절

### 결정 사항
- 없음

### 변경 파일
- `.github/template/README.ko.md`, `.projinit/base/knowledge/procedural/DocumentationRule.md`, `.projinit/base/knowledge/procedural/TeamRule.md`, `knowledge/episodic/Board.md`, `knowledge/procedural/DocumentationRule.md`, `knowledge/procedural/TeamRule.md`, `knowledge/semantic/design/Guide.md`, `knowledge/semantic/design/Language.md`, `knowledge/semantic/design/LongRun.md`, `knowledge/semantic/design/Team.md`, `knowledge/semantic/design/Templates.md`, `knowledge/semantic/design/Trace.md`, `projinit.toml`, `src/projinit/board.py`, `src/projinit/check_commits.py`, `src/projinit/check_docs.py`, `src/projinit/check_hooks.py`, `src/projinit/check_materials.py`, `src/projinit/check_pointers.py`, `src/projinit/check_pr_order.py`, `src/projinit/check_rules.py`, `src/projinit/check_tasks.py`, `src/projinit/check_template.py`, `src/projinit/cli.py`, `src/projinit/code_index.py`, `src/projinit/config.py`, `src/projinit/events.py`, `src/projinit/facts.py`, `src/projinit/feedback.py`, `src/projinit/fragments.py`, `src/projinit/guard.py`, `src/projinit/handoff.py`, `src/projinit/help.py`, `src/projinit/init.py`, `src/projinit/lang/__init__.py`, `src/projinit/lang/en.py`, `src/projinit/managed.py`, `src/projinit/memory.py`, `src/projinit/records.py`, `src/projinit/report.py`, `src/projinit/rule_ids.py`, `src/projinit/rules.py`, `src/projinit/run_checks.py`, `src/projinit/session_context.py`, `src/projinit/signals.py`, `src/projinit/status.py`, `src/projinit/tasks.py`, `src/projinit/team.py`, `src/projinit/template.py`, `src/projinit/templates/ko/knowledge/procedural/DocumentationRule.md`, `src/projinit/templates/ko/knowledge/procedural/TeamRule.md`, `src/projinit/trace.py`, `src/projinit/upgrade.py`, `src/projinit/workflow.py`, `src/projinit/worktree.py`, `tests/unit/test_init.py`, `tests/unit/test_lang.py`, `tests/unit/test_messages.py`, `tests/unit/test_team.py`, `tests/unit/test_template.py`, `tests/unit/test_trace.py`, `tests/unit/test_upgrade.py`, `tests/unit/test_words.py`, `tests/unit/test_workflow.py`

### 결과
- 영어 도움말 한 벌과 두 언어의 처음 설정 주제에 언어 행을 더했다. README를 영어(README.md)와 한국어(README.ko.md)로 나눴고 도움말 구역 도구가 언어를 받는다. 빠진 도움말 검사가 두 언어를 본다. 플러그인 skill을 영어로 바꾸고 초기화 skill이 언어를 묻는다. 템플릿 저장소 도구가 언어를 받고 영어 템플릿 README를 더했다. 검증 도구의 설정 예에 language 키를 넣었다
- 다시 볼 문서 절: knowledge/semantic/design/Checkers.md#1-실행-방법 ↔ src/projinit/cli.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#10-커밋-메시지-검사기 ↔ src/projinit/check_commits.py#check_branch: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#10-커밋-메시지-검사기 ↔ src/projinit/check_commits.py#check_message: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#10-커밋-메시지-검사기 ↔ src/projinit/check_commits.py#check_pr_title: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#10-커밋-메시지-검사기 ↔ src/projinit/check_commits.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#11-설정 ↔ src/projinit/config.py#load_config: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#11-설정 ↔ src/projinit/config.py#report_config_error: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#13-pr-순서-검사기 ↔ src/projinit/check_pr_order.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#14-템플릿-일치-검사기 ↔ src/projinit/check_template.py#check_common_files: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#14-템플릿-일치-검사기 ↔ src/projinit/check_template.py#check_skills: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#14-템플릿-일치-검사기 ↔ src/projinit/check_template.py#check_version: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#14-템플릿-일치-검사기 ↔ src/projinit/check_template.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#15-자료-폴더-검사기 ↔ src/projinit/check_docs.py#check_links: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#15-자료-폴더-검사기 ↔ src/projinit/check_materials.py#check_legacy_frozen: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#15-자료-폴더-검사기 ↔ src/projinit/check_materials.py#check_listed: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#15-자료-폴더-검사기 ↔ src/projinit/check_materials.py#check_nested_git: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#15-자료-폴더-검사기 ↔ src/projinit/check_materials.py#check_private: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#15-자료-폴더-검사기 ↔ src/projinit/check_materials.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#15-자료-폴더-검사기 ↔ src/projinit/check_pointers.py#collect_code_pointers: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#16-세션-시작-안내 ↔ src/projinit/session_context.py#ensure_hooks_path: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; … 외 243개

### 검증
- 평가자가 english 몫(test_language_parity, 도움말 출력, README)과 core 몫(다섯 모듈 108개, 복수형, --root=, README 도구)을 확인했다. 작업자가 projinit check의 검사기 여덟 통과를 확인했다


## M21-T4 메시지 표: 메시지를 감싸고 영어 메시지를 채움

- 시작일: 2026-12-26
- 완료일: 2026-12-26
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-26: 작업을 시작했다.
- 2026-12-26: 완료 절차의 `facts` 절차: 올리지 않음: Language.md 5.1절과 9.8절에 있다. trace --json의 방향 값은 언어를 따른다(E263)
- 2026-12-26: 완료 절차의 정본 병합: Language.md 9.8절, Templates·Trace·Team·Guide·LongRun의 포인터

### 결정 사항
- 없음

### 변경 파일
- `knowledge/episodic/Board.md`, `src/projinit/templates/en/.agents/skills/start/agents/openai.yaml`, `src/projinit/templates/en/.githooks/.gitattributes`, `src/projinit/templates/en/.githooks/commit-msg`, `src/projinit/templates/en/.githooks/pre-commit`, `src/projinit/templates/en/.github/pull_request_template.md`, `src/projinit/templates/en/.github/workflows/projinit-upgrade.yml`, `src/projinit/templates/en/.github/workflows/verify.yml`, `src/projinit/templates/en/AGENTS.md`, `src/projinit/templates/en/CLAUDE.md`, `src/projinit/templates/en/knowledge/episodic/Done.md`, `src/projinit/templates/en/knowledge/episodic/Ongoing.md`, `src/projinit/templates/en/knowledge/index.md`, `src/projinit/templates/en/knowledge/procedural/CodeRule.md`, `src/projinit/templates/en/knowledge/procedural/CommitRule.md`, `src/projinit/templates/en/knowledge/procedural/DocumentationRule.md`, `src/projinit/templates/en/knowledge/procedural/MaterialRule.md`, `src/projinit/templates/en/knowledge/procedural/PullRequestRule.md`, `src/projinit/templates/en/knowledge/procedural/TaskRule.md`, `src/projinit/templates/en/knowledge/procedural/TeamRule.md`, `src/projinit/templates/en/knowledge/procedural/Traceability.md`, `src/projinit/templates/en/knowledge/procedural/VerificationTools.md`, `src/projinit/templates/en/knowledge/prospective/Issue.md`, `src/projinit/templates/en/knowledge/prospective/Roadmap.md`, `src/projinit/templates/en/projinit.toml`, `src/projinit/templates/en/skills/events/SKILL.md`, `src/projinit/templates/en/skills/facts/SKILL.md`, `src/projinit/templates/en/skills/feedback/SKILL.md`, `src/projinit/templates/en/skills/guide/SKILL.md`, `src/projinit/templates/en/skills/recall/SKILL.md`, `src/projinit/templates/en/skills/review/SKILL.md`, `src/projinit/templates/en/skills/start/SKILL.md`, `src/projinit/templates/en/skills/team-assign/SKILL.md`, `src/projinit/templates/en/skills/team-review/SKILL.md`, `src/projinit/templates/en/skills/team-setup/SKILL.md`, `src/projinit/templates/en/skills/workflow/SKILL.md`, `src/projinit/templates/en/team/evaluator.md`, `src/projinit/templates/en/team/worker.md`, `tests/unit/test_language_parity.py`

### 결과
- 사람에게 보이는 메시지 720개를 메시지 표(t)로 감싸고 영어 메시지를 채웠다. 영어 프로젝트에서 명령과 검사기가 영어로 말하고 한국어 출력은 전과 같다. 규칙 문서 크기 예산을 언어별로 나눴고 영어 개선 보고는 영어 양식을 연다
- 다시 볼 문서 절: knowledge/semantic/design/Checkers.md#1-실행-방법 ↔ src/projinit/cli.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#10-커밋-메시지-검사기 ↔ src/projinit/check_commits.py#check_branch: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#10-커밋-메시지-검사기 ↔ src/projinit/check_commits.py#check_message: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#10-커밋-메시지-검사기 ↔ src/projinit/check_commits.py#check_pr_title: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#10-커밋-메시지-검사기 ↔ src/projinit/check_commits.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#11-설정 ↔ src/projinit/config.py#load_config: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#11-설정 ↔ src/projinit/config.py#report_config_error: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#13-pr-순서-검사기 ↔ src/projinit/check_pr_order.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#14-템플릿-일치-검사기 ↔ src/projinit/check_template.py#check_common_files: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#14-템플릿-일치-검사기 ↔ src/projinit/check_template.py#check_skills: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#14-템플릿-일치-검사기 ↔ src/projinit/check_template.py#check_version: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#14-템플릿-일치-검사기 ↔ src/projinit/check_template.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#15-자료-폴더-검사기 ↔ src/projinit/check_docs.py#check_links: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#15-자료-폴더-검사기 ↔ src/projinit/check_materials.py#check_legacy_frozen: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#15-자료-폴더-검사기 ↔ src/projinit/check_materials.py#check_listed: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#15-자료-폴더-검사기 ↔ src/projinit/check_materials.py#check_nested_git: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#15-자료-폴더-검사기 ↔ src/projinit/check_materials.py#check_private: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#15-자료-폴더-검사기 ↔ src/projinit/check_materials.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#15-자료-폴더-검사기 ↔ src/projinit/check_pointers.py#collect_code_pointers: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#16-세션-시작-안내 ↔ src/projinit/session_context.py#ensure_hooks_path: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; … 외 232개

### 검증
- 작업자가 uv run projinit check 통과(테스트 949개)를 확인했고 평가자가 일곱 모듈 145개와 옛 코드와의 한국어 출력 32개 명령 비교, 영어 프로젝트의 메시지를 확인했다


## M21-T5 영어 규칙 문서, skill, 팀 파일, 처음 문서

- 시작일: 2026-12-26
- 완료일: 2026-12-26
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-26: 작업을 시작했다.
- 2026-12-26: 완료 절차의 `facts` 절차: 올리지 않음: Language.md 5.3절과 6절에 있다
- 2026-12-26: 완료 절차의 정본 병합: Templates.md 11절의 언어별 예산, Language.md 9.6

### 결정 사항
- 없음

### 변경 파일
- `.DS_Store`, `.projinit/base/knowledge/procedural/DocumentationRule.md`, `.projinit/base/knowledge/procedural/TeamRule.md`, `knowledge/episodic/Board.md`, `knowledge/procedural/DocumentationRule.md`, `knowledge/procedural/TeamRule.md`, `knowledge/semantic/design/Guide.md`, `knowledge/semantic/design/Language.md`, `knowledge/semantic/design/LongRun.md`, `knowledge/semantic/design/Team.md`, `knowledge/semantic/design/Templates.md`, `knowledge/semantic/design/Trace.md`, `projinit.toml`, `src/projinit/board.py`, `src/projinit/check_commits.py`, `src/projinit/check_docs.py`, `src/projinit/check_hooks.py`, `src/projinit/check_materials.py`, `src/projinit/check_pointers.py`, `src/projinit/check_pr_order.py`, `src/projinit/check_rules.py`, `src/projinit/check_tasks.py`, `src/projinit/check_template.py`, `src/projinit/cli.py`, `src/projinit/code_index.py`, `src/projinit/config.py`, `src/projinit/events.py`, `src/projinit/facts.py`, `src/projinit/feedback.py`, `src/projinit/fragments.py`, `src/projinit/guard.py`, `src/projinit/handoff.py`, `src/projinit/help.py`, `src/projinit/init.py`, `src/projinit/lang/__init__.py`, `src/projinit/lang/en.py`, `src/projinit/managed.py`, `src/projinit/memory.py`, `src/projinit/records.py`, `src/projinit/report.py`, `src/projinit/rule_ids.py`, `src/projinit/rules.py`, `src/projinit/run_checks.py`, `src/projinit/session_context.py`, `src/projinit/signals.py`, `src/projinit/status.py`, `src/projinit/tasks.py`, `src/projinit/team.py`, `src/projinit/template.py`, `src/projinit/templates/en/.agents/skills/start/agents/openai.yaml`, `src/projinit/templates/en/.githooks/.gitattributes`, `src/projinit/templates/en/.githooks/commit-msg`, `src/projinit/templates/en/.githooks/pre-commit`, `src/projinit/templates/en/.github/pull_request_template.md`, `src/projinit/templates/en/.github/workflows/projinit-upgrade.yml`, `src/projinit/templates/en/.github/workflows/verify.yml`, `src/projinit/templates/en/AGENTS.md`, `src/projinit/templates/en/CLAUDE.md`, `src/projinit/templates/en/knowledge/episodic/Done.md`, `src/projinit/templates/en/knowledge/episodic/Ongoing.md`, `src/projinit/templates/en/knowledge/index.md`, `src/projinit/templates/en/knowledge/procedural/CodeRule.md`, `src/projinit/templates/en/knowledge/procedural/CommitRule.md`, `src/projinit/templates/en/knowledge/procedural/DocumentationRule.md`, `src/projinit/templates/en/knowledge/procedural/MaterialRule.md`, `src/projinit/templates/en/knowledge/procedural/PullRequestRule.md`, `src/projinit/templates/en/knowledge/procedural/TaskRule.md`, `src/projinit/templates/en/knowledge/procedural/TeamRule.md`, `src/projinit/templates/en/knowledge/procedural/Traceability.md`, `src/projinit/templates/en/knowledge/procedural/VerificationTools.md`, `src/projinit/templates/en/knowledge/prospective/Issue.md`, `src/projinit/templates/en/knowledge/prospective/Roadmap.md`, `src/projinit/templates/en/projinit.toml`, `src/projinit/templates/en/skills/events/SKILL.md`, `src/projinit/templates/en/skills/facts/SKILL.md`, `src/projinit/templates/en/skills/feedback/SKILL.md`, `src/projinit/templates/en/skills/guide/SKILL.md`, `src/projinit/templates/en/skills/recall/SKILL.md`, `src/projinit/templates/en/skills/review/SKILL.md`, `src/projinit/templates/en/skills/start/SKILL.md`, `src/projinit/templates/en/skills/team-assign/SKILL.md`, `src/projinit/templates/en/skills/team-review/SKILL.md`, `src/projinit/templates/en/skills/team-setup/SKILL.md`, `src/projinit/templates/en/skills/workflow/SKILL.md`, `src/projinit/templates/en/team/evaluator.md`, `src/projinit/templates/en/team/worker.md`, `src/projinit/templates/ko/knowledge/procedural/DocumentationRule.md`, `src/projinit/templates/ko/knowledge/procedural/TeamRule.md`, `src/projinit/trace.py`, `src/projinit/upgrade.py`, `src/projinit/workflow.py`, `src/projinit/worktree.py`, `tests/unit/test_init.py`, `tests/unit/test_lang.py`, `tests/unit/test_language_parity.py`, `tests/unit/test_messages.py`, `tests/unit/test_team.py`, `tests/unit/test_template.py`, `tests/unit/test_trace.py`, `tests/unit/test_upgrade.py`, `tests/unit/test_words.py`, `tests/unit/test_workflow.py`

### 결과
- 영어 템플릿 한 벌(src/projinit/templates/en, 37개)을 썼다. 한국어와 같은 규칙, 같은 절 번호이고 기록 형식은 영어 낱말을 쓴다. 두 언어의 구조를 맞추는 test_language_parity를 더했다. 영어로 초기화한 빈 프로젝트가 검사를 통과한다
- 다시 볼 문서 절: knowledge/semantic/design/Checkers.md#1-실행-방법 ↔ src/projinit/cli.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#10-커밋-메시지-검사기 ↔ src/projinit/check_commits.py#check_branch: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#10-커밋-메시지-검사기 ↔ src/projinit/check_commits.py#check_message: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#10-커밋-메시지-검사기 ↔ src/projinit/check_commits.py#check_pr_title: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#10-커밋-메시지-검사기 ↔ src/projinit/check_commits.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#11-설정 ↔ src/projinit/config.py#load_config: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#11-설정 ↔ src/projinit/config.py#report_config_error: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#13-pr-순서-검사기 ↔ src/projinit/check_pr_order.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#14-템플릿-일치-검사기 ↔ src/projinit/check_template.py#check_common_files: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#14-템플릿-일치-검사기 ↔ src/projinit/check_template.py#check_skills: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#14-템플릿-일치-검사기 ↔ src/projinit/check_template.py#check_version: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#14-템플릿-일치-검사기 ↔ src/projinit/check_template.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#15-자료-폴더-검사기 ↔ src/projinit/check_docs.py#check_links: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#15-자료-폴더-검사기 ↔ src/projinit/check_materials.py#check_legacy_frozen: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#15-자료-폴더-검사기 ↔ src/projinit/check_materials.py#check_listed: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#15-자료-폴더-검사기 ↔ src/projinit/check_materials.py#check_nested_git: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#15-자료-폴더-검사기 ↔ src/projinit/check_materials.py#check_private: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#15-자료-폴더-검사기 ↔ src/projinit/check_materials.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#15-자료-폴더-검사기 ↔ src/projinit/check_pointers.py#collect_code_pointers: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#16-세션-시작-안내 ↔ src/projinit/session_context.py#ensure_hooks_path: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; … 외 232개

### 검증
- 평가자가 test_language_parity·test_words·test_template와 영어로 초기화한 임시 프로젝트의 검사기 여덟을 확인했다


## M21-T3 낱말 표: 검사기와 기록 명령이 기록 형식의 낱말을 표에서 읽고, 한국어와 영어 낱말을 채움

- 시작일: 2026-12-26
- 완료일: 2026-12-26
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-26: 작업을 시작했다.
- 2026-12-26: 완료 절차의 `facts` 절차: 올리지 않음: 낱말의 정본은 lang/ko.py, lang/en.py이고 Language.md 4절에 있다
- 2026-12-26: 완료 절차의 정본 병합: Language.md 4.2절, 4.3절, 9.7절, Learning.md의 영어 이슈 양식, Checkers·Team·Orca·Templates의 포인터

### 결정 사항
- 없음

### 변경 파일
- `.DS_Store`, `.github/ISSUE_TEMPLATE/feedback-en.yml`, `knowledge/semantic/design/Checkers.md`, `knowledge/semantic/design/Language.md`, `knowledge/semantic/design/Learning.md`, `knowledge/semantic/design/Orca.md`, `knowledge/semantic/design/Team.md`, `knowledge/semantic/design/Templates.md`, `src/projinit/board.py`, `src/projinit/check_commits.py`, `src/projinit/check_hooks.py`, `src/projinit/check_pointers.py`, `src/projinit/check_rules.py`, `src/projinit/check_tasks.py`, `src/projinit/check_template.py`, `src/projinit/doclib.py`, `src/projinit/events.py`, `src/projinit/facts.py`, `src/projinit/feedback.py`, `src/projinit/fragments.py`, `src/projinit/handoff.py`, `src/projinit/help.py`, `src/projinit/init.py`, `src/projinit/lang/__init__.py`, `src/projinit/lang/en.py`, `src/projinit/lang/ko.py`, `src/projinit/lang/table.py`, `src/projinit/managed.py`, `src/projinit/memory.py`, `src/projinit/orca.py`, `src/projinit/records.py`, `src/projinit/report.py`, `src/projinit/rules.py`, `src/projinit/run_checks.py`, `src/projinit/status.py`, `src/projinit/tasks.py`, `src/projinit/template.py`, `src/projinit/worktree.py`, `tests/unit/test_fragments.py`, `tests/unit/test_init.py`, `tests/unit/test_words.py`, `tests/unit/test_worktree.py`

### 결과
- 검사기와 기록 명령이 기록 형식의 낱말을 언어별 낱말 표(lang.words)에서 읽고 쓴다. 영어 낱말을 채웠고 명령 인자의 낱말은 대소문자를 가리지 않는다. macOS에서는 언어 변수가 없으면 시스템 언어를 읽는다. 한국어 프로젝트의 출력과 파일은 전과 같다. 영어 개선 보고 양식을 더했다
- 다시 볼 문서 절: knowledge/semantic/design/Agents.md#83-hook-정규-이벤트-하나-어댑터-둘 ↔ src/projinit/check_hooks.py#HOOK_SPECS: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Agents.md#83-hook-정규-이벤트-하나-어댑터-둘 ↔ src/projinit/check_hooks.py#agent_hooks: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#10-커밋-메시지-검사기 ↔ src/projinit/check_commits.py#check_message: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#10-커밋-메시지-검사기 ↔ src/projinit/check_commits.py#parse_subject: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#2-공통-모듈 ↔ src/projinit/doclib.py#Link: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#2-공통-모듈 ↔ src/projinit/doclib.py#extract_links: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#20-blackboard ↔ src/projinit/board.py#parse_board: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제 ↔ src/projinit/check_template.py#check_team_agents: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제 ↔ src/projinit/template.py#team_agent_files: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#22-보고와-평가-검사 ↔ src/projinit/board.py#parse_board: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#22-보고와-평가-검사 ↔ src/projinit/report.py#check_worker_report: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#22-보고와-평가-검사 ↔ src/projinit/report.py#team_report_main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#24-작업자-칸과-팀-스펙-동기화 ↔ src/projinit/report.py#team_report_main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#24-작업자-칸과-팀-스펙-동기화 ↔ src/projinit/template.py#team_agent_files: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ src/projinit/check_tasks.py#collect_problems: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ src/projinit/check_tasks.py#current_milestones: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ src/projinit/records.py#append_to_section: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ src/projinit/records.py#archive_milestone: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ src/projinit/records.py#event_add: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ src/projinit/records.py#fact_replace: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; … 외 65개

### 검증
- 작업자가 uv run projinit check 통과를 확인했고 평가자가 단위 테스트 전체 786개와 옛 코드와의 한국어 출력 비교를 확인했다


## M21-T2 언어 설정과 언어별 폴더: `language` 키, `init --language`, 한국어 템플릿 옮기기, `lang` 모듈의 뼈대

- 시작일: 2026-12-26
- 완료일: 2026-12-26
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-26: 작업을 시작했다.
- 2026-12-26: 완료 절차의 `facts` 절차: 올리지 않음: S17과 Language.md 9절에 있다
- 2026-12-26: 완료 절차의 정본 병합: Language.md 2.2절과 9절, Templates.md, Agents.md, Guide.md, Architecture.md, Checkers.md의 경로와 설정 키

### 결정 사항
- 없음

### 변경 파일
- `.DS_Store`, `.github/install-flow.sh`, `README.md`, `knowledge/semantic/Architecture.md`, `knowledge/semantic/design/Agents.md`, `knowledge/semantic/design/Checkers.md`, `knowledge/semantic/design/Guide.md`, `knowledge/semantic/design/Language.md`, `knowledge/semantic/design/Metrics.md`, `knowledge/semantic/design/Templates.md`, `projinit.toml`, `src/projinit/check_template.py`, `src/projinit/config.py`, `src/projinit/help.py`, `src/projinit/init.py`, `src/projinit/lang/__init__.py`, `src/projinit/lang/en.py`, `src/projinit/lang/ko.py`, `src/projinit/lang/table.py`, `src/projinit/template.py`, `src/projinit/templates/.agents/skills/start/agents/openai.yaml`, `src/projinit/templates/.githooks/.gitattributes`, `src/projinit/templates/.githooks/commit-msg`, `src/projinit/templates/.githooks/pre-commit`, `src/projinit/templates/.github/pull_request_template.md`, `src/projinit/templates/.github/workflows/projinit-upgrade.yml`, `src/projinit/templates/.github/workflows/verify.yml`, `src/projinit/templates/AGENTS.md`, `src/projinit/templates/CLAUDE.md`, `src/projinit/templates/knowledge/episodic/Done.md`, `src/projinit/templates/knowledge/episodic/Ongoing.md`, `src/projinit/templates/knowledge/index.md`, `src/projinit/templates/knowledge/procedural/CodeRule.md`, `src/projinit/templates/knowledge/procedural/CommitRule.md`, `src/projinit/templates/knowledge/procedural/DocumentationRule.md`, `src/projinit/templates/knowledge/procedural/MaterialRule.md`, `src/projinit/templates/knowledge/procedural/PullRequestRule.md`, `src/projinit/templates/knowledge/procedural/TaskRule.md`, `src/projinit/templates/knowledge/procedural/TeamRule.md`, `src/projinit/templates/knowledge/procedural/Traceability.md`, `src/projinit/templates/knowledge/procedural/VerificationTools.md`, `src/projinit/templates/knowledge/prospective/Issue.md`, `src/projinit/templates/knowledge/prospective/Roadmap.md`, `src/projinit/templates/ko/.agents/skills/start/agents/openai.yaml`, `src/projinit/templates/ko/.githooks/.gitattributes`, `src/projinit/templates/ko/.githooks/commit-msg`, `src/projinit/templates/ko/.githooks/pre-commit`, `src/projinit/templates/ko/.github/pull_request_template.md`, `src/projinit/templates/ko/.github/workflows/projinit-upgrade.yml`, `src/projinit/templates/ko/.github/workflows/verify.yml`, `src/projinit/templates/ko/AGENTS.md`, `src/projinit/templates/ko/CLAUDE.md`, `src/projinit/templates/ko/knowledge/episodic/Done.md`, `src/projinit/templates/ko/knowledge/episodic/Ongoing.md`, `src/projinit/templates/ko/knowledge/index.md`, `src/projinit/templates/ko/knowledge/procedural/CodeRule.md`, `src/projinit/templates/ko/knowledge/procedural/CommitRule.md`, `src/projinit/templates/ko/knowledge/procedural/DocumentationRule.md`, `src/projinit/templates/ko/knowledge/procedural/MaterialRule.md`, `src/projinit/templates/ko/knowledge/procedural/PullRequestRule.md`, `src/projinit/templates/ko/knowledge/procedural/TaskRule.md`, `src/projinit/templates/ko/knowledge/procedural/TeamRule.md`, `src/projinit/templates/ko/knowledge/procedural/Traceability.md`, `src/projinit/templates/ko/knowledge/procedural/VerificationTools.md`, `src/projinit/templates/ko/knowledge/prospective/Issue.md`, `src/projinit/templates/ko/knowledge/prospective/Roadmap.md`, `src/projinit/templates/ko/projinit.toml`, `src/projinit/templates/ko/skills/events/SKILL.md`, `src/projinit/templates/ko/skills/facts/SKILL.md`, `src/projinit/templates/ko/skills/feedback/SKILL.md`, `src/projinit/templates/ko/skills/guide/SKILL.md`, `src/projinit/templates/ko/skills/recall/SKILL.md`, `src/projinit/templates/ko/skills/review/SKILL.md`, `src/projinit/templates/ko/skills/start/SKILL.md`, `src/projinit/templates/ko/skills/team-assign/SKILL.md`, `src/projinit/templates/ko/skills/team-review/SKILL.md`, `src/projinit/templates/ko/skills/team-setup/SKILL.md`, `src/projinit/templates/ko/skills/workflow/SKILL.md`, `src/projinit/templates/ko/team/evaluator.md`, `src/projinit/templates/ko/team/worker.md`, `src/projinit/templates/projinit.toml`, `src/projinit/templates/skills/events/SKILL.md`, `src/projinit/templates/skills/facts/SKILL.md`, `src/projinit/templates/skills/feedback/SKILL.md`, `src/projinit/templates/skills/guide/SKILL.md`, `src/projinit/templates/skills/recall/SKILL.md`, `src/projinit/templates/skills/review/SKILL.md`, `src/projinit/templates/skills/start/SKILL.md`, `src/projinit/templates/skills/team-assign/SKILL.md`, `src/projinit/templates/skills/team-review/SKILL.md`, `src/projinit/templates/skills/team-setup/SKILL.md`, `src/projinit/templates/skills/workflow/SKILL.md`, `src/projinit/templates/team/evaluator.md`, `src/projinit/templates/team/worker.md`, `tests/__init__.py`, `tests/metrics/measure.py`, `tests/support.py`, `tests/unit/test_help.py`, `tests/unit/test_lang.py`, `tests/unit/test_metrics.py`, `tests/unit/test_records.py`, `tests/unit/test_template.py`

### 결과
- 프로젝트의 언어 설정(projinit.language, init --language, 컴퓨터의 언어로 고르기)을 만들고 템플릿을 templates/ko로 옮겼다. lang 패키지의 뼈대(use, current, detect, words, t)가 있다. 한국어 프로젝트는 init 출력 한 줄과 설정의 language 줄만 달라진다
- 다시 볼 문서 절: knowledge/semantic/design/Checkers.md#11-설정 ↔ src/projinit/config.py#Config.template_values: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#11-설정 ↔ src/projinit/config.py#load_config: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#14-템플릿-일치-검사기 ↔ src/projinit/check_template.py#check_common_files: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#19-팀-설정 ↔ src/projinit/config.py#load_config: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#23-팀-켜고-끄기 ↔ src/projinit/template.py#render: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#24-작업자-칸과-팀-스펙-동기화 ↔ src/projinit/config.py#load_config: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ tests/unit/test_records.py#CommandsTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#5-테스트 ↔ tests/support.py#RepoTestCase: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Guide.md#121-도움말-원본과-projinit-help-m20-t2 ↔ src/projinit/help.py#HELP_DIR: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Guide.md#121-도움말-원본과-projinit-help-m20-t2 ↔ src/projinit/help.py#UNGUIDED: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Guide.md#7-빠진-도움말-검사 ↔ src/projinit/help.py#UNGUIDED: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Guide.md#7-빠진-도움말-검사 ↔ tests/unit/test_help.py#MissingHelpTests: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#21-설정-키 ↔ src/projinit/config.py#Config: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#23-지금-언어 ↔ src/projinit/config.py#load_config: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#24-언어를-바꾸려-할-때 ↔ src/projinit/check_template.py#check_common_files: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#122-이어-붙인-곳 ↔ src/projinit/config.py#Config: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#122-이어-붙인-곳 ↔ src/projinit/init.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#141-설정과-명령 ↔ src/projinit/config.py#Config: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#141-설정과-명령 ↔ src/projinit/init.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Metrics.md#1-지표 ↔ tests/metrics/measure.py#rule_size: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; … 외 8개

### 검증
- 작업자가 uv run projinit check 통과를 확인했고 평가자가 단위 테스트 여섯 모듈 117개와 설치 흐름 smoke: ok를 다시 확인했다


## M21-T1 설계: 템플릿과 도움말의 언어 선택, 검사기 메시지, 기록 형식의 키워드, 기존 한국어 프로젝트

- 시작일: 2026-12-26
- 완료일: 2026-12-26
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-26: 작업을 시작했다.
- 2026-12-26: 완료 절차의 `facts` 절차: S17
- 2026-12-26: 완료 절차의 정본 병합: knowledge/semantic/design/Language.md를 새로 썼다

### 결정 사항
- 없음

### 변경 파일
- `.DS_Store`, `knowledge/index.md`, `knowledge/semantic/design/Language.md`, `projinit.toml`

### 결과
- 언어 선택 설계를 썼다: 설정 키와 기본 언어, 언어별 폴더, 낱말 표와 영어 낱말, 메시지 표, 두 언어를 맞추는 검사, 작업 나누기. 로드맵의 M21을 일곱 작업으로 다시 나눴다. 팀에 english 역할을 더했다

### 검증
- `projinit check` 통과.


## I70 README 도움말 구역 검사가 CRLF로 체크아웃한 README를 원본과 다르다고 본다(Windows)

- 시작일: 2026-12-24
- 완료일: 2026-12-26
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-24: 작업을 시작했다.
- 2026-12-26: 완료 절차의 `facts` 절차: 올리지 않음: Guide.md 12.3절에 적었다
- 2026-12-26: 완료 절차의 정본 병합: Guide.md 12.3절

### 결정 사항
- 없음

### 변경 파일
- `.DS_Store`, `knowledge/semantic/design/Guide.md`, `src/projinit/help.py`, `tests/unit/test_help.py`

### 결과
- README 도움말 구역을 원본과 견줄 때 구역 안의 줄 끝을 LF로 맞춘다. Windows의 CRLF 체크아웃에서도 같은 글이면 같다고 본다
- 다시 볼 문서 절: knowledge/semantic/design/Guide.md#7-빠진-도움말-검사 ↔ tests/unit/test_help.py#ReadmeRegionTests: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Guide.md#83-readme의-도움말-구역 ↔ src/projinit/help.py#rewrite_readme: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Guide.md#83-readme의-도움말-구역 ↔ tests/unit/test_help.py#ReadmeRegionTests: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다

### 검증
- 작업자가 projinit check 통과를 확인, test_help와 test_system 46개 통과, 평가자 수락 권고


## I69 first-setup의 커밋 검사가 CI(Ubuntu)에서 커밋하지 않은 답을 통과시킨다

- 시작일: 2026-12-24
- 완료일: 2026-12-24
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-24: 작업을 시작했다.
- 2026-12-24: 완료 절차의 `facts` 절차: 올리지 않음: Replay.md 2절에 적었다
- 2026-12-24: 완료 절차의 정본 병합: Replay.md 2절과 6.5절

### 결정 사항
- 없음

### 변경 파일
- `.DS_Store`, `knowledge/semantic/design/Replay.md`, `tests/replay/scenarios/first-setup/finish.sh`, `tests/replay/scenarios/first-setup/hidden/first_task.py.tmpl`, `tests/unit/test_replay.py`

### 결과
- Ubuntu의 sh(dash)는 . 의 인자를 파일에 전하지 않아 커밋하지 않은 답이 CI에서 커밋을 했다. finish.sh가 변수로 받게 하고, 커밋 검사가 git 실패를 통과로 삼키지 않게 했다

### 검증
- 단위 710개와 시나리오 139개 통과, verify 통과, 평가자 수락 권고
