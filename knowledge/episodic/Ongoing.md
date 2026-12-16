# 진행 중

이 문서는 지금 진행 중인 작업의 상세 내역을 적는다. 작업을 시작하면 항목을 추가하고, 끝나면 항목을 [완료](Done.md)로 옮기고 이 문서에서 지운다. 기록 형식과 흐름은 [작업 관리 규칙](../procedural/TaskRule.md#4-작업-흐름)을 따르며, 할 일 목록은 [로드맵](../prospective/Roadmap.md)과 [이슈](../prospective/Issue.md)에 있다. 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.


## M13-T2 작업 기록 명령

- 시작일: 2026-12-17
- 근거 문서: [기록 명령 설계](../semantic/design/Records.md#31-작업-projinit-task)
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- `task start|log|decide|files|done|cancel|show`를 `records.py`로 구현하고 `projinit task`로 연결한다.
- 자리표시 줄을 기록 보존 검사에서 빼고, `check_tasks`의 검사를 `collect_problems`로 꺼내 명령이 쓰기 전후에 쓴다.
- 작업 관리 규칙과 검증 도구에 명령을 적는다.

### 진행 기록
- 2026-12-17: 작업 관리 규칙(4.1, 4.2, 4.3, 4.4의 명령, 4.5와 6.5의 자리표시 줄), 검증 도구 19절 기록 명령, 검사기 설계 25절을 적고 `records.py` 목업을 두었다. `check_tasks`의 `main`에서 검사를 `collect_problems`로 꺼냈다.
