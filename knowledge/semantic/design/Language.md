# 언어 선택 설계

이 문서는 프로젝트의 언어를 한국어와 영어 가운데 고르게 하는 방법을 정한다(M21). 템플릿, 도움말, 기록 형식의 낱말, 검사기 메시지를 언어별로 나눈다. 배경은 [v1.0 비전](../vision/VisionV1.md)의 결정 2다. 전체 문서 목록은 [문서 인덱스](../../index.md)에서 확인한다.

## 1. 목표와 하지 않을 것

- 영어로 초기화한 프로젝트는 처음부터 끝까지 영어다. 규칙 문서, skill, 도움말, 기록 형식의 낱말, 명령과 검사기의 메시지가 모두 영어다(E244).
- 한국어 프로젝트는 아무것도 바뀌지 않는다. 이미 있는 프로젝트는 설정을 고치지 않아도 한국어로 남는다.
- 두 언어의 규칙은 같은 규칙이다. 파일 이름, 절 번호, 규칙 ID, 빈 자리, 명령이 같고 글만 다르다.
- 하지 않을 것:
  - 만든 뒤에 언어를 바꾸는 것은 지원하지 않는다(E244). 쌓인 기록과 고친 규칙 문서를 자동으로 옮길 수 없다.
  - 한 프로젝트에서 두 언어를 섞어 읽지 않는다. 검사기는 그 프로젝트의 언어 낱말만 읽는다.
  - 세 번째 언어는 더하지 않는다. 다만 언어 하나를 더하는 일이 폴더 하나와 표 하나를 더하는 일이 되게 둔다.
  - 이 저장소 자신의 설계 문서와 기록은 옮기지 않는다. 이 저장소는 한국어 프로젝트다.
  - 사용자와 에이전트가 대화하는 언어는 정하지 않는다. 에이전트는 사용자가 쓰는 언어로 답하고, 문서와 기록은 프로젝트의 언어로 쓴다(5.3절).

## 2. 언어 설정

### 2.1 설정 키

- `projinit.toml`의 `[projinit]` 표에 `language`를 둔다. 값은 `"ko"`나 `"en"`이다.
- 키가 없으면 `"ko"`다. 그래서 이미 있는 프로젝트는 그대로 한국어다. `upgrade`는 이 키를 더하지 않는다.
- 그 밖의 값은 설정 오류다.
- `projinit init`은 언제나 이 키를 적는다.

### 2.2 초기화할 때 고르기

- `projinit init --language ko|en`으로 고른다.
- 주지 않으면 컴퓨터의 언어 설정을 따른다(E244). 한국어면 `ko`, 아니면 `en`이다. 읽는 차례는 이렇다.
  1. 환경 변수 `PROJINIT_LANGUAGE`(`ko`나 `en`). 테스트와 CI가 결과를 고정하려고 쓴다.
  2. 환경 변수 `LC_ALL`, `LC_MESSAGES`, `LANG` 가운데 처음으로 비어 있지 않은 것. `C`와 `POSIX`는 비어 있는 것으로 본다.
  3. macOS에서는 시스템 언어(`defaults read -g AppleLocale`). 터미널이 아닌 곳에서 띄운 셸에는 위의 변수가 없을 때가 많기 때문이다(E248). 읽지 못하면 다음으로 넘어간다.
  4. 운영 체제가 알려 주는 언어(Python `locale`).
  - 값이 `ko`나 `Korean`으로 시작하면 한국어이고, 다른 값이거나 알 수 없으면 영어다.
- `init`은 고른 언어를 출력에 한 줄로 알린다. 다른 언어를 원하면 지우고 `--language`로 다시 만들면 된다.
- `--refresh-common`과 `upgrade`는 언어를 고르지 않는다. 설정의 언어를 쓴다.

### 2.3 지금 언어

명령이 메시지와 낱말에 쓰는 언어는 이렇게 정한다.

- 프로젝트 설정을 읽은 명령은 그 프로젝트의 언어를 쓴다. 설정을 읽는 함수가 지금 언어를 그 값으로 바꾼다.
- 프로젝트 밖에서 부른 명령(`projinit --help`, 프로젝트가 아닌 곳의 `projinit help`, 초기화 전의 `init`)은 2.2절의 차례로 정한 언어를 쓴다.
- 지금 언어는 프로세스에 하나다. 한 프로세스는 한 프로젝트만 다루기 때문이다. 테스트는 `lang.use(<언어>)`로 바꾼다.

### 2.4 언어를 바꾸려 할 때

- 설정의 `language`를 손으로 바꾸면 규칙 문서가 그 언어의 템플릿과 달라지므로 템플릿 검사(`check_template`)가 실패한다. 메시지는 언어를 바꾸는 것을 지원하지 않는다는 것과 값을 되돌리라는 것을 알린다.
- 도움말의 처음 설정 주제에 언어를 적는다. 바꿀 수 없는 값이라고 적는다.

## 3. 폴더 구조

언어마다 폴더 하나다.

| 무엇 | 지금 | 바뀐 뒤 |
| --- | --- | --- |
| 초기화 템플릿 | `src/projinit/templates/**` | `src/projinit/templates/<언어>/**` |
| 도움말 | `src/projinit/help/ko/*.md` | `src/projinit/help/<언어>/*.md` (그대로) |
| 낱말 표와 메시지 표 | 코드 곳곳의 글자 | `src/projinit/lang/<언어>.py` |

- 템플릿 폴더 안의 구조와 파일 이름은 두 언어가 같다. 언어와 무관한 파일(`.githooks/.gitattributes` 같은 것)도 언어 폴더마다 둔다. 원본이 어디인지 헷갈리지 않게 하려는 것이다. 두 폴더의 그런 파일이 같은지는 테스트가 본다(6절).
- `template.py`의 `TEMPLATE_DIR`은 지금 언어의 폴더를 돌려주는 함수가 된다.
- 이 저장소의 `.projinit/base/`와 규칙 문서는 한국어 템플릿에서 나온다. 규칙 문서를 고칠 때 고치는 곳은 이제 네 곳이다: `knowledge/procedural/X.md`, `templates/ko/…`, `templates/en/…`, `.projinit/base/…`. 영어 쪽을 함께 고치지 않으면 6절의 테스트가 잡는다.

## 4. 낱말 표

검사기와 기록 명령이 읽고 쓰는 낱말을 **낱말**이라 한다. 작업 기록의 절 이름, 필드 이름, 사건 종류, 커밋 제목의 표시 같은 것이다. 사람에게 보이기만 하는 메시지와 다르게, 낱말은 문서에 남고 검사기가 다시 읽는다.

### 4.1 구조

- `src/projinit/lang/<언어>.py`가 낱말을 이름 붙인 값으로 둔다. 이름은 영어 식별자이고 두 언어가 같은 이름을 모두 가진다.
- 코드는 낱말을 글자로 적지 않고 이름으로 부른다. 예: `words().section_plan`, `words().in_progress`.
- 정규식에 들어가는 낱말은 표의 값으로 정규식을 만든다. 모듈을 불러올 때 한 번 만들어 두지 않고 지금 언어로 만든다.
- 같은 낱말을 여러 모듈이 저마다 적어 둔 것(작업 기록의 절 이름 여섯은 `records.py`와 `check_tasks.py`에 따로 있다)은 표의 한 곳으로 모은다.
- 한국어 표의 값은 지금 코드의 글자와 같다. 한 글자도 바꾸지 않는다.

### 4.2 영어 낱말

영어 낱말은 아래 표로 정한다. 표에 없는 낱말은 같은 방식으로 M21-T3이 정해 표(`lang/en.py`)에 적고, 영어 규칙 문서는 그 표의 낱말을 쓴다.

정하는 기준:
- 짧은 흔한 낱말을 쓴다. 필드 이름은 첫 글자만 대문자로 쓴다.
- 한 뜻에 낱말 하나를 쓴다. 한국어에서 같은 낱말이면 영어에서도 같은 낱말이다.
- 서로 다른 낱말은 한 문서 안에서 앞부분이 겹치지 않게 한다. 검사기가 줄의 앞부분으로 필드를 찾기 때문이다.

| 쓰는 곳 | 한국어 | 영어 |
| --- | --- | --- |
| 작업 기록의 절 | 계획, 진행 기록, 결정 사항, 변경 파일, 결과, 검증 | Plan, Progress, Decisions, Changed files, Result, Verification |
| 작업 기록의 필드 | 시작일, 완료일, 근거 문서, 참고 자료, 관련 이슈 | Started, Finished, Basis documents, References, Related issues |
| 빈 자리 | 없음, 아직 없음, 등록된 이슈 없음. | None, Not yet, No issues registered. |
| 로드맵과 이슈의 필드 | 의존, 쓰기 범위, 완료 조건, 등록일, 경량, 연결 작업, 취소 | Depends on, Write scope, Done when, Registered, Light, Linked task, Cancelled |
| 커밋 메시지 | `(진행 중)`, `규칙 후보:` | `(in progress)`, `Rule candidate:` |
| 표시 | `<!-- projinit: 보호 -->`, `- 포인터 확인: `, 선택 링크의 제목 `"선택"` | `<!-- projinit: protected -->`, `- Pointer check: `, `"optional"` |
| 사건 종류 | 사용자 요청, 사용자 결정, 맡김, 보고, 수락, 반려, 사용자에게 올림, 사용자에게 알림 | User request, User decision, Assigned, Report, Accepted, Rejected, Raised to user, Told user |
| 사건의 필드 | 날짜, 작업, 주체, 근거, 규칙, 반려 기준, 고칠 점 | Date, Task, Parties, Basis, Rule, Reject reason, To fix |
| 사건의 주체 | 사용자, 리드 | User, Lead |
| 반려 기준 | 보고 충돌, 지나치게 구체적, 지나치게 넓음, 결정 충돌, 근거 없음, 완료 조건 미달 | Report conflict, Too specific, Too broad, Decision conflict, No basis, Done-when unmet |
| 사실·결정 목록 | 결정, 사실, 선호, 상태, 유효, 대체됨 | Decision, Fact, Preference, State, Valid, Replaced |
| 검토 대기 목록 | 잠정 결정, 다른 선택지, 미룬 이유, 멈춤, 검토, 승인, 변경 | Provisional decision, Alternatives, Why deferred, Stopped, Review, Approved, Changed |
| 자율 실행 기록 | 지금 실행, 지난 실행, 범위, 진행, 멈춘 이유, 마침 | Current run, Past runs, Scope, Running, Stop reason, Finished |
| blackboard | 맡긴 일, 공유 요약, 목표, 참고, 평가, 간단 | Assignments, Shared summary, Goal, Notes, Evaluation, light |
| 작업자의 보고 | 보고, 바꾼 파일, 검사, 막힌 점, 완료, 막힘 | Report, Changed files, Checks, Blockers, Done, Blocked |
| 평가자의 평가 | 평가, 작업자, 판정, 확인한 것, 올릴 결정, 수락 권고, 반려 권고, 자동 반려 | Evaluation, Worker, Verdict, Checked, Decisions to raise, Accept, Reject, Auto reject |
| 기록 조각 | 진행, 완료 | Running, Done |

- 명령의 인자도 낱말이다. 영어 프로젝트에서는 `event add "User decision" …`, `fact add Decision …`처럼 쓴다. 대소문자는 가리지 않고 받고, 표의 모양으로 적는다.
- 작업 ID(`M1-T2`, `I3`), 사건·사실 ID(`E1`, `S1`), 규칙 후보 ID(`R1`), 상태 표시(`[ ]`, `[~]`, `[x]`)는 언어와 무관하다.
- 파일 이름(`Roadmap.md`, `Ongoing.md`, `Events-M1.md`)은 이미 영어이고 두 언어가 같다.

### 4.3 코드가 만드는 문서

템플릿 없이 코드가 머리말을 쓰는 문서가 있다: 사건 기록, 사실·결정 목록, 검토 대기 목록, 자율 실행 기록, 완료 보관 문서, 기록 조각, 개선 보고 초안, 갱신 질문. 이 머리말과 그 안의 링크 앵커(`TaskRule.md#610-사건-기록` 같은 것)도 낱말 표에 둔다. 앵커가 그 언어의 규칙 문서에 실제로 있는지는 테스트가 본다(6절).

### 4.4 한국어에만 있는 처리

- 기억 검색의 조사 떼기(`memory.korean_stem`)는 그대로 둔다. 한글이 없는 낱말에는 아무 일도 하지 않으므로 영어 프로젝트에 해가 없다.
- ID 뒤에 한국어 조사가 붙어도 찾게 한 ASCII 낱말 경계도 그대로 둔다. 영어에서도 맞게 동작한다.

## 5. 메시지와 글

### 5.1 메시지 표

사람에게 보이기만 하는 글(오류, 알림, 검사기의 문제 설명, hook의 안내, `--help`의 설명)을 **메시지**라 한다.

- 메시지는 한국어 글을 열쇠로 쓴다. 코드는 `t("{id}: 기록 조각이 이미 있음", id=work_id)`처럼 한국어 글과 값을 넘긴다. 값이 들어갈 자리는 `{이름}`으로 적는다.
- 한국어일 때 `t`는 그 글에 값을 넣어 돌려준다. 영어일 때는 `lang/en.py`의 메시지 표에서 같은 열쇠의 영어 글을 찾아 값을 넣는다.
- 이렇게 하는 이유: 메시지가 1,500줄쯤 된다. 메시지마다 이름을 지으면 코드에서 무슨 말인지 보이지 않고 이름을 짓는 일도 크다. 한국어 글을 열쇠로 쓰면 코드가 지금처럼 읽히고 바꾸는 양이 가장 적다.
- 영어 표에 없는 열쇠는 테스트가 잡는다(6절). 실행 중에 없는 열쇠를 만나면 한국어 글을 그대로 보인다. 메시지 하나가 빠졌다고 명령이 죽으면 안 되기 때문이다.
- f-string은 `t`의 열쇠로 쓰지 않는다. 열쇠가 실행할 때마다 달라지기 때문이다. 테스트가 `t`의 첫 인자가 글자 그대로인지 본다.
- 메시지 안에서 낱말을 말할 때(예: "커밋 제목에 `(진행 중)`을 붙인다")는 낱말 표의 값을 값으로 넣는다.
- 규칙 문서의 절을 가리키는 메시지(예: "작업 관리 규칙 4.9절")는 문서 이름과 절 번호로 가리킨다. 절 번호는 두 언어가 같다.

### 5.2 신호의 열쇠

신호의 열쇠(`signals.normalize`)는 검사기 메시지에서 만든다. 언어가 다르면 열쇠가 다르다. 신호 파일은 그 프로젝트의 git 폴더 안에만 있고 프로젝트의 언어는 바뀌지 않으므로 문제가 없다. 개선 보고의 열쇠도 같다. ProjInit 저장소가 받은 보고를 분류할 때 두 언어의 같은 문제를 사람이 묶는다.

### 5.3 영어 규칙 문서를 쓰는 기준

- 영어 규칙 문서는 한국어 규칙 문서와 같은 규칙을 말한다. 절 번호와 절의 차례, 표의 행 수, 코드 블록의 명령, 빈 자리, 보호 표시가 같다.
- 글은 낱말마다 옮기지 않고 영어로 자연스럽게 쓴다. 쉬운 낱말과 짧은 문장을 쓴다.
- 문서 작업 규칙의 글쓰기 규칙처럼 한국어에만 맞는 내용(한국어 낱말 고르기의 예 같은 것)은 같은 절에 영어에 맞는 내용으로 쓴다. 절을 빼거나 더하지 않는다.
- 문서와 기록은 프로젝트의 언어로 쓰고 사용자에게는 사용자가 쓰는 언어로 답한다는 문장을 문서 작업 규칙에 한 줄 더한다. 두 언어 모두에 더한다.
- 크기 예산(`RULE_DOCS_BUDGET`)은 언어마다 따로 둔다. 영어의 예산은 M21-T5가 다 쓴 크기에 맞춰 정한다.

### 5.4 도움말과 README

- 도움말은 `help/en/*.md`를 더한다. 주제 열쇠는 같다. 명령 요약(`help.COMMANDS`)과 도움말이 없어도 되는 이유(`UNGUIDED`)는 메시지 표로 옮긴다.
- 프로젝트 안에서는 그 프로젝트의 언어로 도움말을 보인다.
- 이 저장소의 `README.md`는 영어이고 한국어는 `README.ko.md`다(E244). 두 파일은 맨 위에서 서로를 링크한다.
- README의 도움말 구역은 언어마다 그 언어의 원본에서 만든다. `python -m projinit.help --readme README.md --language en`, `--readme README.ko.md --language ko`. 테스트가 둘 다 본다.
- 플러그인의 skill은 영어로 쓰고, 사용자가 쓰는 언어로 답하라고 적는다. 플러그인은 프로젝트 밖에 깔리므로 프로젝트의 언어를 알 수 없기 때문이다.

### 5.5 템플릿 저장소

- 한국어는 `qazcdesnu/projinit-template`, 영어는 `qazcdesnu/projinit-template-en`이다(E244).
- `.github/template.sh <버전> <ProjInit 폴더> <언어>`가 그 언어로 초기화하고 `.github/template/README.<언어>.md`를 README로 넣는다.
- [릴리스 절차](Package.md#11-릴리스-절차)의 템플릿 저장소 단계를 두 저장소로 고친다.

## 6. 두 언어가 어긋나지 않게 하는 검사

이 저장소의 단위 테스트로 둔다. 프로젝트에는 깔지 않는다.

| 보는 것 | 어긋나면 |
| --- | --- |
| 두 템플릿 폴더의 파일 목록이 같다 | 한쪽에만 있는 파일 |
| 규칙 문서마다 제목의 수준과 절 번호의 차례가 같다 | 한쪽에만 있는 절, 차례가 다른 절 |
| 규칙 문서마다 빈 자리, 코드 블록, 보호 표시의 수가 같다 | 한쪽에서 빠진 명령이나 표시 |
| 규칙 문서와 skill의 표가 행 수가 같다 | 한쪽에서 빠진 행 |
| 언어와 무관한 파일이 두 폴더에서 같다 | 한쪽만 고친 hook이나 워크플로 |
| 두 낱말 표가 같은 이름을 가진다. 한 표 안에서 한 문서에 함께 쓰이는 낱말이 겹치지 않는다 | 빠진 낱말, 헷갈리는 낱말 |
| 코드의 모든 `t` 열쇠가 영어 메시지 표에 있고 값의 이름이 같다. 표에 쓰이지 않는 열쇠가 없다 | 옮기지 않은 메시지, 남은 메시지 |
| 낱말 표의 앵커가 그 언어의 규칙 문서에 있다 | 깨진 링크를 쓰는 기록 명령 |
| 영어 템플릿과 영어 도움말, 영어 표에 한글이 없다 | 옮기다 남은 한국어 |
| 두 언어의 도움말 주제 파일이 같다. 영어 도움말도 [빠진 도움말 검사](Guide.md#7-빠진-도움말-검사)를 통과한다 | 한쪽에만 있는 주제 |
| 영어로 초기화한 빈 프로젝트가 `projinit check`를 통과한다 | 영어 템플릿이 규칙을 어김 |

시나리오 테스트는 주요 흐름(작업 시작과 완료, 사건, 사실, 커밋 검사, 팀의 보고와 평가)을 영어 프로젝트로도 한 번씩 돌린다. 모든 테스트를 두 언어로 돌리지는 않는다. 낱말을 표에서 읽는 구조가 같으므로 흐름마다 한 번이면 된다.

테스트는 언어를 고정한다. `tests/__init__.py`가 `PROJINIT_LANGUAGE=ko`를 둔다. 그러지 않으면 CI의 언어 설정에 따라 결과가 달라진다. 영어를 보는 테스트는 언어를 직접 준다.

## 7. 기존 프로젝트와 갱신

- 이미 있는 프로젝트는 `language` 키가 없으므로 한국어다. `upgrade`는 `templates/ko/`에서 읽는다. 기준본(`.projinit/base/`)의 경로는 그대로다. 폴더가 바뀐 것은 패키지 안뿐이다.
- 이전 목록(`migrations.py`)에 더할 것은 없다.
- 영어 프로젝트는 0.15.0부터 만들 수 있다. 그보다 앞선 이전 단계는 영어 프로젝트에 적용되지 않는다.

## 8. 작업 나누기

| 작업 | 하는 일 | 맡는 역할 |
| --- | --- | --- |
| M21-T2 | 언어 설정(2절), 언어별 폴더로 한국어 템플릿 옮기기(3절), `lang` 모듈의 뼈대, 테스트의 언어 고정 | core |
| M21-T3 | 낱말 표(4절): 검사기와 기록 명령이 낱말을 표에서 읽게 하고 한국어·영어 낱말을 채운다 | core |
| M21-T4 | 메시지 표(5.1절): 메시지를 `t`로 감싸고 영어 메시지를 채운다 | core |
| M21-T5 | 영어 규칙 문서, skill, 팀 파일, 처음 문서(5.3절) | english |
| M21-T6 | 영어 도움말, 영어 README와 한국어 README 나누기, 플러그인 skill, 템플릿 저장소 도구(5.4절, 5.5절) | english, 리드 |
| M21-T7 | 영어로 초기화한 프로젝트를 실제 에이전트로 확인하고 릴리스 | replay, 리드 |

- M21-T3이 영어 낱말 표를 끝내야 M21-T5가 시작한다. 영어 규칙 문서가 그 낱말을 쓰기 때문이다.
- M21-T4와 M21-T5는 쓰는 곳이 겹치지 않으므로 함께 한다.
- 6절의 검사는 그 검사가 보는 것을 만드는 작업이 함께 만든다.

## 9. 구현

M21-T2가 만든 것이다. 낱말 표의 낱말은 M21-T3이, 영어 메시지는 M21-T4가 채운다.

### 9.1 언어 패키지

[src/projinit/lang/](../../../src/projinit/lang/__init__.py)가 지금 언어와 두 표를 가진다. 다른 `projinit` 모듈을 불러오지 않으므로 어느 모듈에서든 쓴다.

- [LANGUAGES](../../../src/projinit/lang/__init__.py#LANGUAGES): 지원하는 언어 `("ko", "en")`. [DEFAULT](../../../src/projinit/lang/__init__.py#DEFAULT)는 설정에 키가 없을 때의 언어 `ko`다. [NAMES](../../../src/projinit/lang/__init__.py#NAMES)는 언어를 사람에게 보일 때의 이름이다(`한국어`, `English`). [ENV](../../../src/projinit/lang/__init__.py#ENV)는 환경 변수의 이름 `PROJINIT_LANGUAGE`다.
- [detect](../../../src/projinit/lang/__init__.py#detect): 2.2절의 차례로 컴퓨터의 언어를 고른다. 환경과 운영 체제의 값을 읽는 함수를 인자로 받을 수 있어 테스트가 값을 준다. 주지 않으면 `os.environ`과 `locale.getlocale()`을 읽는다. `PROJINIT_LANGUAGE`가 `ko`도 `en`도 아니면 없는 것으로 본다. `C.UTF-8`처럼 `.` 앞이 `C`나 `POSIX`인 값도 비어 있는 것으로 본다. 값이 `ko` 뒤에 글자가 아닌 것이 오거나 끝나면(`ko`, `ko_KR.UTF-8`), 또는 `Korean`으로 시작하면 한국어다. 대소문자는 가리지 않는다. `kok_IN`처럼 `ko`로 시작하는 다른 언어는 영어로 본다.
- [use](../../../src/projinit/lang/__init__.py#use): 지금 언어를 바꾼다. `None`을 주면 정한 언어를 지워 다시 컴퓨터의 언어를 따른다. 모르는 언어면 `ValueError`다.
- [current](../../../src/projinit/lang/__init__.py#current): 지금 언어. `use`로 정한 언어가 없으면 부를 때마다 `detect`의 값이다.
- [using](../../../src/projinit/lang/__init__.py#using): `with` 블록 안에서만 언어를 바꾸고 나올 때 앞의 것으로 되돌린다.
- [words](../../../src/projinit/lang/__init__.py#words): 지금 언어의 낱말 표. 표의 모양은 [Words](../../../src/projinit/lang/table.py#Words)([src/projinit/lang/table.py](../../../src/projinit/lang/table.py))이고 지금은 낱말이 없다.
- [t](../../../src/projinit/lang/__init__.py#t): 메시지 하나를 지금 언어로 돌려준다(5.1절). 지금 언어의 메시지 표에서 열쇠를 찾고, 없으면 열쇠인 한국어 글을 쓴다. 값은 `str.format`으로 넣는다.
- [src/projinit/lang/ko.py](../../../src/projinit/lang/ko.py), [src/projinit/lang/en.py](../../../src/projinit/lang/en.py): 언어마다의 낱말 표 [ko.WORDS](../../../src/projinit/lang/ko.py#WORDS), [en.WORDS](../../../src/projinit/lang/en.py#WORDS)와 메시지 표 [ko.MESSAGES](../../../src/projinit/lang/ko.py#MESSAGES), [en.MESSAGES](../../../src/projinit/lang/en.py#MESSAGES). 한국어 메시지 표는 늘 비어 있다. 한국어 글이 열쇠이기 때문이다.

### 9.2 설정과 지금 언어

- [Config](../../../src/projinit/config.py#Config)의 `language` 필드가 `[projinit] language`다. 기본은 `ko`다. [load_config](../../../src/projinit/config.py#load_config)가 값을 확인해 `ko`도 `en`도 아니면 "모르는 언어" 설정 오류를 낸다.
- `load_config`는 설정 파일을 읽었으면 그 언어로 `use`를 부른다(2.3절). 설정 파일이 없는 폴더에서는 부르지 않으므로 지금 언어가 그대로다. 설정 오류가 나도 부르지 않는다.

### 9.3 언어별 템플릿 폴더

- [TEMPLATES_ROOT](../../../src/projinit/template.py#TEMPLATES_ROOT): 언어 폴더들이 든 `src/projinit/templates/`. 그 안에는 언어 폴더만 둔다.
- [template_dir](../../../src/projinit/template.py#template_dir): 언어의 템플릿 폴더 `templates/<언어>/`. 언어를 주지 않으면 지금 언어다. `TEMPLATE_DIR` 상수를 대신한다. `render`가 이 폴더에서 읽으므로 갱신과 템플릿 검사도 프로젝트의 언어를 따른다.
- 한국어 템플릿은 `src/projinit/templates/ko/`에 있다. 영어 폴더는 M21-T5가 만든다.
- [help_dir](../../../src/projinit/help.py#help_dir): 지금 언어의 도움말 폴더 `help/<언어>/`. `help.LANGUAGE` 상수를 대신한다. 그 언어의 폴더가 없으면 한국어 폴더를 돌려준다. 영어 도움말(M21-T6)이 들어오기 전에 영어 컴퓨터에서 `projinit help`가 죽지 않게 하려는 것이다.

### 9.4 초기화

- [init_project](../../../src/projinit/init.py#init_project)가 `language` 인자를 받는다. 주지 않으면 `detect`의 값이다. 그 언어의 템플릿 폴더가 없으면 아무것도 쓰기 전에 `InitError`를 낸다. 메시지는 언어의 이름과 없는 폴더(`templates/<언어>`)를 알린다. 폴더가 있으면 `use`로 지금 언어를 바꾸고 만든다.
- 설정 템플릿(`templates/<언어>/projinit.toml`)에 빈 자리 `language`가 있고 `init_project`가 고른 언어를 넣는다. 그래서 `init`은 언제나 `language`를 적는다.
- `projinit init --language ko|en`. 주지 않으면 `detect`의 값이다. 만든 뒤 [LANGUAGE_NOTE](../../../src/projinit/init.py#LANGUAGE_NOTE)의 글로 고른 언어와 바꾸는 방법을 한 줄로 알린다. `--refresh-common`과 함께 주면 오류다.

### 9.5 템플릿 검사

[check_common_files](../../../src/projinit/check_template.py#check_common_files)가 2.4절을 구현한다. 두 경우 모두 `projinit.toml`의 문제 한 건만 내고 파일마다의 문제는 내지 않는다. 메시지는 언어를 바꾸는 것을 지원하지 않는다는 것과 `language`를 되돌리라는 것을 알린다.

- 설정의 언어의 템플릿 폴더가 없다.
- 공통 파일이 템플릿과 다른데, 그 파일이나 기준본이 다른 언어의 템플릿으로 만든 것과 같다.

### 9.6 테스트

- [tests/__init__.py](../../../tests/__init__.py)가 `PROJINIT_LANGUAGE=ko`를 둔다. 테스트가 띄우는 하위 프로세스도 이 값을 물려받는다.
- `tests/support.py`의 `RepoTestCase`는 테스트마다 앞뒤로 `use(None)`을 불러, 한 테스트가 읽은 설정의 언어가 다음 테스트에 남지 않게 한다.
- [tests/unit/test_lang.py](../../../tests/unit/test_lang.py)가 2절, 3절, 이 절을 본다. 영어 템플릿이 필요한 테스트는 한국어 폴더를 베껴 규칙 문서 하나만 고친 임시 폴더를 `TEMPLATES_ROOT`로 준다.
- 설정 키 `projinit.language`는 도움말이 없어도 되는 키(`help.UNGUIDED`)에 넣었다. 도움말의 처음 설정 주제에 언어를 적는 일(2.4절)은 영어 도움말과 함께 M21-T6이 한다.
