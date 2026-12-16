# 완료

이 문서는 끝난 작업의 상세 기록이다. 최신 기록이 맨 위에 온다. 기록 형식은 [작업 관리 규칙](../procedural/TaskRule.md#5-기록-형식)을 따르며, 할 일 목록은 [로드맵](../prospective/Roadmap.md)과 [이슈](../prospective/Issue.md)에 있다. 닫힌 마일스톤의 기록은 [작업 관리 규칙](../procedural/TaskRule.md#47-완료-기록-보관)에 따라 보관 문서로 옮긴다. 보관 문서: [M0 규칙 체계 정비](Done-M0.md), [M1 검사기 패키지](Done-M1.md), [M2 초기화](Done-M2.md), [M3 갱신](Done-M3.md), [M4 첫 적용](Done-M4.md), [M5 갱신](Done-M5.md), [M6 자료 폴더](Done-M6.md), [M7 테스트 체계](Done-M7.md), [M8 Codex 지원](Done-M8.md), [M9 리드·작업자 팀](Done-M9.md), [M10 긴 자율 작업](Done-M10.md), [M11 장기 메모리](Done-M11.md), [M12 v1.0 비전](Done-M12.md). 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.


## M13-T1 기록 명령 설계

- 시작일: 2026-12-16
- 완료일: 2026-12-17
- 근거 문서: [기록 명령 설계](../semantic/design/Records.md)
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 작업 시작·완료, 이슈, 사건, 사실, 자율 실행 기록을 쓰는 명령과 `--json` 출력, 손 편집과 검사의 관계, 자리표시 줄 처리를 설계한다.
- 명령 이름과 출력은 1.0 호환성 약속의 대상인 공개 인터페이스라 미루지 않고 사용자에게 확인받는다.

### 진행 기록
- 2026-12-16: 사용자가 M13 진행을 맡겼다. 자율 실행 범위를 M13-T1 ~ M13으로 적었다.
- 2026-12-16: 작업 관리 규칙의 흐름과 형식, `check_tasks`·`events`·`facts`의 해석 함수, 지금의 `events` skill을 읽었다. M12에서 손 기록으로 막힌 두 경우(사건 번호, 이관 때 빠진 자리표시 줄)를 설계의 근거로 삼았다.
- 2026-12-16: 기록 명령 설계 문서를 썼다. 명령은 `task`(start, log, decide, files, done, cancel, show), `issue`(add, done), `event add`, `fact`(add, replace), `run`(start, stop, resume, end)으로 묶고, 모두 `--json`과 종료 코드 0·1·2를 쓴다. 자리표시 줄은 보존 검사에서 빼고 명령이 지운다.
- 2026-12-16: 설계를 사용자에게 확인받으려고 자율 실행을 멈췄다.
- 2026-12-17: 사용자가 설계를 그대로 확정했다(E39). 자율 실행을 다시 진행으로 바꿨다.
- 2026-12-17: 완료 절차의 `facts` 절차: 다시 쓸 새 결정이 없어 올리지 않았다. 설계는 기록 명령 설계 문서가 정본이다.

### 결정 사항
- 기록 명령의 이름, 묶음, 출력, 종료 코드, 자리표시 줄 규칙을 설계 문서대로 한다(사용자 결정, E39).

### 변경 파일
- `knowledge/semantic/design/Records.md`, `knowledge/index.md`, `knowledge/episodic/Events-M13.md`, `knowledge/episodic/AutonomousRunLog.md`

### 결과
- 기록 명령의 공개 인터페이스가 정해졌다.

### 검증
- `uv run projinit check` 통과.
