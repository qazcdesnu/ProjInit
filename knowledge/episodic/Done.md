# 완료

이 문서는 끝난 작업의 상세 기록이다. 최신 기록이 맨 위에 온다. 기록 형식은 [작업 관리 규칙](../procedural/TaskRule.md#5-기록-형식)을 따르며, 할 일 목록은 [로드맵](../prospective/Roadmap.md)과 [이슈](../prospective/Issue.md)에 있다. 닫힌 마일스톤의 기록은 [작업 관리 규칙](../procedural/TaskRule.md#47-완료-기록-보관)에 따라 보관 문서로 옮긴다. 보관 문서: [M0 규칙 체계 정비](Done-M0.md), [M1 검사기 패키지](Done-M1.md), [M2 초기화](Done-M2.md), [M3 갱신](Done-M3.md), [M4 첫 적용](Done-M4.md), [M5 갱신](Done-M5.md), [M6 자료 폴더](Done-M6.md), [M7 테스트 체계](Done-M7.md), [M8 Codex 지원](Done-M8.md), [M9 리드·작업자 팀](Done-M9.md), [M10 긴 자율 작업](Done-M10.md), [M11 장기 메모리](Done-M11.md), [M12 v1.0 비전](Done-M12.md), [M13 기록 명령과 가벼운 규칙](Done-M13.md), [M14 안전한 갱신](Done-M14.md). 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.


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
