# 완료

이 문서는 끝난 작업의 상세 기록이다. 최신 기록이 맨 위에 온다. 기록 형식은 [작업 관리 규칙](../procedural/TaskRule.md#5-기록-형식)을 따르며, 할 일 목록은 [로드맵](../prospective/Roadmap.md)과 [이슈](../prospective/Issue.md)에 있다. 닫힌 마일스톤의 기록은 [작업 관리 규칙](../procedural/TaskRule.md#47-완료-기록-보관)에 따라 보관 문서로 옮긴다. 보관 문서: [M0 규칙 체계 정비](Done-M0.md), [M1 검사기 패키지](Done-M1.md), [M2 초기화](Done-M2.md), [M3 갱신](Done-M3.md), [M4 첫 적용](Done-M4.md), [M5 갱신](Done-M5.md), [M6 자료 폴더](Done-M6.md), [M7 테스트 체계](Done-M7.md), [M8 Codex 지원](Done-M8.md), [M9 리드·작업자 팀](Done-M9.md), [M10 긴 자율 작업](Done-M10.md), [M11 장기 메모리](Done-M11.md), [M12 v1.0 비전](Done-M12.md), [M13 기록 명령과 가벼운 규칙](Done-M13.md), [M14 안전한 갱신](Done-M14.md), [M15 두 에이전트 같은 수준](Done-M15.md), [M16 추적과 어긋남, 기억 점검](Done-M16.md). 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.


## M17-T1 설계: 기계가 읽는 완료 조건, 반복 상한, 맥락 인계, 작업 의존성과 쓰기 범위 필드, 팀의 실험 표시와 worktree, Orca 최소 결합

- 시작일: 2026-12-18
- 완료일: 2026-12-18
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-18: 작업을 시작했다.
- 2026-12-18: 팀을 켜고 역할 넷(records, longrun, team, orca)을 모듈 배치로 정했다. 설정·명령 등록·템플릿·규칙 문서는 여러 역할이 함께 쓰므로 리드 범위에 두었다.
- 2026-12-18: 긴 실행과 병렬 작업 설계(`Parallel.md`)를 쓰고, 사용자가 정할 것 셋(R9 작업 필드, R10 기록 조각, R11 반복 상한)을 멈춤으로, 맥락 인계 방식(R12)을 잠정 결정으로 남겼다.
- 2026-12-18: 완료 절차의 `facts` 절차: 올리지 않음: 핵심 결정(R9~R11)이 사용자 검토 전이다
- 2026-12-18: 완료 절차의 정본 병합: 새 설계 문서 Parallel.md를 썼다. 고칠 기존 정본은 없다

### 결정 사항
- Stop hook은 완료 조건 명령을 돌리지 않고 `task done`과 작업자 보고 때만 돌린다. 문서만 고쳐도 hook이 임의 명령을 돌리는 길을 만들지 않기 위해서다(리드 판단).

### 변경 파일
- `.claude/agents/evaluator.md`, `.claude/agents/worker-1.md`, `.claude/agents/worker-2.md`, `.claude/agents/worker-3.md`, `.claude/agents/worker-4.md`, `.claude/settings.json`, `.claude/skills/team-assign/SKILL.md`, `.claude/skills/team-review/SKILL.md`, `.projinit/base/.claude/agents/evaluator.md`, `.projinit/base/.claude/agents/worker-1.md`, `.projinit/base/.claude/agents/worker-2.md`, `.projinit/base/.claude/agents/worker-3.md`, `.projinit/base/.claude/agents/worker-4.md`, `.projinit/base/.claude/settings.json`, `.projinit/base/.claude/skills/team-assign/SKILL.md`, `.projinit/base/.claude/skills/team-review/SKILL.md`, `knowledge/index.md`, `knowledge/prospective/ReviewQueue.md`, `knowledge/semantic/design/Parallel.md`, `projinit.toml`

### 결과
- 작업 필드, 반복 상한, 맥락 인계, 팀 격리와 자동 반려, Orca 최소 결합을 설계하고 팀 구성을 정했다.

### 검증
- `projinit check` 통과.
