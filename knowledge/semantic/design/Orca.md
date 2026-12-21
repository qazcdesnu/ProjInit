# Orca 최소 결합 설계

이 문서는 Orca가 읽는 파일의 내용, worktree 점검 명령, 작업별 기록 조각의 형식과 함수, 실행기 어댑터를 정한다(M17-T5). 여러 역할에 걸친 약속은 [긴 실행과 병렬 작업 설계 6절](Parallel.md#6-orca-최소-결합-m17-t5)에, Orca를 고른 이유는 [오케스트레이터 결합 선정](../vision/Integration.md#5-결합-설계)에 있다. 전체 문서 목록은 [문서 인덱스](../../index.md)에서 확인한다.

## 1. 범위

- 설정 `[integrations.orca] enabled`가 참인 프로젝트만 Orca 파일과 기록 조각을 쓴다. 기본은 거짓이다.
- Orca가 없어도 검사와 점검의 결과는 같다. Orca는 판정에 들어가지 않는다.
- Orca에 관한 지식(파일 형식, 명령 이름, 버전 읽기)은 [orca.py](../../../src/projinit/orca.py) 하나에만 둔다. worktree와 기록 조각은 git만 알면 되므로 [worktree.py](../../../src/projinit/worktree.py)와 [fragments.py](../../../src/projinit/fragments.py)로 나눈다.
- 관리 파일 등록, 설정, 명령 등록은 리드가 한다. 기록 명령이 조각을 쓰는 일과 `task fold`는 records 역할이 한다.

## 2. Orca가 읽는 파일

형식은 2026-12-18에 Orca 공식 문서 [orca.yaml & .worktreeinclude](https://orca.dev/docs/model/orca-yaml)와 [그 원본](https://github.com/stablyai/orca/blob/main/docs/site/content/docs/model/orca-yaml.mdx)으로 확인했다. 실제 Orca 앱으로는 아직 돌려 보지 않았고, M17-T6에서 확인한다.

### 2.1 orca.yaml

파일 이름은 [ORCA_YAML](../../../src/projinit/orca.py#ORCA_YAML)이고, 실행 명령을 받아 내용을 돌려주는 함수는 [orca_yaml](../../../src/projinit/orca.py#orca_yaml)이다. 쓰는 키는 셋이다.

| 키 | 값 | 확인한 동작 |
| --- | --- | --- |
| `scripts.setup` | `<projinit> worktree setup` | 새 worktree에서 돈다. 새 worktree의 `orca.yaml`을 읽는다. macOS와 Linux에서는 `set -e`라 실패하면 멈춘다. |
| `scripts.archive` | `<projinit> worktree archive \|\| true` | 로컬 worktree를 지우기 전에 그 worktree를 작업 폴더로 해 돈다. 주 작업 트리의 `orca.yaml`을 읽는다. 실패하면 지우기가 막히므로 `\|\| true`를 붙인다. CLI로 지울 때는 `--run-hooks`를 주어야 돈다. |
| `setupAgentStartupPolicy` | `wait-for-setup` | setup이 성공한 뒤에 에이전트를 띄운다. 기본값은 `start-immediately`다. |

- 명령은 블록 문자열(`|`)로 적는다. 실행 명령에 YAML 특수 문자가 있어도 따옴표가 필요 없다.
- 같은 키가 두 번 있거나 YAML이 깨지면 Orca는 파일 전체를 버린다.
- 사용자는 Orca에서 명령을 한 번 승인해야 한다. 저장소 설정에서 로컬 명령만 쓰게 했거나 setup을 건너뛰게 했으면 돌지 않는다. 그래서 이 점검은 편의이고, 강제는 git hook과 CI가 맡는다.
- Windows 기본 셸(`.cmd`)에는 `true` 명령이 없다. 그곳에서의 archive는 확인하지 않았다.

### 2.2 .worktreeinclude

파일 이름은 [WORKTREE_INCLUDE](../../../src/projinit/orca.py#WORKTREE_INCLUDE)이고, 내용은 [worktree_include](../../../src/projinit/orca.py#worktree_include)가 돌려준다. 설명 주석만 있고 경로는 없다. 무엇을 복사할지는 사용자가 정한다.

- 한 줄에 저장소 루트 기준 경로 하나다. `#`으로 시작하는 줄과 빈 줄은 무시한다. 경로 뒤의 주석은 지우지 않으므로 쓸 수 없다.
- glob(`*`, `?`)과 제외(`!`)는 건너뛴다. 있고 git이 무시하는 파일·폴더만 복사한다.
- 주 작업 트리의 파일을 읽는다.

## 3. worktree 점검

`projinit worktree <setup|archive> [--root <폴더>]`이고 [main](../../../src/projinit/worktree.py#main)이 처리한다. Orca가 아닌 방법으로 만든 worktree에서도 쓸 수 있다.

### 3.1 worktree setup

[setup](../../../src/projinit/worktree.py#setup)이 다음을 차례로 본다. 점검만 하고 아무것도 고치지 않는다.

1. 강제 장치 검사기([검사기 설계 8절](Checkers.md#8-강제-장치-검사기))를 그대로 돌린다. `core.hooksPath`, `pre-commit`과 `commit-msg`, 켠 에이전트의 hook 파일, 실행 명령을 만들 설정이 있는지를 본다. 문제면 종료 코드 1이다.
2. [check_command](../../../src/projinit/worktree.py#check_command)가 실행 명령의 첫 낱말을 worktree 루트에서 셸이 찾을 수 있는지 본다(`command -v`). 없으면 종료 코드 1이다. 명령 전체를 돌려 보지는 않는다. Orca의 setup은 이미 그 명령으로 실행된 것이기 때문이다.
3. [branch_warnings](../../../src/projinit/worktree.py#branch_warnings)가 브랜치를 커밋 검사기의 브랜치 규칙([검사기 설계 10절](Checkers.md#10-커밋-메시지-검사기))으로 본다. 어긋나거나 브랜치가 없으면 `경고:` 줄만 내고 종료 코드는 바꾸지 않는다. 규칙이 허용하는 환경 브랜치(`workflow.host_branches`)는 경고하지 않는다.
4. Orca 결합을 켰으면 [어댑터](#5-실행기-어댑터)가 본 버전을 한 줄로 알린다. 종료 코드는 바꾸지 않는다.

설정 파일이 깨졌으면 그 문제를 내고 종료 코드 1이다.

### 3.2 worktree archive

[archive](../../../src/projinit/worktree.py#archive)는 [unfinished_records](../../../src/projinit/worktree.py#unfinished_records)가 찾은 끝내지 않은 작업을 알리고 늘 0을 돌려준다. 설정이나 기록을 읽다 실패해도 이유만 알리고 0이다.

- 상태가 `진행`인 조각을 알린다. 읽을 수 없는 조각도 알린다. 지우면 되찾을 수 없기 때문이다.
- 조각을 쓰지 않는 작업 트리([4.1절](#41-쓰는-곳))에서는 진행 중 기록도 알린다. 조각을 쓰는 worktree의 진행 중 기록은 주 작업 트리에서 하던 다른 작업이므로 뺀다.

## 4. 작업별 기록 조각

여러 worktree가 같은 기록 문서를 고쳐 병합 때 충돌하는 것을 막는다(E59). 구현은 [fragments.py](../../../src/projinit/fragments.py)다. 작업 관리 검사기와 기록 명령이 함께 부르므로 이 모듈은 `check_tasks`와 `records`를 가져오지 않는다.

### 4.1 쓰는 곳

- [is_linked_worktree](../../../src/projinit/fragments.py#is_linked_worktree)는 git 폴더와 공통 git 폴더가 다르면 딸린 worktree로 본다. 하위 모듈은 둘이 같아 딸린 worktree가 아니다. git 저장소가 아니거나 git이 없으면 거짓이다.
- [uses_fragments](../../../src/projinit/fragments.py#uses_fragments)는 Orca 결합을 켰고 딸린 worktree일 때만 참이다. 기록 명령은 이 함수 하나로 조각을 쓸지 정한다.

### 4.2 형식

위치는 `knowledge/episodic/tasks/<작업 ID>.md`다([fragments_dir](../../../src/projinit/fragments.py#fragments_dir), 폴더 이름 [FRAGMENT_DIR](../../../src/projinit/fragments.py#FRAGMENT_DIR)). 조각 하나에 작업 하나만 둔다.

```markdown
# M2-T3 작업 기록 조각

이 문서는 worktree에서 한 작업 하나의 기록이다. …

## M2-T3 결제 API 오류 처리

- 상태: 진행
- 시작일: 2026-12-18

### 계획
- …
```

- `## ` 제목은 하나이고, 그 ID가 파일 이름과 같아야 한다.
- 첫 필드는 `상태`이고 값은 `진행`([IN_PROGRESS](../../../src/projinit/fragments.py#IN_PROGRESS))이나 `완료`([FINISHED](../../../src/projinit/fragments.py#FINISHED))다.
- 나머지 필드와 절은 진행 중·완료 기록과 같다. 필드와 절이 빠졌는지는 작업 관리 검사기가 기록과 같은 규칙으로 본다.
- 메모리에서는 [Fragment](../../../src/projinit/fragments.py#Fragment)다. `block`은 `상태` 줄을 뺀 기록의 줄들이라, 진행 중·완료 기록에 그대로 넣을 수 있다.
- **링크**: 조각은 기록 문서보다 한 단계 아래에 있어 같은 상대 링크가 깨진다. `block`의 링크는 늘 기록 문서 위치(`knowledge/episodic/`) 기준이고, [render_fragment](../../../src/projinit/fragments.py#render_fragment)가 조각 위치 기준으로 바꿔 쓰고 [parse_fragment](../../../src/projinit/fragments.py#parse_fragment)가 되돌린다. 바깥 주소, `#`으로 시작하는 링크, 코드 안의 링크는 바꾸지 않는다. 기록 보존 검사는 링크 대상을 비교하지 않으므로 합친 뒤에도 통과한다.

### 4.3 함수

| 함수 | 하는 일 |
| --- | --- |
| [fragment_path](../../../src/projinit/fragments.py#fragment_path) | 작업 ID의 조각 경로. 작업 ID가 아니면 오류다. |
| [read_fragment](../../../src/projinit/fragments.py#read_fragment) | 조각을 읽는다. 없으면 `None`, 형식이 틀리면 오류다. 틀린 조각을 없는 것으로 보면 덮어쓰기 때문이다. |
| [write_fragment](../../../src/projinit/fragments.py#write_fragment) | 다시 읽을 수 있는 내용인지 본 뒤 쓴다. 아니면 쓰지 않고 오류다. |
| [list_fragments](../../../src/projinit/fragments.py#list_fragments) | 모든 조각을 작업 ID 순서로 돌려주고, 읽을 수 없는 조각은 문제로 돌려준다. |
| [render_fragment](../../../src/projinit/fragments.py#render_fragment) | 쓸 내용만 만든다. 여러 파일을 한 번에 쓰고 되돌리는 기록 명령이 쓴다. |
| [parse_fragment](../../../src/projinit/fragments.py#parse_fragment) | 파일이나 주어진 글을 읽어 조각과 문제를 돌려준다. |

오류는 [FragmentError](../../../src/projinit/fragments.py#FragmentError)이고 문제 목록 `problems`를 가진다.

## 5. 실행기 어댑터

[orca_status](../../../src/projinit/orca.py#orca_status)가 Orca CLI가 있는지와 버전만 보고 [OrcaStatus](../../../src/projinit/orca.py#OrcaStatus)로 돌려준다. 맡기기와 회수는 1.x에서 더한다.

- 명령 이름은 [orca_executable](../../../src/projinit/orca.py#orca_executable)이 정한다. Linux는 `orca-ide`, 그 밖은 `orca`다. Linux의 `orca`는 GNOME 화면 낭독기라 부르지 않는다([CLI 문서](https://orca.dev/docs/cli/reference)).
- 버전은 `<명령> --version`의 출력이다. CLI 문서에는 없고 [소스](https://github.com/stablyai/orca/blob/main/src/cli/cli-main.ts)로 확인했다. 앱이 꺼져 있어도 나온다. `status --json`은 앱이 돌 때만 버전을 주므로 쓰지 않는다.
- 명령이 없으면 `installed`가 거짓이다. 실패하거나, 10초 안에 끝나지 않거나, 출력이 버전 모양이 아니면 버전만 빈다. 어느 경우도 오류가 아니다.

## 6. 테스트

- [test_orca.py](../../../tests/unit/test_orca.py): 파일 내용과 어댑터([OrcaFilesTest](../../../tests/unit/test_orca.py#OrcaFilesTest), [OrcaStatusTest](../../../tests/unit/test_orca.py#OrcaStatusTest)).
- [test_worktree.py](../../../tests/unit/test_worktree.py): 실제 git worktree에서 점검과 알림([WorktreeSetupTest](../../../tests/unit/test_worktree.py#WorktreeSetupTest), [WorktreeArchiveTest](../../../tests/unit/test_worktree.py#WorktreeArchiveTest)).
- [test_fragments.py](../../../tests/unit/test_fragments.py): worktree 판별, 형식, 읽기·쓰기([LinkedWorktreeTest](../../../tests/unit/test_fragments.py#LinkedWorktreeTest), [FragmentTest](../../../tests/unit/test_fragments.py#FragmentTest)).
