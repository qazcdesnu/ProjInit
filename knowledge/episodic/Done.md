# 완료

이 문서는 끝난 작업의 상세 기록이다. 최신 기록이 맨 위에 온다. 기록 형식은 [작업 관리 규칙](../procedural/TaskRule.md#5-기록-형식)을 따르며, 할 일 목록은 [로드맵](../prospective/Roadmap.md)과 [이슈](../prospective/Issue.md)에 있다. 닫힌 마일스톤의 기록은 [작업 관리 규칙](../procedural/TaskRule.md#47-완료-기록-보관)에 따라 보관 문서로 옮긴다. 보관 문서: [M0 규칙 체계 정비](Done-M0.md), [M1 검사기 패키지](Done-M1.md), [M2 초기화](Done-M2.md), [M3 갱신](Done-M3.md), [M4 첫 적용](Done-M4.md), [M5 갱신](Done-M5.md), [M6 자료 폴더](Done-M6.md), [M7 테스트 체계](Done-M7.md), [M8 Codex 지원](Done-M8.md), [M9 리드·작업자 팀](Done-M9.md), [M10 긴 자율 작업](Done-M10.md), [M11 장기 메모리](Done-M11.md), [M12 v1.0 비전](Done-M12.md), [M13 기록 명령과 가벼운 규칙](Done-M13.md), [M14 안전한 갱신](Done-M14.md), [M15 두 에이전트 같은 수준](Done-M15.md), [M16 추적과 어긋남, 기억 점검](Done-M16.md), [M17 긴 실행, 팀, Orca 결합](Done-M17.md), [M18 측정](Done-M18.md), [M19 배우는 고리와 개선 보고](Done-M19.md), [M20 처음 쓰는 경험과 도움말](Done-M20.md), [M21 언어를 고르는 템플릿](Done-M21.md), [M23 Antigravity 지원](Done-M23.md), [M24 검사·CI 속도와 구조 정비](Done-M24.md). 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.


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
