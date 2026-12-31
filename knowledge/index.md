# 문서 인덱스

프로젝트의 모든 문서로 들어가는 진입점이다. 작업을 시작하기 전에 이 문서에서 해당 작업에 필요한 문서를 찾아 읽는다.

모든 문서는 이 인덱스에서 링크를 따라 도달할 수 있어야 한다. 새 문서를 추가하면 반드시 이 인덱스(또는 인덱스에서 도달 가능한 상위 문서)에 링크를 추가한다. 자세한 규칙은 [문서 작업 규칙](procedural/DocumentationRule.md)을 따른다.

문서는 담는 기억의 종류에 따라 네 폴더에 있다. `procedural/`은 일하는 방법(규칙), `semantic/`은 참인 사실(제품 비전, 구조, 설계), `episodic/`은 일어난 일(작업 기록), `prospective/`는 앞으로 할 일(로드맵, 이슈)이다([문서 위치](procedural/DocumentationRule.md#21-문서-위치)).

## 작업별 읽어야 할 문서

### 제품 이해

ProjInit이 무엇을 만드는지 이해할 때 읽는다. 제품 기능에 관한 문서 작업과 코드 작업은 모두 이 문서를 먼저 읽는다.

| 문서 | 설명 |
| --- | --- |
| [제품 비전](semantic/ProductVision.md) | 목적, 출발점(AgentVis), 핵심 요구사항, 구성 초안, 알려진 약점, 미결정 사항 |
| [v1.0 비전 조사](semantic/vision/Survey.md) | v1.0 비전을 정하려고 ProjInit과 공통점이 있는 오픈소스를 모아 비교하는 조사의 설계와 결과, 자기 진단, 비교 분석, 비전 초안 (M12) |
| [v1.0 완료 기준 점검](semantic/vision/V1Readiness.md) | v1.0 완료 기준 열둘을 대어 본 결과, 모자란 것을 채우는 계획, 사용자 확인 목록 (M22) |
| [1.2.x 비전](semantic/vision/Vision12x.md) | 1.2.x의 목표(검사와 CI 개선, 팀 안정화와 효율화), 할 일, 하지 않을 것, 1.3.0으로 넘어갈 기준 (I80) |
| [시스템 구조](semantic/Architecture.md) | 디렉터리 구조, 개발 언어와 스타일, 테스트 방식 |
| [README](../README.md) | 저장소 소개, 설치·사용법, 명령 목록. 사용법이 바뀌거나 릴리스하면 함께 고친다. |

### 작업 관리

작업을 시작하거나 끝낼 때, 할 일을 계획하거나 이슈를 등록할 때, 커밋하거나 PR을 만들 때 읽는다. 모든 작업은 [로드맵](prospective/Roadmap.md) 또는 [이슈](prospective/Issue.md)의 ID로 시작한다.

| 문서 | 설명 |
| --- | --- |
| [작업 관리 규칙](procedural/TaskRule.md) | 작업 ID(M-T, I, H), 상태 표기(`[ ]`, `[~]`, `[x]`), 작업 흐름, 기록 형식 |
| [로드맵](prospective/Roadmap.md) | 마일스톤별 할 일 목록과 상태 (한 줄씩) |
| [진행 중](episodic/Ongoing.md) | 진행 중인 작업의 상세 내역 |
| [완료](episodic/Done.md) | 끝난 작업의 상세 기록 |
| [이슈](prospective/Issue.md) | 작업 중 발생한 문제, 계획과 별도의 사용자 요구사항 |
| [검토 대기 목록](prospective/ReviewQueue.md) | 사용자 검토를 미룬 결정. 미룬 결정이 생기면 만든다. |
| [자율 실행 기록](episodic/AutonomousRunLog.md) | 작업 하나보다 긴 범위를 맡았을 때 그 범위와 상태 |
| [blackboard](episodic/Board.md "선택") | 리드·작업자 팀의 작업 기억. 리드만 쓰고 고치고 지운다. 팀을 켜면 만든다. |
| [사실·결정 목록](semantic/Facts.md) | 작업 뒤에도 다시 쓸, 지금 참인 사실·결정·선호. 작업을 시작할 때 유효한 항목을 읽는다. |
| [사건 기록 M9](episodic/Events-M9.md) | M9 리드·작업자 팀 진행 중의 사건 |
| [사건 기록 M11](episodic/Events-M11.md) | M11 진행 중에 생긴 사용자·에이전트 사이의 결정, 요청, 맡김, 보고, 수락, 반려 |
| [사건 기록 M12](episodic/Events-M12.md) | M12 v1.0 비전 진행 중의 사건 |
| [사건 기록 M13](episodic/Events-M13.md) | M13 기록 명령과 가벼운 규칙 진행 중의 사건 |
| [사건 기록 M14](episodic/Events-M14.md) | M14 안전한 갱신 진행 중의 사건 |
| [사건 기록 M15](episodic/Events-M15.md) | M15 두 에이전트 같은 수준 진행 중의 사건 |
| [사건 기록 M16](episodic/Events-M16.md) | M16 추적과 어긋남, 기억 점검 진행 중의 사건 |
| [사건 기록 M17](episodic/Events-M17.md) | M17 긴 실행, 팀, Orca 결합 진행 중의 사건 |
| [사건 기록 M18](episodic/Events-M18.md) | M18 측정 진행 중의 사건 |
| [사건 기록 M19](episodic/Events-M19.md) | M19 배우는 고리와 개선 보고 진행 중의 사건 |
| [사건 기록 M20](episodic/Events-M20.md) | M20 처음 쓰는 경험과 도움말 진행 중의 사건 |
| [사건 기록 M21](episodic/Events-M21.md) | M21 언어를 고르는 템플릿 진행 중의 사건 |
| [사건 기록 M22](episodic/Events-M22.md) | M22 v1.0 진행 중의 사건 |
| [사건 기록 M23](episodic/Events-M23.md) | M23 Antigravity 지원 진행 중의 사건 |
| [사건 기록 M24](episodic/Events-M24.md) | M24 검사·CI 속도와 구조 정비 진행 중의 사건 |
| [사건 기록 M25](episodic/Events-M25.md) | M25 v1.2.0 진행 중의 사건 |
| [사건 기록 M27](episodic/Events-M27.md) | M27 v1.2.1 검사와 CI 개선 진행 중의 사건 |
| [사건 기록 M28](episodic/Events-M28.md) | M28 v1.2.2 팀 안정화 진행 중의 사건 |
| [팀 규칙](procedural/TeamRule.md) | 리드·작업자·평가자 팀을 켰을 때의 구성, 범위, 보고·평가 형식, 수락과 반려, 커밋 |
| [커밋 규칙](procedural/CommitRule.md) | 작업 ID 기준 커밋 단위·시점·메시지 형식, `commit-msg` hook |
| [PR 규칙](procedural/PullRequestRule.md) | 쌓는 작업 브랜치, 커밋 후 push, PR 제목·본문, 번호 순서 merge commit, CI |

### 상세 설계

구성 요소를 구현하기 전에 읽는다. 구성 요소별 상세 설계 문서는 `knowledge/semantic/design/`에 둔다.

| 문서 | 설명 | 관련 태스크 |
| --- | --- | --- |
| [패키지 구성](semantic/design/Package.md) | 검사기를 `projinit` 패키지로 만드는 구조, 명령, 프로젝트 설정 파일, hook 명령, 검증 도구 문서 분리 | M1-T2, M1-T3, M1-T4 |
| [템플릿 구성](semantic/design/Templates.md) | `projinit init`이 만드는 것, 공통과 고유의 경계, 템플릿 원본과 빈 자리, 템플릿·버전 일치 검사(I10), 릴리스 | M2-T2~T7 |
| [자료 폴더 설계](semantic/design/Materials.md) | 참고 자료 `reference/`와 기존 프로젝트 `legacy/`의 이름, 목록 문서, 아카이브 불변을 정한 이유와 작업 범위 | M6-T1 |
| [검사기 설계](semantic/design/Checkers.md) | 검사기(`projinit` 패키지)의 모듈·함수·상수와 테스트 구성. 이 저장소에만 있다. | M1-T4 |
| [긴 자율 작업 설계](semantic/design/LongRun.md) | PR 단위(태스크·마일스톤), 자율 진행 범위와 자율 실행 기록, 미룰 수 있는 결정, 검토 대기 문서와 모아서 검토 | M10-T1~T6 |
| [팀 운영 설계](semantic/design/Team.md) | 리드·작업자 팀의 역할과 설정, 범위 강제, blackboard, 보고와 검토, 검사·커밋, 켜고 끄기, 팀과 혼자 비교 | M9-T2~T7, I42 |
| [기록 명령 설계](semantic/design/Records.md) | 작업 관리 기록(작업 시작·완료, 이슈, 사건, 사실, 자율 실행)을 쓰는 `projinit` 명령, 자리표시 줄, 출력과 종료 코드 | M13 |
| [안전한 갱신 설계](semantic/design/Upgrade.md) | 관리 파일의 기준본과 사용자 수정, 이전 목록과 갱신 계획·`--dry-run`, 3-way 병합과 충돌, 기록 형식, 갱신 PR 워크플로 | M14 |
| [1.0 호환성 약속 설계](semantic/design/Compatibility.md) | 1.x 안에서 지키는 공개 표면, 약속에서 빼는 것, 바꾸는 방법, 공개 표면 목록과 검사 |
| [추적과 어긋남, 기억 점검 설계](semantic/design/Trace.md) | 포인터 쌍과 의심 포인터, 다시 볼 문서 절, `projinit trace`, semantic lint, 정본 병합 단계, 기억 회수율 | M16 |
| [긴 실행과 병렬 작업 설계](semantic/design/Parallel.md) | 작업의 의존·쓰기 범위·완료 조건 필드, Stop 반복 상한, 맥락 인계, 팀 격리와 자동 반려, Orca 결합, 작업별 기록 조각 | M17 |
| [작업 필드 설계](semantic/design/Tasks.md "선택") | 의존·쓰기 범위·완료 조건 필드의 읽기와 검사, `projinit tasks`, 완료 조건 실행 | M17-T2 |
| [Orca 결합 설계](semantic/design/Orca.md "선택") | `orca.yaml`·`.worktreeinclude`, `projinit worktree`, 실행기 어댑터, 기록 조각 형식 | M17-T5 |
| [배우는 고리 설계](semantic/design/Learning.md) | 신호 기록, 규칙 항목 ID와 쓰임, 규칙 후보, 규칙 변경 관문, 동의형 개선 보고, 받은 보고 분류 | M19 |
| [처음 쓰는 경험과 도움말 설계](semantic/design/Guide.md) | 도움말 원본과 주제, `help`·`status` 명령, `guide` skill, 첫 마일스톤 전의 설정 안내, 웹에서 시작 | M20 |
| [언어 선택 설계](semantic/design/Language.md) | 언어 설정, 언어별 템플릿·도움말 폴더, 기록 형식의 낱말 표와 영어 낱말, 메시지 표, 두 언어가 어긋나지 않게 하는 검사 | M21 |
| [재생 시나리오 설계](semantic/design/Replay.md) | 지난 이슈에서 뽑은 과제를 에이전트에게 비대화형으로 시키고 결정적으로 판정하는 도구, 시나리오 형식, 회귀 판단 | M18 |
| [비용 지표 설계](semantic/design/Metrics.md) | 규칙 크기, 작업당 기록 줄 수, 검사 시간을 릴리스마다 재는 방법 | M18 |
| [측정 기록](semantic/Measurements.md) | 릴리스마다 잰 비용 지표와 재생 시나리오 결과 | M18 |
| [장기 메모리 설계](semantic/design/Memory.md) | procedural·semantic·episodic·prospective 메모리, 지식 저장소 `knowledge/`로 옮기기, 문서 정본과 로컬 검색 색인, 팀 검토와의 연결 | M11-T1~T7 |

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
