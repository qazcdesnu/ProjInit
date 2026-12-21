# 작업 필드와 작업 목록 설계

이 문서는 로드맵 태스크와 이슈의 선택 필드(`의존`, `쓰기 범위`, `완료 조건`)를 읽고 검사하는 법, 시작할 수 있는 작업을 계산하는 `projinit tasks`, 완료 조건 실행을 정한다(M17-T2). 여러 역할에 걸친 약속은 [긴 실행과 병렬 작업 설계 2절](Parallel.md#2-작업-필드-m17-t2)에, 기록 명령의 나머지는 [기록 명령 설계](Records.md)에 있다. 전체 문서 목록은 [문서 인덱스](../../index.md)에서 확인한다.

## 1. 필드 읽기와 검사

필드는 태스크나 이슈 줄 아래의 들여 쓴 줄이다. 모두 선택이고, 같은 필드를 여러 줄에 적으면 합친다. 마일스톤 제목 다음, 첫 태스크 앞에 있는 줄은 어느 태스크의 필드도 아니다.

| 필드 | 값 | 여러 개 |
| --- | --- | --- |
| `의존` | 작업 ID | 쉼표로 나눈다 |
| `쓰기 범위` | 인라인 코드로 적은 glob | 쉼표로 나눈다 |
| `완료 조건` | 인라인 코드로 적은 명령 | 쉼표로 나누거나 줄을 여러 번 적는다 |

- 인라인 코드는 백틱 하나나 여럿으로 감싼다. 명령에 백틱이 있으면 두 개로 감싼다. 인라인 코드 밖에는 쉼표와 공백만 올 수 있다. 명령 안의 쉼표는 나누는 쉼표가 아니다.
- 값이 비었거나 형식이 틀리면 문제로 보고하고 그 줄의 값은 쓰지 않는다.
- 필드를 읽는 일은 [parse_roadmap](../../../src/projinit/check_tasks.py#parse_roadmap)과 [parse_issues](../../../src/projinit/check_tasks.py#parse_issues)가 하고, 값은 [WorkItem](../../../src/projinit/check_tasks.py#WorkItem)의 `title`, `depends_on`, `write_scope`, `done_criteria`에 담는다. `title`은 줄에서 ID 다음의 글이다.
- [check_dependencies](../../../src/projinit/check_tasks.py#check_dependencies): 로드맵·이슈에 없는 ID, 자기 자신, 순환 의존을 보고한다. 순환은 하나마다 한 번, `M1-T1 → M1-T2 → M1-T1`처럼 길을 보여 준다. 연결 이슈는 연결 작업이 끝나야 끝나므로, 순환을 볼 때는 `연결 작업`도 의존으로 본다. 작업 관리 검사기가 부른다.

## 2. 의존과 시작

의존 작업의 상태가 `[x]`면 끝난 것이다. 취소한 작업도 `[x]`이므로 끝난 것으로 본다. 취소한 작업에 기대던 작업을 그대로 할지는 사람이 정할 일이고, 막아 두면 필드를 지우는 것 말고는 시작할 길이 없기 때문이다.

`task start`는 의존 작업 가운데 `[x]`가 아닌 것이 있으면 그 ID와 상태를 알리고 쓰지 않는다([unfinished_dependencies](../../../src/projinit/tasks.py#unfinished_dependencies)). 이미 시작한 작업의 의존은 다시 보지 않는다.

## 3. 쓰기 범위 겹침

glob의 문법은 팀 역할의 `paths`와 같다. `*`와 `?`는 `/`를 넘지 않고, `**`는 넘으며, `**/`는 폴더가 없어도 맞는다. 그 밖의 글자는 글자 그대로다.

- [scopes_overlap](../../../src/projinit/tasks.py#scopes_overlap): 두 glob 묶음이 함께 맞는 경로가 하나라도 있을 수 있으면 참이다. 파일이 아직 없을 수 있으므로 지금 있는 파일과 견주지 않고, 두 glob을 상태 기계로 보고 함께 받아들이는 글이 있는지 찾는다.
- **확실히 겹치지 않을 때만 거짓이다.** 그래서 다음은 문법보다 넓게 본다.
  - 대소문자를 나누지 않는다. 대소문자를 구분하지 않는 파일 시스템에서는 같은 파일이다.
  - 마지막 조각에 와일드카드도 확장자도 없으면 폴더를 적은 것일 수 있으므로 그 아래 전체도 범위로 본다(`src/api`는 `src/api/a.py`와 겹친다). 문법대로면 그 이름 하나만 맞지만, 적은 사람의 뜻은 폴더이기 쉽다.
  - 앞의 `./`는 없는 것으로 보고, `..` 조각이 있거나 비어 있는 glob은 모든 것과 겹친다고 본다.

## 4. `projinit tasks`

`projinit tasks [--ready] [--json] [--root <경로>]`는 작업을 로드맵, 이슈의 차례대로 보여 준다. 읽기만 하고 아무것도 쓰거나 실행하지 않는다. 구현은 [src/projinit/tasks.py](../../../src/projinit/tasks.py)다.

- [TaskView](../../../src/projinit/tasks.py#TaskView): 작업 하나와 계산한 값. `as_json`이 [긴 실행과 병렬 작업 설계 2절](Parallel.md#2-작업-필드-m17-t2)의 JSON 한 항목을 만든다. 이슈의 `milestone`은 `null`이고, `branch`는 `<작업 ID 소문자>-work`(예: `m2-t3-work`)다. `conflicts_with`는 쓰기 범위가 겹치는 진행 중인 다른 작업의 ID이며, 끝난 작업은 늘 비어 있다.
- [load_tasks](../../../src/projinit/tasks.py#load_tasks): `Project`를 받아 모든 작업을 `TaskView`로 돌려준다.
- [ready_tasks](../../../src/projinit/tasks.py#ready_tasks): 그 가운데 지금 시작할 수 있는 작업만 돌려준다. 다른 모듈(맥락 인계)도 이 함수를 쓴다.
- [TaskDocsError](../../../src/projinit/tasks.py#TaskDocsError): 로드맵, 이슈, 검토 대기 목록이 없거나 형식이 틀렸거나 의존이 잘못되면 위 두 함수가 문제 목록을 담아 올린다. 읽지 못한 의존을 없는 것으로 보고 시작할 수 있다고 답하지 않기 위해서다. 검토 대기 목록은 없어도 된다.
- [main](../../../src/projinit/tasks.py#main): 명령의 입구다.

작업의 상태는 기록 조각이 있으면 조각의 상태다([기록 명령 설계 9.2절](Records.md#92-검사기가-보는-상태)). 의존이 끝났는지, 진행 중인지, 연결 이슈가 끝났는지 모두 이 상태로 본다.

시작할 수 있는 작업은 다음 네 조건을 모두 채운다.

1. 상태가 `[ ]`다. `task start`로 시작하지 않는 경량 이슈와 연결 작업이 있는 이슈는 뺀다.
2. 의존 작업이 모두 `[x]`다.
3. 검토하지 않은 `멈춤` 검토 항목의 `작업`이 아니다.
4. 진행 중인 작업과 쓰기 범위가 겹치지 않는다.

범위를 모르면 겹치는지 알 수 없다. 이때는 빼지 않고 표시한다.

- 쓰기 범위가 없는 작업은 `scope_known`이 거짓이다.
- 진행 중인 작업에 쓰기 범위가 없으면 어떤 작업과도 겹칠 수 있다. 그런 작업의 ID를 JSON의 `unknown_scopes`와 사람이 읽는 출력의 마지막 줄에 알린다.

시작할 수 있는 작업끼리 겹치는지는 보지 않는다. 여럿을 함께 시작하려면 `write_scope`를 서로 견준다.

`--json`은 `{"ok": true, "result": [<항목>…], "unknown_scopes": [<ID>…]}`를, 문서에 문제가 있으면 [기록 명령](Records.md#5-출력과-종료-코드)과 같은 `{"ok": false, "problems": […]}`를 낸다. 종료 코드는 0(보여 줬다. 작업이 없어도 0), 1(문서에 문제가 있다), 2(사용법 오류)다.

## 5. 완료 조건 실행

- [work_criteria](../../../src/projinit/tasks.py#work_criteria): 작업 하나를 끝낼 때 채워야 할 명령 목록. 그 작업의 것 다음에, 함께 닫히는 연결 이슈 가운데 끝나지 않은 것의 완료 조건을 더하고 같은 명령은 한 번만 둔다. 로드맵·이슈에 없는 ID면 `ValueError`다.
- [run_criteria](../../../src/projinit/tasks.py#run_criteria): 그 명령을 저장소 루트에서 셸로 차례로 돌리고 명령마다 결과를 돌려준다. 완료 조건이 없으면 빈 목록이다. 하나가 실패해도 나머지를 마저 돌려 고칠 것을 한 번에 알린다. 쓰는 일은 하지 않으므로 `task done` 밖(작업자 보고 검사)에서도 쓴다.
- [CriterionResult](../../../src/projinit/tasks.py#CriterionResult): 명령, 종료 코드, 출력의 끝부분, 시간 초과 여부. `passed`는 시간 안에 종료 코드 0으로 끝났는지이고, `describe`는 실패를 알리는 글이다.
- [CRITERION_TIMEOUT](../../../src/projinit/tasks.py#CRITERION_TIMEOUT): 명령 하나의 시간 제한, 600초. `run_criteria`의 `timeout`으로 바꾼다. 시간이 지나면 셸이 띄운 프로세스까지 묶음으로 끝내고 실패로 본다. 셸을 고르고 묶음을 끝내는 방법은 [운영체제](Package.md#10-운영체제)에 있다.
- 표준 입력은 비워 둔다. 답을 기다리는 명령이 멈춰 있지 않게 하기 위해서다. 출력은 임시 파일로 받는다. 파이프로 받으면 명령이 남긴 백그라운드 프로세스가 파이프를 쥐고 있을 때 시간 제한이 듣지 않는다.

`task done`이 이것을 부르는 자리는 [기록 명령 설계 3.2절](Records.md#32-task-done의-순서)에 있다. 경량 이슈를 닫는 `issue done`과 Stop hook, 일괄 검사는 완료 조건을 돌리지 않는다.

## 6. 테스트

- [tests/unit/test_tasks.py](../../../tests/unit/test_tasks.py): 작업 목록([TaskListTest](../../../tests/unit/test_tasks.py#TaskListTest)), 쓰기 범위 겹침([ScopeOverlapTest](../../../tests/unit/test_tasks.py#ScopeOverlapTest)), 완료 조건 실행([CriteriaTest](../../../tests/unit/test_tasks.py#CriteriaTest)). 겹침은 짧은 glob의 모든 쌍에서, 팀 역할의 판정으로 함께 맞는 경로가 있으면 늘 겹친다고 하는지도 본다.
- [WorkFieldsTest](../../../tests/unit/test_check_tasks.py#WorkFieldsTest): 필드 읽기와 형식, 없는 ID·자기 자신·순환 의존.
- `task start`와 `task done`의 동작은 기록 명령의 테스트가 함께 본다.
