# 진행 중

이 문서는 지금 진행 중인 작업의 상세 내역을 적는다. 작업을 시작하면 항목을 추가하고, 끝나면 항목을 [완료](Done.md)로 옮기고 이 문서에서 지운다. 기록 형식과 흐름은 [작업 관리 규칙](../procedural/TaskRule.md#4-작업-흐름)을 따르며, 할 일 목록은 [로드맵](../prospective/Roadmap.md)과 [이슈](../prospective/Issue.md)에 있다. 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.

## I44 팀에서 독립 작업을 함께 맡기고 보고의 절대 경로를 바로 읽기

- 시작일: 2026-12-16
- 근거 문서: [팀 운영 설계](../semantic/design/Team.md#12-독립-작업-함께-맡기기-i44)
- 참고 자료: 없음
- 관련 이슈: I44

### 계획
- 팀 규칙 1절, `team-assign` skill, PR 규칙의 브랜치, 작업 관리 규칙 4.1에 서로 독립인 작업을 함께 맡기고 대표 작업 브랜치 하나에서 하는 규칙을 더한다.
- 보고 검사가 바꾼 파일의 절대 경로를 프로젝트 기준 경로로 바꿔 보게 한다(`report_path`).
- 버전을 0.6.2로 올리고 PR, 병합, 태그, 릴리스까지 한다(E25).

### 진행 기록
- 2026-12-16: 사용자가 작업자가 하나만 켜지는 것 같다며 병렬 실행이 망가졌는지 확인하라고 했다(E24). 헤드리스 세션(Haiku 4.5)에서 역할 둘(alpha `a/**`, beta `b/**`)의 칸을 한 응답에서 백그라운드로 띄우자 실행 시간이 겹쳤다(10:03:33~58, 10:03:36~04:01). 장치는 동작하고, 작업 하나 기준의 맡기기 절차와 작업마다 브랜치를 만드는 규칙 때문에 차례로 맡기게 됨을 확인했다. 같은 확인에서 작업자가 바꾼 파일을 절대 경로로 적자 보고 검사가 범위 밖으로 잘못 판단했다.
- 2026-12-16: 사용자가 세 가지를 고쳐 v0.6.2로 내라고 했다(E25). 팀 운영 설계 7·12절, 검사기 설계 22절, 팀 규칙, `team-assign`, PR 규칙, 작업 관리 규칙을 고치고 `report_path`를 목업으로 두었다.

### 결정 사항
- 함께 시작한 작업은 PR 단위가 작업이어도 대표 작업의 브랜치 하나에서 하고, PR 하나로 연다. 작업 폴더 하나에서 두 브랜치를 동시에 쓸 수 없고, 기존 브랜치 이름·PR 제목 형식으로 표현되기 때문이다(사용자 결정, E25).
- 작업마다 git worktree를 두는 방식은 쓰지 않는다. 기록 문서가 작업 트리마다 갈라지고 리드가 커밋할 곳이 여럿이 되기 때문이다(리드 판단).

### 변경 파일
- `src/projinit/report.py`, `tests/unit/test_report.py`
- `src/projinit/templates/knowledge/procedural/TeamRule.md`, `PullRequestRule.md`, `TaskRule.md`, `src/projinit/templates/.claude/skills/team-assign/SKILL.md`, 공통 파일(`init --refresh-common`)
- `knowledge/semantic/design/Team.md`, `knowledge/semantic/design/Checkers.md`
