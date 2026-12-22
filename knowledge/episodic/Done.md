# 완료

이 문서는 끝난 작업의 상세 기록이다. 최신 기록이 맨 위에 온다. 기록 형식은 [작업 관리 규칙](../procedural/TaskRule.md#5-기록-형식)을 따르며, 할 일 목록은 [로드맵](../prospective/Roadmap.md)과 [이슈](../prospective/Issue.md)에 있다. 닫힌 마일스톤의 기록은 [작업 관리 규칙](../procedural/TaskRule.md#47-완료-기록-보관)에 따라 보관 문서로 옮긴다. 보관 문서: [M0 규칙 체계 정비](Done-M0.md), [M1 검사기 패키지](Done-M1.md), [M2 초기화](Done-M2.md), [M3 갱신](Done-M3.md), [M4 첫 적용](Done-M4.md), [M5 갱신](Done-M5.md), [M6 자료 폴더](Done-M6.md), [M7 테스트 체계](Done-M7.md), [M8 Codex 지원](Done-M8.md), [M9 리드·작업자 팀](Done-M9.md), [M10 긴 자율 작업](Done-M10.md), [M11 장기 메모리](Done-M11.md), [M12 v1.0 비전](Done-M12.md), [M13 기록 명령과 가벼운 규칙](Done-M13.md), [M14 안전한 갱신](Done-M14.md), [M15 두 에이전트 같은 수준](Done-M15.md), [M16 추적과 어긋남, 기억 점검](Done-M16.md), [M17 긴 실행, 팀, Orca 결합](Done-M17.md), [M18 측정](Done-M18.md). 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.


## M19-T5 ProjInit 쪽 보고용 이슈 양식과 라벨, 받은 보고를 이슈로 분류하는 절차

- 시작일: 2026-12-22
- 완료일: 2026-12-22
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-22: 작업을 시작했다.
- 2026-12-22: 완료 절차의 `facts` 절차: 올리지 않음: 양식과 절차는 설계 문서 7절이 정본이다
- 2026-12-22: 완료 절차의 정본 병합: Learning.md 7.1·7.2절

### 결정 사항
- 없음

### 변경 파일
- `.DS_Store`, `.github/ISSUE_TEMPLATE/feedback.yml`, `.projinit/base/knowledge/procedural/TaskRule.md`, `knowledge/episodic/Board.md`, `knowledge/procedural/TaskRule.md`, `knowledge/semantic/design/Learning.md`, `knowledge/semantic/design/Templates.md`, `src/projinit/template.py`, `src/projinit/templates/knowledge/procedural/TaskRule.md`

### 결과
- ProjInit 저장소에 개선 보고용 이슈 양식(feedback.yml)과 라벨 feedback, triaged를 만들고, 받은 보고를 이슈 문서로 분류하는 절차와 양식을 채우는 링크 형식을 Learning.md 7절에 적었다
- 다시 볼 문서 절: knowledge/semantic/design/Templates.md#11-규칙-문서-크기-예산 ↔ src/projinit/template.py#RULE_DOCS_BUDGET: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다

### 검증
- check_docs, check_tasks, check_template, check_pointers 통과. core가 같은 작업 트리에서 M19-T2를 하는 중이라 전체 단위 테스트는 T2 수락 때 돌린다. 양식 YAML 구문 확인


## M19-T1 설계: 규칙 후보 모으기, 결정적 관문, 규칙 항목 ID와 쓰임 세기, 동의형 개선 보고의 설정·신호·거르기·보내기

- 시작일: 2026-12-22
- 완료일: 2026-12-22
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-22: 작업을 시작했다.
- 2026-12-22: 완료 절차의 `facts` 절차: S14: 규칙 항목 ID, 관문 상한과 승인 경로, 초안 위치
- 2026-12-22: 완료 절차의 정본 병합: 새 설계 문서 Learning.md와 인덱스 링크

### 결정 사항
- 없음

### 변경 파일
- `.DS_Store`, `knowledge/index.md`, `knowledge/semantic/design/Learning.md`, `projinit.toml`

### 결과
- 배우는 고리 설계(Learning.md): 신호 기록, 규칙 항목 ID와 쓰임, 규칙 후보, 규칙 변경 관문, 동의형 개선 보고, 받은 보고 분류를 정하고 뒤 태스크에 의존·쓰기 범위·완료 조건을 적었다

### 검증
- `projinit check` 통과.
