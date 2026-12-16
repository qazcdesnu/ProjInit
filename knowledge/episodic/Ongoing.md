# 진행 중

이 문서는 지금 진행 중인 작업의 상세 내역을 적는다. 작업을 시작하면 항목을 추가하고, 끝나면 항목을 [완료](Done.md)로 옮기고 이 문서에서 지운다. 기록 형식과 흐름은 [작업 관리 규칙](../procedural/TaskRule.md#4-작업-흐름)을 따르며, 할 일 목록은 [로드맵](../prospective/Roadmap.md)과 [이슈](../prospective/Issue.md)에 있다. 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.


## M13-T3 사건·사실·이슈 명령과 skill이 명령을 쓰게 바꾸기

- 시작일: 2026-12-17
- 근거 문서: [기록 명령 설계](../semantic/design/Records.md#33-이슈-projinit-issue)
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- issue add·done, event add, fact add·replace, run start·stop·resume·end를 records.py에 더하고 projinit issue, event, fact, run으로 연결한다.
- 작업 관리 규칙(4.6, 4.11, 4.14, 4.15)과 검증 도구 19절에 명령을 적고, events·facts skill이 명령을 쓰게 바꾼다.
- task done이 고른 변경 파일에 작업과 상관없는 작업 트리 변경이 들어가지 않게, 스테이징한 것이 있으면 그것만 쓴다.

### 진행 기록
- 2026-12-17: 작업을 시작했다.
- 2026-12-17: 작업 관리 규칙(4.6, 4.11, 4.14, 4.15), 검증 도구 19절, events·facts skill에 명령을 적고, 검사기 설계 25절에 issue_add, issue_done, event_add, fact_add, fact_replace, run_command, command_main을 적어 목업을 두었다.
- 2026-12-17: Codex용 events·facts skill 본문도 Claude Code와 같게 맞췄다.
