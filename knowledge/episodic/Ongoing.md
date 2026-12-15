# 진행 중

이 문서는 지금 진행 중인 작업의 상세 내역을 적는다. 작업을 시작하면 항목을 추가하고, 끝나면 항목을 [완료](Done.md)로 옮기고 이 문서에서 지운다. 기록 형식과 흐름은 [작업 관리 규칙](../procedural/TaskRule.md#4-작업-흐름)을 따르며, 할 일 목록은 [로드맵](../prospective/Roadmap.md)과 [이슈](../prospective/Issue.md)에 있다. 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.

## M9-T3 blackboard

- 시작일: 2026-12-15
- 근거 문서: [팀 운영 설계](../semantic/design/Team.md#5-blackboard)
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 팀 규칙에 blackboard 절을, 검증 도구에 blackboard 검사와 팀 hook 절을 쓰고, 검사기 설계에 20절을 더한다.
- `board.py`(형식 검사, `team-board` hook)를 만들고 작업 관리 검사기에 잇는다.
- 리드의 `team-assign` skill을 팀을 켠 프로젝트의 공통 파일로 더한다.

### 진행 기록
- 2026-12-15: M9-T2를 마치고 이어 시작했다. 규칙과 설계, skill을 썼다.

### 결정 사항
- hook이 기억하는 상태(본 해시, 일하는 작업자)는 `.projinit/`가 아니라 git 폴더 안(`.git/projinit/team/`)에 둔다. `.gitignore` 없이도 커밋되지 않는다(리드 판단).
- 팀 skill은 팀을 켠 프로젝트에만 공통 파일로 만든다. 팀 규칙 문서와 달리 꺼진 프로젝트에는 쓸모가 없다(리드 판단).
