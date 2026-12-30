# 완료

이 문서는 끝난 작업의 상세 기록이다. 최신 기록이 맨 위에 온다. 기록 형식은 [작업 관리 규칙](../procedural/TaskRule.md#5-기록-형식)을 따르며, 할 일 목록은 [로드맵](../prospective/Roadmap.md)과 [이슈](../prospective/Issue.md)에 있다. 닫힌 마일스톤의 기록은 [작업 관리 규칙](../procedural/TaskRule.md#47-완료-기록-보관)에 따라 보관 문서로 옮긴다. 보관 문서: [M0 규칙 체계 정비](Done-M0.md), [M1 검사기 패키지](Done-M1.md), [M2 초기화](Done-M2.md), [M3 갱신](Done-M3.md), [M4 첫 적용](Done-M4.md), [M5 갱신](Done-M5.md), [M6 자료 폴더](Done-M6.md), [M7 테스트 체계](Done-M7.md), [M8 Codex 지원](Done-M8.md), [M9 리드·작업자 팀](Done-M9.md), [M10 긴 자율 작업](Done-M10.md), [M11 장기 메모리](Done-M11.md), [M12 v1.0 비전](Done-M12.md), [M13 기록 명령과 가벼운 규칙](Done-M13.md), [M14 안전한 갱신](Done-M14.md), [M15 두 에이전트 같은 수준](Done-M15.md), [M16 추적과 어긋남, 기억 점검](Done-M16.md), [M17 긴 실행, 팀, Orca 결합](Done-M17.md), [M18 측정](Done-M18.md), [M19 배우는 고리와 개선 보고](Done-M19.md), [M20 처음 쓰는 경험과 도움말](Done-M20.md), [M21 언어를 고르는 템플릿](Done-M21.md), [M23 Antigravity 지원](Done-M23.md), [M24 검사·CI 속도와 구조 정비](Done-M24.md), [M22 v1.0](Done-M22.md). 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.


## M25-T2 Codex hook 재승인 줄이기: hook 명령이 버전을 설정에서 읽어, 버전을 올려도 `/hooks`에서 다시 승인하지 않게 한다

- 시작일: 2026-12-30
- 완료일: 2026-12-30
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- Codex hook 명령이 projinit.toml에서 버전을 읽게 하고(Agents.md 8.3절), 갱신 뒤 승인이 필요할 때만 알린다. 규칙 문서와 도움말도 맞춘다.

### 진행 기록
- 2026-12-30: 작업을 시작했다.
- 2026-12-30: 완료 절차의 `facts` 절차: 올리지 않음: 설계 문서로 충분하다
- 2026-12-30: 완료 절차의 정본 병합: Agents.md 8.3절, VerificationTools.md 9절, 도움말 agents

### 결정 사항
- 없음

### 변경 파일
- `.projinit/base/knowledge/procedural/VerificationTools.md`, `README.ko.md`, `README.md`, `knowledge/episodic/Board.md`, `knowledge/index.md`, `knowledge/procedural/VerificationTools.md`, `knowledge/semantic/design/Agents.md`, `knowledge/semantic/design/Language.md`, `plugins/projinit/.claude-plugin/plugin.json`, `plugins/projinit/plugin.json`, `plugins/projinit/skills/projinit-init/SKILL.md`, `plugins/projinit/skills/projinit-upgrade/SKILL.md`, `pyproject.toml`, `src/projinit/agents.py`, `src/projinit/check_hooks.py`, `src/projinit/feedback.py`, `src/projinit/help/en/agents.md`, `src/projinit/help/ko/agents.md`, `src/projinit/init.py`, `src/projinit/lang/__init__.py`, `src/projinit/lang/en.py`, `src/projinit/rules.py`, `src/projinit/template.py`, `src/projinit/templates/en/knowledge/procedural/VerificationTools.md`, `src/projinit/templates/ko/knowledge/procedural/VerificationTools.md`, `src/projinit/upgrade.py`, `tests/unit/test_check_hooks.py`, `tests/unit/test_init.py`, `tests/unit/test_messages.py`, `tests/unit/test_upgrade.py`, `tests/unit/test_words.py`, `uv.lock`

### 결과
- Codex hook 명령이 projinit.toml에서 버전을 읽어 macOS와 Linux에서는 버전을 올려도 다시 승인하지 않는다. 초기화·갱신·README·도움말·플러그인이 승인 방법을 알린다
- 다시 볼 문서 절: knowledge/semantic/design/Agents.md#83-hook-정규-이벤트-하나-어댑터-둘 ↔ src/projinit/check_hooks.py#agent_hook_command: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Agents.md#83-hook-정규-이벤트-하나-어댑터-둘 ↔ src/projinit/check_hooks.py#agent_hooks: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Agents.md#88-에이전트-어댑터-레지스트리-m24-t4 ↔ src/projinit/agents.py#ADAPTERS: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Agents.md#88-에이전트-어댑터-레지스트리-m24-t4 ↔ src/projinit/agents.py#AgentAdapter: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#23-팀-켜고-끄기 ↔ src/projinit/template.py#render_common: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#5-테스트 ↔ tests/unit/test_check_hooks.py#CheckHooksTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#8-강제-장치-검사기 ↔ src/projinit/check_hooks.py#hook_commands: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행 ↔ src/projinit/check_hooks.py#hook_commands: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#4-낱말-표 ↔ tests/unit/test_words.py#EnglishRecordsTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#91-언어-패키지 ↔ src/projinit/lang/__init__.py#t: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#91-언어-패키지 ↔ src/projinit/lang/en.py#MESSAGES: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#91-언어-패키지 ↔ src/projinit/lang/en.py#WORDS: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#97-낱말-표 ↔ src/projinit/lang/en.py#WORDS: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#97-낱말-표 ↔ tests/unit/test_words.py#TableTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#98-메시지-표 ↔ src/projinit/doclib.py#problem_count: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#98-메시지-표 ↔ src/projinit/init.py#codex_start_hint: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#98-메시지-표 ↔ src/projinit/lang/en.py#MESSAGES: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#104-쓰임과-후보 ↔ src/projinit/rules.py#rule_candidates: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#122-이어-붙인-곳 ↔ src/projinit/init.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#141-설정과-명령 ↔ src/projinit/init.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; … 외 6개

### 검증
- tests.run 1078개, tests.compat 통과. 실제 Codex 0.175.0에서 버전만 다른 hook 셋의 해시가 같음


## I71 영어 메시지에서 문제 수가 아닌 개수(문서 수, 작업 수 등)가 한 건일 때도 복수형으로 나온다

- 시작일: 2026-12-30
- 완료일: 2026-12-30
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 영어 메시지 글에 {count:document|documents} 꼴로 단수와 복수를 함께 적고 t가 개수로 고르게 한다.

### 진행 기록
- 2026-12-30: 작업을 시작했다.
- 2026-12-30: 완료 절차의 `facts` 절차: 올리지 않음: 설계 문서로 충분하다
- 2026-12-30: 완료 절차의 정본 병합: Language.md 9.8절

### 결정 사항
- 없음

### 변경 파일
- `.projinit/base/knowledge/procedural/VerificationTools.md`, `README.ko.md`, `README.md`, `knowledge/episodic/Board.md`, `knowledge/index.md`, `knowledge/procedural/VerificationTools.md`, `knowledge/semantic/design/Agents.md`, `knowledge/semantic/design/Language.md`, `plugins/projinit/.claude-plugin/plugin.json`, `plugins/projinit/plugin.json`, `plugins/projinit/skills/projinit-init/SKILL.md`, `plugins/projinit/skills/projinit-upgrade/SKILL.md`, `pyproject.toml`, `src/projinit/agents.py`, `src/projinit/check_hooks.py`, `src/projinit/feedback.py`, `src/projinit/help/en/agents.md`, `src/projinit/help/ko/agents.md`, `src/projinit/init.py`, `src/projinit/lang/__init__.py`, `src/projinit/lang/en.py`, `src/projinit/rules.py`, `src/projinit/template.py`, `src/projinit/templates/en/knowledge/procedural/VerificationTools.md`, `src/projinit/templates/ko/knowledge/procedural/VerificationTools.md`, `src/projinit/upgrade.py`, `tests/unit/test_check_hooks.py`, `tests/unit/test_init.py`, `tests/unit/test_messages.py`, `tests/unit/test_upgrade.py`, `tests/unit/test_words.py`, `uv.lock`

### 결과
- 영어 메시지와 낱말 표의 개수 글이 1일 때 단수로 나온다. 형식 지정의 |로 단수와 복수를 함께 적고 t와 fill이 고른다
- 다시 볼 문서 절: knowledge/semantic/design/Agents.md#83-hook-정규-이벤트-하나-어댑터-둘 ↔ src/projinit/check_hooks.py#agent_hook_command: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Agents.md#83-hook-정규-이벤트-하나-어댑터-둘 ↔ src/projinit/check_hooks.py#agent_hooks: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Agents.md#88-에이전트-어댑터-레지스트리-m24-t4 ↔ src/projinit/agents.py#ADAPTERS: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Agents.md#88-에이전트-어댑터-레지스트리-m24-t4 ↔ src/projinit/agents.py#AgentAdapter: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#23-팀-켜고-끄기 ↔ src/projinit/template.py#render_common: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#5-테스트 ↔ tests/unit/test_check_hooks.py#CheckHooksTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#8-강제-장치-검사기 ↔ src/projinit/check_hooks.py#hook_commands: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#9-일괄-실행과-자동-실행 ↔ src/projinit/check_hooks.py#hook_commands: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#4-낱말-표 ↔ tests/unit/test_words.py#EnglishRecordsTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#91-언어-패키지 ↔ src/projinit/lang/__init__.py#t: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#91-언어-패키지 ↔ src/projinit/lang/en.py#MESSAGES: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#91-언어-패키지 ↔ src/projinit/lang/en.py#WORDS: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#97-낱말-표 ↔ src/projinit/lang/en.py#WORDS: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#97-낱말-표 ↔ tests/unit/test_words.py#TableTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#98-메시지-표 ↔ src/projinit/doclib.py#problem_count: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#98-메시지-표 ↔ src/projinit/init.py#codex_start_hint: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Language.md#98-메시지-표 ↔ src/projinit/lang/en.py#MESSAGES: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#104-쓰임과-후보 ↔ src/projinit/rules.py#rule_candidates: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#122-이어-붙인-곳 ↔ src/projinit/init.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Learning.md#141-설정과-명령 ↔ src/projinit/init.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; … 외 6개

### 검증
- tests.run 1078개, tests.compat 통과
