# 완료

이 문서는 끝난 작업의 상세 기록이다. 최신 기록이 맨 위에 온다. 기록 형식은 [작업 관리 규칙](../procedural/TaskRule.md#5-기록-형식)을 따르며, 할 일 목록은 [로드맵](../prospective/Roadmap.md)과 [이슈](../prospective/Issue.md)에 있다. 닫힌 마일스톤의 기록은 [작업 관리 규칙](../procedural/TaskRule.md#47-완료-기록-보관)에 따라 보관 문서로 옮긴다. 보관 문서: [M0 규칙 체계 정비](Done-M0.md), [M1 검사기 패키지](Done-M1.md), [M2 초기화](Done-M2.md), [M3 갱신](Done-M3.md), [M4 첫 적용](Done-M4.md), [M5 갱신](Done-M5.md), [M6 자료 폴더](Done-M6.md), [M7 테스트 체계](Done-M7.md), [M8 Codex 지원](Done-M8.md), [M9 리드·작업자 팀](Done-M9.md), [M10 긴 자율 작업](Done-M10.md), [M11 장기 메모리](Done-M11.md), [M12 v1.0 비전](Done-M12.md), [M13 기록 명령과 가벼운 규칙](Done-M13.md), [M14 안전한 갱신](Done-M14.md), [M15 두 에이전트 같은 수준](Done-M15.md), [M16 추적과 어긋남, 기억 점검](Done-M16.md), [M17 긴 실행, 팀, Orca 결합](Done-M17.md), [M18 측정](Done-M18.md), [M19 배우는 고리와 개선 보고](Done-M19.md), [M20 처음 쓰는 경험과 도움말](Done-M20.md). 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.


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
