# 진행 중

이 문서는 지금 진행 중인 작업의 상세 내역을 적는다. 작업을 시작하면 항목을 추가하고, 끝나면 항목을 [완료](Done.md)로 옮기고 이 문서에서 지운다. 기록 형식과 흐름은 [작업 관리 규칙](../procedural/TaskRule.md#4-작업-흐름)을 따르며, 할 일 목록은 [로드맵](../prospective/Roadmap.md)과 [이슈](../prospective/Issue.md)에 있다. 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.

## I46 팀 실제 사용 기록에서 드러난 리드 쪽 문제 막기

- 시작일: 2026-12-16
- 근거 문서: [팀 운영 설계](../semantic/design/Team.md#14-실제-사용-기록에서-고친-것-i46)
- 참고 자료: 없음
- 관련 이슈: I46

### 계획
- 반려 기준에 `완료 조건 미달`을 더하고, 완료 조건을 덜 채운 보고는 수락 후 보완이 아니라 반려한다.
- blackboard 맡긴 일의 `범위`를 역할의 쓰는 곳 안으로 적고 고칠 파일은 예시로만 적는다. 범위 밖이 필요하면 작업자가 막힘으로 올린다.
- 팀 작업자가 일하는 중이면 pre-commit과 `check --staged`가 스테이징한 내용의 스냅숏을 검사해, 리드가 수락한 결과를 기다리지 않고 바로 커밋한다.
- 맡긴 일에 선택 필드 `평가: 간단`을 두어 작은 변경은 평가자가 바뀐 줄, 완료 조건, 검사만 본다.
- 공개 인터페이스의 예를 적고, 평가자가 보고에 잠정으로 들어간 미루지 않는 결정을 `올릴 결정`으로 리드에게 알린다.
- 마일스톤을 시작할 때 시스템 구조로 역할을 한 번에 정하고, 사용자와 이야기 중인 주제에 걸린 작업은 맡기지 않는다.
- 버전을 0.6.4로 올리고 릴리스한다(E29).

### 진행 기록
- 2026-12-16: 다른 프로젝트에서 팀을 실제로 쓴 M1 기록의 분석을 받았다(E28). 평가자 검증과 병렬화는 잘 됐고, 흔들린 곳은 역할 설계, 맡긴 범위, 맡기는 시점, 결정 미루기, 수락 후 보완, 막힌 커밋, 작은 일의 평가 비용이었다. 반려 기준에 완료 조건 미달이 없고, blackboard 범위 설명이 파일 목록을 유도하며, pre-commit이 작업 트리 전체를 봐 다른 작업자가 일하는 중에는 커밋할 수 없는 것이 ProjInit 쪽 원인이었다. 일곱 가지를 고쳐 v0.6.4로 내기로 했다(E29).
- 2026-12-16: 팀 운영 설계 6.3·6.4·7절과 새 14절, 검사기 설계 9·20·22절, 장기 메모리 설계 6절, 팀 규칙, 작업 관리 규칙 4.10·6.10, 검증 도구 9절, 평가자·작업자 정의, `team-assign`·`team-review`·`team-setup` skill을 고쳤다. 반려 기준에 `완료 조건 미달`을 더하고 `staged_snapshot`, `run_staged`를 목업으로 두었다.

### 결정 사항
- 일곱 가지를 고쳐 v0.6.4로 낸다(사용자 결정, E29).
- 스냅숏 검사는 검사기만 돌리고 프로젝트 명령은 돌리지 않는다. 임시 작업 폴더에 가상 환경과 의존성이 없기 때문이다(리드 판단).
- 평가의 `올릴 결정`은 넣지 않아도 되는 필드로 둔다. 이전 평가자 정의로 만든 평가도 통과하게 하기 위해서다(리드 판단).
- 칸 수 경고는 더하지 않는다. 역할이 칸보다 많으면 설정 검사가 이미 오류로 알린다(리드 판단).

### 변경 파일
- `src/projinit/run_checks.py`, `src/projinit/events.py`, `src/projinit/board.py`, 테스트
- `src/projinit/templates/knowledge/procedural/`(`TeamRule.md`, `TaskRule.md`, `VerificationTools.md`), `src/projinit/templates/team/`(`evaluator.md`, `worker.md`), `src/projinit/templates/.claude/skills/`(`team-assign`, `team-review`, `team-setup`), 공통 파일
- `knowledge/semantic/design/Team.md`, `knowledge/semantic/design/Checkers.md`, `knowledge/semantic/design/Memory.md`
