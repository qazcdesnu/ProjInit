# 진행 중

이 문서는 지금 진행 중인 작업의 상세 내역을 적는다. 작업을 시작하면 항목을 추가하고, 끝나면 항목을 [완료](Done.md)로 옮기고 이 문서에서 지운다. 기록 형식과 흐름은 [작업 관리 규칙](../procedural/TaskRule.md#4-작업-흐름)을 따르며, 할 일 목록은 [로드맵](../prospective/Roadmap.md)과 [이슈](../prospective/Issue.md)에 있다. 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.

## M9-T6 팀 켜고 끄기와 team-setup

- 시작일: 2026-12-15
- 근거 문서: [팀 운영 설계](../semantic/design/Team.md#8-켜고-끄기와-명령)
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- `team on`, `team off`, `init --team`으로 팀을 켜고 끄고, 켜면 `.claude/settings.json`에 팀 hook을 더한다. 끄면 팀 skill과 역할 정의를 지운다.
- 역할을 정하는 `team-setup` skill을 Claude Code 공통 파일로 더한다.
- 팀 규칙, 검증 도구, 작업 관리 규칙의 skill 표, 검사기 설계 23절에 적는다.

### 진행 기록
- 2026-12-15: M9-T5를 마치고 이어 시작했다. 규칙, 설계, skill을 썼다.

### 결정 사항
- `team-setup` skill은 팀을 켜기 전에 써야 하므로 팀 skill과 달리 Claude Code의 공통 파일로 늘 둔다(리드 판단).
- 팀 hook은 따로 검사하지 않고 템플릿 일치 검사에 맡긴다. 팀을 켜면 설정 파일이 팀 hook을 더한 결과와 같아야 하기 때문이다(리드 판단, 설계 9절의 강제 장치 검사를 대신한다).
