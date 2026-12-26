# 완료

이 문서는 끝난 작업의 상세 기록이다. 최신 기록이 맨 위에 온다. 기록 형식은 [작업 관리 규칙](../procedural/TaskRule.md#5-기록-형식)을 따르며, 할 일 목록은 [로드맵](../prospective/Roadmap.md)과 [이슈](../prospective/Issue.md)에 있다. 닫힌 마일스톤의 기록은 [작업 관리 규칙](../procedural/TaskRule.md#47-완료-기록-보관)에 따라 보관 문서로 옮긴다. 보관 문서: [M0 규칙 체계 정비](Done-M0.md), [M1 검사기 패키지](Done-M1.md), [M2 초기화](Done-M2.md), [M3 갱신](Done-M3.md), [M4 첫 적용](Done-M4.md), [M5 갱신](Done-M5.md), [M6 자료 폴더](Done-M6.md), [M7 테스트 체계](Done-M7.md), [M8 Codex 지원](Done-M8.md), [M9 리드·작업자 팀](Done-M9.md), [M10 긴 자율 작업](Done-M10.md), [M11 장기 메모리](Done-M11.md), [M12 v1.0 비전](Done-M12.md), [M13 기록 명령과 가벼운 규칙](Done-M13.md), [M14 안전한 갱신](Done-M14.md), [M15 두 에이전트 같은 수준](Done-M15.md), [M16 추적과 어긋남, 기억 점검](Done-M16.md), [M17 긴 실행, 팀, Orca 결합](Done-M17.md), [M18 측정](Done-M18.md), [M19 배우는 고리와 개선 보고](Done-M19.md), [M20 처음 쓰는 경험과 도움말](Done-M20.md). 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.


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
