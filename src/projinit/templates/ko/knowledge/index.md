# 문서 인덱스

프로젝트의 모든 문서로 들어가는 진입점이다. 작업을 시작하기 전에 이 문서에서 해당 작업에 필요한 문서를 찾아 읽는다.

모든 문서는 이 인덱스에서 링크를 따라 도달할 수 있어야 한다. 새 문서를 추가하면 반드시 이 인덱스(또는 인덱스에서 도달 가능한 상위 문서)에 링크를 추가한다. 자세한 규칙은 [문서 작업 규칙](procedural/DocumentationRule.md)을 따른다.

문서는 담는 기억의 종류에 따라 네 폴더에 있다. `procedural/`은 일하는 방법(규칙), `semantic/`은 참인 사실(제품 비전, 구조, 설계), `episodic/`은 일어난 일(작업 기록), `prospective/`는 앞으로 할 일(로드맵, 이슈)이다([문서 위치](procedural/DocumentationRule.md#21-문서-위치)).

## 작업별 읽어야 할 문서

### 제품 이해

이 프로젝트가 무엇을 만들고 어떤 구조로 만드는지 이해할 때 읽는다. 아직 없는 문서는 첫 세션에서 사용자와 함께 만들고 여기에 링크한다.

| 문서 | 설명 |
| --- | --- |
| 제품 비전 (`semantic/ProductVision.md`, 아직 없음) | 목적, 핵심 요구사항, 범위 |
| 시스템 구조 (`semantic/Architecture.md`, 아직 없음) | 디렉터리 구조, 개발 언어와 스타일, 테스트 방식 |
| [README](../README.md "선택") | 저장소 소개와 설치·실행 방법. 없어도 되며, 있으면 사용법이 바뀔 때 함께 고친다. |
| [참고 자료 목록](semantic/Reference.md "선택") | `reference/`의 자료와 어디에 쓰는지. 작업을 시작할 때 관련 자료를 찾는다. |
| [기존 프로젝트 목록](semantic/Legacy.md "선택") | `legacy/`의 기존 프로젝트. 예전 동작이나 결정을 확인할 때 읽는다. |

### 작업 관리

작업을 시작하거나 끝낼 때, 할 일을 계획하거나 이슈를 등록할 때, 커밋하거나 PR을 만들 때 읽는다. 모든 작업은 [로드맵](prospective/Roadmap.md) 또는 [이슈](prospective/Issue.md)의 ID로 시작한다.

| 문서 | 설명 |
| --- | --- |
| [작업 관리 규칙](procedural/TaskRule.md) | 작업 ID(M-T, I, H), 상태 표기(`[ ]`, `[~]`, `[x]`), 작업 흐름, 기록 형식 |
| [로드맵](prospective/Roadmap.md) | 마일스톤별 할 일 목록과 상태 (한 줄씩) |
| [진행 중](episodic/Ongoing.md) | 진행 중인 작업의 상세 내역 |
| [완료](episodic/Done.md) | 끝난 작업의 상세 기록 |
| [이슈](prospective/Issue.md) | 작업 중 발생한 문제, 계획과 별도의 사용자 요구사항 |
| [검토 대기 목록](prospective/ReviewQueue.md "선택") | 사용자 검토를 미룬 결정. 미룬 결정이 생기면 만든다. |
| [자율 실행 기록](episodic/AutonomousRunLog.md "선택") | 작업 하나보다 긴 범위를 맡았을 때 그 범위와 상태. 필요할 때 만든다. |
| [blackboard](episodic/Board.md "선택") | 리드·작업자 팀의 작업 기억. 리드만 쓰고 고치고 지운다. 팀을 켜면 만든다. |
| [사실·결정 목록](semantic/Facts.md "선택") | 작업 뒤에도 다시 쓸, 지금 참인 사실·결정·선호. 작업을 시작할 때 유효한 항목을 읽는다. |
| 사건 기록 (`episodic/Events-M<n>.md`) | 마일스톤마다 그 진행 중에 생긴 사용자·에이전트 사이의 사건. 만들면 여기에 링크한다. |
| [팀 규칙](procedural/TeamRule.md) | 리드·작업자·평가자 팀을 켰을 때의 구성, 범위, 보고·평가 형식, 수락과 반려, 커밋 |
| [커밋 규칙](procedural/CommitRule.md) | 작업 ID 기준 커밋 단위·시점·메시지 형식, `commit-msg` hook |
| [PR 규칙](procedural/PullRequestRule.md) | 쌓는 작업 브랜치, 커밋 후 push, PR 제목·본문, 번호 순서 merge commit, CI |

### 상세 설계

구성 요소를 구현하기 전에 읽는다. 구성 요소별 상세 설계 문서는 `knowledge/semantic/design/`에 둔다.

| 문서 | 설명 | 관련 태스크 |
| --- | --- | --- |
| _(아직 없음)_ | 상세 설계 문서를 만들면 여기에 링크한다. | |

### 문서 작업

문서를 새로 만들거나 수정할 때 읽는다.

| 문서 | 설명 |
| --- | --- |
| [문서 작업 규칙](procedural/DocumentationRule.md) | 문서 작성 형식, 링크·앵커 규칙, 고아 문서 금지, 문서 우선 원칙 |
| [포인터 규약](procedural/Traceability.md) | 문서에 코드 포인터를 걸 때의 형식 |
| [자료 폴더 규칙](procedural/MaterialRule.md) | 참고 자료 `reference/`, 기존 프로젝트 `legacy/`, 로컬 자료 `private/`, 목록 문서 |
| [검증 도구](procedural/VerificationTools.md) | 링크·고아 문서·포인터 검사 실행 방법 |

### 코드 작업

코드를 작성하거나 수정할 때 읽는다. 코드 작업 전에는 항상 [문서 작업 규칙](procedural/DocumentationRule.md)의 문서 우선 원칙을 먼저 확인한다.

| 문서 | 설명 |
| --- | --- |
| [코드 작업 규칙](procedural/CodeRule.md) | 문서 우선 작업 절차, 디렉터리 구조, 스타일, 테스트, 완료 조건 |
| [포인터 규약](procedural/Traceability.md) | 문서 ↔ 코드 양방향 포인터(구문 트리 심볼 포인터, `@doc:` 포인터, 언어별 심볼 규칙) 규칙 |
| [검증 도구](procedural/VerificationTools.md) | 검사기가 무엇을 검사하는지, 실행 방법, 자동 실행 장치, 설정 |
