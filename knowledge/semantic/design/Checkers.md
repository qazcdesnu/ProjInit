# 검사기 설계

이 문서는 ProjInit 검사기(`projinit` 패키지)의 구현, 즉 모듈·자료형·함수·상수와 테스트 구성을 정한다. 검사기가 무엇을 검사하고 어떻게 실행되는지는 공통 문서인 [검증 도구](../../procedural/VerificationTools.md)가 정하며, 둘이 다르면 검증 도구가 기준이다. 이 문서는 ProjInit 저장소에만 있고 초기화할 때 다른 프로젝트로 내보내지 않는다([패키지 구성 설계](Package.md#7-검증-도구-문서의-분리)). 절의 구성은 검증 도구와 같다. 전체 문서 목록은 [문서 인덱스](../../index.md)에서 확인한다.

## 1. 실행 방법

모든 명령은 저장소 루트에서 uv 환경으로 실행한다([시스템 구조](../Architecture.md#2-언어와-스타일)).

```sh
uv run projinit check                       # 아래 검사 전체와 설정의 프로젝트 명령(테스트 등)을 한 번에 실행
uv run python -m projinit.check_docs        # 문서 링크와 고아 문서 검사
uv run python -m projinit.check_pointers    # 문서 ↔ 코드 포인터 검사
uv run python -m projinit.check_tasks       # 작업 ID 기준 작업 관리 문서 정합성 검사
uv run python -m projinit.check_hooks       # 강제 장치(Stop hook, pre-commit, commit-msg) 설치 검사
uv run python -m projinit.check_commits     # 커밋 메시지 이력 검사 (--message-file, --subject·--branch로 다른 검사)
uv run python -m projinit.check_pr_order --pr <번호> --open-prs <파일>   # PR 순서 검사
uv run python -m projinit.check_materials   # 자료 폴더(reference/, legacy/, private/)와 데이터 폴더 검사
uv run python -m projinit.check_rules       # 규칙 변경 관문 (--message-file로 commit-msg 단계)
uv run projinit context                     # 세션 시작 안내 출력 (검사 아님)
```

`projinit` 명령의 하위 명령 가운데 다음은 이 절에서 다룬다. `trace`는 [포인터 질의](Trace.md#5-포인터-질의-m16-t4)를, `rules`와 `feedback`은 [배우는 고리 설계](Learning.md)를, `tasks`, `handoff`, `worktree`는 [긴 실행과 병렬 작업 설계](Parallel.md)를, 기록 명령은 [25절](#25-기록-명령)을 본다. `init`은 [초기화 명령](Templates.md#9-초기화-명령)을, `upgrade`는 [갱신 명령](Templates.md#10-갱신-명령)을, `context`는 [세션 시작 안내](#16-세션-시작-안내)를 부른다. 나머지 넷 중 `check`는 `projinit.run_checks`, `commits`는 `projinit.check_commits`, `pr-order`는 `projinit.check_pr_order`의 `main`에 나머지 인자를 넘기고, `commit-msg <파일>`은 `projinit.check_commits`의 `main`에 `--message-file <파일>`과 나머지 인자를 넘긴 뒤 `projinit.check_rules`의 `main`에 `--message-file <파일>`을 넘기고 둘 중 큰 종료 코드를 돌려준다. [src/projinit/cli.py](../../../src/projinit/cli.py)의 [main](../../../src/projinit/cli.py#main)이 진입점이다. 검사 하나만 돌릴 때는 모듈을 직접 실행한다. 다른 프로젝트에서는 `uv run projinit` 대신 설정에서 만든 명령(`uvx --from …`)을 쓴다([설정](#11-설정)).

- 문제가 없으면 종료 코드 0으로 끝나고 통과 요약을 한 줄 출력한다.
- 문제가 있으면 문제마다 `<저장소 기준 경로>:<줄>: <메시지>` 형식으로 한 줄씩 출력하고 종료 코드 1로 끝난다.
- 모든 검사기는 `--root <경로>` 옵션으로 검사할 저장소 루트를 바꿀 수 있다. 기본값은 현재 디렉터리다.
- 모든 검사기는 루트의 [설정 파일](#11-설정)을 읽는다. 설정 오류가 있으면 그것을 문제로 보고하고 종료 코드 1로 끝난다.

## 2. 공통 모듈

[src/projinit/doclib.py](../../../src/projinit/doclib.py)는 검사기들이 공유하는 프로젝트 구성 상수와 마크다운 해석 기능을 제공한다.

**코드 파일 상수**

프로젝트마다 다른 경로(문서 디렉터리, 진입 문서, 인덱스, 코드 루트)는 [설정](#11-설정)에서 온다.

| 상수 | 값 | 의미 |
| --- | --- | --- |
| [LANGUAGE_SUFFIXES](../../../src/projinit/doclib.py#LANGUAGE_SUFFIXES) | 확장자 → 언어 이름 (`.py` → `python` 등) | 코드 파일로 취급하는 확장자와 그 언어. 목록은 [포인터 규약](../../procedural/Traceability.md#7-언어별-심볼-규칙)의 언어 표와 같다. |
| [CODE_SUFFIXES](../../../src/projinit/doclib.py#CODE_SUFFIXES) | `LANGUAGE_SUFFIXES`의 키 | 코드 포인터로 취급하는 링크 대상 확장자 |

**자료형**

- [Problem](../../../src/projinit/doclib.py#Problem): 검사에서 발견된 문제 하나. 파일 경로, 줄 번호, 메시지를 가지며 [Problem.format](../../../src/projinit/doclib.py#Problem.format)으로 출력 형식 문자열을 만든다.
- [Link](../../../src/projinit/doclib.py#Link): 문서에서 찾은 마크다운 링크 하나. 출처 문서, 줄 번호, 표시 이름, 원본 대상 문자열, [선택 링크](../../procedural/DocumentationRule.md#3-링크-규칙)인지(`optional`, 링크 제목이 [낱말 표](Language.md#97-낱말-표)의 `optional_title`, 한국어로 `선택`)를 가진다.

**함수**

- [find_doc_files](../../../src/projinit/doclib.py#find_doc_files): `Project`를 받아 검사 대상 문서 목록을 돌려준다. 있는 진입 문서([Project.entry_docs](../../../src/projinit/config.py#Project.entry_docs)), 루트의 [README_DOC](../../../src/projinit/doclib.py#README_DOC)(`README.md`, 있으면), 문서 디렉터리 아래의 모든 `.md` 파일이다. 고아 문서 판정은 이 목록에서 진입 문서들만 뺀다.
- [find_code_files](../../../src/projinit/doclib.py#find_code_files): `Project`를 받아 코드 루트 아래를 한 번 순회하며 모든 코드 파일 목록을 정렬해 돌려준다(`.git`, `__pycache__` 제외). 없는 디렉터리는 건너뛴다.
- [extract_links](../../../src/projinit/doclib.py#extract_links): 문서 본문에서 링크를 찾는다. 이미지 링크(`![...](...)`), 펜스 코드 블록(```` ``` ````, `~~~`) 안, 인라인 코드 안의 링크는 제외한다.
- [is_external](../../../src/projinit/doclib.py#is_external): `http://`, `https://`, `mailto:`로 시작하는 외부 링크인지 판정한다. 외부 링크는 검사하지 않는다.
- [resolve_link](../../../src/projinit/doclib.py#resolve_link): 링크 대상을 (절대 경로, 앵커)로 나눈다. `#앵커`만 있는 링크는 출처 문서 자신을 가리킨다. 앵커는 URL 디코딩한다.
- [written_path](../../../src/projinit/doclib.py#written_path): 기준 폴더와 링크 대상을 받아 적힌 그대로의 경로를 돌려준다. `.`과 `..`만 접고 `resolve()`하지 않는다. Windows의 `resolve()`는 대소문자를 실제 이름으로 고치므로, `actual_case`에는 이 경로를 넘긴다(I57).
- [slugify](../../../src/projinit/doclib.py#slugify): 제목 문자열을 앵커로 바꾼다. 규칙은 [문서 작업 규칙](../../procedural/DocumentationRule.md#3-링크-규칙)에 있다.
- [actual_case](../../../src/projinit/doclib.py#actual_case): 경로와 저장소 루트를 받아, 경로가 루트 안에 있고 실제로 있으며 대소문자만 다르면 디스크의 실제 이름으로 된 저장소 기준 경로를 돌려준다. 그 밖에는 `None`이다. 루트부터 경로의 각 부분을 디렉터리 목록과 정확히 비교하고, 정확한 이름이 없으면 대소문자를 무시하고 같은 이름을 찾는다. 대소문자를 구분하지 않는 파일 시스템에서는 `exists()`가 참이 되므로 디렉터리 목록으로 비교한다(M7-T2). 선택 인자 `entries_cache`를 넘기면 디렉터리 목록 조회를 재사용한다(M24-T1).
- [display_path](../../../src/projinit/doclib.py#display_path): 출력용 경로 문자열. 저장소 루트 기준 상대 경로이며, 루트 밖이면 절대 경로다. 어느 운영체제에서나 `/`로 쓴다. [Problem.format](../../../src/projinit/doclib.py#Problem.format)과 검사기 메시지가 함께 쓴다.
- [heading_anchors](../../../src/projinit/doclib.py#heading_anchors): 문서의 모든 ATX 제목(`#` ~ `######`, 코드 블록 밖)의 앵커 집합. 같은 앵커가 반복되면 두 번째부터 `-1`, `-2`를 붙인다.
- [section_anchor](../../../src/projinit/doclib.py#section_anchor): 문서 내용과 줄 번호를 받아, 그 줄이 속한 절(그 줄이나 그 위의 가장 가까운 제목)의 앵커를 돌려준다. 앵커는 `heading_anchors`와 같은 규칙으로 만든다. 제목이 없으면 빈 문자열이다.
- [iter_prose_lines](../../../src/projinit/doclib.py#iter_prose_lines): 펜스 코드 블록 밖의 줄을 (줄 번호, 줄)로 차례로 돌려준다. 펜스 줄 자체도 제외한다.
- [strip_inline_code](../../../src/projinit/doclib.py#strip_inline_code): 줄에서 인라인 코드 구간을 지운다. 여는 백틱 수와 같은 수의 백틱으로 닫힌 구간을 지운다.

## 3. 문서 링크 검사기

[src/projinit/check_docs.py](../../../src/projinit/check_docs.py)는 [문서 작업 규칙](../../procedural/DocumentationRule.md)의 링크 규칙과 고아 문서 금지 규칙을 검증한다.

- [check_links](../../../src/projinit/check_docs.py#check_links): 모든 문서의 링크를 검사한다. 외부 링크가 아니고 로컬 자료 링크도 아니며 대상이 있는 링크(코드 파일 링크 포함)는 `actual_case`가 경로를 돌려주면 `링크 대상의 대소문자가 다름: <대상> (실제: <경로>)`를 보고한다. 대상이 로컬 자료 폴더 안이면([Project.in_private](../../../src/projinit/config.py#Project.in_private)) 선택 링크든 대상이 없든 `로컬 자료로 링크할 수 없음: <대상>. 경로는 인라인 코드로 적는다`를 보고하고 그 링크는 더 보지 않는다. 선택 링크는 대상이 없으면 건너뛴다. 자료 폴더 안의 코드 파일 링크는 포인터가 아니므로 여기서 파일이 있는지만 본다.
  - 외부 링크와 코드 파일 링크는 건너뛴다. 코드 파일 링크는 [포인터 검사기](#4-포인터-검사기)가 검사한다.
  - 대상 파일이나 디렉터리가 없으면 문제다.
  - 대상이 `.md` 문서이고 앵커가 있으면, 대상 문서에 그 앵커가 있어야 한다.
  - 참고 자료 폴더의 마크다운 문서([find_reference_docs](../../../src/projinit/doclib.py#find_reference_docs))도 보되, 대상이 자료 폴더 밖인 링크만 본다(I48). 자료끼리의 링크는 밖에서 가져온 자료의 것일 수 있기 때문이다. 이 문서들은 고아 문서 검사 대상이 아니다.
- [check_entry](../../../src/projinit/check_docs.py#check_entry): `Project.entry_docs`의 진입 문서(`AGENTS.md`)가 존재하고 인덱스로 가는 링크를 가지는지 검사한다.
- [check_claude_import](../../../src/projinit/check_docs.py#check_claude_import): Claude를 켰으면 `CLAUDE.md`가 있고, 진입 문서를 가져오는 `@<진입 문서>` 줄(코드 블록 밖)이 있는지 검사한다([에이전트 지원 설계 8.1절](Agents.md#81-진입-문서-agentsmd가-원본)). `CLAUDE.md`는 이 줄만 두므로 진입 문서 형식 검사는 하지 않는다.
- [check_entry_format](../../../src/projinit/check_docs.py#check_entry_format): 진입 문서마다 [진입 문서 형식](../../procedural/DocumentationRule.md#7-진입-문서)을 지키는지 검사한다. 위반한 줄마다 문제를 보고한다.
  - 첫 줄이 `# ` 제목이어야 한다. 그 뒤 빈 줄 다음의 연속된 줄들이 목적 문단이다.
  - 목적 문단 뒤의 빈 줄이 아닌 줄은 `## ` 제목이거나, `- `로 시작하고 문서 디렉터리 아래 `.md` 문서로 가는 링크를 가진 줄이어야 한다.
  - 펜스 코드 블록은 줄 위치와 상관없이 문제이며, 인라인 코드가 있는 줄도 문제다.
- [find_orphans](../../../src/projinit/check_docs.py#find_orphans): 인덱스에서 문서 간 링크를 따라 너비 우선 탐색을 하고, 도달하지 못한 검사 대상 문서(진입 문서들 제외, README 포함)를 고아 문서로 보고한다. 작업별 기록 조각(`knowledge/episodic/tasks/`, [긴 실행과 병렬 작업 설계 6.1절](Parallel.md#61-작업별-기록-조각))은 병합 뒤 접혀 사라지는 파일이라 뺀다. 인덱스가 없으면 그 자체를 문제로 보고한다.
- [main](../../../src/projinit/check_docs.py#main): 네 검사를 실행하고 결과를 [1. 실행 방법](#1-실행-방법)의 형식으로 출력한다.

## 4. 포인터 검사기

[src/projinit/check_pointers.py](../../../src/projinit/check_pointers.py)는 [포인터 규약](../../procedural/Traceability.md)을 검증한다.

**자료형**

- [CodePointer](../../../src/projinit/check_pointers.py#CodePointer): 문서 → 코드 포인터. 출처 문서, 줄, 대상 심볼을 가진다.
- 심볼, 코드 → 문서 포인터, 파일 분석 결과는 [7. 코드 분석 모듈](#7-코드-분석-모듈)의 자료형을 쓴다.

**함수**

- [collect_code_pointers](../../../src/projinit/check_pointers.py#collect_code_pointers): 모든 문서에서 코드 포인터를 모으고 검사한다. 대상 파일이 없거나, 앵커가 줄 번호 형식(`L` 뒤에 숫자)이거나, 구문 트리에 해당 한정 이름이 없으면 문제다. 코드 루트 밖의 코드 파일은 가리키는 문서가 있을 때 분석한다.
- [check_doc_pointers](../../../src/projinit/check_pointers.py#check_doc_pointers): 코드 → 문서 포인터의 대상 문서와 앵커가 존재하는지 검사한다. 근거 문서가 있으면 `actual_case`로 `근거 문서의 대소문자가 다름: <경로> (실제: <경로>)`도 보고한다(M7-T2).
- [check_coverage](../../../src/projinit/check_pointers.py#check_coverage): [커버리지 규칙](../../procedural/Traceability.md#4-커버리지-규칙)을 검사한다.
  - 코드가 없는 파일(`ModuleIndex.has_code`가 거짓)은 건너뛴다.
  - 파일 자체에 포인터가 없으면 1줄에 문제를 보고한다.
  - 분류가 정의이고 최상위이며 공개인 심볼마다, 같은 한정 이름의 심볼 중 하나라도 포인터를 가져야 한다. 없으면 그 심볼의 시작 줄에 문제를 보고한다.
- [check_reciprocity](../../../src/projinit/check_pointers.py#check_reciprocity): [상호 참조 규칙](../../procedural/Traceability.md#5-상호-참조-규칙)을 두 방향 모두 검사한다. 포인터를 `(문서, 코드 파일)` 쌍으로 묶어 대조한다(M24-T1). 문서가 모듈이 아닌 심볼을 가리킬 때는 모듈의 포인터를 역방향 포인터로 세지 않는다. 보고는 [어긋났을 때의 우선순위](../../procedural/Traceability.md#9-어긋났을-때의-우선순위)를 따른다.
  - 역방향이 없는 문서 → 코드 포인터: 대상 심볼의 첫 정의 줄(모듈이면 1줄)에 `역방향 포인터 없음: <문서>:<줄>이 <심볼>을 가리킴. <심볼>에 @doc: <문서>#<앵커>를 단다`. 앵커는 `section_anchor`로 링크가 있는 절에서 구한다. 모듈이면 "파일 머리에"를 붙인다.
  - 받아 주는 문서 포인터가 없는 `@doc:`: 그 `@doc:`의 줄에 `받아 주는 문서 포인터 없음: <문서>가 <심볼> 또는 관련 심볼을 가리키지 않음. 문서가 이 심볼을 뜻하는지 문서에서 판단한다`.
- [check_confirmations](../../../src/projinit/check_pointers.py#check_confirmations): [포인터 확인](../../procedural/Traceability.md#9-어긋났을-때의-우선순위)을 검사한다. 대상 심볼이 모듈이 아니고 `HEAD`의 그 파일 분석 결과에 그 한정 이름이 없으면 새 심볼이므로 건너뛴다(I25).
  - 먼저 `git diff --name-only -z HEAD`와 미추적 파일 목록으로 `HEAD`와 내용이 다른 문서만 걸러, 바뀌지 않은 문서의 반복 `git show`를 생략한다(M24-T1).
  - 바뀐 문서마다 `git show HEAD:<문서>`의 링크로 `HEAD`의 문서 → 코드 포인터 (문서, 파일, 한정 이름) 집합을 만든다. 지금 포인터 중 이 집합에 없는 것이 새 포인터다.
  - 새 포인터 D → S마다 `git show HEAD:<S의 파일>`을 `index_module`로 분석해, S와 관련 있는 심볼(S가 모듈이 아니면 모듈 제외)의 `@doc:`이 D를 가리켰는지 본다. 가리켰으면 확인이 필요하다. 파일이 `HEAD`에 없거나 분석에 실패하면 확인이 필요 없다.
  - 진행 중 문서에 [낱말 표](Language.md#97-낱말-표)의 `pointer_check`(한국어로 `- 포인터 확인: `) 뒤에 `<문서> → <파일>[#<한정 이름>]: <이유>`인 줄이 있으면 확인된 것이다. 이유가 비어 있으면 확인으로 보지 않는다. 없으면 문서 포인터의 줄에 `포인터 확인 필요`와 남길 줄을 보고한다.
  - git 저장소가 아니거나 `HEAD`가 없으면 빈 목록이다.
- [check_stubs](../../../src/projinit/check_pointers.py#check_stubs): [목업 표시](../../procedural/Traceability.md#8-목업-표시)를 검사한다. 로드맵과 이슈를 [작업 관리 검사기](#6-작업-관리-검사기)의 `parse_roadmap`, `parse_issues`로 읽는다. 표시한 작업 ID가 없거나, 그 작업(연결 작업이 있으면 연결 작업)의 상태가 `[~]`가 아니면 문제다. 작업의 상태는 기록 조각이 있으면 조각의 상태다([기록 명령 설계 9.2절](Records.md#92-검사기가-보는-상태)). 로드맵과 이슈는 `read_work_items`로 읽는다(I55).
- [main](../../../src/projinit/check_pointers.py#main): 설정의 코드 루트에 있는 코드 파일과 문서가 가리키는 코드 파일을 모두 분석하고, 위 검사를 두 단계로 실행해 결과를 [1. 실행 방법](#1-실행-방법)의 형식으로 출력한다. 1단계는 파일 분석의 문제, `collect_code_pointers`, `check_stubs`다. `collect_code_pointers`가 문제를 내면 `문서→코드 포인터 문제 <N>건을 먼저 고친다. 코드 쪽 검사는 그 뒤에 한다`를 출력하고 2단계 없이 끝난다. 2단계는 `check_doc_pointers`, `check_coverage`, `check_reciprocity`, `check_confirmations`다. 통과 요약에는 남은 목업 수를 함께 적는다.

## 5. 테스트

각 도구의 동작은 아래 단위 테스트(`tests/unit/`)가 검증한다. 테스트는 임시 디렉터리에 작은 저장소를 만들어 `--root`와 같은 방식으로 검사기를 실행한다. 테스트의 종류와 폴더는 [시스템 구조](../Architecture.md#3-테스트)가 정한다.

- [tests/support.py](../../../tests/support.py): 테스트 공통 기반. [RepoTestCase](../../../tests/support.py#RepoTestCase)는 테스트마다 임시 저장소 루트(`self.root`)를 만들고 지우며, [RepoTestCase.write](../../../tests/support.py#RepoTestCase.write)로 그 아래에 파일을 만든다.
- [tests/run.py](../../../tests/run.py): 표준 라이브러리만 쓰는 병렬 테스트 실행기(`python -m tests.run [--workers N] [--part K/N] [modules...]`, M24-T2. `--part`는 [Package.md 10절](Package.md)의 Windows CI 묶음). [ModuleResult](../../../tests/run.py#ModuleResult)에 대상별 실행 결과(대상 이름, 종료 코드, 테스트 수, 걸린 시간, stdout, stderr)를 담는다. [discover_modules](../../../tests/run.py#discover_modules)가 `tests/unit/test_*.py`와 `tests/scenario/test_*.py`를 찾아 [order_modules](../../../tests/run.py#order_modules)로 무거운 대상을 잰 시간이 긴 것부터 먼저 배치하고, [expand_modules](../../../tests/run.py#expand_modules)가 특히 무거운 모듈을 최상위 `TestCase` 클래스 단위 대상으로 펼쳐 꼬리 지연을 줄인다. [run_modules](../../../tests/run.py#run_modules)가 `ThreadPoolExecutor`로 각 대상을 `unittest` 하위 프로세스로 병렬 실행한다. [main](../../../tests/run.py#main)이 실패 대상의 출력을 stderr에 그대로 보여 준 뒤 `Ran N tests across M modules in X.XXs` 요약을 출력하고 모두 통과할 때만 종료 코드 0을 돌려준다.
- [tests/unit/test_run.py](../../../tests/unit/test_run.py): 병렬 테스트 실행기([RunTest](../../../tests/unit/test_run.py#RunTest))의 모듈 탐색, 무거운 모듈 우선 배치, 클래스 단위 펼침과 테스트 수 보존, 묶음 나누기(합치면 전체와 같고 겹치지 않음)와 잘못된 `--part`, 병렬 실행과 요약·종료 코드.
- [tests/unit/test_doclib.py](../../../tests/unit/test_doclib.py): 링크 추출(코드 블록·인라인 코드·이미지 제외), 앵커 생성(한글, 중복 제목).
- [tests/unit/test_check_docs.py](../../../tests/unit/test_check_docs.py): 깨진 링크, 없는 앵커, 고아 문서, 진입 문서 누락, 정상 저장소, README 링크 검사와 README 고아 판정(링크 없음, 인덱스에서 링크), 진입 문서 형식(정상, 코드 블록, 인라인 코드, 링크 없는 목록 줄, 추가 문단, 제목 누락).
- [tests/unit/test_check_pointers.py](../../../tests/unit/test_check_pointers.py): 정상 양방향 포인터, 없는 심볼, 줄 번호 포인터, 주석 포인터, 소속 없는 주석 포인터, 커버리지 누락, 역방향 포인터 누락과 계산한 `@doc:` 수정안, 받아 주는 문서 포인터가 없는 `@doc:`, 문서→코드 문제가 있으면 코드 쪽 검사를 하지 않음, 포인터 확인(코드 포인터가 먼저 있던 새 문서 포인터는 확인 줄이 있어야 통과, 이유 없는 확인 줄, 함께 생긴 포인터와 git 밖은 확인 불필요), 모듈 포인터만으로는 심볼 포인터의 역방향이 되지 않음, Python 밖의 언어로 된 저장소, 목업 표시(진행 중 작업이면 통과, 완료·시작 전·없는 작업이면 문제, 연결 작업의 상태를 따름).
- [tests/unit/test_code_index.py](../../../tests/unit/test_code_index.py): 주석 포인터의 소속(바로 아래 정의, 파일 머리, 빈 줄로 떨어진 경우, 코드와 같은 줄), 블록 주석 안의 여러 태그, 구문 오류.
- [tests/unit/test_cli.py](../../../tests/unit/test_cli.py): 하위 명령이 해당 모듈의 `main`에 인자를 넘기는지(`commit-msg`는 `--message-file`을 붙여서), 모르는 하위 명령.
- [tests/unit/test_check_hooks.py](../../../tests/unit/test_check_hooks.py): 설정에서 만든 hook 명령(직접 지정, `uvx` 조합, 만들 수 없는 경우), 정상 설치, settings 파일 누락·형식 오류·명령 불일치, SessionStart hook 누락, pre-commit 누락·실행 권한 없음·명령 불일치, commit-msg 누락, `core.hooksPath` 미설정, git 저장소가 아닌 경우.
- [tests/unit/test_check_commits.py](../../../tests/unit/test_check_commits.py): 정상 메시지(여러 ID, 진행 중, 트레일러, 주석 줄), git이 만드는 제목, 제목 형식·길이·마침표·빈 줄·중복 ID 오류, 없는 ID, 시작하지 않은 ID, PR 제목의 진행 중 표기, 브랜치 이름 형식과 없는 ID, 임시 git 저장소의 이력 검사와 기준 커밋·병합 커밋 제외, 명령의 세 가지 쓰임.
- [tests/unit/test_check_pr_order.py](../../../tests/unit/test_check_pr_order.py): 임시 git 저장소로 쌓인 브랜치(포함)와 `main`에서 따로 만든 브랜치(빠짐), 번호가 뒤인 PR은 무시함, 저장소에 없는 커밋. CI 워크플로(저장소와 두 언어 템플릿)의 단계 순서와 대상 브랜치 PR 거르기([VerifyWorkflowTest](../../../tests/unit/test_check_pr_order.py#VerifyWorkflowTest), `jq`가 없으면 거르기는 건너뜀).
- [tests/unit/test_config.py](../../../tests/unit/test_config.py): 기본 설정, 설정 파일 읽기, 설정 오류(TOML 형식, 모르는 키, 값의 형), `Project`의 경로.
- [tests/unit/test_run_checks.py](../../../tests/unit/test_run_checks.py): 실행할 검사 목록, 설정의 프로젝트 명령 실행, Stop hook 응답(통과, 첫 실패에서 막기, 이미 막힌 뒤 허용과 사용자 경고), 실패 요약의 길이 제한, 결과 줄과 전체의 걸린 시간.
- [tests/unit/test_reuse.py](../../../tests/unit/test_reuse.py): 통과한 프로젝트 명령을 다시 쓰기. 세 에이전트의 Stop hook, 새로 돌리는 변화들, 열쇠를 만들 수 없는 경우, 도는 동안 바뀐 파일, 실패가 지우는 기록, 끄기, 사용자의 인덱스와 객체 저장소를 건드리지 않음.
- [tests/unit/test_languages.py](../../../tests/unit/test_languages.py): 언어마다 [포인터 규약](../../procedural/Traceability.md#7-언어별-심볼-규칙)의 표에 있는 정의·값·이름 붙이기·공개 규칙. `LANGUAGES`와 `LANGUAGE_SUFFIXES`의 일치.
- [tests/unit/test_check_tasks.py](../../../tests/unit/test_check_tasks.py): 정상 저장소, 형식 오류, 번호 누락, 상태와 기록의 불일치, 연결 작업, 기록 필드·절 누락, 완료 순서, `없음` 규칙, 알 수 없는 ID 참조(한글 조사가 붙은 ID 포함), 완료 보관(정상 보관, 닫힌 마일스톤 기록이 완료 문서에 남은 경우, 닫히지 않은 마일스톤의 보관, 잘못된 보관 문서 이름, 다른 마일스톤 태스크, 중복 기록, 보관으로 옮긴 기록의 보존), 경량 이슈(정상, `[~]` 상태, 기록이 있는 경우, 완료일 누락, 빈 결과, 연결 작업), 기록 보존(그대로 옮긴 경우 통과, 옮기며 줄이 빠진 경우, 진행 중 기록의 진행 기록 줄을 지운 경우, 진행 중 기록이 사라진 경우, 완료 기록의 줄이 바뀐 경우, 링크 대상만 바꾼 경우 통과, 링크 표시 이름을 바꾼 경우, git 저장소가 아닌 경우).

### 5.1 시나리오 테스트

[tests/scenario/](../../../tests/scenario)는 종단 테스트다([시스템 구조](../Architecture.md#3-테스트)). M7에서 손으로 한 전수조사를 영구 테스트로 옮긴 것이다. 초기화로 실제 프로젝트를 만들고 규칙을 하나씩 일부러 깨뜨려, 담당 검사기가 맞는 메시지로 잡는지 본다. 검사기가 "무조건 통과"하지 않는다는 것을 확인하는 것이 목적이므로, 통과해야 하는 경우(대상 없는 선택 링크, 목록 없는 참고 자료, 정상 커밋 등)도 함께 둔다.

[tests/scenario/project.py](../../../tests/scenario/project.py)가 공통 도구다.

- [COMMAND](../../../tests/scenario/project.py#COMMAND): 시나리오 프로젝트에서 `projinit`을 실행하는 명령. 지금 테스트를 돌리는 Python으로 `-m projinit.cli`를 실행한다. 기준 프로젝트 설정의 `projinit.command`에 넣어 hook도 이 명령을 쓴다. 배포된 태그가 아니라 지금 코드를 시험하기 위해서다. 그래서 버전 일치 검사는 건너뛰며, 그것은 단위 테스트가 본다.
- [baseline](../../../tests/scenario/project.py#baseline): 기준 프로젝트를 프로세스에서 한 번만 만들고 그 경로를 돌려준다. 프로세스가 끝나면 지운다. 만드는 순서는 다음과 같다.
  1. 빈 git 저장소를 [초기화 명령](Templates.md#9-초기화-명령)의 `init_project`로 초기화하고, 설정에 `COMMAND`를 넣어 `refresh_common`으로 강제 장치를 다시 만든다.
  2. 설계 문서 하나(`knowledge/semantic/design/Feature.md`, 인덱스에서 링크)와 그것이 가리키는 Python 모듈(함수, 클래스, 목업)과 TypeScript 모듈을 만든다.
  3. 로드맵에 완료한 태스크와 아직 시작하지 않은 태스크(마일스톤을 열어 둔다), 완료 기록, 경량 이슈, 진행 중 이슈와 그 기록을 만든다.
  4. `reference/`, `legacy/`(목록 문서 포함), `private/`에 자료를 하나씩 넣는다.
  5. 모든 검사기가 통과하는지 확인하고, 실제 `git commit`(pre-commit과 commit-msg hook 통과)으로 커밋한다. 확인이 실패하면 오류를 낸다.
- [ScenarioCase](../../../tests/scenario/project.py#ScenarioCase): 테스트마다 기준 프로젝트를 임시 폴더로 복사해 `self.root`로 둔다. 파일을 고치는 도우미(`write`, `append`, `replace`, `remove`), `git`, 실제 hook을 거치는 `commit`, `COMMAND`로 하위 명령을 실행하는 `projinit`, 같은 프로세스에서 `cli.main`을 실행하는 [ScenarioCase.run_cli](../../../tests/scenario/project.py#ScenarioCase.run_cli)(실행 뒤 작업 디렉터리와 현재 언어 설정을 되돌린다, M24-T2)를 둔다.
  - [ScenarioCase.checks](../../../tests/scenario/project.py#ScenarioCase.checks): [CHECKS](../../../src/projinit/run_checks.py#CHECKS)의 검사기마다 `main(["--root", <루트>])`을 같은 프로세스에서 부르고, 이름 → (종료 코드, 출력)을 돌려준다. 명령으로 실행하면 경우마다 검사기 일곱 개의 프로세스가 떠서 느리다.
  - [ScenarioCase.assert_caught](../../../tests/scenario/project.py#ScenarioCase.assert_caught): 검사기 이름과 기대 문자열을 받아, 그 검사기 하나만 같은 프로세스에서 실행해 실패하고 출력에 그 문자열이 있는지 확인한다(M24-T2).
  - [ScenarioCase.assert_clean](../../../tests/scenario/project.py#ScenarioCase.assert_clean): 모든 검사기가 통과하는지 확인한다.

시나리오는 규칙 영역마다 파일 하나다.

- [tests/scenario/test_doc_rules.py](../../../tests/scenario/test_doc_rules.py): 깨진 링크와 앵커, 고아 문서, 진입 문서 형식(인덱스 링크, 인라인 코드, 산문, 코드 블록, 없음), 인덱스 없음, 로컬 자료 링크(일반, 선택), 있는 선택 링크의 앵커, 없는 기존 프로젝트 파일 링크, README의 깨진 링크, 대소문자만 다른 링크. 통과: 대상 없는 선택 링크.
- [tests/scenario/test_pointer_rules.py](../../../tests/scenario/test_pointer_rules.py): 없는 심볼·파일, 줄 번호, 없는 근거 문서와 앵커, 커버리지(Python 함수, 모듈, TypeScript 함수), 역방향 포인터 없음, 받아 주는 문서 포인터 없음, 모듈 포인터로는 심볼의 역방향이 안 됨, 목업의 없는 작업·완료된 작업, 구문 오류, 소속 없는 주석과 코드와 같은 줄의 주석, 포인터 확인, 검사 단계 순서, 문서 포인터 삭제, 클래스 `@doc` 삭제.
- [tests/scenario/test_task_rules.py](../../../tests/scenario/test_task_rules.py): 진행 중 기록 없는 `[~]`, 이슈 번호 건너뜀과 중복, 모르는 ID의 기록, 완료 기록 고침과 지움, 완료 기록 없는 `[x]`, 필수 절 없음, 경량 이슈의 빈 결과와 완료일 없음, 날짜 형식, `없음` 규칙, 로드맵 형식, 마일스톤 번호, 진행 기록 줄 지움, 완료 순서, 없는 마일스톤의 보관 문서, 본문의 모르는 ID, 완료한 이슈에 남은 진행 중 기록, 계획 절 없음.
- [tests/scenario/test_material_rules.py](../../../tests/scenario/test_material_rules.py): 목록에 없는 기존 프로젝트, 목록 문서 없음, 커밋된 기존 프로젝트의 고침·지움·새 파일·스테이징, 중첩 `.git`, 로컬 자료의 `.gitignore` 줄 지움과 강제 스테이징, 세션 시작 안내. 통과: 목록 없는 참고 자료, 새 기존 프로젝트 폴더.
- [tests/scenario/test_device_rules.py](../../../tests/scenario/test_device_rules.py): Stop·SessionStart hook 제거, pre-commit 실행 권한과 내용, commit-msg 없음, `core.hooksPath`, 설정 JSON 오류, 공통 문서와 강제 장치 손수정, 공통 문서 지움, 실패하는 프로젝트 명령, 실제 커밋을 막는 pre-commit과 commit-msg, Stop hook의 막기와 두 번째 허용. 통과: 정상 커밋, 깨끗한 상태의 Stop.
- [tests/scenario/test_agent_rules.py](../../../tests/scenario/test_agent_rules.py): 기준 프로젝트에 Codex를 켠 사본. 통과: 깨끗한 Codex 프로젝트, Codex를 켜도 Claude 파일이 Claude만 쓰는 프로젝트와 같음. Codex Stop hook과 hook 파일 제거, `AGENTS.md` 손수정과 인라인 코드. `.codex/hooks.json`의 명령을 Codex처럼 하위 폴더에서 실행해, Stop이 통과할 때 `{}`, 실패하면 막고(종료 코드 2) 이미 이어 간 뒤에는 허용하는지, SessionStart가 자료를 알리는지 본다.
- [tests/scenario/test_trace_rules.py](../../../tests/scenario/test_trace_rules.py): 작업이 포인터 쌍의 한쪽만 바꾸면 `task done`이 다시 볼 문서 절을 알리고, 둘 다 바꾸면 알리지 않는다([추적 설계 4절](Trace.md#4-바뀐-심볼에-이어진-문서-절-m16-t3)).
- [tests/scenario/test_real_upgrade.py](../../../tests/scenario/test_real_upgrade.py): 실제 릴리스 태그로 차례로 갱신하는 확인. 환경 변수로만 돌고 기본 실행에서는 건너뛴다([안전한 갱신 설계 13절](Upgrade.md#13-실제-릴리스로-갱신-확인)).
- [tests/scenario/test_commit_rules.py](../../../tests/scenario/test_commit_rules.py): 커밋 메시지(ID 없음, 없는 ID, 마침표, 길이, 중복 ID, 빈 줄 없음, 빈 메시지, 콜론 뒤 공백, 범위 표기, 시작 안 한 작업), hook을 우회한 커밋의 이력 검사, PR 제목·브랜치, PR 순서. 통과: 진행 중 커밋, 완료한 작업, 병합 제목, 정상 PR, 쌓은 PR.

새 규칙이나 검사를 더하면 그 규칙을 깨뜨리는 시나리오도 더한다.

## 6. 작업 관리 검사기

[src/projinit/check_tasks.py](../../../src/projinit/check_tasks.py)는 [작업 관리 규칙](../../procedural/TaskRule.md)을 작업 ID 기준으로 검증한다. 해석하는 문서 형식은 [작업 관리 규칙의 문서 형식](../../procedural/TaskRule.md#6-문서-형식)에 있다.

**상수**

| 상수 | 값 |
| --- | --- |
| [ROADMAP_DOC](../../../src/projinit/check_tasks.py#ROADMAP_DOC) | `Roadmap.md` |
| [ISSUE_DOC](../../../src/projinit/check_tasks.py#ISSUE_DOC) | `Issue.md` |
| [ONGOING_DOC](../../../src/projinit/check_tasks.py#ONGOING_DOC) | `Ongoing.md` |
| [DONE_DOC](../../../src/projinit/check_tasks.py#DONE_DOC) | `Done.md` |
| [DONE_ARCHIVE_GLOB](../../../src/projinit/check_tasks.py#DONE_ARCHIVE_GLOB) | `Done-M*.md` |
| [REVIEW_DOC](../../../src/projinit/check_tasks.py#REVIEW_DOC) | `ReviewQueue.md`. 없어도 된다. |
| [RUN_LOG_DOC](../../../src/projinit/check_tasks.py#RUN_LOG_DOC) | `AutonomousRunLog.md`. 없어도 된다. |

문서 이름은 모두 설정의 문서 디렉터리 안에서의 이름이다.

**자료형**

- [WorkItem](../../../src/projinit/check_tasks.py#WorkItem): 로드맵의 태스크 또는 이슈 하나. 제목과 작업 필드(`depends_on`, `write_scope`, `done_criteria`, [작업 필드 설계](Tasks.md), M17-T2)도 가진다. ID, 상태 문자(` `, `~`, `x`), 출처 문서, 줄, 연결 작업 ID, 경량 결과, 완료일(셋 다 없으면 `None`)을 가진다.
- [ReviewItem](../../../src/projinit/check_tasks.py#ReviewItem): 검토 대기 목록의 항목 하나. ID(`R<n>`), 상태 문자(` `, `x`), 출처 문서, 줄, 필드 사전(`작업`, `등록일`, `잠정 결정`, `멈춤`, `검토` 등)을 가진다.
- [AutonomousRun](../../../src/projinit/check_tasks.py#AutonomousRun): 자율 실행 기록의 지금 실행. 출처 문서, 줄(`## 지금 실행` 제목), 범위의 시작과 끝 ID, 필드 사전(`범위`, `시작일`, `상태`, `멈춘 이유` 등)을 가진다. 범위를 읽지 못하면 시작과 끝은 빈 문자열이다.
- [Record](../../../src/projinit/check_tasks.py#Record): 진행 중·완료 문서의 기록 하나. ID, 출처 문서, 줄, 필드 사전, 절 이름 집합, 본문 줄 목록을 가진다. 본문 줄은 제목 줄을 포함한 빈 줄이 아닌 줄을 (속한 절 이름, 줄 끝 공백을 뗀 줄)로 담으며, 절 앞의 줄은 절 이름이 빈 문자열이다.

**고정된 기록**

[고정된 기록](../../procedural/TaskRule.md#65-기록-보존-검사)은 형식 검사를 받지 않는다(M14-T5, [안전한 갱신 설계 9절](Upgrade.md#9-기록-형식)). 기록은 쓸 때의 규칙으로 이미 검사받았고 고칠 수 없으므로, 나중에 생긴 규칙이 옛 기록을 막지 않게 한다.

- [BASE_ENV](../../../src/projinit/check_tasks.py#BASE_ENV): 고정 기준을 받는 환경 변수 `PROJINIT_BASE`. `check --base <ref>`가 검사기 프로세스에 넘긴다.
- [frozen_ref](../../../src/projinit/check_tasks.py#frozen_ref): 고정 기준 커밋. `BASE_ENV`가 있으면 그 ref와 `HEAD`의 merge base, 없거나 구할 수 없으면 `HEAD`다.
- [frozen_lines](../../../src/projinit/check_tasks.py#frozen_lines): 문서 목록을 받아 문서마다 고정 기준 커밋의 줄 집합을 돌려준다(줄 끝 공백을 뗀 줄). 기준 커밋에 없는 문서는 빈 집합이다. 지식 저장소 이관 전 커밋이면 옛 `docs/`의 같은 문서를 읽는다. `collect_problems` 실행 중에는 `git cat-file --batch`로 필요한 기준 커밋 문서를 한 번에 읽어 캐시한다(M24-T1).
- 고정 판단은 줄 단위다. 문제가 보고된 줄(기록이면 제목 줄, 사건이면 사건 줄)이 그 문서의 고정 줄 집합에 있으면 그 문제를 뺀다. 빼는 문제는 완료·보관 기록의 필드·절 검사([check_records](../../../src/projinit/check_tasks.py#check_records), [check_archives](../../../src/projinit/check_tasks.py#check_archives)), 사건의 필드 검사(종류, 필수 필드, 날짜, 작업, 주체, 반려 필드, [check_events](../../../src/projinit/events.py#check_events)), 완료·보관 문서의 검토 항목 ID([check_references](../../../src/projinit/check_tasks.py#check_references))다. 읽기 형식 오류(기록으로 읽을 수 없는 줄, 중복 기록), 완료일 차례, 상태 일관성, 번호 차례와 중복, 보존 검사는 빼지 않는다. 이것들은 기록의 모양이 아니라 문서 전체의 사실이라, 옛 기록이 새 규칙에 걸릴 일이 없기 때문이다.
- 보존 검사와 사건 위치 검사는 지금처럼 `HEAD`와 비교한다. 고정 기준만 CI에서 PR의 merge base로 넓힌다. 그래서 `--no-verify`로 들어온 기록도 CI에서는 형식 검사를 받는다.

**함수**

- [parse_roadmap](../../../src/projinit/check_tasks.py#parse_roadmap): 로드맵에서 태스크와 그 아래 작업 필드를 읽는다. 형식에 맞지 않는 `- [` 줄과 `##` 제목, 마일스톤 밖이나 다른 마일스톤 아래의 태스크, 차례가 맞지 않는 마일스톤·태스크 번호를 문제로 보고한다.
- [parse_issues](../../../src/projinit/check_tasks.py#parse_issues): 이슈 문서에서 이슈와 세부 필드(연결 작업, 경량, 완료일, 작업 필드)를 읽는다. 작업 필드의 검사와 의존 검사(`check_dependencies`)는 작업 필드 설계에 있다. 형식 오류와 접두어별 번호 차례를 검사한다.
- [parse_records](../../../src/projinit/check_tasks.py#parse_records): 진행 중 또는 완료 문서에서 기록을 읽는다. 문서 내용을 따로 넘기면 파일 대신 그 내용을 읽는다(`HEAD`의 내용을 읽을 때 쓴다). 작업 ID로 시작하지 않는 `##` 제목과 같은 문서 안의 중복 기록을 문제로 보고한다.
- [check_states](../../../src/projinit/check_tasks.py#check_states): 상태와 기록의 대응을 검사한다.
  - 경량 이슈([가벼운 작업 경로](../../procedural/TaskRule.md#46-가벼운-작업-경로)): `[~]`가 아니어야 하고, 진행 중·완료 기록과 연결 작업이 없어야 하며, 경량 결과가 비어 있지 않아야 한다. `[x]`이면 올바른 형식의 완료일이 있어야 한다. 경량 이슈에는 아래의 일반 규칙을 적용하지 않는다.
  - 로드맵과 이슈 전체에서 ID는 하나뿐이어야 한다.
  - 연결 작업이 없는 항목: `[~]`이면 진행 중 기록만, `[x]`이면 완료 기록만 있어야 하고, `[ ]`이면 어느 기록도 없어야 한다.
  - 연결 작업이 있는 항목: 연결 작업이 존재하고 그 자신은 연결 작업이 없어야 하며, 상태가 연결 작업과 같고, 자체 기록이 없어야 한다.
  - 로드맵·이슈에 없는 ID의 기록은 문제다.
- [parse_reviews](../../../src/projinit/check_tasks.py#parse_reviews): 검토 대기 목록에서 항목과 필드를 읽는다. 문서 내용을 따로 넘기면 그 내용을 읽는다. `- [` 줄이 `- [ ] R<n> <제목>`이나 `- [x] R<n> <제목>`이 아니면 형식 오류이고, 번호가 1부터 차례가 아니면 문제다.
- [check_reviews](../../../src/projinit/check_tasks.py#check_reviews): 항목마다 [검토 대기 목록 형식](../../procedural/TaskRule.md#68-검토-대기-목록)을 검사한다. `작업`이 없거나 로드맵·이슈에 없는 ID, `등록일`이 없거나 날짜가 아님, `잠정 결정`과 `멈춤`이 둘 다 있거나 둘 다 없음, `[x]`인데 `검토`가 없거나 잠정 결정 항목에서 `<날짜> 승인` 또는 `<날짜> 변경, <이슈 ID>`가 아님(변경의 이슈는 이슈 문서에 있어야 함), `멈춤` 항목에서 `<날짜> 결정`이 아니거나 `결정` 필드가 없음, `[ ]`인데 `검토`나 `결정`이 있음, `[ ]`인 `멈춤` 항목의 작업이 `[~]`나 `[x]`임을 보고한다.
- [parse_run_log](../../../src/projinit/check_tasks.py#parse_run_log): 자율 실행 기록의 `## 지금 실행` 절을 읽는다. 절이 없으면 문제다. 절 본문이 `없음` 한 줄이면 실행이 없는 것(`None`)이다. 그 밖에는 `- <필드>: <값>` 줄을 필드로 읽고, `범위`를 `<시작> ~ <끝>`으로 나눈다.
- [run_tasks](../../../src/projinit/check_tasks.py#run_tasks): 로드맵 순서로 범위 시작 태스크부터 끝 태스크(끝이 마일스톤이면 그 마일스톤의 마지막 태스크)까지의 태스크 목록을 돌려준다. 시작이나 끝이 로드맵에 없거나 시작이 끝보다 뒤면 `None`이다.
- [check_run](../../../src/projinit/check_tasks.py#check_run): [자율 실행 기록 형식](../../procedural/TaskRule.md#69-자율-실행-기록)을 검사한다. `범위`가 없거나 형식이 틀림, 범위가 로드맵에서 풀리지 않음, `시작일`이 없거나 날짜가 아님, `상태`가 `진행`·`멈춤`이 아님, `멈춤`인데 `멈춘 이유`가 없음을 보고한다.
- [check_review_preservation](../../../src/projinit/check_tasks.py#check_review_preservation): `HEAD`의 검토 대기 목록에 있던 항목 ID가 지금 없으면 보고한다. git 저장소가 아니거나 `HEAD`에 문서가 없으면 건너뛴다.
- [check_preservation](../../../src/projinit/check_tasks.py#check_preservation): [기록 보존 검사](../../procedural/TaskRule.md#65-기록-보존-검사)를 한다. `git show HEAD:<문서>`로 마지막 커밋의 진행 중·완료 문서와 보관 문서(`git ls-tree`로 문서 디렉터리의 파일 중 `DONE_ARCHIVE_GLOB`에 맞는 것을 찾는다)를 읽고, 지금의 완료 문서와 보관 문서를 합친 기록과 비교한다. 비교할 때는 양쪽 줄에서 링크 대상을 지운다(이미지 링크는 그대로 둔다). 빠진 줄은 기록마다 하나의 문제로 보고하며, 빠진 줄 수와 첫 번째 빠진 줄을 메시지에 담는다.
- [check_records](../../../src/projinit/check_tasks.py#check_records): 기록의 필수 필드·절, 날짜 형식, 완료 기록의 순서(`완료일`이 늦은 것부터), 진행 중 문서의 `없음` 규칙을 검사한다.
- [find_done_archives](../../../src/projinit/check_tasks.py#find_done_archives): 문서 디렉터리에서 `DONE_ARCHIVE_GLOB`에 맞는 파일 목록.
- [check_archives](../../../src/projinit/check_tasks.py#check_archives): [완료 보관 형식](../../procedural/TaskRule.md#66-완료-보관)을 검사한다. 보관 문서마다 이름과 마일스톤, 기록의 위치, 완료 기록 규칙을 검사하고, 완료 문서와 보관 문서 사이의 중복 기록과, 닫힌 마일스톤인데 완료 문서에 남은 태스크 기록을 보고한다.
- [check_references](../../../src/projinit/check_tasks.py#check_references): 작업 관리 문서 네 개, 검토 대기 목록과 자율 실행 기록(있으면), 보관 문서의 본문(코드 블록·인라인 코드 제외)에 나온 작업 ID가 모두 존재하는지, 검토 항목 ID(`R<n>`)가 검토 대기 목록에 있는지 검사한다. `frozen`(문서별 줄 글의 집합)에 든 줄은 검토 항목 ID를 보지 않는다. `main`은 완료 기록과 보관 문서마다 `HEAD`의 줄을 넘긴다. 고칠 수 없는 기록에 다른 뜻으로 쓴 `R<n>`(예: `FHIR R4`)이 커밋을 막지 않게 하기 위해서다(I47). 작업 ID는 그대로 모든 줄에서 본다. ID 앞뒤가 영문자·숫자·`-`가 아니면 ID로 인식하므로 `M0-T6으로`처럼 한글 조사가 붙어도 찾는다.
- [current_milestones](../../../src/projinit/check_tasks.py#current_milestones): 태스크와 진행 중·완료 기록을 받아 [진행 중인 마일스톤](../../procedural/TaskRule.md#414-사건-기록) 번호 집합을 돌려준다. `[~]` 태스크가 있는 마일스톤들이고, 없으면 `시작일`이 가장 늦은 태스크 기록의 마일스톤 하나다(같은 날이면 진행 중 문서, 그다음 완료 문서에서 먼저 나온 기록). 둘 다 없으면 빈 집합이다.
- [check_decision_events](../../../src/projinit/check_tasks.py#check_decision_events): 진행 중·완료 기록의 `결정 사항` 절에서 `HEAD`의 같은 기록에 없던 줄(링크 대상을 지우고 비교) 가운데 `사용자 결정`이 있는 줄에, 있는 사건 ID(`E<n>`)가 없으면 보고한다.
- [main](../../../src/projinit/check_tasks.py#main): 네 문서와 보관 문서, 있으면 검토 대기 목록과 자율 실행 기록, 사건 기록을 읽어 기록 보존 검사를 포함한 위 검사를 실행하고 결과를 [1. 실행 방법](#1-실행-방법)의 형식으로 출력한다. 문서가 없으면 그 자체를 문제로 보고한다.

### 6.1 사건 기록 검사

사건에 선택 필드 `규칙`이 있으면 `<규칙 문서 이름>#<절 번호>` 형식과 그 문서와 절이 실제로 있는지 본다(M19-T2, [배우는 고리 설계 10.5절](Learning.md#105-사건과-검토-대기-목록)).

[src/projinit/events.py](../../../src/projinit/events.py)가 [사건 기록](../../procedural/TaskRule.md#610-사건-기록)을 해석하고 검사한다. git을 읽는 일은 [main](../../../src/projinit/check_tasks.py#main)이 하고, 이 모듈은 받은 내용만 본다.

- [EVENTS_GLOB](../../../src/projinit/events.py#EVENTS_GLOB): 사건 기록 이름 `Events-M*.md`. 완료 문서와 같은 폴더에 있다.
- 사건 종류와 반려 기준 목록은 [낱말 표](Language.md#97-낱말-표)의 `event_kinds`, `reject_criteria`다. 한국어 반려 기준은 `보고 충돌`, `지나치게 구체적`, `지나치게 넓음`, `결정 충돌`, `근거 없음`, `완료 조건 미달`(I46)이다.
- [Event](../../../src/projinit/events.py#Event): 사건 하나. 번호, 종류, 출처 문서, 줄, 필드 사전, 본문 줄 목록(사건 줄과 세부 줄, 줄 끝 공백을 뗀 것)을 가진다. ID는 `E<번호>`다.
- [parse_events](../../../src/projinit/events.py#parse_events): 사건 기록 하나를 읽는다. 문서 내용을 따로 넘기면 그 내용을 읽는다. 들여쓰지 않은 `- ` 줄이 `- E<n> <종류>: <요약>`이 아니면 형식 오류다.
- [find_event_files](../../../src/projinit/events.py#find_event_files): 완료 문서 폴더에서 `EVENTS_GLOB`에 맞는 파일 목록.
- [check_events](../../../src/projinit/events.py#check_events): 문서별 사건, 알려진 작업 ID, 로드맵의 마일스톤 번호를 받아 형식을 검사한다. 문서 이름(`Events-M<n>.md`, 마일스톤이 로드맵에 있음), 종류, `날짜`·`작업`·`주체` 필드, 반려의 `반려 기준`·`고칠 점`, 전체 번호가 1부터 빠짐없이 한 번씩 있는지, 한 문서 안에서 번호가 늘어나는 차례인지를 본다.
- [check_event_placement](../../../src/projinit/events.py#check_event_placement): 문서별 사건, `HEAD`에 있던 사건 ID 집합, 진행 중인 마일스톤 집합을 받아, 새 사건이 진행 중인 마일스톤의 문서에 없으면 보고한다. 다만 새 사건의 `작업`이 진행 중인 마일스톤보다 뒤의 마일스톤 태스크(`M<n>-T<k>`)이면 그 마일스톤의 문서(`Events-M<n>.md`)도 받아들인다. 새 마일스톤의 첫 작업을 시작하기 전에 적은 사건이다(I59). 진행 중인 마일스톤이 없으면 건너뛴다.
- [event_milestone](../../../src/projinit/events.py#event_milestone): 사건의 작업 ID와 진행 중인 마일스톤 집합을 받아 사건을 적을 마일스톤을 돌려준다(I59). 작업이 로드맵 태스크 `M<n>-T<k>`이고 진행 중인 마일스톤이 없거나 `n`이 그 가장 큰 것보다 크면 `n`이다. 아니면 진행 중인 마일스톤 가운데 가장 큰 것이고(이슈와 지난 마일스톤의 태스크도 여기), 둘 다 없으면 None이다. `event_add`와 `check_event_placement`가 같은 규칙을 쓴다.
- [check_event_preservation](../../../src/projinit/events.py#check_event_preservation): 문서별 사건과 문서별 `HEAD` 내용을 받아, `HEAD`의 사건이 같은 문서에 없거나 줄이 빠졌으면 보고한다. 줄은 링크 대상을 지우고 비교한다.

[tests/unit/test_events.py](../../../tests/unit/test_events.py)가 이 모듈을 확인한다.

### 6.2 사실·결정 목록 검사

[src/projinit/facts.py](../../../src/projinit/facts.py)가 [사실·결정 목록](../../procedural/TaskRule.md#611-사실결정-목록)을 해석하고 검사한다. 사건 기록 검사처럼 git을 읽는 일은 [main](../../../src/projinit/check_tasks.py#main)이 한다.

- [FACTS_DOC](../../../src/projinit/facts.py#FACTS_DOC): 문서 이름 `Facts.md`(semantic 폴더). 항목 종류 목록은 [낱말 표](Language.md#97-낱말-표)의 `fact_kinds`다.
- [Fact](../../../src/projinit/facts.py#Fact): 항목 하나. 번호, 종류, 출처 문서, 줄, 필드 사전, 본문 줄 목록을 가진다. ID는 `S<번호>`다.
- [parse_facts](../../../src/projinit/facts.py#parse_facts): 목록을 읽는다. 문서 내용을 따로 넘기면 그 내용을 읽는다. 들여쓰지 않은 `- ` 줄이 `- S<n> <종류>: <내용>`이 아니면 형식 오류이고, 번호가 1부터 차례가 아니면 문제다.
- [check_facts](../../../src/projinit/facts.py#check_facts): 항목과 알려진 ID 집합(작업·사건·검토 항목)을 받아 종류, `등록일`·`근거`·`상태` 필드, 근거의 ID, 선호의 사건 ID, `상태`의 형식과 대체 항목(있고 번호가 더 큼)을 검사한다.
- [check_fact_citations](../../../src/projinit/facts.py#check_fact_citations): 지식 저장소의 `semantic/`·`procedural/` 문서(사실·결정 목록 자신은 뺀다) 본문에서 인라인 코드 밖의 `S<n>`이 `대체됨` 항목이면 그 줄에 대체한 ID와 함께 보고한다([semantic lint](Trace.md#61-semantic-lint), M16-T5).
- [check_fact_preservation](../../../src/projinit/facts.py#check_fact_preservation): 지금 항목과 `HEAD`의 목록 내용을 받아, `HEAD`의 항목이 사라졌거나 `상태`가 아닌 줄이 바뀌었거나, `상태`가 `유효`에서 `대체됨`이 아닌 쪽으로 바뀌었으면 보고한다. 줄은 링크 대상을 지우고 비교한다.

[tests/unit/test_facts.py](../../../tests/unit/test_facts.py)가 이 모듈을 확인한다.

## 7. 코드 분석 모듈

코드 파일을 [tree-sitter](https://tree-sitter.github.io/)로 파싱해 심볼과 코드 → 문서 포인터를 찾는다. [포인터 검사기](#4-포인터-검사기)가 쓴다.

### 7.1 언어 모듈

[src/projinit/languages.py](../../../src/projinit/languages.py)는 [포인터 규약의 언어별 심볼 규칙](../../procedural/Traceability.md#7-언어별-심볼-규칙)을 구현한다. 언어마다 문법 패키지(`tree-sitter-python`, `tree-sitter-rust` 등)를 쓴다.

**자료형**

- [Definition](../../../src/projinit/languages.py#Definition): 구문 트리에서 찾은 심볼 하나. 한정 이름, 시작 줄(데코레이터·어트리뷰트 등 포함), 분류(`definition`, `value`, `namespace` 중 하나), 최상위 여부, 공개 여부, docstring(시작 줄과 원문, 없으면 `None`), 끝 줄(`end`, 정의 노드의 마지막 줄, 모르면 0)을 가진다. 끝 줄은 [의심 포인터](Trace.md#3-의심-포인터-m16-t2)가 심볼 본문을 비교할 때 쓴다(M16-T2). 최상위와 공개의 뜻은 [커버리지 규칙](../../procedural/Traceability.md#4-커버리지-규칙)에 있다.
- [Language](../../../src/projinit/languages.py#Language): 언어 하나. 이름, 주석 노드 종류, 문법, 구문 트리에서 `Definition` 목록을 만드는 함수, 모듈 docstring을 찾는 함수(Python만, 다른 언어는 `None`)를 가진다.

**상수**

- [LANGUAGES](../../../src/projinit/languages.py#LANGUAGES): 언어 이름 → `Language`. 키는 [LANGUAGE_SUFFIXES](../../../src/projinit/doclib.py#LANGUAGE_SUFFIXES)의 값과 같아야 한다.

**함수**

- [parse](../../../src/projinit/languages.py#parse): 소스를 그 언어로 파싱해 구문 트리를 돌려준다. 언어별 파서는 한 번만 만든다.

### 7.2 파일 분석

[src/projinit/code_index.py](../../../src/projinit/code_index.py)는 코드 파일 하나를 분석한다.

**자료형**

- [SymbolRef](../../../src/projinit/code_index.py#SymbolRef): 코드 심볼 하나를 (파일 절대 경로, 한정 이름)으로 나타낸다. 모듈 자체는 한정 이름이 빈 문자열이다. [SymbolRef.is_related](../../../src/projinit/code_index.py#SymbolRef.is_related)는 [상호 참조 규칙](../../procedural/Traceability.md#5-상호-참조-규칙)의 "관련 있다"를 판정한다.
- [DocPointer](../../../src/projinit/code_index.py#DocPointer): 코드 → 문서 포인터. 출처 심볼, 줄, 대상 문서 절대 경로, 앵커와, 대소문자를 비교할 적힌 그대로의 경로(`written`)를 가진다.
- [ModuleIndex](../../../src/projinit/code_index.py#ModuleIndex): 코드 파일 하나의 분석 결과. 한정 이름 → `Definition` 목록 사전(`symbols`, 모듈은 빈 이름), 코드 → 문서 포인터 목록(`doc_pointers`), 분석 중 발견한 문제 목록(`problems`), 주석 말고 코드가 있는지(`has_code`), 목업 표시 목록(`stubs`, (줄, 작업 ID))을 가진다.

**함수**

- [index_module](../../../src/projinit/code_index.py#index_module): 코드 파일을 분석해 `ModuleIndex`를 만든다. 내용(`source`)을 넘기면 파일 대신 그것을 분석한다. 포인터 확인이 `HEAD`의 내용을 분석할 때 쓴다.
  - 언어는 확장자로 정한다.
  - 구문 트리에 오류 노드가 있으면 첫 오류 위치에 `파싱 실패` 문제를 보고하고, 심볼 없이 돌려준다.
  - 심볼: 모듈(빈 이름)과 `Language`의 함수가 찾은 `Definition`을 등록한다.
  - docstring 포인터: 모듈과 각 `Definition`의 docstring에서 `@doc:` 줄을 찾는다. 줄 번호는 docstring 시작 줄에 docstring 안의 줄 위치를 더한 값이다.
  - 주석 포인터: 구문 트리의 주석 노드에서 `@doc:`을 찾고, [포인터 규약](../../procedural/Traceability.md#31-주석)에 따라 소속 심볼을 정한다. 줄 번호는 태그가 있는 줄이다. 코드와 같은 줄에 있거나 소속 심볼이 없으면 문제다.
  - 목업 표시: 모든 주석과 docstring에서 `@stub:` 태그를 찾아 줄과 작업 ID를 모은다. 소속 심볼은 따지지 않는다.

## 8. 강제 장치 검사기

[src/projinit/check_hooks.py](../../../src/projinit/check_hooks.py)는 [9. 일괄 실행과 자동 실행](#9-일괄-실행과-자동-실행)의 장치가 설치되어 있는지 검사한다. 장치가 빠지면 검사기가 자동으로 돌지 않는데, 그 사실을 아무도 모르게 되는 것을 막는다.

**상수**

| 상수 | 값 |
| --- | --- |
| [CLAUDE_SETTINGS](../../../src/projinit/check_hooks.py#CLAUDE_SETTINGS) | `.claude/settings.json` |
| [PRE_COMMIT_HOOK](../../../src/projinit/check_hooks.py#PRE_COMMIT_HOOK) | `.githooks/pre-commit` |
| [COMMIT_MSG_HOOK](../../../src/projinit/check_hooks.py#COMMIT_MSG_HOOK) | `.githooks/commit-msg` |
| [HOOKS_PATH](../../../src/projinit/check_hooks.py#HOOKS_PATH) | `.githooks` |
| [CODEX_HOOKS](../../../src/projinit/check_hooks.py#CODEX_HOOKS) | `.codex/hooks.json` |
| [ANTIGRAVITY_HOOKS](../../../src/projinit/check_hooks.py#ANTIGRAVITY_HOOKS) | `.agents/hooks.json` |

**hook 명령**

hook이 실행할 명령은 고정하지 않고 [설정](#11-설정)에서 만든다([패키지 구성 설계](Package.md#5-hook-명령)).

- [HookCommands](../../../src/projinit/check_hooks.py#HookCommands): hook의 명령. `stop`, `session_start`, `post_edit`, `pre_commit`, `commit_msg`, `codex_stop`, `codex_session_start`, `codex_post_edit`, `antigravity_stop`, `antigravity_session_start`, `antigravity_post_edit`를 가진다.
- [projinit_command](../../../src/projinit/check_hooks.py#projinit_command): 설정의 `projinit.command`를 돌려준다. 비어 있으면 `uvx --from <source>@v<version> projinit`을 만든다. 이때 `source`나 `version`이 비어 있으면 `None`이다.
- [hook_commands](../../../src/projinit/check_hooks.py#hook_commands): `projinit_command`의 결과 `<command>`로 `HookCommands`를 만든다. `stop`은 `cd "$CLAUDE_PROJECT_DIR" && <command> check --hook stop`, `session_start`는 `cd "$CLAUDE_PROJECT_DIR" && <command> context`, `post_edit`는 `cd "$CLAUDE_PROJECT_DIR" && <command> check --hook post-edit`, `codex_stop`은 `cd "$(git rev-parse --show-toplevel)" && <command> check --hook stop --agent codex`, `codex_session_start`는 `cd "$(git rev-parse --show-toplevel)" && <command> context`, `antigravity_*`는 Codex와 같은 `cd` 뒤 명령에 `--agent antigravity`를 붙인 것(세션 시작 `context`에도 붙인다), `pre_commit`은 `<command> check --hook pre-commit`, `commit_msg`는 `<command> commit-msg "$1"`이다. `projinit_command`가 `None`이면 `None`이다.

**함수**

세 검사는 `Project`와 기대하는 명령을 받는다. `main`은 `hook_commands`가 `None`이면 "설정에 `projinit.command`도, `source`와 `version`도 없어 hook 명령을 만들 수 없음"을 설정 파일의 문제로 보고하고, 나머지 장치 검사는 건너뛴다.

- [check_stop_hook](../../../src/projinit/check_hooks.py#check_stop_hook): `CLAUDE_SETTINGS`가 있고 JSON으로 읽히며, `hooks.Stop` 아래에 명령이 정확히 기대하는 Stop 명령인 command hook이 있는지 검사한다.
- [check_session_start_hook](../../../src/projinit/check_hooks.py#check_session_start_hook): `check_stop_hook`과 같은 검사를 `hooks.SessionStart`와 기대하는 SessionStart 명령으로 한다. 설정 파일이 없거나 JSON 형식 오류면 `check_stop_hook`이 이미 보고하므로 빈 목록이다.
- [check_post_edit_hook](../../../src/projinit/check_hooks.py#check_post_edit_hook): 같은 검사를 `hooks.PostToolUse`와 기대하는 편집 뒤 검사 명령으로 한다.
- [check_codex_hooks](../../../src/projinit/check_hooks.py#check_codex_hooks): `CODEX_HOOKS`가 있고 JSON으로 읽히며, `hooks.Stop`, `hooks.SessionStart`, `hooks.PostToolUse` 아래에 각각 기대하는 Codex 명령인 command hook이 있는지 검사한다. 기대하는 명령은 [hook 목록](Agents.md#83-hook-정규-이벤트-하나-어댑터-둘)에서 만든다. 설정 형식이 Claude Code와 같아 같은 해석 함수를 쓴다.
- [check_antigravity_hooks](../../../src/projinit/check_hooks.py#check_antigravity_hooks): `ANTIGRAVITY_HOOKS`가 있고 JSON으로 읽히며, 켜진(`enabled`가 `false`가 아닌) 이름 붙인 항목 어느 것의 `Stop`, `SessionStart`, `PostToolUse` 아래에 기대하는 Antigravity 명령이 있는지 검사한다. 핸들러가 이벤트 목록에 바로 있어도, matcher 묶음의 `hooks` 안에 있어도 읽는다([에이전트 지원 설계 8.6절](Agents.md#86-antigravity-m23)).
- [check_pre_commit](../../../src/projinit/check_hooks.py#check_pre_commit): `PRE_COMMIT_HOOK`이 있고, 실행 권한이 있으며, 기대하는 pre-commit 명령을 담고 있는지 검사한다. Windows에서는 파일 권한 대신 git 인덱스의 모드를 본다([운영체제](Package.md#10-운영체제)).
- [check_commit_msg_hook](../../../src/projinit/check_hooks.py#check_commit_msg_hook): `COMMIT_MSG_HOOK`에 대해 `check_pre_commit`과 같은 검사를 기대하는 commit-msg 명령으로 한다.
- [check_hooks_path](../../../src/projinit/check_hooks.py#check_hooks_path): 루트가 git 저장소이고, git 설정 `core.hooksPath`가 `HOOKS_PATH`인지 검사한다. 이 작업 트리나 주 작업 트리의 `.githooks`를 가리키는 절대 경로도 맞다. Claude Code가 격리한 서브에이전트의 worktree를 만들 때 상대 경로를 절대 경로로 바꿔 적기 때문이다(M28-T5에서 확인). 이 설정은 저장소에 포함되지 않으므로 클론할 때마다 한 번 해 줘야 하며, 이 검사가 빠뜨린 것을 알려 준다.
- [check_team_hooks](../../../src/projinit/check_hooks.py#check_team_hooks): 팀이 켜져 있으면 에이전트 하나의 hook 설정에 그 에이전트의 [팀 hook](#23-팀-켜고-끄기)이 모두 있는지 이벤트마다 검사한다. 팀 hook이 빠지면 범위와 보고 검사가 조용히 풀리기 때문이다. 팀이 꺼져 있거나 설정 파일을 읽지 못하면(위 검사가 보고한다) 빈 목록이다.
- [main](../../../src/projinit/check_hooks.py#main): 설정의 `agents`에 `claude`가 있으면 `check_stop_hook`, `check_session_start_hook`, `check_post_edit_hook`을, `codex`가 있으면 `check_codex_hooks`를, `antigravity`가 있으면 `check_antigravity_hooks`를, 켠 에이전트마다 `check_team_hooks`를, 그리고 언제나 git hook 검사 세 가지를 실행하고 결과를 [1. 실행 방법](#1-실행-방법)의 형식으로 출력한다.

## 9. 일괄 실행과 자동 실행

pre-commit, Stop, 편집 뒤 검사가 ProjInit 검사기 실패로 막으면 `check-fail` 신호를, pre-commit은 갱신 뒤 다음 커밋에서 `upgrade-fix` 신호를 적는다. 신호 기록이 실패해도 결과는 바뀌지 않는다(M19-T2, [배우는 고리 설계 10.2절](Learning.md#102-신호를-적는-곳)).

검사기를 작업자의 기억에 맡기지 않고 자동으로 실행한다([제품 비전](../ProductVision.md#4-구성-초안)). 장치는 두 가지이며 서로 다른 구멍을 막는다.

| 장치 | 실행 시점 | 실패하면 |
| --- | --- | --- |
| Claude Code Stop hook | Claude가 턴을 끝내려 할 때 | 첫 시도에서는 턴 종료를 막고 실패 요약을 Claude에게 돌려준다. 이미 한 번 막힌 뒤의 종료(`stop_hook_active`)는 허용하고, 남은 실패를 사용자에게 경고로 보여 준다. |
| git pre-commit | 사람이든 Claude든 커밋하려 할 때 | 커밋을 거부한다. |
| git commit-msg | 커밋 메시지를 확정할 때 | [커밋 메시지 형식](../../procedural/CommitRule.md#3-메시지-형식)을 어기면 커밋을 거부한다. |

Stop hook이 두 번째 종료를 허용하는 이유는 [코드 작업 규칙](../../procedural/CodeRule.md#1-문서-우선-작업-절차)이 진행 중인 작업에서 포인터 검사기가 일부러 실패하는 상태를 허용하기 때문이다. 이때 Claude는 실패를 고치거나, 남긴 이유를 사용자에게 보고해야 한다. 끝없이 막으면 작업 중에 사용자에게 질문할 수도 없게 된다.

**설치**

- `.claude/settings.json`에 `hooks.Stop` command hook으로 [hook_commands](../../../src/projinit/check_hooks.py#hook_commands)의 Stop 명령을, `hooks.SessionStart` command hook으로 SessionStart 명령을, `hooks.PostToolUse` command hook(`matcher` `Edit|Write|MultiEdit`)으로 편집 뒤 검사 명령을 둔다. SessionStart는 `matcher` 없이 두어 새 세션, 재개, 지우기, 맥락 압축 뒤 모두에서 실행한다.
- `.githooks/pre-commit`에 pre-commit 명령을, `.githooks/commit-msg`에 commit-msg 명령을 실행하는 셸 스크립트를 두고 실행 권한을 준다.
- 이 저장소는 설정의 `projinit.command`가 `uv run projinit`이므로 Stop 명령은 `cd "$CLAUDE_PROJECT_DIR" && uv run projinit check --hook stop`이다.
- 클론한 뒤 한 번 `git config core.hooksPath .githooks`를 실행한다. 빠뜨리면 [강제 장치 검사기](#8-강제-장치-검사기)가 Stop hook에서 알려 준다.
- pre-commit은 언제나 스테이징한 내용의 스냅숏을 검사한다(I76, E333). 커밋될 내용만 보므로 `check --staged`가 통과한 커밋이 스테이징하지 않은 파일 때문에 막히지 않는다. 처음에는 작업 트리를 검사하고 팀의 작업자나 평가자가 일할 때만([running_agents](../../../src/projinit/team_state.py#running_agents)) 스냅숏을 검사했지만([팀 운영 설계 14절](Team.md#14-실제-사용-기록에서-고친-것-i46)), 혼자 일할 때도 나눠 커밋하면 같은 문제가 생겨 늘 스냅숏을 쓰게 했다. 첫 커밋 전처럼 스냅숏을 만들 수 없으면 그렇다고 알리고 작업 트리를 검사한다. 프로젝트 명령(`check.commands`)은 pre-commit에서 돌리지 않는다. Stop 검사와 CI가 돌린다.

[src/projinit/run_checks.py](../../../src/projinit/run_checks.py)는 모든 검사를 한 번에 실행하고, hook으로 불렸을 때의 응답을 만든다.

**상수와 자료형**

- [CHECKS](../../../src/projinit/run_checks.py#CHECKS): 실행할 검사기의 (이름, 모듈) 목록. `check_docs`, `check_pointers`, `check_tasks`, `check_hooks`, `check_commits`(이력 검사), `check_template`, `check_materials`, `check_rules`(규칙 변경 관문, [배우는 고리 설계 12절](Learning.md#12-구현-m19-t3)) 순서다. 검사기는 `--root`로 루트를 넘긴다. 그 뒤에 설정의 `check.commands`를 하나씩 루트에서 셸 명령으로 실행하며, 명령 문자열을 그 검사의 이름으로 쓴다.
- [CheckResult](../../../src/projinit/run_checks.py#CheckResult): 검사 하나의 결과. 이름, 종료 코드, 출력(표준 출력과 표준 오류를 합친 것), 걸린 시간([9.2절](#92-검사마다-걸린-시간-m27-t3)), 다시 쓴 결과인지([9.1절](#91-통과한-프로젝트-명령을-다시-쓰기-m27-t1))를 가진다.
- [HookResponse](../../../src/projinit/run_checks.py#HookResponse): hook에 돌려줄 응답. 종료 코드, 표준 출력, 표준 오류를 가진다.

**함수**

- [run_all](../../../src/projinit/run_checks.py#run_all): `Project`를 받아 `CHECKS`를 차례로 같은 Python 프로세스 안에서(환경 격리 및 표준 출력·오류 수집, M24-T1), 이어서 `check.commands`를 셸로 실행해 `CheckResult` 목록을 돌려준다. 하나가 실패해도 나머지를 실행한다. 프로젝트 명령은 git hook이 자기 저장소를 위해 넣은 `GIT_INDEX_FILE`, `GIT_DIR`, `GIT_WORK_TREE`를 뺀 환경에서 돌린다. 테스트가 임시 저장소를 만들어 git을 부를 때 hook의 저장소를 건드리지 않게 하기 위해서다(I53).
- [staged_snapshot](../../../src/projinit/run_checks.py#staged_snapshot): 루트를 받아 스테이징한 내용의 스냅숏을 담은 임시 git 작업 폴더(worktree)를 여는 context manager다. 루트에서 `git write-tree`로 인덱스의 트리를 만들고, 임시 폴더에 `git worktree add --detach`로 HEAD를 꺼낸 뒤 `git read-tree --reset -u <트리>`로 그 트리를 올린다. 그래서 스냅숏의 인덱스와 파일이 커밋될 내용과 같고, HEAD와 이력은 원래 저장소의 것이다. 끝나면 `git worktree remove --force`로 지운다. HEAD가 없거나 인덱스에 충돌이 있어 트리를 만들 수 없으면 None을 준다. git hook이 넘기는 `GIT_INDEX_FILE`은 루트의 `write-tree`에만 쓰고, 임시 폴더의 git 명령과 검사기에서는 `GIT_DIR`, `GIT_WORK_TREE`와 함께 뺀다.
- [run_staged](../../../src/projinit/run_checks.py#run_staged): `Project`를 받아 `staged_snapshot` 안에서 그 폴더를 루트로 `CHECKS`만 돌린 `CheckResult` 목록을 돌려준다. 검사기 환경에 원래 루트를 `PROJINIT_SOURCE_ROOT`로 넘겨, worktree마다 따로인 `MERGE_HEAD`를 규칙 변경 관문이 원래 작업 트리에서 보게 한다([배우는 고리 설계 12절](Learning.md#12-구현-m19-t3)). 프로젝트 명령은 돌리지 않는다. 스냅숏을 만들 수 없으면 None이다.
- [FIX_HINTS](../../../src/projinit/run_checks.py#FIX_HINTS): 검사기 이름마다 고치는 법 한 줄. 프로젝트 명령에는 공통 안내를 쓴다.
- [summarize](../../../src/projinit/run_checks.py#summarize): 실패한 검사마다 이름, 출력의 마지막 40줄, `고치는 법:` 한 줄을 모으고, 끝에 사람이 에이전트에게 맡기는 말("검사 실패를 고쳐 줘")을 붙인 요약 문자열을 만든다.
- [post_edit_response](../../../src/projinit/run_checks.py#post_edit_response): PostToolUse 입력(JSON)에서 [edited_paths](../../../src/projinit/run_checks.py#edited_paths)가 읽은 파일(Claude Code는 `tool_input.file_path`, Codex는 `tool_input.command` 패치의 `*** Add File:`·`Update File:`·`Delete File:`·`Move to:` 줄, 입력의 `cwd` 기준) 가운데 저장소 안의 `.md` 파일이 있으면 `check_docs`와 `check_tasks`만 돌린다. 실패하면 요약과 "편집 중이면 계속해도 된다"를 담아 종료 코드 2(표준 오류는 에이전트에게 전달된다)를, 그 밖에는 0을 돌려준다. `--agent codex`면 0일 때 `{}`를 출력한다. `--agent antigravity`면 입력의 `toolCall.args.Path`를 읽고, 응답을 [antigravity_response](../../../src/projinit/run_checks.py#antigravity_response)로 바꿔 언제나 종료 코드 0과 JSON(실패면 `overwriteResult`, 아니면 `{}`)을 낸다([에이전트 지원 설계 8.6절](Agents.md#86-antigravity-m23)).
- [autonomous_run_reminder](../../../src/projinit/run_checks.py#autonomous_run_reminder): 자율 실행 기록이 있고 지금 실행이 `진행`이면, 범위 안에서 끝나지 않은 태스크가 남았을 때 그 목록과 다음 태스크를 이어 가라는 안내를, 모두 끝났을 때 실행을 지난 실행으로 옮기고 PR과 (`questions`가 `batch`면) 모아 둔 검토를 하라는 안내를 돌려준다. 기록이 없거나, 실행이 없거나 `멈춤`이거나, 범위가 풀리지 않으면 `None`이다.
- `autonomous_run_response`: 검사가 모두 통과한 뒤의 자율 실행 판정. `autonomous_run_reminder`의 안내로, 진척 없이 `stop_limit`번까지 막고 그다음은 놓아 준다. 횟수와 진척은 [긴 자율 작업 설계 8절](LongRun.md#8-반복-상한-m17-t3)이 정한다(M17-T3).
- [stop_hook_response](../../../src/projinit/run_checks.py#stop_hook_response): 검사 결과로 Stop hook 응답을 만든다. 에이전트(`claude` 또는 `codex`)를 받는다. 통과하면 Claude는 출력 없이, Codex는 `{}`를 출력하고 종료 코드 0이다. 실패를 막는 응답(종료 코드 2와 표준 오류)과 이미 막힌 뒤 허용하는 응답(종료 코드 0과 `systemMessage` JSON)은 두 에이전트가 같다. `main`은 `--agent`(기본 `claude`)를 받는다. `antigravity`면 응답을 `antigravity_response`로 바꾼다(막기는 `{"decision": "continue", "reason": <요약>}`, 그 밖은 `{}`). 입력의 `continuationActive`는 `stop_hook_active`로, `conversationId`는 세션 ID로 읽는다. 설정을 읽지 못해도 Antigravity hook은 오류를 표준 오류에 쓰고 `{}`와 종료 코드 0이다.
  - 모두 통과: 종료 코드 0, 출력 없음.
  - 실패, `stop_hook_active`가 거짓: 종료 코드 2, 표준 오류에 요약과 "고치거나, 진행 중인 작업이라 남기는 실패면 그 이유를 사용자에게 보고하라"는 안내.
  - 실패, `stop_hook_active`가 참: 종료 코드 0, 표준 출력에 `systemMessage`로 실패한 검사 이름을 담은 JSON.
- [main](../../../src/projinit/run_checks.py#main): `--root`와 `--hook`(`stop`, `pre-commit`, `post-edit`), `--staged`, `--base <ref>` 옵션을 받는다.
  - `--base`가 있으면 검사기 프로세스의 환경에 [BASE_ENV](../../../src/projinit/check_tasks.py#BASE_ENV)로 넘겨 [고정된 기록](#6-작업-관리-검사기)의 기준으로 쓰게 한다. CI가 PR을 검사할 때 대상 브랜치를 넘긴다.
  - `--staged`나 `--hook pre-commit`이면: `run_staged`의 결과를 `스테이징한 내용을 검사한다` 줄과 함께 출력한다. 스냅숏을 만들 수 없으면 그렇다고 알리고 작업 트리를 검사한다([run_all](../../../src/projinit/run_checks.py#run_all)). 이때 pre-commit이면 프로젝트 명령은 빼고 검사기만 돌린다.
  - `--hook`이 없거나 `pre-commit`: 각 검사의 결과를 한 줄씩 출력하고, 실패가 있으면 요약을 출력한 뒤 종료 코드 1로 끝난다.
  - `--hook stop`: 표준 입력의 JSON에서 `session_id`와 `stop_hook_active`를 읽고, 검사가 모두 통과했으면 `autonomous_run_response`를, 응답이 없거나 실패가 있으면 `stop_hook_response`를 써서 그대로 출력하고 끝난다. 입력이 비었거나 JSON이 아니면 `stop_hook_active`를 거짓으로 본다.

### 9.1 통과한 프로젝트 명령을 다시 쓰기 (M27-T1)

턴을 끝낼 때마다 전체 검사를 기다리는 시간은 거의 모두 프로젝트 명령(`check.commands`, 테스트 등)이 쓴다. 2026-12-30에 이 저장소에서 검사기 여덟은 1.9초, 전체는 74초였다. 그래서 바뀐 것이 없으면 Stop hook이 앞서 통과한 프로젝트 명령의 결과를 다시 쓴다.

**무엇을 다시 쓰고 무엇을 새로 돌리나**

| 부르는 곳 | 검사기 | 프로젝트 명령 |
| --- | --- | --- |
| Stop hook(세 에이전트) | 늘 새로 | 같은 내용으로 통과한 적이 있으면 다시 쓴다 |
| 직접 친 `check`, CI, `task done` | 늘 새로 | 늘 새로 돌리고, 통과하면 적어 둔다 |
| pre-commit, `check --staged` | 늘 새로 | 돌리지 않는다(지금과 같음) |

- 직접 친 `check`가 통과한 것도 적어 두므로, 에이전트가 턴을 끝내기 전에 직접 검사했으면 Stop hook이 같은 것을 두 번 돌리지 않는다.
- 실패는 적지 않는다. 적어 둔 명령이 실패하면 그 명령의 기록을 지운다. 같은 내용에서 통과와 실패가 갈리는 테스트를 통과로 남기지 않기 위해서다.
- PR을 올리기 전에는 새로 돌린 전체 검사가 통과해야 한다(E440). `task done`과 CI가 새로 돌린다.

**같은 내용의 판정**

- 내용 열쇠는 작업 트리의 git 트리 해시, HEAD 커밋, ProjInit 버전, 명령 문자열을 합친 것이다. 하나라도 다르면 새로 돌린다. HEAD를 넣는 것은 이력을 읽는 테스트가 있을 수 있어서다.
- 트리 해시는 인덱스의 사본에 `git add -A`를 하고 `git write-tree`로 얻는다. 추적하는 파일과 추적하지 않는 파일(무시하는 파일은 빼고)의 내용, 이름(대소문자까지), 실행 권한이 모두 들어간다. macOS와 Windows의 git은 `core.ignoreCase`가 켜져 있어 대소문자만 바꾼 이름을 놓친다. 끄기만 하면 `.gitignore`의 예외(`!keep.log`)가 `Keep.log`에 맞지 않아 그 파일을 놓친다. 그래서 `git add -A`를 사용자의 설정대로 한 번, `core.ignoreCase`를 끄고 한 번 더 한다. 사용자의 인덱스와 객체 저장소는 건드리지 않는다. 인덱스와 새 객체는 임시 폴더에 둔다(`GIT_INDEX_FILE`, `GIT_OBJECT_DIRECTORY`, `GIT_ALTERNATE_OBJECT_DIRECTORIES`). 이 저장소에서 0.1초 걸린다.
- 내용을 다 볼 수 없으면 열쇠가 없고, 열쇠가 없으면 다시 쓰지도 적지도 않는다: git 저장소가 아님, 커밋이 없음, git 명령 실패, 트리에 서브모듈이나 중첩 저장소(모드 160000)가 있음, 인덱스에 `skip-worktree`나 `assume-unchanged` 표시가 있음.
- 명령을 돌리기 전과 돌린 뒤의 열쇠가 같을 때만 적는다. 도는 동안 파일이 바뀌었으면 무엇이 통과했는지 알 수 없다.

**알 수 없는 것과 끄는 방법**

- git이 무시하는 파일(`.env`, 설치한 패키지), 데이터베이스와 바깥 서비스, 날짜가 바뀐 것은 알 수 없다. git이 내용으로 보지 않는 것도 알 수 없다: git이 정규화하는 차이(줄바꿈 변환, clean 필터, `ident`), 저장소 밖을 가리키는 심볼릭 링크의 대상, 빈 폴더, `core.fileMode`가 꺼진 저장소의 실행 권한, 인덱스에 대소문자만 다른 두 이름이 함께 있거나 이름을 스테이징해 바꾼 뒤, 디스크의 이름만 대소문자를 바꾸거나 되돌린 것. git의 기본 설정으로 보통처럼 쓸 때 놓치는 것은 결함으로 고치고, 일부러 만들어야 생기는 것은 여기에 적는다. 이런 것에 기대는 프로젝트는 설정 `check.reuse_passed = false`로 끈다. 기본은 켬이고, 적지 않아도 켜져 있다. 끄면 적어 두지도 않는다.
- 시간 제한은 두지 않는다(사용자 결정, E440). 잘못 다시 쓴 결과는 PR 전의 전체 검사와 CI가 잡는다.

**적어 두는 곳**: git 폴더의 `projinit/passed.json`(커밋되지 않고, worktree마다 따로다). 명령마다 마지막으로 통과한 열쇠 하나와 날짜, 걸린 시간을 둔다. 임시 파일에 쓰고 바꿔치기한다. 읽을 수 없거나 형식이 틀리면 빈 것으로 본다. 쓰지 못해도 검사 결과는 바뀌지 않는다.

**구현**: [src/projinit/reuse.py](../../../src/projinit/reuse.py)

- [content_state](../../../src/projinit/reuse.py#content_state): 열쇠에서 명령을 뺀 나머지(트리 해시, HEAD, ProjInit 버전)를 잰다. 한 저장소의 두 프로젝트가 같은 명령을 쓸 수 있어 루트의 저장소 안 위치도 넣는다. 만들 수 없으면 None이다.
- [content_key](../../../src/projinit/reuse.py#content_key): 루트와 명령을 받아 열쇠를 돌려준다. 만들 수 없으면 None이다. 트리 해시는 명령이 여럿이어도 필요한 만큼만 다시 잰다(이미 잰 `content_state`를 받을 수 있다).
- [passed](../../../src/projinit/reuse.py#passed): 적어 둔 열쇠가 지금 열쇠와 같은지 본다.
- [remember](../../../src/projinit/reuse.py#remember), [forget](../../../src/projinit/reuse.py#forget): 통과를 적고, 실패한 명령의 기록을 지운다.
- [src/projinit/local_state.py](../../../src/projinit/local_state.py): git 폴더의 작은 JSON 파일을 다룬다. 자율 실행의 멈춤 횟수([긴 자율 작업 설계 8.3절](LongRun.md#83-구현))와 함께 쓴다. [state_file](../../../src/projinit/local_state.py#state_file)이 위치를, [read_state](../../../src/projinit/local_state.py#read_state)가 내용을(읽을 수 없으면 빈 것) 돌려주고, [write_state](../../../src/projinit/local_state.py#write_state)가 바꿔치기해 쓴다.
- [run_all](../../../src/projinit/run_checks.py#run_all)은 다시 쓸지(`reuse`, 기본 거짓)를 받는다. `main`의 `--hook stop`만 설정이 켜져 있을 때 참으로 부른다. [CheckResult](../../../src/projinit/run_checks.py#CheckResult)에 다시 쓴 결과인지(`reused`)를 더한다.

### 9.1.1 경로 조건이 있는 프로젝트 명령 (M28-T8)

문서만 고친 턴에도 전체 테스트가 도는 프로젝트가 많다(I81, GitHub #84). 열쇠가 저장소 전체의 내용이라 무엇이든 바뀌면 달라지기 때문이다. 그래서 명령마다 기대는 경로를 적을 수 있게 한다.

```toml
[check]
commands = [
  "uv run pytest",                                        # 무엇이든 바뀌면 돈다
  { run = "npm --prefix web test", paths = ["web/**"] },  # web/ 안이 바뀌었을 때만 돈다
]
```

- `commands`의 항목은 문자열이거나 `run`(문자열)과 `paths`(비지 않은 glob 목록)만 있는 표다. 둘을 섞어 쓸 수 있고, 문자열만 쓴 설정의 동작은 바뀌지 않는다. glob은 팀의 역할 `paths`와 같은 뜻이다.
- **건너뛰는 때**: Stop hook에서, 그 경로에 맞는 파일들의 내용이 그 명령이 마지막으로 통과했을 때와 같으면 건너뛴다. 열쇠는 맞는 파일의 이름과 내용, 명령, 경로 목록, 루트의 위치, ProjInit 버전이고 `HEAD`는 넣지 않는다. 문서만 커밋해도 다시 돌지 않게 하기 위해서다. 한 번도 통과한 적이 없거나 마지막에 실패했으면 경로 밖만 바뀌었어도 돈다. "지난 턴에서 바뀐 파일"로 정하지 않는 것은, 실패한 채로 다음 턴을 넘기면 놓치기 때문이다.
- **늘 도는 때**: 직접 친 `check`, `task done`, CI. PR을 올리기 전의 전체 검사도 조건과 관계없이 모두 돌린다.
- `check.reuse_passed = false`면 경로 조건도 쓰지 않고 늘 돌린다. 내용을 잴 수 없을 때도 돌린다.
- 경로를 좁게 적어 놓치는 것은 PR 전 검사와 CI가 잡는다. 문서만 바뀌면 무조건 건너뛰는 기본값은 두지 않는다. 문서를 읽는 테스트가 있는 프로젝트에서는 틀리기 때문이다.

### 9.2 검사마다 걸린 시간 (M27-T3)

- [CheckResult](../../../src/projinit/run_checks.py#CheckResult)에 걸린 시간(`seconds`)을 더한다. 검사기와 프로젝트 명령을 하나씩 잰다.
- 직접 친 `check`, `check --staged`, pre-commit, CI에서 [main](../../../src/projinit/run_checks.py#main)이 결과 줄 끝에 시간을 붙이고(`check_docs: 통과 (0.3초)`), 마지막에 전체 시간을 한 줄 적는다. 0.05초보다 짧아도 `0.0초`로 적는다.
- Stop hook은 통과하면 지금처럼 아무것도 출력하지 않는다. 막을 때의 요약에는 실패한 검사의 시간을 적지 않는다.
- 출력의 문장은 1.x 호환성 약속에 들지 않는다([1.0 호환성 약속 설계](Compatibility.md)).

## 10. 커밋 메시지 검사기

commit-msg(`--message-file`)로 막으면 문제마다 `check-fail` 신호를 적는다(M19-T2, [배우는 고리 설계 10.2절](Learning.md#102-신호를-적는-곳)).

[src/projinit/check_commits.py](../../../src/projinit/check_commits.py)는 [커밋 규칙](../../procedural/CommitRule.md)의 메시지 형식과 [PR 규칙](../../procedural/PullRequestRule.md)의 브랜치 이름·PR 제목을 검사한다. 세 가지 쓰임(이력, 커밋 시점, PR)은 [검증 도구](../../procedural/VerificationTools.md#10-커밋-메시지-검사기)에 있다.

- [SUBJECT_MAX_LENGTH](../../../src/projinit/check_commits.py#SUBJECT_MAX_LENGTH): 72.
- [GIT_SUBJECT_PREFIXES](../../../src/projinit/check_commits.py#GIT_SUBJECT_PREFIXES): 검사를 건너뛰는 git이 만든 제목의 접두어. `Merge `, `Revert `, `fixup! `, `squash! `.
- [work_statuses](../../../src/projinit/check_commits.py#work_statuses): `Project`를 받아 로드맵 태스크와 이슈의 ID → 상태 문자 사전을 돌려준다. 문서가 없으면 그 문서의 ID는 없는 것으로 본다. 기록 조각이 있는 작업은 조각의 상태를 쓴다(`read_work_items`, I55).
- [parse_subject](../../../src/projinit/check_commits.py#parse_subject): 제목 줄을 (작업 ID 목록, 진행 중 표기 여부, 요약)으로 나눈다. 형식이 틀리면 `None`이다.
- [check_message](../../../src/projinit/check_commits.py#check_message): 메시지 하나의 문제 문장 목록을 돌려준다. 인자로 상태 사전, 시작 여부 확인(`[ ]` ID를 문제로 볼지), PR 제목인지(진행 중 표기를 문제로 볼지)를 받는다. `#` 줄을 지우고 앞뒤 빈 줄을 뗀 뒤 첫 줄을 제목으로 본다. git이 만든 제목이면 빈 목록이다.
- [is_host_branch](../../../src/projinit/check_commits.py#is_host_branch): 브랜치 이름이 실행 환경이 정한 브랜치 패턴(`workflow.host_branches`, fnmatch) 중 하나에 맞는지 돌려준다(I45).
- [check_branch](../../../src/projinit/check_commits.py#check_branch): 브랜치 이름의 형식과 작업 ID 존재를 검사해 문제 문장 목록을 돌려준다. PR 단위(`task`, `milestone`, 기본 `task`)와 실행 환경 브랜치 패턴(기본 없음)을 받는다. 패턴에 맞는 브랜치는 빈 목록이다. `m<n>-t<m>-…`는 태스크 브랜치, `i<n>-…`·`h<n>-…`는 이슈 브랜치, 그 밖의 `m<n>-…`는 마일스톤 브랜치로 본다. `task`에서 마일스톤 브랜치는 문제다. `milestone`에서 태스크 브랜치는 같은 마일스톤에 그 태스크보다 번호가 작은 `[x]` 태스크가 있으면 이어 쓰는 브랜치로 허용하고, 없으면 문제다. 마일스톤 브랜치의 마일스톤은 로드맵 태스크 ID(`M<n>-T…`)가 하나라도 있으면 있는 것으로 본다.
- [check_pr_title](../../../src/projinit/check_commits.py#check_pr_title): PR 제목의 문제 문장 목록을 돌려준다. PR 단위가 `milestone`이고 브랜치가 마일스톤 브랜치나 태스크 브랜치면(태스크 브랜치의 마일스톤은 그 태스크의 마일스톤) 제목은 `M<n>: <요약>`이어야 하고 그 ID가 브랜치의 마일스톤과 같아야 하며, 72자와 마침표 검사를 한다. 브랜치가 실행 환경 브랜치이고 PR 단위가 `milestone`이면 제목이 `M<n>: <요약>` 형식일 때 그 마일스톤이 로드맵에 있는지와 72자·마침표를 보고, 아니면 작업 ID 제목으로 본다. 그 밖에는 `check_message`의 PR 제목 검사다.
- [commit_messages](../../../src/projinit/check_commits.py#commit_messages): `git log --no-merges`로 주어진 범위의 (짧은 해시, 메시지) 목록을 읽는다. git 명령이 실패하면 예외를 낸다.
- [main](../../../src/projinit/check_commits.py#main): `--message-file`이 있으면 커밋 시점 검사를, `--subject`·`--branch`가 있으면 설정의 PR 단위와 `host_branches`로 `check_pr_title`과 `check_branch`를 써서 PR 검사를, 셋 다 없으면 이력 검사를 한다. 이력 범위는 설정의 `check.commit_baseline`이 있으면 `<기준>..HEAD`, 없으면 `HEAD`다. 커밋이 하나도 없는 저장소(갓 초기화한 저장소)는 검사할 커밋 0개로 본다. 커밋 문제의 위치는 `commit <짧은 해시>:1`, PR 문제의 위치는 `PR:1`이다. git 오류가 나면 그 자체를 문제로 보고한다.

## 11. 설정

[src/projinit/config.py](../../../src/projinit/config.py)는 프로젝트 루트의 설정 파일을 읽는다. 설정 파일의 형식과 각 키의 뜻은 [패키지 구성 설계](Package.md#4-프로젝트-설정-파일)에 있다.

- [CONFIG_FILE](../../../src/projinit/config.py#CONFIG_FILE): `projinit.toml`.
- [INDEX_NAME](../../../src/projinit/config.py#INDEX_NAME): `index.md`. 지식 저장소 바로 아래의 인덱스 이름이다.
- [KNOWLEDGE_KINDS](../../../src/projinit/config.py#KNOWLEDGE_KINDS): 지식 저장소의 메모리 종류 폴더 `procedural`, `semantic`, `episodic`, `prospective`([장기 메모리 설계](Memory.md#3-폴더-구조)).
- [DOC_KINDS](../../../src/projinit/config.py#DOC_KINDS): 공통 규칙이 이름을 정한 문서 → 메모리 종류. 규칙 문서는 `procedural`, 제품 비전·시스템 구조·자료 목록·사실·결정 목록은 `semantic`, 진행 중·완료·자율 실행 기록은 `episodic`, 로드맵·이슈·검토 대기 목록은 `prospective`다. 완료 보관 문서(`Done-M<n>.md`)와 사건 기록(`Events-M<n>.md`)은 `episodic`, 상세 설계 폴더 `design`과 여기에 없는 이름은 `semantic`이다. [doc_kind](../../../src/projinit/config.py#doc_kind)가 이 규칙으로 옛 문서 디렉터리 기준 경로(`TaskRule.md`, `design/Package.md`)의 종류를 돌려준다.
- [AGENTS](../../../src/projinit/config.py#AGENTS): 지원하는 에이전트 이름 `claude`, `codex`, `antigravity`. 이 순서가 공통 파일의 순서다.
- [TEAM_ISOLATIONS](../../../src/projinit/config.py#TEAM_ISOLATIONS): 팀 격리 방식(`team.isolation`) `none`, `worktree`. 기본은 `none`이다([긴 실행과 병렬 작업 설계 5절](Parallel.md#5-팀-m17-t4)).
- [CLAUDE_ENTRY](../../../src/projinit/config.py#CLAUDE_ENTRY): Claude Code가 읽는 파일 `CLAUDE.md`. 진입 문서를 `@` import로 가져온다(M15-T2).
- [PR_UNITS](../../../src/projinit/config.py#PR_UNITS): PR 단위 `task`, `milestone`.
- [QUESTION_MODES](../../../src/projinit/config.py#QUESTION_MODES): 질문 시점 `now`, `batch`.
- [Config](../../../src/projinit/config.py#Config): 설정 값. `version`, `source`, `command`, `agents`(기본 `claude` 하나), `language`(`projinit.language`, `ko`·`en`, 기본 `ko`, [언어 선택 설계 2절](Language.md#2-언어-설정)), `knowledge`(기본 `knowledge`), `entry`(기본 `AGENTS.md`, M15-T2 전에는 `CLAUDE.md`), `code_roots`(기본 `src`, `tests`), `reference`(기본 `reference`), `legacy`(기본 `legacy`), `private`(기본 `private`), `data`(`paths.data`, 데이터 폴더, 기본 `localdata`, 빈 문자열이면 끔, [자료 폴더 설계 3절](Materials.md#3-폴더의-뜻과-비밀값의-자리)), `check_commands`(기본 없음), `commit_baseline`(기본 빈 문자열), `reuse_passed`(`check.reuse_passed`, 참·거짓, 기본 참, [9.1절](#91-통과한-프로젝트-명령을-다시-쓰기-m27-t1)), `pr_unit`(`workflow.pr_unit`, 기본 `task`), `questions`(`workflow.questions`, 기본 `now`), `host_branches`(`workflow.host_branches`, 기본 `claude/*` 하나), `upgrade_pr`(`workflow.upgrade_pr`, 참·거짓, 기본 참), `stop_limit`(`workflow.stop_limit`, 1 이상의 정수, 기본 3, [긴 실행과 병렬 작업 설계 3절](Parallel.md#3-완료-판정과-반복-상한-m17-t3)), `orca`(`integrations.orca.enabled`, 기본 거짓, [6절](Parallel.md#6-orca-최소-결합-m17-t5)), `template`(`[template]` 표의 (키, 값) 목록, 기본 없음), `rule_check_paths`(`rules.check_paths`, 규칙 변경 관문이 검사 설정으로 볼 경로 glob 목록, 기본 없음, [배우는 고리 설계 12절](Learning.md#12-구현-m19-t3)), `feedback`(`feedback.mode`, `off`·`batch`·`now`, 기본 `off`, [14절](Learning.md#141-설정과-명령))을 가진다. [Config.template_values](../../../src/projinit/config.py#Config.template_values)는 그것을 사전으로 돌려준다.
- [Project](../../../src/projinit/config.py#Project): 검사할 프로젝트. 루트 절대 경로와 `Config`를 가지며, [Project.knowledge_dir](../../../src/projinit/config.py#Project.knowledge_dir), [Project.entry_doc](../../../src/projinit/config.py#Project.entry_doc), [Project.index_doc](../../../src/projinit/config.py#Project.index_doc), [Project.code_roots](../../../src/projinit/config.py#Project.code_roots), [Project.reference_dir](../../../src/projinit/config.py#Project.reference_dir), [Project.legacy_dir](../../../src/projinit/config.py#Project.legacy_dir), [Project.private_dir](../../../src/projinit/config.py#Project.private_dir), [Project.data_dir](../../../src/projinit/config.py#Project.data_dir)로 경로를 돌려준다(데이터 폴더가 꺼져 있으면 `data_dir`은 None). [Project.doc_path](../../../src/projinit/config.py#Project.doc_path)는 문서 이름을 받아 `DOC_KINDS`가 정한 종류 폴더 안의 경로를 돌려준다. `Project.entry_docs`는 진입 문서 경로 목록이다. `paths.entry`의 문서와, `codex`를 켰으면 `CODEX_ENTRY`다(둘이 같은 파일이면 하나). [Project.in_materials](../../../src/projinit/config.py#Project.in_materials)는 경로가 세 자료 폴더 중 하나의 안에 있는지(데이터 폴더는 자료 폴더가 아니어서 넣지 않는다), [Project.in_private](../../../src/projinit/config.py#Project.in_private)는 로컬 자료 폴더 자신이거나 그 안에 있는지 돌려준다.
- [ConfigError](../../../src/projinit/config.py#ConfigError): 설정 오류. 메시지와 줄 번호(모르면 1)를 가진다.
- [settings_keys](../../../src/projinit/config.py#settings_keys): 설정 파일에 둘 수 있는 키 전부를 `표.키` 이름으로 돌려준다. `load_config`가 읽을 때 쓰는 표(`_KEYS`, 1 이상의 정수 키, 팀 표의 키, 연동 키)에서 만들므로, 읽는 키를 더하면 여기에도 나온다. 사용자가 이름을 정하는 `[template]`의 키와 `team.roles` 아래 역할의 필드는 뺀다. 빠진 도움말 검사([도움말 설계 7절](Guide.md#7-빠진-도움말-검사))가 쓴다.
- [load_config](../../../src/projinit/config.py#load_config): 루트의 설정 파일을 읽어 `Config`를 돌려준다. 파일이 없으면 기본값이다. TOML 형식 오류, 모르는 표나 키, 형이 틀린 값(문자열이어야 하는 곳에 다른 값, 문자열 목록이어야 하는 곳에 다른 값), `AGENTS`에 없는 에이전트 이름, 옛 키 `paths.docs`(`upgrade`로 `paths.knowledge`로 바꾸라는 메시지), `PR_UNITS`에 없는 PR 단위, `QUESTION_MODES`에 없는 질문 시점은 `ConfigError`다.
- [load_project](../../../src/projinit/config.py#load_project): 루트를 받아 `Project`를 돌려준다. 루트는 절대 경로로 바꾼다.
- [report_config_error](../../../src/projinit/config.py#report_config_error): 각 검사기의 `main`이 쓴다. `ConfigError`를 `<설정 파일>:<줄>: 설정 오류: <메시지>`로 출력하고 종료 코드 1을 돌려준다.

## 12. CI

[.github/workflows/verify.yml](../../../.github/workflows/verify.yml)이 [검증 도구의 CI](../../procedural/VerificationTools.md#12-ci)를 구현한다. 이 저장소는 `uv run projinit`으로 검사기를 실행한다. PR 본문 템플릿은 [.github/pull_request_template.md](../../../.github/pull_request_template.md)다.

## 13. PR 순서 검사기

[src/projinit/check_pr_order.py](../../../src/projinit/check_pr_order.py)는 [검증 도구의 PR 순서 검사기](../../procedural/VerificationTools.md#13-pr-순서-검사기)를 구현한다.

- [missing_earlier_prs](../../../src/projinit/check_pr_order.py#missing_earlier_prs): 루트, 열린 PR 목록(`number`, `headRefName`, `headRefOid`), 검사하는 번호를 받아, 번호가 더 작고 마지막 커밋이 `HEAD`의 조상이 아닌 PR들을 번호 순으로 돌려준다. 조상 여부는 `git merge-base --is-ancestor`로 판정한다.
- [main](../../../src/projinit/check_pr_order.py#main): `--root`, `--pr`, `--open-prs`를 받아 빠진 PR마다 문제를 출력한다.
- CI(`verify.yml`)는 PR 제목·브랜치 이름과 PR 순서를 일괄 검사보다 먼저 본다(M27-T2, GitHub 이슈 #72). 규칙에 어긋난 PR은 테스트를 기다리지 않고 실패한다.
- 열린 PR 목록에서 대상 브랜치 자체를 올리는 같은 저장소의 PR은 워크플로가 `gh`의 `--jq`로 뺀다. CI가 검사하는 병합 커밋에 그때의 대상 브랜치가 이미 들어 있고, CI가 도는 동안 대상 브랜치에 커밋이 더해져도 판정이 뒤집히지 않아야 하기 때문이다. 이름이 같은 포크 브랜치의 PR(`isCrossRepository`)은 남긴다. `gh`는 기본으로 30개까지만 주므로 200개까지 받는다. 세 겹으로 쌓은 PR에서 대상 브랜치의 대상 브랜치에 커밋이 더해지면 여전히 실패할 수 있다. 그때는 대상 브랜치부터 최신으로 맞춘다.

## 14. 템플릿 일치 검사기

[src/projinit/check_template.py](../../../src/projinit/check_template.py)는 [검증 도구의 템플릿 일치 검사기](../../procedural/VerificationTools.md#14-템플릿-일치-검사기)를 구현한다. 템플릿과 빈 자리 값은 [템플릿 구성의 구현](Templates.md#8-구현)을 쓴다.

- [check_common_files](../../../src/projinit/check_template.py#check_common_files): `Project`를 받아 관리 파일마다 새 판([managed_texts](../../../src/projinit/managed.py#managed_texts)의 공통 파일 몫)과 파일, 기준본을 [안전한 갱신 설계 8절](Upgrade.md#8-검사)의 표대로 비교해 문제를 그 파일의 1줄에 보고한다: 파일이 없으면 `공통 파일 없음`, 충돌 표시가 있으면 `충돌 표시가 남아 있음`, 고정 파일이 새 판과 다르면 `고정 파일은 템플릿과 같아야 함`, 고칠 수 있는 파일이 새 판과 다른데 기준본이 없으면 `템플릿과 다름`, 기준본이 새 판과 다르면 `기준본이 지금 템플릿과 다름`. 그리고 [read_questions](../../../src/projinit/managed.py#read_questions)의 질문마다 질문 문서의 그 줄에 `갱신 질문이 남아 있음`을 보고한다. 빈 자리 값이 없으면 `TemplateError`의 메시지를 설정 파일의 문제로 보고한다. 사용자가 고친 파일 수는 [user_modified](../../../src/projinit/check_template.py#user_modified)가 센다.
- [check_version](../../../src/projinit/check_template.py#check_version): `Project`와 실행 중인 버전을 받아, 설정의 `projinit.command`가 비어 있고 `version`이 실행 중인 버전과 다르면 설정 파일의 문제로 보고한다.
- [check_skills](../../../src/projinit/check_template.py#check_skills): `Project`를 받아 [절차 skill](../../procedural/TaskRule.md#416-절차-skill)을 검사한다. `.claude/skills/`와 `.agents/skills/`의 하위 폴더마다 `SKILL.md`가 있고, `---` 줄로 둘러싼 frontmatter의 `name`이 폴더 이름과 같으며 `description`이 비어 있지 않아야 한다. 설정의 `agents`에 `claude`와, `codex`나 `antigravity`(둘이 `.agents/skills/`를 함께 쓴다)가 있으면 두 폴더에 같은 이름으로 있는 skill은 frontmatter 뒤 본문이 같아야 한다. ProjInit의 공통 skill은 두 폴더에 모두 있어야 하며, 빠지면 공통 파일 검사([check_common_files](../../../src/projinit/check_template.py#check_common_files))가 잡는다. 프로젝트가 직접 만든 skill은 한쪽에만 있어도 된다. 에이전트가 필요해서 만든 skill이나 한 에이전트의 기능에 기대는 skill 때문에 커밋과 CI가 막히지 않게 하기 위해서다(M24-T5). 팀 skill(템플릿 구성 설계의 `TEAM_FILES`)도 두 폴더에 같은 본문으로 있어야 한다(M28-T7). Agent Skills 표준의 필수 규칙도 본다: 이름은 영문 소문자·숫자를 `-`로 이은 64자 이하, `description`은 1024자 이하([에이전트 지원 설계 8.2절](Agents.md#82-skill-원본-한-벌-위치-둘)).
- [main](../../../src/projinit/check_template.py#main): 세 검사를 실행하고 결과를 [1. 실행 방법](#1-실행-방법)의 형식으로 출력한다. 실행 중인 버전은 [초기화 명령](Templates.md#9-초기화-명령)의 `package_version`으로 얻는다.

테스트는 [tests/unit/test_check_template.py](../../../tests/unit/test_check_template.py)다. 갓 초기화한 폴더 통과, 손으로 고친 공통 문서, 없는 공통 파일, 빈 자리 값이 없는 설정, 버전 불일치, 실행 명령이 있으면 버전 검사를 건너뜀, skill의 frontmatter(`name`, `description`)와 폴더, 두 에이전트를 켰을 때 한쪽에만 있는 고유 skill 통과, 양쪽에 있는 skill의 본문 일치, 한쪽에 없는 공통 skill 실패, 팀 skill의 짝을 검사한다. 템플릿의 `facts`·`events` skill이 두 에이전트에서 같은지는 템플릿 테스트(`tests/unit/test_template.py`)가 확인한다.

## 15. 자료 폴더 검사기

[src/projinit/check_materials.py](../../../src/projinit/check_materials.py)는 [검증 도구의 자료 폴더 검사기](../../procedural/VerificationTools.md#15-자료-폴더-검사기)를 구현한다. 결정의 이유는 [자료 폴더 설계](Materials.md)에 있다.

- [REFERENCE_DOC](../../../src/projinit/check_materials.py#REFERENCE_DOC), [LEGACY_DOC](../../../src/projinit/check_materials.py#LEGACY_DOC): 목록 문서 이름 `Reference.md`, `Legacy.md`. 문서 디렉터리 안에 있다.
- [material_files](../../../src/projinit/check_materials.py#material_files): 자료 폴더 아래 파일(`.git` 안은 빼고)을 정렬해 돌려준다. 폴더가 없으면 빈 목록이다.
- [unlisted_files](../../../src/projinit/check_materials.py#unlisted_files): 자료 폴더와 목록 문서 경로를 받아, 목록 문서의 링크(외부 링크 제외)가 덮지 않는 파일을 돌려준다. 파일 자신이나 그 조상 폴더(자료 폴더 자신 포함)가 링크되면 덮인 것이다. 목록 문서가 없으면 모든 파일이다. [세션 시작 안내](#16-세션-시작-안내)도 쓴다.
- [check_listed](../../../src/projinit/check_materials.py#check_listed): `Project`를 받아 `legacy/`에만, 파일이 있으면 `Legacy.md`가 있는지 보고 없으면 폴더의 첫 파일에 `목록 문서 없음`을 보고한다. 있으면 `unlisted_files`의 파일마다 1줄에 `목록 문서에 없는 자료`를 보고한다. `reference/`는 검사하지 않는다(I23).
- [check_legacy_frozen](../../../src/projinit/check_materials.py#check_legacy_frozen): `git ls-tree --name-only HEAD <legacy>/`로 커밋된 기존 프로젝트 폴더를 얻고, `git status --porcelain --untracked-files=all -- <legacy>/`의 변경 중 그 폴더들 안의 경로를 `커밋된 기존 프로젝트를 바꿈`으로 보고한다. 옮김은 옛 경로와 새 경로를 모두 본다. git 저장소가 아니거나 `HEAD`가 없으면 빈 목록이다.
- [check_private](../../../src/projinit/check_materials.py#check_private): `private/`에 파일이 없거나 git 저장소가 아니면 빈 목록이다. `git ls-files -- <private>/`의 파일마다 `로컬 자료가 git에 추적됨: git rm --cached로 빼고 커밋하지 않는다`를 보고한다. `git check-ignore --no-index -z --stdin`에 모든 파일을 NUL로 나눈 바이트로 넘겨 무시되지 않는 파일이 하나라도 있으면, 폴더에 한 번 `로컬 자료가 git에서 빠지지 않음: .gitignore에 /<private>/를 더한다`를 보고한다.
- [check_data](../../../src/projinit/check_materials.py#check_data): 데이터 폴더(`paths.data`)를 `check_private`와 같은 방식으로 본다. 데이터 폴더가 꺼져 있으면 빈 목록이다. 메시지는 `데이터가 git에 추적됨: git rm --cached로 빼고 커밋하지 않는다`와 `데이터 폴더가 git에서 빠지지 않음: .gitignore에 /<data>/를 더한다`다(I72).
- [SECRET_PATTERNS](../../../src/projinit/check_materials.py#SECRET_PATTERNS): 비밀값처럼 보이는 파일 이름의 glob(`.env`, `.env.*`, `*.pem`, `*.key`, `*.p12`, `id_rsa*`, `*credential*`, `*secret*`, `*token*`, `*.session`, `session*.json`, `*cookie*`). [secret_like_files](../../../src/projinit/check_materials.py#secret_like_files)는 `private/`와 데이터 폴더(꺼져 있으면 빼고)의 파일 중 이름(경로가 아니라 파일 이름)이 이 glob 하나에 대소문자 없이 맞는 것을 정렬해 돌려준다. 내용은 읽지 않는다. [secret_notes](../../../src/projinit/check_materials.py#secret_notes)는 그 파일이 있으면 알림 줄을, 없으면 빈 목록을 돌려준다. 첫 줄은 `비밀값처럼 보이는 파일 <N>개: 에이전트가 읽으면 모델로 전송된다. 저장소 밖(사용자 설정 폴더나 비밀 보관소)으로 옮긴다.`이고, 다음 줄들은 처음 `SECRET_NOTE_LIMIT`(5)개의 `- <저장소 기준 경로>`, 넘으면 `- … 외 <M>개`다(I72).
- [check_nested_git](../../../src/projinit/check_materials.py#check_nested_git): `legacy/` 아래의 `.git`(파일이든 폴더든)을 `기존 프로젝트 안의 .git`으로 보고한다.
- [main](../../../src/projinit/check_materials.py#main): 다섯 검사(`check_listed`, `check_legacy_frozen`, `check_private`, `check_data`, `check_nested_git`)를 실행하고 결과를 [1. 실행 방법](#1-실행-방법)의 형식으로 출력한다. 그 뒤 `secret_notes`의 알림을 출력한다. 알림은 문제가 아니어서 종료 코드를 바꾸지 않는다. 문제가 없으면 알림이 있어도 0이다.

자료 폴더 안 코드 파일 링크는 [collect_code_pointers](../../../src/projinit/check_pointers.py#collect_code_pointers)가 건너뛰고 [check_links](../../../src/projinit/check_docs.py#check_links)가 대상 파일이 있는지 본다.

테스트는 [tests/unit/test_check_materials.py](../../../tests/unit/test_check_materials.py)다. 자료 폴더 없음, 목록 없는 참고 자료는 통과, 기존 프로젝트의 목록 문서 없음, 목록에 없는 파일, 폴더 링크로 덮임, 커밋된 기존 프로젝트의 고침·지움·새 파일, 새 기존 프로젝트 폴더는 허용, git이 아닌 폴더, 중첩 `.git`, 로컬 자료와 데이터 폴더의 무시 안 됨·추적됨·정상, 비밀값처럼 보이는 이름의 알림(종료 코드 0, 내용을 읽지 않음, 평범한 이름은 알리지 않음)을 검사한다. 자료 폴더 안 코드 파일 링크는 [tests/unit/test_check_pointers.py](../../../tests/unit/test_check_pointers.py)와 [tests/unit/test_check_docs.py](../../../tests/unit/test_check_docs.py)에서 검사한다.

## 16. 세션 시작 안내

[src/projinit/session_context.py](../../../src/projinit/session_context.py)는 [검증 도구의 세션 시작 안내](../../procedural/VerificationTools.md#16-세션-시작-안내)를 구현한다. 결정의 이유는 [자료 폴더 설계](Materials.md)에 있다.

- [MAX_ITEMS](../../../src/projinit/session_context.py#MAX_ITEMS): 목록 항목과 목록에 없는 자료를 각각 출력하는 최대 개수 `100`.
- [reference_context](../../../src/projinit/session_context.py#reference_context): `Project`를 받아 안내 문자열을 돌려준다. [material_files](../../../src/projinit/check_materials.py#material_files)가 비면 빈 문자열이다. 아니면 다음 줄들이다.
  1. `참고 자료: <reference>/에 자료 <N>개가 있다. 작업을 시작할 때 이 중 관련 자료를 찾아 읽고 진행 중 기록의 참고 자료 줄에 적는다(<docs>/MaterialRule.md의 3.4 쓰는 방법).`
  2. 목록 문서가 있으면 `목록 문서 <docs>/Reference.md의 항목:`과, 그 문서에서 코드 블록 밖의 `- `로 시작하는 줄. 없으면 `목록 문서 <docs>/Reference.md 없음.`
  3. [unlisted_files](../../../src/projinit/check_materials.py#unlisted_files)가 있으면 `목록에 없는 자료:`와 `- <저장소 기준 경로>` 줄.
  - 2와 3은 각각 `MAX_ITEMS`개까지 쓰고, 넘으면 `- … 외 <M>개`를 쓴다.
- [private_context](../../../src/projinit/session_context.py#private_context): `Project`를 받아 로컬 자료 안내를 돌려준다. `private/`에 파일이 없으면 빈 문자열이다. 아니면 `로컬 자료: <private>/에 자료 <N>개가 있다. 커밋하지 않는 로컬 자료다. 읽어도 되지만 읽은 내용은 모델로 전송된다. 이 컴퓨터에만 있다. 커밋하지 않고 문서에서 링크하지 않으며, 문서에는 공개해도 되는 결정만 옮긴다(<docs>/MaterialRule.md의 5 로컬 자료 폴더).`와, `MAX_ITEMS`개까지의 `- <저장소 기준 경로>` 줄이다.
- 데이터 폴더(`paths.data`)는 목록을 싣지 않는다(I72).
- [ensure_hooks_path](../../../src/projinit/session_context.py#ensure_hooks_path): 루트를 받아, git 저장소이고 `core.hooksPath`가 비어 있으며 `.githooks/`가 있으면 `core.hooksPath`를 `.githooks`로 설정하고 안내 문장을 돌려준다. 그 밖에는(다른 값이 있음, git이 아님, 실패) 아무것도 바꾸지 않고 빈 문자열이다. 클라우드 세션은 저장소를 새로 클론하므로 이 설정이 없다(I45).
- [main](../../../src/projinit/session_context.py#main): `--root`를 받아 `ensure_hooks_path`를 먼저 부르고, 설정을 읽고 `ensure_hooks_path`, [맥락 인계](LongRun.md#9-맥락-인계-m17-t3), `reference_context`, `private_context` 중 비지 않은 것을 이 차례로 빈 줄 하나로 이어 출력한다. 모두 비면 아무것도 출력하지 않는다. 설정 오류나 읽기 오류가 나도 출력 없이 종료 코드 0이다. `projinit` 명령의 하위 명령 `context`가 이 `main`을 부른다.

테스트는 [tests/unit/test_session_context.py](../../../tests/unit/test_session_context.py)다. 자료가 없을 때 빈 출력, 목록 문서가 없을 때, 목록 항목과 목록에 없는 자료, 개수 제한, 로컬 자료 안내, 설정 오류에도 종료 코드 0을 검사한다.

## 17. 지식 저장소 이관

[src/projinit/migrate.py](../../../src/projinit/migrate.py)는 `docs/` 구조의 프로젝트를 `knowledge/` 구조로 옮긴다([장기 메모리 설계](Memory.md#4-옮기기-m11-t2)). `upgrade`와 이 저장소의 이관이 쓴다.

- [OLD_DOCS](../../../src/projinit/migrate.py#OLD_DOCS): 옛 문서 디렉터리 이름 `docs`.
- [new_doc_path](../../../src/projinit/migrate.py#new_doc_path): 옛 문서 디렉터리 기준 상대 경로(`TaskRule.md`, `design/Package.md`)를 받아 지식 저장소 기준 상대 경로(`procedural/TaskRule.md`, `semantic/design/Package.md`)를 돌려준다. 인덱스는 그대로 `index.md`다. 종류는 [DOC_KINDS](../../../src/projinit/config.py#DOC_KINDS)를 따른다.
- [rewrite_links](../../../src/projinit/migrate.py#rewrite_links): 마크다운 문서 내용, 옛 파일 위치, 새 파일 위치, 경로 대응 함수를 받아 상대 링크를 새 위치 기준으로 다시 계산한 내용을 돌려준다. 링크 대상을 옛 위치에서 풀고, 옛 문서 디렉터리 안이면 대응 함수로 새 경로로 바꾼 뒤, 새 위치에서의 상대 경로로 쓴다. 앵커와 링크 제목은 그대로 둔다. 외부 링크, 앵커만 있는 링크, 펜스 코드 블록과 인라인 코드 안은 고치지 않는다.
- [old_doc_path](../../../src/projinit/migrate.py#old_doc_path): 저장소 기준 새 경로(`knowledge/procedural/TaskRule.md`)를 받아 옛 경로(`docs/TaskRule.md`)를 돌려준다. 지식 저장소 밖이면 `None`이다. 기록 보존 검사가 이관하는 커밋에서 `HEAD`의 옛 문서를 찾을 때 쓴다.
- [rewrite_pointers](../../../src/projinit/migrate.py#rewrite_pointers): 코드 파일 내용을 받아 `@doc:` 포인터의 경로 중 옛 문서 디렉터리 아래 경로를 새 경로로 바꾼다. 앵커는 그대로 둔다.
- [old_docs_name](../../../src/projinit/migrate.py#old_docs_name): 설정 파일에 `paths.docs`가 남아 있으면 그 값을, 없으면 `docs`를 옛 문서 디렉터리 이름으로 돌려준다.
- [needs_migration](../../../src/projinit/migrate.py#needs_migration): 설정 파일에 `paths.docs`가 있거나, `docs/`가 있고 `knowledge/`가 없으면 옛 구조로 본다.
- [plan_moves](../../../src/projinit/migrate.py#plan_moves): 프로젝트 루트와 옛 문서 디렉터리 이름을 받아 그 디렉터리의 모든 파일에 대해 (옛 경로, 새 경로) 목록을 돌려준다.
- [rewrite_plain_paths](../../../src/projinit/migrate.py#rewrite_plain_paths): 글과 옛 문서 디렉터리 이름을 받아, 링크가 아닌 글에 적힌 옛 문서 경로(`docs/VerificationTools.md`)를 새 경로(`knowledge/procedural/VerificationTools.md`)로 바꾼다. 앞에 영문자·숫자·`/`·`.`·`-`·`_`가 붙은 경로는 다른 폴더의 것이라 두지 않는다. 설정 파일의 주석처럼 ProjInit이 만든 글에만 쓴다(I49).
- [find_old_paths](../../../src/projinit/migrate.py#find_old_paths): 루트와 옛 문서 디렉터리 이름을 받아, git이 추적하는 텍스트 파일에서 옛 문서 경로(`docs/`로 시작하는 경로)가 남은 곳을 (경로, 줄 번호, 줄) 목록으로 돌려준다. 고칠 수 없는 기록(`knowledge/episodic/`)과 기존 프로젝트·로컬 자료 폴더는 보지 않는다. 고치지는 않는다. 내용 해시로 버전을 가리는 파일처럼 주석만 바뀌어도 의미가 달라지는 파일이 있기 때문이다(I49).
- [migrate](../../../src/projinit/migrate.py#migrate): 루트와 방식(`move` 또는 `copy`)을 받아 이관한다. `.md` 파일은 새 위치에 쓰며 링크를 고치고 다른 파일은 그대로 복사하며, 진입 문서·README·참고 자료 폴더의 마크다운 문서 링크(I48), 설정 파일의 옛 문서 경로(`rewrite_plain_paths`, I49)와 코드 루트의 `@doc:` 포인터를 고친다. `move`면 옛 파일을 지운다. 설정 파일의 `paths.docs` 키를 `paths.knowledge`로 바꾼다. 바뀐 파일 목록을 돌려준다.

[upgrade](../../../src/projinit/upgrade.py#upgrade_project)는 이 이관을 [이전 목록](Templates.md#101-이전-목록)의 `knowledge-layout` 항목(0.5.0)으로 부른다. 옛 버전이 0.5.0보다 오래되고 옛 구조면 `move`로 이관하고 나서 버전을 올리고 공통 파일을 다시 쓴다. 이관한 파일은 동작 `이전`으로 알리고, `find_old_paths`가 찾은 곳을 알린다.

[tests/unit/test_migrate.py](../../../tests/unit/test_migrate.py)가 경로 대응, 링크·포인터 고치기, 복사·이동 이관, 사용자 지정 옛 디렉터리 이름, `upgrade`의 이관을 확인한다([PathTest](../../../tests/unit/test_migrate.py#PathTest), [MigrateTest](../../../tests/unit/test_migrate.py#MigrateTest), [UpgradeMigrationTest](../../../tests/unit/test_migrate.py#UpgradeMigrationTest)).

기록 보존 검사([6절](#6-작업-관리-검사기))는 `HEAD`에 지금 경로의 문서가 없으면 옛 문서 디렉터리의 같은 이름 문서와 비교한다. 그래서 이관하는 커밋도 검사된다.

## 18. 기억 검색

[src/projinit/memory.py](../../../src/projinit/memory.py)는 [검증 도구의 기억 검색](../../procedural/VerificationTools.md#17-기억-검색) `memory search`를 구현한다. 구성과 단위는 [장기 메모리 설계 5절](Memory.md#5-검색-색인-m11-t6)이다. 의존성은 표준 라이브러리 `sqlite3`뿐이다.

- [SearchUnit](../../../src/projinit/memory.py#SearchUnit): 검색 단위 하나. 종류(`semantic`, `episodic`), ID, 파일, 시작 줄, 날짜(없으면 빈 문자열), 본문, 대체됨 여부를 가진다.
- [collect_units](../../../src/projinit/memory.py#collect_units): `Project`를 받아 [장기 메모리 설계 5.2](Memory.md#52-검색-단위와-구분)의 단위를 모은다. 사실 항목은 [parse_facts](../../../src/projinit/facts.py#parse_facts), 사건은 [parse_events](../../../src/projinit/events.py#parse_events), 기록은 [parse_records](../../../src/projinit/check_tasks.py#parse_records)의 결과와 같은 줄 범위를 쓰며, 기록은 `###` 절마다 나눈다. 그 밖의 문서는 `##` 제목마다 나누고, 첫 `##` 앞의 머리말도 한 단위다. 코드 블록 안의 제목은 제목으로 보지 않는다.
- [search](../../../src/projinit/memory.py#search): 단위 목록, 검색어, 종류, 개수, 대체된 항목 포함 여부를 받아 결과를 돌려준다. 메모리 SQLite에 FTS5 표(`unicode61` 분할)를 만들고 단위를 넣는다. 검색어를 낱말로 나눠 낱말마다 큰따옴표로 감싸고 `*`를 붙여 OR로 잇는다. BM25 순서로 정렬하고, 맞은 부분은 FTS5 `snippet`으로 한 줄을 만든다. 낱말이 없으면 빈 목록이다. 낱말마다 [korean_stem](../../../src/projinit/memory.py#korean_stem)으로 조사·어미 하나를 뗀 말(두 음절 이상 남을 때)도 함께 찾는다. 후보를 `max(개수×5, 50)`개 받아, 사실·사건 단위(ID `S<n>`, `E<n>`)의 BM25 점수에 [DECISION_BOOST](../../../src/projinit/memory.py#DECISION_BOOST)(2.0)를 곱해 다시 정렬한 뒤 개수만큼 돌려준다(M16-T6, [기억 회수](Trace.md#7-기억-회수-m16-t6)).
- [format_hit](../../../src/projinit/memory.py#format_hit): 결과 하나를 `<파일>:<줄> <ID> [<종류>] <날짜>` 줄과 들여쓴 맞은 부분 줄로 만든다.
- [main](../../../src/projinit/memory.py#main): `memory search <검색어> [--kind] [--limit] [--all] [--root]`를 받아 결과를 출력한다. 결과가 없으면 검색어를 바꿔 보라는 한 줄을 출력한다. 종료 코드는 설정 오류만 1이고 그 밖에는 0이다.

[tests/unit/test_memory.py](../../../tests/unit/test_memory.py)가 단위 나누기, 앞부분 일치, 종류 거르기, 대체된 항목 숨기기, 순위, 출력 형식을 확인한다.

## 19. 팀 설정

[src/projinit/team.py](../../../src/projinit/team.py)는 [팀 운영 설계 3절](Team.md#3-팀-설정)의 `[team]` 설정과 `team` 명령([검증 도구의 설정](../../procedural/VerificationTools.md#11-설정))을 구현한다. 설정을 읽는 일은 [config.py](../../../src/projinit/config.py)가 한다.

- [Role](../../../src/projinit/config.py#Role): 역할 하나. 이름, 설명, 쓰는 곳(`paths`), 더 읽는 곳(`read`), 모델, 작업자 칸(`slot`, 24절).
- [TeamConfig](../../../src/projinit/config.py#TeamConfig): `[team]` 표. 켜짐 여부, `lead_paths`, `shared_read`, `evaluator_model`, 작업자 칸 수(`slots`), 역할 목록. `Config.team`이 이것이고 기본값은 꺼진 빈 팀이다.
- [load_config](../../../src/projinit/config.py#load_config)는 `team` 표를 따로 읽는다. `enabled`는 참·거짓, 나머지 키는 문자열이나 문자열 목록이고, `roles`의 하위 표가 역할이다. [검증 도구](../../procedural/VerificationTools.md#11-설정)의 팀 설정 오류를 `ConfigError`로 낸다.
- [EVALUATOR](../../../src/projinit/team.py#EVALUATOR): 평가자의 고정 이름 `evaluator`.
- [DEFAULT_LEAD_PATHS](../../../src/projinit/team.py#DEFAULT_LEAD_PATHS), [DEFAULT_SHARED_READ](../../../src/projinit/team.py#DEFAULT_SHARED_READ): `lead_paths`, `shared_read`가 비었을 때의 glob. 지식 저장소 경로는 설정의 `paths.knowledge`로 채운다.
- [lead_paths](../../../src/projinit/team.py#lead_paths), [shared_read](../../../src/projinit/team.py#shared_read): `Project`를 받아 실제로 쓰는 glob 목록을 돌려준다.
- [matches](../../../src/projinit/team.py#matches): 루트 기준 상대 경로 하나가 glob 목록 가운데 하나에 맞는지 돌려준다. `**`는 폴더 여러 단계, `*`는 한 단계 안이다.
- [unowned_files](../../../src/projinit/team.py#unowned_files): git이 추적하는 파일 가운데 리드의 쓰기 범위에도, 어느 역할의 `paths`에도 맞지 않는 파일을 돌려준다. projinit이 만드는 공통 파일, 역할 정의, 설정 파일, `.gitignore`는 명령으로 바꾸므로 뺀다.
- [render_team_section](../../../src/projinit/team.py#render_team_section): `TeamConfig`를 `[team]` 표와 역할 표의 TOML 줄로 만든다. 빈 값의 키도 적어 고칠 곳이 보이게 한다.
- [replace_team_section](../../../src/projinit/team.py#replace_team_section): 설정 글에서 `[team]`과 `[team.…]` 표를 지우고 새 줄을 `[template]` 앞(없으면 끝)에 넣는다. 다른 표와 주석은 그대로 둔다.
- [main](../../../src/projinit/team.py#main): `team`, `team role add`, `team role remove`, `team set`을 받는다. 칸을 주지 않은 새 역할에는 빈 칸을 주고, 빈 칸이 없으면 거부한다. 바꾸면 설정을 다시 쓰고 다시 읽어 확인하며, 오류면 되돌리고 설정 오류를 출력한다. 끝에 지금 설정을 출력한다.

[tests/unit/test_team.py](../../../tests/unit/test_team.py)가 설정 읽기와 오류, glob 맞추기, 속하지 않는 파일, 표 다시 쓰기, 명령을 확인한다.

## 20. blackboard

[src/projinit/board.py](../../../src/projinit/board.py)는 [팀 규칙의 blackboard](../../procedural/TeamRule.md#3-blackboard) 형식 검사와 `team-board` hook([검증 도구의 팀 hook](../../procedural/VerificationTools.md#18-팀-hook))을 구현한다.

- [BOARD_DOC](../../../src/projinit/board.py#BOARD_DOC): `Board.md`. 위치는 `doc_kind`가 정한다(episodic).
- [Assignment](../../../src/projinit/board.py#Assignment): 맡긴 일 하나. 작업 ID, 역할, 줄, 필드.
- [parse_board](../../../src/projinit/board.py#parse_board): 파일을 읽어 맡긴 일 목록과 형식 문제를 돌려준다. 첫 줄 `# blackboard`, 두 절이 차례로 있는지, 절이 비었으면 `없음` 한 줄인지, 맡긴 일 제목이 `### <ID> → <역할>`인지, 네 필드가 있는지, 선택 필드 `평가`가 있으면 값이 `간단`인지 본다. 코드 블록 안은 보지 않는다.
- [check_board](../../../src/projinit/board.py#check_board): 맡긴 일의 작업 ID가 알려진 ID인지, 역할이 설정의 역할인지, 같은 작업 ID와 역할이 두 번 나오지 않는지 본다. [check_tasks.main](../../../src/projinit/check_tasks.py#main)이 blackboard가 있으면 부른다.
- [board_context](../../../src/projinit/board.py#board_context): hook 입력과 `Project`를 받아, 그 에이전트에게 넣을 blackboard 글(또는 None)을 돌려주고 본 해시를 적는다. 팀이 꺼짐, 빈 `agent_type`, 작업자 칸·평가자가 아님, blackboard 없음, 이미 본 내용이면 None이다. SubagentStart면 늘 넣고, 작업자 칸이면 배정된 역할도 넣는다(24절).
- [team_state_dir](../../../src/projinit/team_state.py#team_state_dir): 팀 hook이 상태를 두는 git 폴더 안의 `projinit/team/`을 돌려준다.
- [team_board_main](../../../src/projinit/board.py#team_board_main): stdin의 JSON을 읽어(프로젝트 루트는 인자, 없으면 입력의 `cwd`) `board_context`의 글을 `hookSpecificOutput.additionalContext`로 출력한다. 작업자와 평가자의 도구 호출이면 있는 표시의 시각을 새로 한다(26절). Antigravity에서는 띄운 작업자의 이름을 적고 글을 도구 결과에 덧붙인다(26절). 오류가 나도 종료 코드 0이다. 에이전트를 막지 않기 위해서다.

[tests/unit/test_board.py](../../../tests/unit/test_board.py)가 형식, ID·역할 검사, hook 출력과 본 해시를 확인한다.

## 21. 역할 정의와 범위 강제

역할 정의 파일은 [src/projinit/template.py](../../../src/projinit/template.py)가 설정에서 만들고, 범위 강제 hook은 [src/projinit/guard.py](../../../src/projinit/guard.py)가 구현한다([팀 운영 설계 4절](Team.md#4-범위-강제)).

- [team_agent_files](../../../src/projinit/template.py#team_agent_files): `Project`를 받아 팀이 켜져 있으면 켠 에이전트마다 평가자와 작업자 칸의 역할 정의를 돌려준다(24절). 위치는 [어댑터](Agents.md#88-에이전트-어댑터-레지스트리-m24-t4)의 `team_agent_file`이다: `.claude/agents/<이름>.md`, `.codex/agents/<이름>.toml`, `.agents/agents/<이름>.md`. 본문은 템플릿 `team/worker.md`(칸 이름 `slot`, 공통 읽기 `reads`로 채운다)나 `team/evaluator.md`이고, 에이전트마다 다른 문장(시작할 때 맥락이 오는 방법, 셸의 이름, 웹 도구, 보고를 보내는 방법)은 템플릿 `team/agents.toml`에서 그 에이전트의 표로 채운다.
  - Claude Code는 frontmatter(`name`, `description`, `tools`, 평가자 모델이 있으면 `model`) 뒤에 본문을 붙인다. Codex는 `name`, `description`, `developer_instructions`를 적은 TOML이다. Antigravity는 `tools`를 목록으로 적고, 리드로 고르는 에이전트가 되지 않게 `mainAgent: false`를 적는다. 모델은 Claude Code에만 적는다([팀 운영 설계 18.3절](Team.md#183-구현-m28-t7)).
  - Antigravity의 `tools`에는 [공식 문서](https://antigravity.google/docs/subagents)에 나오는 이름만 쓴다. 모르는 이름이 있으면 서브에이전트가 멈출 수 있다고 하기 때문이다. 작업자는 `read_file`, `edit_file`, `write_file`, `run_command`, `search_web`, `send_message`, 평가자는 `read_file`, `run_command`, `send_message`다.
  - Claude Code의 작업자 도구는 Read, Grep, Glob, Edit, Write, Bash, Skill, WebSearch, WebFetch이고 평가자는 Read, Grep, Glob, Bash, Skill이다(Edit·Write와 웹 도구가 없다, [팀 운영 설계 15절](Team.md#15-작업자의-웹-도구-i51)).
- [낱말 표](Language.md#97-낱말-표)의 `agent_mark`: projinit이 만든 역할 정의의 본문 첫 줄. 이 표시가 있는 파일만 다시 만들고 지운다. 사용자가 직접 쓴 서브에이전트는 건드리지 않는다.
- [is_team_agent](../../../src/projinit/template.py#is_team_agent): 경로가 어느 에이전트든 역할 정의를 두는 폴더 안인지 돌려준다. 고정 파일인지 볼 때 `is_fixed`가 쓴다.
- [made_team_agents](../../../src/projinit/template.py#made_team_agents): 프로젝트에 있는, 표시가 있는 역할 정의를 돌려준다. 팀이 켜져 있으면 켠 에이전트의 폴더만, 꺼져 있으면 모든 에이전트의 폴더를 본다.
- [write_team_agents](../../../src/projinit/init.py#write_team_agents): 역할 정의를 쓰고, 표시가 있는데 지금 설정에 없는 역할 정의를 지운 뒤 바뀐 파일마다의 동작([FileAction](../../../src/projinit/init.py#FileAction))을 돌려준다. [refresh_actions](../../../src/projinit/init.py#refresh_actions)와, 역할을 바꾼 뒤의 [team.main](../../../src/projinit/team.py#main)이 부른다.
- [check_team_agents](../../../src/projinit/check_template.py#check_team_agents): 역할 정의가 없거나 설정에서 만든 내용과 다르거나, 표시가 있는데 설정에 없는 역할이면 문제다. 템플릿 일치 검사기의 `main`이 부른다.
- [guard](../../../src/projinit/guard.py#guard): `Project`와 PreToolUse 입력을 받아, 막을 때 이유를, 아니면 None을 돌려준다. [검증 도구의 팀 hook](../../procedural/VerificationTools.md#18-팀-hook)의 `team-guard` 규칙대로다. 도구 입력의 `file_path`, `notebook_path`, `path`를 루트 기준 상대 경로로 바꿔 [matches](../../../src/projinit/team.py#matches)로 본다. 루트 밖 경로는 작업자와 평가자에게 막는다. 여러 파일을 고치는 패치는 `file_paths`로 받아 하나라도 막을 것이면 막는다. 이름을 찾지 못한 Antigravity 서브에이전트와 `agent_id`만 있고 `agent_type`이 없는 Codex 서브에이전트(`unnamed`)는 쓰지 못하게 한다(26절).
- [find_git_write](../../../src/projinit/git_writes.py#find_git_write): 셸 명령 한 줄을 받아 처음 찾은 git 쓰기 명령의 이름을, 없으면 None을 돌려준다([팀 운영 설계 4절](Team.md#4-범위-강제)). `guard`가 Bash 판정에 쓴다. [src/projinit/git_writes.py](../../../src/projinit/git_writes.py)는 명령을 셸처럼 낱말로 읽는다.
  - 따옴표 안의 글과 주석은 가린 뒤 git 명령을 찾는다. 한 낱말만 따옴표로 묶은 것(`git "commit"`)은 셸처럼 그 낱말로 본다. 다만 따옴표로 묶은 `git`은 명령 자리에 있을 때만 git으로 본다(`grep "git" commit.py`는 허용). 큰따옴표 안이라도 `$(…)`와 백틱 안은 명령으로 본다.
  - 글을 명령으로 실행하는 자리가 명령 어디에든 있으면, 어느 글이 그리로 가는지 따지지 않고 따옴표와 here-document 안의 글을 모두 다시 명령으로 읽는다. 그 자리는 셋이다. 글을 받아 실행하는 명령(`eval`, `trap`, `alias`, `su`, `ssh`, `watch` 등), `-c`나 `-s`가 있거나 실행할 파일이 없거나 그 파일이 `/dev/`, `/proc/` 아래인 셸(`sh`, `bash`, `zsh`, `$SHELL` 등), 같은 조건의 `source`와 `.`이다. 읽을 때 글 안의 `\n`은 줄바꿈으로(`printf`), 맨 앞의 `이름=`은 없는 것으로(변수, `alias`) 본다. 셸이 파일을 실행하는 것(`bash run.sh`)은 그 자리가 아니다. `grep`이나 `echo` 같은 명령의 인자로 쓴 셸 이름도 아니다.
  - `git merge-base`와 `git merge-tree`는 `merge`로 읽지 않고 허용한다. `git merge-file`은 작업 트리의 파일을 바꾸므로 막되, 결과를 출력만 하는 `-p`나 `--stdout`이 있으면 허용한다. 그 밖에 이름이 `-`로 이어지는 명령(`checkout-index`, `commit-tree`, `merge-index` 등)은 앞 이름의 쓰기 명령으로 보고 막는다.
  - 여덟 겹보다 깊으면 따옴표를 무시하고 낱말만으로 판정한다.
  - 그런 자리가 없으면 here-document의 본문은 자료로 보고, 따옴표 없는 구분자의 본문에 `$(…)`나 백틱이 있을 때만 글 그대로 찾는다.
  - 따옴표가 닫히지 않으면 무엇이 따옴표 안인지 알 수 없으므로 글 그대로도 찾는다. 읽는 시간은 명령 길이에 비례한다.
  - 잡지 못하는 것은 [팀 운영 설계 4절](Team.md#4-범위-강제)대로 규칙으로 지킨다: 다른 언어에 넣은 명령(`python -c`, `node -e`, `perl -e`, awk `system()`), 변수나 파일로 만들어 부르는 명령, 글을 셸에 넘기는 다른 도구(`entr -s`, `npx -c`, `git submodule foreach`, `git -c alias.x='!…'`, `make 'X=…'`), 명령 자리에 있지 않거나 경로를 붙인 `ssh`·`su`·`watch`(`timeout 5 ssh …`, `/usr/bin/ssh …`).
- [team_guard_main](../../../src/projinit/guard.py#team_guard_main): stdin의 JSON을 읽어 `guard`가 이유를 돌려주면 막는다. Claude Code와 Codex는 stderr와 종료 코드 2, Antigravity는 JSON이다(26절). 판정 뒤에 일하는 표시를 남긴다. 셸이 쓰기 전이라 그 뒤의 변경을 가려낼 수 있다. 입력을 읽지 못하거나 설정 오류면 통과시킨다.

[tests/unit/test_guard.py](../../../tests/unit/test_guard.py)가 역할 정의 생성·지우기·검사와 범위 강제 규칙을 확인한다. [tests/unit/test_git_writes.py](../../../tests/unit/test_git_writes.py)는 git 쓰기 명령을 찾는 규칙을 확인한다.

## 22. 보고와 평가 검사

[src/projinit/report.py](../../../src/projinit/report.py)는 `team-report` hook([검증 도구의 팀 hook](../../procedural/VerificationTools.md#18-팀-hook))과 일하는 에이전트 표시를 구현한다([팀 운영 설계 6·7절](Team.md#6-보고와-검토-i35)).

- [parse_section](../../../src/projinit/report.py#parse_section): 응답 글에서 마지막 `## <제목>` 절의 `- 이름: 값` 필드를 돌려준다. 절이 없으면 None이다. 첫 필드보다 더 들여 쓴 줄은 앞 필드의 값에 이어지고, 이름과 값 전체를 감싼 `**`는 뗀다. 항목이 하나뿐인 목록은 그 항목이 값이다(`- 없음`). 내용 없는 항목과 `****`만 있는 줄은 버리므로 그것뿐이면 빈 필드다. 들여 쓰지 않은 다른 글은 값에 넣지 않는다([팀 운영 설계 19절](Team.md#19-보고가-리드에게-오지-않은-까닭-m28-t4)).
- [check_worker_report](../../../src/projinit/report.py#check_worker_report): `Project`, 역할, 응답 글을 받아 [팀 규칙의 보고](../../procedural/TeamRule.md#4-보고) 문제 목록을 돌려준다. 맡긴 일은 [parse_board](../../../src/projinit/board.py#parse_board)로, 바뀐 파일은 [changed_files](../../../src/projinit/team_state.py#changed_files)(`git status --porcelain -z`, 이름을 바꾼 파일은 옛 이름과 새 이름 모두)로 본다. 바꾼 파일에서는 `/`가 들었거나 저장소에 실제로 있거나 git에서 바뀐 것만 경로로 읽고, 백틱 안에 경로가 없으면 쉼표와 줄로 나눈 글에서 찾는다. 하나도 읽지 못하면 문제다. 폴더와 glob은 안의 바뀐 파일 하나라도 역할의 범위 안이면 맞다고 본다. 바꾼 파일의 경로는 [report_path](../../../src/projinit/report.py#report_path)로 프로젝트 기준 경로로 바꿔 본다.
- [report_path](../../../src/projinit/report.py#report_path): 보고에 적힌 경로 하나를 프로젝트 기준 POSIX 경로로 돌려준다. 프로젝트 안의 절대 경로(심볼릭 링크를 따라간 경로 포함, 예: macOS의 `/tmp`와 `/private/tmp`)는 상대 경로로 바꾸고, 그 밖의 경로는 앞뒤 `/`와 `./`를 떼어 정규화한다. 그래서 `/src/a.py`처럼 앞에 `/`를 붙인 프로젝트 기준 경로도 그대로 읽고, 프로젝트 밖의 절대 경로는 범위 밖으로 잡힌다(I44).
- [check_evaluation](../../../src/projinit/report.py#check_evaluation): `Project`와 응답 글을 받아 [평가](../../procedural/TeamRule.md#5-평가) 문제 목록을 돌려준다. 반려 기준은 [낱말 표](Language.md#97-낱말-표)의 `reject_criteria`다. 쉼표나 줄로 나눈 목록으로 읽는다. `올릴 결정`은 넣지 않아도 되는 필드라 보지 않는다.
- [last_message](../../../src/projinit/report.py#last_message): SubagentStop 입력의 `last_assistant_message`, 없으면 `agent_transcript_path`(JSON 줄)의 마지막 assistant 글을 돌려준다.
- [running_agents](../../../src/projinit/team_state.py#running_agents): 일하는 중 표시 가운데 한 시간 안에 바뀐 것의 `agent_id`를 돌려준다. [run_checks.main](../../../src/projinit/run_checks.py#main)의 Stop hook이 이것이 비어 있지 않으면 세 에이전트 모두 검사를 건너뛴다. Antigravity에서는 입력의 `fullyIdle`이 `false`이거나 서브에이전트의 Stop이어도 건너뛴다.
- [team_report_main](../../../src/projinit/report.py#team_report_main): stdin의 JSON으로 SubagentStart면 표시를 적고, SubagentStop이면 검사해 문제가 있고 `stop_hook_active`가 아니면 돌려보낸다. 맡은 범위 밖에서 바뀐 파일(26절)도 이때 함께 알린다. 통과하면 표시를 지운다. Antigravity는 `send_message`와 `Stop`에서 본다(26절). 팀이 꺼짐, 빈 `agent_type`, 역할·평가자가 아님, 입력 오류면 아무것도 하지 않고 0이다.

[tests/unit/test_report.py](../../../tests/unit/test_report.py)가 보고·평가 검사, 마지막 응답 읽기, 일하는 표시와 리드 Stop 건너뛰기를 확인한다.

## 23. 팀 켜고 끄기

[팀 운영 설계 8절](Team.md#8-켜고-끄기와-명령)의 켜고 끄기와 팀 hook 설정을 구현한다.

- [render_common](../../../src/projinit/template.py#render_common): 공통 파일 하나를 설정으로 만든다. [render](../../../src/projinit/template.py#render) 결과에, 팀이 켜져 있고 파일이 에이전트의 hook 설정이면 [with_team_hooks](../../../src/projinit/template.py#with_team_hooks)를 적용한다. 초기화, 공통 파일 다시 쓰기, 템플릿 일치 검사가 모두 이것을 쓴다.
- [with_team_hooks](../../../src/projinit/template.py#with_team_hooks): 에이전트의 hook 설정 JSON에 그 에이전트의 팀 hook을 더한다.
- [TeamHook](../../../src/projinit/agents.py#TeamHook): 팀 hook 하나(이벤트, 하위 명령, 도구 matcher, 시간 제한). 에이전트마다의 목록은 어댑터의 `team_hooks`에 있다.

  | | Claude Code | Codex | Antigravity |
  | --- | --- | --- | --- |
  | `team-guard` | PreToolUse, 파일 도구와 `Bash` | PreToolUse, `apply_patch`와 `Bash` | PreToolUse, `edit_file`, `write_file`, `run_command` |
  | `team-board` | PostToolUse, SubagentStart | PostToolUse, SubagentStart | PostToolUse |
  | `team-report` | SubagentStart, SubagentStop | SubagentStart, SubagentStop | PreToolUse의 `send_message`, Stop |

- [agent_team_hooks](../../../src/projinit/check_hooks.py#agent_team_hooks): 팀 hook마다 설정에 넣을 항목을 만든다. 만드는 쪽(`with_team_hooks`)과 검사하는 쪽(`check_team_hooks`)이 함께 쓴다. Claude Code의 명령은 `cd "$CLAUDE_PROJECT_DIR" && <projinit> <명령> "$CLAUDE_PROJECT_DIR"`이고, Codex와 Antigravity는 저장소 루트로 옮긴 뒤 `<projinit> <명령> --agent <이름>`이다. Codex는 [버전 없는 모양](Agents.md#83-hook-정규-이벤트-하나-어댑터-둘)이다.
- [refresh_common](../../../src/projinit/init.py#refresh_common)은 팀이 꺼져 있으면 `TEAM_FILES`를 지운다.
- [set_team_enabled](../../../src/projinit/team.py#set_team_enabled): 설정의 `team.enabled`를 바꾸고 공통 파일을 다시 만든 뒤 바뀐 경로를 돌려준다. 켤 때 PR 단위가 `task`면 `milestone`으로 바꾼다. 지금 브랜치가 `milestone`의 브랜치 규칙에 맞지 않아 [branch_problem](../../../src/projinit/workflow.py#branch_problem)이 거부하면 바꾸지 않고 알린다(I45). `team on`, `team off`와 `init --team`이 쓴다. `team on`과 `team off`는 Codex의 hook이 바뀌었으면 승인하라고 알린다.

[tests/unit/test_team.py](../../../tests/unit/test_team.py)가 켜고 끄기와 팀 hook 설정을 확인한다.

- [TEAM_REPORT_TIMEOUT](../../../src/projinit/agents.py#TEAM_REPORT_TIMEOUT): 작업자 보고 hook(SubagentStop의 `team-report`, Antigravity는 `send_message`의 `team-report`)의 시간 제한 1800초. 보고 hook이 맡은 작업의 완료 조건 명령(하나에 600초까지)을 돌리므로, 다른 팀 hook의 60초로는 시간이 넘어 자동 반려 없이 통과한다(M17-T4, [팀 운영 설계 16절](Team.md)).

## 24. 작업자 칸과 팀 스펙 동기화

[팀 운영 설계 3절](Team.md#3-팀-설정)의 작업자 칸과, 리드가 고친 팀 스펙에 켠 에이전트의 팀 파일을 맞추는 일을 구현한다(I43).

- [Role](../../../src/projinit/config.py#Role)에 칸(`slot`), [TeamConfig](../../../src/projinit/config.py#TeamConfig)에 칸 수(`slots`, 기본 4)가 있다. [load_config](../../../src/projinit/config.py#load_config)는 칸 이름과 범위, 겹침, 역할 수를 검사하고, 칸을 비운 역할에 남은 칸을 적힌 차례로 준다.
- [slot_names](../../../src/projinit/config.py#slot_names): `worker-1` ~ `worker-<slots>`를 돌려준다.
- [role_of](../../../src/projinit/config.py#role_of): 팀 설정과 `agent_type`을 받아 그 칸에 배정된 역할(없으면 None)을 돌려준다. [guard](../../../src/projinit/guard.py#guard), [board_context](../../../src/projinit/board.py#board_context), [team_report_main](../../../src/projinit/report.py#team_report_main)이 칸을 역할로 바꿀 때 쓴다.
- [team_agent_files](../../../src/projinit/template.py#team_agent_files)는 역할마다가 아니라 평가자와 칸마다 역할 정의를 만든다. 칸의 본문(`team/worker.md`)은 역할에 매이지 않는다.
- [board_context](../../../src/projinit/board.py#board_context)는 칸이 시작할 때 배정된 역할과 쓰는 곳·읽는 곳을 blackboard 앞에 넣는다. 배정된 역할이 없으면 일하지 말고 막힘으로 보고하라고 넣는다.
- [sync_team_spec](../../../src/projinit/board.py#sync_team_spec): PostToolUse 입력이 편집 도구로 `projinit.toml`을 고친 것이면 [refresh_common](../../../src/projinit/init.py#refresh_common)으로 공통 파일과 역할 정의를 다시 만든다. 칸을 적지 않은 역할이 있으면 배정된 칸을 `[team]` 표에 적어 고정한다. 나중에 역할을 앞에 끼워 넣어도 일하는 작업자의 칸이 바뀌지 않게 하기 위해서다. [team_board_main](../../../src/projinit/board.py#team_board_main)이 부른다.

[tests/unit/test_team.py](../../../tests/unit/test_team.py)가 칸 설정과 오류, 칸 배정, 스펙 동기화를 확인한다.

## 25. 기록 명령

`event add --rule <규칙 ID>`는 사건에 `- 규칙:` 필드를 적는다. 규칙 ID가 없는 문서나 절이면 쓰지 않는다(M19-T2, [배우는 고리 설계 10.5절](Learning.md#105-사건과-검토-대기-목록)).

[src/projinit/records.py](../../../src/projinit/records.py)는 [검증 도구의 기록 명령](../../procedural/VerificationTools.md#19-기록-명령)을 구현한다. 설계는 [기록 명령 설계](Records.md)다. 문서를 해석하는 일은 [작업 관리 검사기](#6-작업-관리-검사기)의 해석 함수를 쓰고, 쓰는 일은 줄 단위로 넣고 바꾼다.

- [collect_problems](../../../src/projinit/check_tasks.py#collect_problems): `Project`를 받아 작업 관리 검사기의 모든 검사를 돌려 문제 목록을 돌려준다. `check_tasks`의 `main`과 기록 명령이 함께 쓴다. 작업별 기록 조각이 있으면 조각의 형식과 보존을 먼저 검사하고([Orca 결합 설계](Orca.md)) 조각의 상태를 로드맵과 이슈에 반영한 뒤 나머지를 검사하며, 작업 필드의 의존은 있는 작업인지와 순환이 없는지를 검사한다([작업 필드 설계](Tasks.md)).
- [낱말 표](Language.md#97-낱말-표)의 `placeholder_lines`: 자리표시 줄. 한국어로 `- 아직 없음`, `- 없음`이다. 기록 보존 검사가 비교하지 않는다([기록 명령 설계 4절](Records.md#4-자리표시-줄)).
- [RecordError](../../../src/projinit/records.py#RecordError): 명령이 쓰지 않고 멈출 때의 예외. 문제 목록(`Problem`)을 담는다.
- [Change](../../../src/projinit/records.py#Change): 명령 하나가 바꿀 파일과 새 내용의 묶음. 새 내용이 `None`이면 그 파일을 지운다(`task fold`가 조각을 지울 때, M17-T5). 기록 조각과 `task fold`는 [기록 명령 설계 9절](Records.md)에 있다. 모두 만든 뒤 [apply_change](../../../src/projinit/records.py#apply_change)가 쓴다.
- [apply_change](../../../src/projinit/records.py#apply_change): 쓰기 전에 [collect_problems](../../../src/projinit/check_tasks.py#collect_problems)가 비어 있는지 보고, 파일을 쓴 뒤 다시 검사해 문제가 생기면 옛 내용으로 되돌리고 `RecordError`를 낸다. 바뀐 파일의 상대 경로 목록을 돌려준다.
- [append_to_section](../../../src/projinit/records.py#append_to_section): 기록 하나의 줄 목록, 절 이름, 덧붙일 줄을 받아 그 절 끝에 줄을 덧붙인다. 그 절의 자리표시 줄은 지운다. 절이 없으면 [기록 형식](../../procedural/TaskRule.md#5-기록-형식)의 절 차례에서 뒤에 오는 첫 절 앞(없으면 끝)에 만든다.
- [task_start](../../../src/projinit/records.py#task_start): 로드맵·이슈 줄을 `[~]`로 바꾸고 진행 중 끝에 기록을 만든다. 의존 작업이 `[x]`가 아니면 거부한다(M17-T2). 상태가 `[ ]`가 아니거나 경량 이슈면 멈춘다.
- [task_append](../../../src/projinit/records.py#task_append): `task log`(진행 기록, 날짜 붙임), `task decide`(결정 사항, `--event`면 사건이 있는지 보고 `(사용자 결정, E<n>)`를 붙임), `task files`(변경 파일)가 쓴다. 진행 중에 기록이 없으면 멈춘다.
- [work_base](../../../src/projinit/records.py#work_base): 작업이 시작한 커밋. 기록 제목이 진행 중 문서에 처음 들어간 커밋의 부모이고, 그 기록이 아직 커밋되지 않았으면 `HEAD`다.
- [review_sections](../../../src/projinit/records.py#review_sections): `work_base`부터 지금까지 한쪽만 바뀐 포인터([의심 포인터](Trace.md#3-의심-포인터-m16-t2))를 사람이 읽는 줄로 돌려준다. `task_done`이 결과 절에 `- 다시 볼 문서 절: …`로 남기고(20개까지, 넘으면 `… 외 N개`) 출력에 알린다(M16-T3).
- [changed_files](../../../src/projinit/records.py#changed_files): 기록 제목이 진행 중 문서에 처음 들어간 커밋의 부모부터 작업 트리까지 바뀐 파일과 추적되지 않은 새 파일을 돌려준다. 그 기록이 아직 커밋되지 않았으면 `HEAD`부터다. 스테이징한 파일이 있으면 스테이징한 것(그 기준에서 인덱스까지 바뀐 파일)만 쓴다. 작업 관리 문서와 사건 기록, 사실·결정 목록, 자율 실행 기록은 뺀다.
- [task_done](../../../src/projinit/records.py#task_done): [기록 명령 설계 3.2절](Records.md#32-task-done의-순서)의 순서로 완료한다. 일괄 검사는 같은 파이썬으로 `projinit.cli check`를 하위 프로세스로 돌린다. 결과 절에는 `review_sections`의 다시 볼 문서 절도 남긴다(있을 때만). `--canon`(정본 병합)이 비면 거부하고, 있으면 진행 기록에 `완료 절차의 정본 병합:` 줄을 남긴다. 일괄 검사 뒤 작업의 완료 조건 명령(`tasks.run_criteria`)을 돌려 하나라도 실패하면 쓰지 않고, 통과한 명령은 검증 절에 남긴다(M17-T2).
- [task_cancel](../../../src/projinit/records.py#task_cancel): 로드맵·이슈 줄에 `(취소)`를 붙여 `[x]`로 바꾸고, 결과에 사유를, 검증에 취소해 검증하지 않았음을 적어 완료로 옮긴다.
- [archive_milestone](../../../src/projinit/records.py#archive_milestone): 완료 문서와 로드맵 내용, 마일스톤 번호를 받아, 그 마일스톤 태스크와 이슈의 기록을 뺀 완료 문서와 보관 문서 내용을 돌려준다. 완료 머리말에 보관 문서 링크를 더한다(`보관 문서:` 목록이 있으면 끝에, 없으면 새 문장으로).
- [task_show](../../../src/projinit/records.py#task_show): 진행 중 기록 목록이나 기록 하나의 내용을 돌려준다.
- [main](../../../src/projinit/records.py#main): `task <start|log|decide|files|done|cancel|show>`를 받아 실행하고, 사람이 읽는 출력이나 `--json` 출력을 낸다. 종료 코드는 0, 1(`RecordError`), 2(사용법 오류)다.
- [issue_add](../../../src/projinit/records.py#issue_add): 다음 번호의 이슈를 `등록일`과 함께 이슈 문서 끝에 덧붙인다. 첫 이슈면 템플릿의 `등록된 이슈 없음.` 줄을 지운다([기록 명령 설계](Records.md)). 경량(`경량`), 연결(`연결 작업`), `H` 접두어를 고를 수 있다.
- [issue_done](../../../src/projinit/records.py#issue_done): 경량 이슈를 `[x]`로 바꾸고 `완료일`을 그 이슈의 세부 줄 끝에 덧붙인다. 경량이 아니면 멈춘다.
- [event_add](../../../src/projinit/records.py#event_add): 사건을 적을 마일스톤은 [event_milestone](../../../src/projinit/events.py#event_milestone)으로 고른다. 진행 중인 마일스톤은 [current_milestones](../../../src/projinit/check_tasks.py#current_milestones)에 기록 조각을 반영한 작업 상태와 조각의 기록을 넣어 얻는다([기록 설계 9.2절](Records.md#92-검사기가-보는-상태)). 그래서 조각만 있는 worktree에서도 조각으로 시작한 작업의 마일스톤을 본다(I73). 진행 중인 마일스톤이 없고 `--task`도 로드맵 태스크가 아니면 거부한다. 고른 마일스톤의 사건 기록에 모든 사건 기록의 가장 큰 번호 다음 번호로 사건을 덧붙인다. 문서가 없으면 제목·목적 문단과 함께 만들고, 인덱스의 마지막 사건 기록 줄(없으면 사건 기록 안내 줄) 뒤에 링크 줄을 넣는다.
- [fact_add](../../../src/projinit/records.py#fact_add): 다음 번호의 사실 항목을 덧붙인다. 문서가 없으면 만든다. [fact_replace](../../../src/projinit/records.py#fact_replace)는 새 항목을 덧붙이고 옛 항목의 `상태` 줄만 `대체됨, <새 ID>`로 바꾼다.
- [run_command](../../../src/projinit/records.py#run_command): 자율 실행 기록의 `## 지금 실행` 절을 `start`(범위·시작일·상태 진행), `stop`(상태 멈춤과 멈춘 이유), `resume`(상태 진행, 멈춘 이유 지움), `end`(지난 실행 맨 위에 한 줄, 지금 실행은 `없음`)로 바꾼다. 문서가 없으면 만든다.
- [command_main](../../../src/projinit/records.py#command_main): `issue`, `event`, `fact`, `run` 하위 명령을 받아 실행하고 `task`와 같은 출력과 종료 코드를 낸다.

[tests/unit/test_records.py](../../../tests/unit/test_records.py)가 시작, 덧붙이기와 자리표시 줄, 완료 이관과 상태, 보관, 취소, 되돌리기, `--json` 출력, 이슈·사건·사실·자율 실행 명령을 확인한다.

## 26. 세 에이전트의 팀 hook (M28-T7)

[팀 운영 설계 18.3절](Team.md#183-구현-m28-t7)을 구현한다. 판정은 20~22절의 함수 하나씩이고, 에이전트마다 다른 입력과 응답은 [src/projinit/team_events.py](../../../src/projinit/team_events.py)가, hook 사이에 기억할 것은 [src/projinit/team_state.py](../../../src/projinit/team_state.py)가 맡는다.

**입력과 응답**

- [run_team_hook](../../../src/projinit/team_events.py#run_team_hook): 팀 hook 셋이 함께 쓰는 바깥 틀이다. 인자(`--agent <이름>`, 프로젝트 루트)와 stdin의 JSON을 읽어 판정 함수에 넘긴다. 입력이나 설정을 읽지 못하면 통과시킨다. 종료 코드 0과 JSON만 받는 에이전트(Antigravity)에는 예상하지 못한 오류에서도 그 모양으로 답한다.
- [TeamCall](../../../src/projinit/team_events.py#TeamCall): 부른 에이전트, 프로젝트 루트, Claude Code의 이름으로 바꾼 입력, 받은 그대로의 입력.
- [patch_paths](../../../src/projinit/team_events.py#patch_paths): `apply_patch` 글에서 경로를 모두 뽑는다. [edited_paths](../../../src/projinit/run_checks.py#edited_paths)도 쓴다. 경로는 입력의 `cwd` 기준이다.
- [is_antigravity_subagent](../../../src/projinit/team_events.py#is_antigravity_subagent): `conversationId`가 `rootConversationId`와 다른지 본다.
- [let_through](../../../src/projinit/team_events.py#let_through), [hold_back](../../../src/projinit/team_events.py#hold_back), [hand_text](../../../src/projinit/team_events.py#hand_text): 통과, 막기, 맥락에 글 넣기를 에이전트의 응답으로 쓴다.
- Antigravity에서 판정하다 예상하지 못한 오류가 나면, 서브에이전트의 편집 도구는 막는다. 오류를 통과로 읽는 에이전트라서 범위 검사가 조용히 풀리기 때문이다. 리드와 다른 도구는 통과시킨다.

**기억하는 것**

- [is_member](../../../src/projinit/team_state.py#is_member): 켜진 팀의 작업자 칸이나 평가자가 부른 hook인지 돌려준다.
- [mark_working](../../../src/projinit/team_state.py#mark_working): 일하는 표시를 만들거나 시각을 새로 한다. 작업자의 표시에는 그때 바뀌어 있던 파일과 내용의 해시를 함께 적는다. 이어서 지시한 작업자에게는 시작 이벤트가 없으므로 도구를 쓰기 전(PreToolUse)마다 부른다. 끝나면 표시를 지우므로 이어서 일하면 바뀐 파일의 기준을 그때 새로 잡는다. 한 시간 넘게 그대로인 표시는 끝을 보지 못한 옛 일의 것이므로 역시 새로 만든다.
- [refresh_mark](../../../src/projinit/team_state.py#refresh_mark): 있는 표시의 시각만 새로 하고 없으면 만들지 않는다. PostToolUse(`team-board`)가 부른다. Claude Code는 보고를 전하는 도구(`SubagentHandback`) 안에서 SubagentStop을 돌리고, 그 뒤에 같은 도구의 PostToolUse를 돌린다. 여기서 표시를 만들면 끝난 작업자의 표시가 되살아나 리드의 Stop이 한 시간 동안 검사를 건너뛴다.
- [finish_working](../../../src/projinit/team_state.py#finish_working): 표시를 지우고, 아직 일하는 다른 작업자의 메모에 이 칸이 함께 일했다고 적는다.
- [outside_changes](../../../src/projinit/team_state.py#outside_changes): 표시를 만든 뒤에 바뀐 파일 가운데 자기 역할, 리드, 함께 일한 역할의 쓰는 곳에 들지 않는 것을 돌려준다. 함께 일하다 먼저 끝난 작업자의 파일도 뺀다. 빼지 않으면 남은 작업자가 남의 파일 때문에 돌려보내진다. 해시로 견주므로 시작하기 전에 사용자가 고친 파일은 다시 바뀌었을 때만 나온다. 저장소 안의 다른 저장소와 worktree는 보지 않는다. 리드가 팀 스펙을 고치면 ProjInit이 역할 정의와 hook 설정을 다시 만들므로, ProjInit이 만드는 내용 그대로인 관리 파일도 뺀다.
- [add_note](../../../src/projinit/team_state.py#add_note), [has_note](../../../src/projinit/team_state.py#has_note): 에이전트마다의 메모를 파일 하나씩으로 적고 읽는다. 함께 도는 hook이 서로의 메모를 덮어쓰지 않게 하기 위해서다. 다시 일을 시작하면 지운다. [SENT_BACK](../../../src/projinit/team_state.py#SENT_BACK)은 Antigravity의 보고를 형식 문제로 이미 돌려보냈다는 것, [REPORTED](../../../src/projinit/team_state.py#REPORTED)는 보고가 리드에게 갔다는 것이다. 보고한 뒤 깨어난 작업자에게는 이 메모가 남아 있어 보고를 다시 달라고 하지 않는다.
- [remember_conversation](../../../src/projinit/team_state.py#remember_conversation), [find_conversation](../../../src/projinit/team_state.py#find_conversation): Antigravity의 대화 ID마다 작업자 이름, 리드, 프로젝트 루트를 git 공통 폴더에 적고 찾는다. 한 번에 여럿을 띄웠는데 ID와 이름의 수가 다르면 짝을 알 수 없으므로 적지 않는다.

[tests/unit/test_team_agents.py](../../../tests/unit/test_team_agents.py)가 두 에이전트의 실제 입력 모양으로 범위, git 쓰기, 보고, 표시, 이름 찾기, 오류의 응답과, 에이전트마다의 파일과 hook, 갱신을 확인한다.
