# 패키지 구성 상세 설계

이 문서는 검사기를 다른 프로젝트에도 설치해 쓸 수 있는 `projinit` 패키지로 만드는 구성을 정한다. 근거는 [제품 비전](../ProductVision.md#4-구성-초안)의 구성 초안(검사기는 프로젝트에 복사하지 않고, 버전을 고정해 `uvx`로 실행한다)과 [자기 적용 원칙](../ProductVision.md#3-핵심-요구사항)이다. 구현은 [로드맵](../../prospective/Roadmap.md)의 M1-T2, M1-T3, M1-T4가 맡는다. 전체 문서 목록은 [문서 인덱스](../../index.md)에서 확인한다.

## 1. 지금 구조의 문제

검사기는 지금 이 저장소의 `tools/` 패키지이고, 이 저장소에서만 돌아간다.

| 문제 | 지금 | 다른 프로젝트에서 생기는 일 |
| --- | --- | --- |
| 고정된 경로 | 문서 디렉터리, 진입 문서, 코드 루트(`src`, `tools`, `tests`), 작업 관리 문서 경로가 코드 상수다. | 구조가 다른 프로젝트를 검사할 수 없다. |
| 고정된 테스트 명령 | 일괄 실행이 `python -m unittest discover -s tests`를 실행한다. | Rust·TypeScript 프로젝트의 테스트를 돌릴 수 없다. |
| 고정된 hook 명령 | hook이 `uv run python -m tools.…`를 실행한다. | 그 프로젝트에는 `tools/`가 없다. |
| 검사기 내부를 담은 공통 문서 | [검증 도구](../../procedural/VerificationTools.md)는 공통 규칙 문서인데, 검사기 내부 심볼을 가리키는 코드 포인터를 담고 있다. | 템플릿으로 배포하면 그 프로젝트에는 검사기 코드가 없어서 포인터 검사가 모두 실패한다. |

## 2. 패키지 구조

검사기는 이 저장소의 제품 코드가 된다. [시스템 구조](../Architecture.md#1-디렉터리-구조)대로 `src/` 아래에 둔다.

```text
src/projinit/
  __init__.py
  cli.py            명령줄 진입점 (projinit 명령)
  config.py         프로젝트 설정 파일 읽기
  doclib.py         ← tools/doclib.py
  languages.py      ← tools/languages.py
  code_index.py     ← tools/code_index.py
  check_docs.py     ← tools/check_docs.py
  check_pointers.py ← tools/check_pointers.py
  check_tasks.py    ← tools/check_tasks.py
  check_hooks.py    ← tools/check_hooks.py
  check_commit_msg.py ← tools/check_commit_msg.py
  run_checks.py     ← tools/run_checks.py
```

- 모듈 이름과 역할은 지금 `tools/`와 같게 옮긴다. 옮기면서 동작을 바꾸지 않는다. 동작 변경은 아래 절의 설정 도입에 한정한다.
- 옮긴 뒤 `tools/`에는 검사기가 남지 않는다. M1-T2와 M1-T3 사이에 둔 임시 진입점을 M1-T3에서 지우면서 `tools/` 디렉터리도 없앤다.
- 빌드 백엔드는 `uv_build`, 패키지 이름은 `projinit`, Python 요구 버전과 의존성(`tree-sitter`, 언어별 문법 패키지)은 지금 `pyproject.toml` 그대로다.

## 3. 명령

`pyproject.toml`의 `[project.scripts]`로 `projinit` 명령을 만든다. 사용자가 쓰는 명령은 M2의 `projinit init` 하나다([제품 비전](../ProductVision.md#4-구성-초안)). M1에서는 초기화된 프로젝트의 hook이 검사기를 실행하는 데 필요한 하위 명령만 만든다.

| 명령 | 하는 일 | 부르는 곳 |
| --- | --- | --- |
| `projinit check` | 모든 검사를 한 번에 실행한다. `--hook stop`, `--hook pre-commit`을 받는다. | Stop hook, pre-commit hook, 작업자의 직접 확인 |
| `projinit commit-msg <파일>` | 커밋 메시지를 검사한다. | commit-msg hook |
| `projinit init` | 폴더를 초기화한다. M2에서 만든다. | 사용자 |
| `projinit workflow` | 작업 방식 설정(PR 단위, 질문 시점)을 보거나 바꾼다([긴 자율 작업 설계](LongRun.md#71-cli)). M10-T7에서 만든다. | `/workflow`, `$workflow` |

검사 하나만 돌리는 명령은 따로 만들지 않는다. 필요하면 `python -m projinit.check_docs`처럼 모듈을 직접 실행한다.

모든 명령은 `--root <경로>`를 받으며, 기본값은 현재 디렉터리다. 지금처럼 검사기 파일 위치로부터 루트를 정하지 않는다. 설치된 패키지는 검사할 프로젝트 밖에 있기 때문이다.

## 4. 프로젝트 설정 파일

프로젝트마다 다른 값은 프로젝트 루트의 `projinit.toml`에 둔다. Python이 아닌 프로젝트에도 쓸 수 있도록 `pyproject.toml`의 `[tool.*]`가 아닌 별도 파일로 한다. 표준 라이브러리 `tomllib`로 읽는다.

```toml
[projinit]
version = "0.1.0"                   # 이 프로젝트가 쓰는 ProjInit 버전 (git 태그 v0.1.0)
source = "git+https://github.com/qazcdesnu/ProjInit"   # 설치 출처
command = ""                        # 비우면 version과 source로 만든다
agents = ["claude"]                 # 쓸 에이전트: claude, codex (knowledge/semantic/design/Agents.md)

[paths]
docs = "docs"
entry = "CLAUDE.md"
code_roots = ["src", "tests"]
reference = "reference"             # 참고 자료 폴더
legacy = "legacy"                   # 기존 프로젝트 폴더
private = "private"                 # 로컬 자료 폴더 (git에서 뺀다)
data = "localdata"                  # 데이터 폴더: 프로그램이 만드는 데이터 (git에서 뺀다, ""이면 끔)

[check]
commands = ["cargo test"]           # 검사 뒤에 이어서 실행할 프로젝트 명령 (테스트 등)

[workflow]
pr_unit = "task"                    # PR 단위: task, milestone (knowledge/semantic/design/LongRun.md)
questions = "now"                   # 질문 시점: now, batch
```

- 파일이 없거나 키가 빠지면 기본값을 쓴다. 기본값은 위 예시의 `paths` 값, 빈 `check.commands`, `workflow.pr_unit`의 `task`, `workflow.questions`의 `now`다.
- 작업 관리 문서(`Roadmap.md` 등)와 보관 문서의 이름, 인덱스 이름(`index.md`)은 공통 규칙이 정하는 것이므로 설정하지 않고 `paths.docs` 아래에 고정한다.
- `check.commands`는 셸 명령으로 루트에서 차례로 실행하며, 일괄 실행의 검사 하나로 취급한다. 이것으로 개발 언어에 맞는 테스트를 돌린다.
- 설정은 `config.py`의 `Config`(파일의 값)와 `Project`(루트 경로와 `Config`, 그리고 거기서 나오는 문서 디렉터리·진입 문서·인덱스·코드 루트 경로)로 다룬다. 지금 경로 상수(`REPO_ROOT`, `INDEX_DOC`, `ENTRY_DOC`, `DOCS_DIR`, `CODE_ROOTS`)를 쓰던 함수는 루트 대신 `Project`를 받는다.
- 설정 파일이 TOML로 읽히지 않거나, 모르는 키가 있거나, 값의 형이 틀리면 설정 오류다. 오타로 설정이 조용히 무시되지 않게 하기 위해서다. 각 검사기는 설정 오류를 `projinit.toml:<줄>: 설정 오류: …` 형식의 문제로 보고하고 종료 코드 1로 끝난다.

## 5. hook 명령

hook이 실행하는 명령은 설정의 `projinit.command`다. 비어 있으면 `uvx --from <source>@v<version> projinit`으로 만든다. 그래서 버전을 바꾸려면 설정 파일 한 곳만 바꾸면 된다.

| 장치 | 실행하는 명령 |
| --- | --- |
| Stop hook | `cd "$CLAUDE_PROJECT_DIR" && <command> check --hook stop` |
| SessionStart hook | `cd "$CLAUDE_PROJECT_DIR" && <command> context` |
| pre-commit | `<command> check --hook pre-commit` |
| commit-msg | `<command> commit-msg "$1"` |

[강제 장치 검사기](../../procedural/VerificationTools.md#8-강제-장치-검사기)는 고정된 문자열 대신 설정에서 만든 명령과 비교한다. hook 파일을 만드는 일은 `init`(M2)이 맡는다.

## 6. 이 저장소 자신

[자기 적용 원칙](../ProductVision.md#3-핵심-요구사항)대로 이 저장소도 같은 설정 파일과 같은 `projinit` 명령으로 검사한다. 다른 점은 다음 둘뿐이다.

- `projinit.command = "uv run projinit"`: 이 저장소는 `projinit` 패키지 자체이므로, 설치된 버전이 아니라 작업 트리의 코드로 검사한다. 고친 검사기가 곧바로 자기 자신을 검사한다.
- `check.commands = ["uv run python -m unittest discover -s tests -t ."]`: 검사기 테스트를 돌린다.

## 7. 검증 도구 문서의 분리

[검증 도구](../../procedural/VerificationTools.md)를 두 문서로 나눈다.

| 문서 | 내용 | 코드 포인터 | 배포 |
| --- | --- | --- | --- |
| 검증 도구 (공통) | 검사기가 무엇을 검사하는지, 명령, 출력 형식, 자동 실행 장치와 그 동작, 설정 파일 | 없음 | 템플릿으로 모든 프로젝트에 배포 |
| 검사기 설계 (`knowledge/semantic/design/Checkers.md`) | 검사기의 모듈, 자료형, 함수, 상수와 테스트 구성 | 있음 | ProjInit 저장소에만 둔다 |

- 공통 문서에는 코드 포인터를 두지 않는다. 다른 프로젝트에는 검사기 코드가 없기 때문이다.
- 검사기 코드의 `@doc:` 포인터는 대부분 검사기 설계 문서를 가리키게 바뀐다. 공통 규칙 문서(포인터 규약, 작업 관리 규칙 등)를 직접 근거로 하는 코드는 그 문서를 함께 가리킬 수 있지만, 그러면 [상호 참조 규칙](../../procedural/Traceability.md#5-상호-참조-규칙)상 그 공통 문서가 코드를 가리켜야 하므로 피한다.
- 공통 규칙 문서와 프로젝트 고유 문서의 전체 경계는 M2-T1에서 정한다. 이 분리는 그 경계의 첫 사례다.

## 8. 작업 나누기

| 태스크 | 범위 |
| --- | --- |
| M1-T2 | `src/projinit/`로 옮기고, 설정 파일(`config.py`)을 도입해 고정된 경로와 테스트 명령을 설정으로 바꾼다. 이 저장소에 `projinit.toml`을 둔다. |
| M1-T3 | `projinit` 명령(`cli.py`)과 하위 명령 `check`, `commit-msg`를 만들고, hook 명령을 설정에서 만들게 바꾼다. 이 저장소의 hook을 `uv run projinit`으로 바꾸고 `tools/`의 임시 진입점을 지운다. |
| M1-T4 | 검증 도구 문서를 공통 문서와 검사기 설계 문서로 나누고, 검사기 코드의 포인터를 옮긴다. |

M1-T2와 M1-T3 사이에는 `tools.run_checks` 등 기존 모듈 실행 경로가 한동안 남아 hook이 계속 동작하게 한다. 예를 들어 `tools/`에 `projinit`의 함수를 부르는 얇은 진입점을 두었다가 M1-T3에서 지운다.

## 9. 원격 저장소

ProjInit의 원격 저장소는 GitHub의 `qazcdesnu/ProjInit`이다. 설정 파일의 `source`에는 어느 컴퓨터에서나 쓸 수 있는 `git+https://github.com/qazcdesnu/ProjInit`를 쓴다. 이 저장소의 `origin`에 쓴 SSH 주소(`github-qazcdesnu`)는 개인 SSH 설정의 별칭이라 다른 컴퓨터에서 쓸 수 없다.

## 10. 운영체제

macOS, Ubuntu, Windows에서 같은 명령이 같은 결과를 내야 한다(I57). Windows는 Git for Windows를 전제한다. git hook과 에이전트 hook이 셸(`sh`)로 돌기 때문이다.

- **인코딩**: 표준 입출력은 시스템 인코딩과 관계없이 UTF-8이다. 진입점이 표준 입력·출력·오류를 UTF-8로 바꾸고, 일괄 실행이 띄우는 검사기에는 UTF-8을 쓰라는 환경 변수를 준다. 프로젝트의 명령에는 그 환경 변수를 주지 않는다. 사용자 프로그램의 동작을 바꾸기 때문이다. 하위 프로세스의 출력은 언제나 UTF-8로 읽고, 프로젝트 명령의 읽을 수 없는 바이트는 바꿔 넣는다.
- **줄바꿈**: ProjInit이 쓰는 파일은 언제나 LF다. git이 체크아웃할 때 hook을 CRLF로 바꾸면 셸이 읽지 못하므로, `.githooks/.gitattributes`를 공통 파일로 두어 그 폴더를 LF로 고정한다. 루트의 `.gitattributes`는 사용자 파일이라 건드리지 않는다.
- **경로**: 출력하고 기록하는 경로는 언제나 `/`로 쓴다. 대소문자만 다른 링크는 구분하지 않는 파일 시스템에서도 실제 이름과 비교해 잡는다.
- **셸 명령**: 완료 조건과 `check.commands`는 어느 운영체제에서나 `sh`로 돈다. 같은 저장소를 여러 운영체제에서 쓰므로 명령의 뜻이 같아야 한다. Windows에서는 PATH에서, 없으면 git 설치 폴더에서 `sh`를 찾고, 그래도 없으면 시스템 셸을 쓴다.
- **제한 시간**: 시간이 지나면 명령이 띄운 자식 프로세스까지 끝낸다. Windows에서는 `taskkill /T /F`를 쓴다.
- **실행 권한**: Windows에는 실행 권한이 없다. 그곳에서 만든 저장소는 hook이 실행 권한 없이 커밋되어, 다른 운영체제와 CI의 강제 장치 검사가 실패한다. Windows에서는 파일 대신 git 인덱스의 모드를 보고, 실행 권한이 없으면 `git update-index --chmod=+x`를 알려 준다. 아직 인덱스에 없는 파일은 문제로 보지 않는다.

구현은 [system.py](../../../src/projinit/system.py)에 모은다.

- [is_windows](../../../src/projinit/system.py#is_windows): Windows인지 돌려준다. 운영체제에 따라 갈리는 자리는 모두 이것을 본다.
- [use_utf8_streams](../../../src/projinit/system.py#use_utf8_streams): 표준 입력·출력·오류를 UTF-8로 바꾼다. 읽거나 쓸 수 없는 글자를 다루는 방식은 그대로 둔다. `cli.main`이 맨 먼저 부른다.
- [utf8_env](../../../src/projinit/system.py#utf8_env): 받은 환경에 `PYTHONIOENCODING=utf-8`을 더해 돌려준다. 일괄 실행이 검사기를 띄울 때만 쓴다.
- [find_sh](../../../src/projinit/system.py#find_sh): 명령을 돌릴 `sh`를 돌려준다. Windows에서는 PATH, 그다음 `git --exec-path`의 상위 폴더에서 `bin/sh.exe`, `usr/bin/sh.exe` 순서로 찾고, 없으면 `None`이다.
- [shell_arguments](../../../src/projinit/system.py#shell_arguments): 명령과 환경을 받아 `subprocess`에 넘길 인자(`args`, `shell`, `env`)를 돌려준다. macOS와 Linux에서는 `shell=True` 그대로다. Windows에서는 명령을 환경 변수로 넘겨 `sh`가 `eval`한다. 명령줄로 넘기면 Windows의 `sh`가 역슬래시와 따옴표를 한 번 더 풀어 명령의 뜻이 바뀌기 때문이다. 그 환경 변수는 명령을 돌리기 전에 지운다.
- [end_process_tree](../../../src/projinit/system.py#end_process_tree): 프로세스와 그 자식을 끝내고 기다린다. 묶음으로 끝내지 못하면 그 프로세스만이라도 끝낸다.

CI는 `.github/workflows/os.yml`이다. 세 운영체제에서(PR에서는 macOS를 빼고) 새 프로젝트를 설치해 첫 커밋까지 하고(`.github/install-flow.sh`), Windows에서 전체 테스트를 다섯 묶음으로 나눠 돌린다. Ubuntu의 전체 검사는 `verify.yml`이 한다. 설치 흐름에는 UTF-8 설정을 주지 않는다. 주면 인코딩 문제가 가려지기 때문이다.

- **실행 조건(`paths`)**: `pull_request`와 `main` `push`는 코드·테스트·패키지 설정·설치 스크립트·워크플로(`src/**`, `tests/**`, `pyproject.toml`, `uv.lock`, `.python-version`, `.github/install-flow.sh`, `.github/workflows/os.yml`)가 바뀔 때만 실행해, 문서만 바뀐 PR에서는 8개 OS 작업을 건너뛴다. `workflow_dispatch`로는 언제나 수동 실행한다.
- **동시 실행 제한(`concurrency`)**: 같은 PR이나 브랜치에서 새 실행이 시작되면 진행 중인 이전 실행을 취소하되, `main` 브랜치 `push`는 취소하지 않는다(`cancel-in-progress: ${{ github.ref != 'refs/heads/main' }}`). 공통 템플릿 `verify.yml`도 같은 `concurrency` 규칙을 쓴다.
- **uv 캐시**: `install-flow`와 `windows-tests` 모두 `astral-sh/setup-uv@v7`의 `enable-cache: true`를 켜 패키지 캐시를 재사용한다. 공통 템플릿 `verify.yml`도 같다.
- **Windows 5묶음 균등 분배(M27-T4)**: 묶음마다 `python -m tests.run --part <k>/5`를 돌린다. 묶음은 모듈이 아니라 러너의 실행 단위(무거운 모듈은 테스트 클래스)로 나누고, 무거운 것부터 다섯 묶음에 돌아가며 배정한다. 나누는 규칙은 워크플로의 셸이 아니라 러너에 두어 테스트가 지킨다: 다섯 묶음을 합치면 전체와 같고 겹치지 않는다([select_part](../../../tests/run.py#select_part)). `<k>`는 0부터이고, `<k>/<n>` 꼴이 아니거나 `<k>`가 `<n>`보다 작지 않으면 명령 오류(종료 코드 2)다. 모듈 이름을 함께 주면 그 모듈들을 나눈다. 재생 시나리오 전체를 확인하는 테스트는 하나로 두면 묶음 하나가 230~325초 걸리므로(나머지는 40~134초), 시나리오를 다섯 클래스에 나눠 서로 다른 묶음으로 보낸다([재생 테스트 설계 4절](Replay.md#4-판정-확인)).
- **macOS는 PR 밖에서(M27-T4)**: macOS 기계는 배정에만 10분 넘게 걸리거나 시작하지 못하고 취소되는 일이 있어, `install-flow`의 macOS는 `main` `push`와 `workflow_dispatch`에서만 돈다. 릴리스 태그는 그것이 통과한 뒤에 단다([11절](#11-릴리스-절차)).

테스트는 [test_system.py](../../../tests/unit/test_system.py)에 있다. `is_windows`를 바꿔 끼워 Windows의 갈래를 다른 운영체제에서도 돌린다.

- 인코딩([StreamTest](../../../tests/unit/test_system.py#StreamTest), [CheckEnvironmentTest](../../../tests/unit/test_system.py#CheckEnvironmentTest)), 셸([ShellTest](../../../tests/unit/test_system.py#ShellTest)), 제한 시간([EndProcessTreeTest](../../../tests/unit/test_system.py#EndProcessTreeTest)), 실행 권한([HookModeTest](../../../tests/unit/test_system.py#HookModeTest)), 경로([PathTest](../../../tests/unit/test_system.py#PathTest)).
- [PortableSourceTest](../../../tests/unit/test_system.py#PortableSourceTest): 코드와 테스트에 인코딩 없는 읽기·쓰기가 없고, 코드의 쓰기가 모두 LF인지 구문 트리로 본다.

## 11. 릴리스 절차

버전을 올리는 작업의 리드가 차례로 한다. 태그와 릴리스는 사용자가 승인한 뒤에 한다.

1. 버전을 올린다: `pyproject.toml`, `uv.lock`(`uv lock`), 플러그인의 `plugin.json` 둘, README의 버전.
2. 비용 지표를 재어 [측정 기록](../Measurements.md)에 한 줄을 더한다([비용 지표 설계](Metrics.md)).
3. README 둘의 도움말 구역을 다시 쓴다: `uv run python -m projinit.help --readme README.md --language en`, `--readme README.ko.md --language ko`([도움말 설계 8.3절](Guide.md#83-readme의-도움말-구역)).
4. 전체 검사와 테스트를 통과시키고 PR을 병합한다.
5. `main`의 `os` 실행이 macOS까지 통과했는지 보고, `main`에 태그 `v<버전>`을 달고 GitHub 릴리스를 만든다. `uvx --from git+https://github.com/qazcdesnu/ProjInit@v<버전> projinit --help`로 설치를 확인한다.
6. 템플릿 저장소 둘을 새 버전으로 다시 만든다: `sh .github/template.sh <버전> . ko`가 만든 폴더의 커밋 하나를 `qazcdesnu/projinit-template`의 `main`에, `sh .github/template.sh <버전> . en`의 것을 `qazcdesnu/projinit-template-en`의 `main`에 올린다([도움말 설계 9.2절](Guide.md#92-템플릿-저장소), [언어 선택 설계 5.5절](Language.md#55-템플릿-저장소)).
7. 이 버전이 고친 GitHub 이슈에 버전을 적어 닫는다([배우는 고리 설계 7.2절](Learning.md#72-받은-보고-분류)).

