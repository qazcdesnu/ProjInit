# 진행 중

이 문서는 지금 진행 중인 작업의 상세 내역을 적는다. 작업을 시작하면 항목을 추가하고, 끝나면 항목을 [완료](Done.md)로 옮기고 이 문서에서 지운다. 기록 형식과 흐름은 [작업 관리 규칙](../procedural/TaskRule.md#4-작업-흐름)을 따르며, 할 일 목록은 [로드맵](../prospective/Roadmap.md)과 [이슈](../prospective/Issue.md)에 있다. 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.

## I45 팀의 PR 단위와 실행 환경이 정한 브랜치

- 시작일: 2026-12-16
- 근거 문서: [팀 운영 설계](../semantic/design/Team.md#7-검사-커밋-브랜치)
- 참고 자료: 없음
- 관련 이슈: I45

### 계획
- 팀을 켜면 PR 단위를 마일스톤으로 하고, I44의 대표 작업 브랜치 규칙을 마일스톤 브랜치로 바꾼다.
- 설정에 실행 환경이 정한 브랜치 패턴(예: `claude/*`)을 두고, 그 브랜치는 이름 검사를 건너뛰고 PR 제목으로 작업 ID를 본다.
- Claude Code를 클라우드 환경에서 실행할 때 ProjInit의 다른 가정(git hook 설정, `gh` 로그인, `uvx` 네트워크)이 깨지는지 확인하고 함께 고친다.
- 버전을 0.6.3으로 올리고 릴리스한다(E27).

### 진행 기록
- 2026-12-16: 다른 프로젝트의 클라우드 세션이 정해진 브랜치(`claude/…`)에만 push할 수 있어 브랜치 이름 검사와 부딪혔고, 팀에서 함께 시작한 작업(M1-T1, I2)이 대표 작업 브랜치에 들어가 브랜치 이름과 PR 내용이 어긋났다(E26). 고쳐서 v0.6.3으로 내기로 했다(E27).

- 2026-12-16: 클라우드 세션의 공식 문서를 조사했다. 새로 클론해 `core.hooksPath`가 없고, GitHub 프록시가 GraphQL과 태그 push를 막아 `gh pr create`가 403이며, 저장소 hook은 저장소 하나로 연 세션에서만 실린다. github.com과 PyPI는 기본 네트워크에서 열려 있고 `uv`가 깔려 있어 `uvx`로 ProjInit을 받는 데는 문제가 없다. 팀 운영 설계 7·13절, 검사기 설계 10·11·16·23절, PR 규칙, 작업 관리 규칙, 팀 규칙, 검증 도구, `team-assign`을 고치고 `is_host_branch`, `ensure_hooks_path`를 목업으로 두었다.

### 결정 사항
- 팀이면 PR 단위를 마일스톤으로 하고 I44의 대표 작업 브랜치 규칙은 없앤다(사용자 결정, E27).
- `host_branches`의 기본값을 `claude/*`로 둔다. 클라우드 세션을 따로 설정하지 않고 쓸 수 있게 하기 위해서다(리드 판단).
- 팀을 켤 때만 PR 단위를 바꾸고, 팀이 켜진 채 `task`로 바꾸는 것은 막지 않는다. 사용자가 원하면 작업 하나씩 맡기면 되기 때문이다(리드 판단).

### 변경 파일
- `src/projinit/check_commits.py`, `src/projinit/config.py`, `src/projinit/session_context.py`, `src/projinit/team.py`, 테스트
- `src/projinit/templates/knowledge/procedural/`(`TeamRule.md`, `PullRequestRule.md`, `TaskRule.md`, `VerificationTools.md`), `src/projinit/templates/.claude/skills/team-assign/SKILL.md`, 공통 파일
- `knowledge/semantic/design/Team.md`, `knowledge/semantic/design/Checkers.md`, `README.md`
