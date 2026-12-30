# 처음 쓰는 경험과 도움말 설계

이 문서는 설정을 처음에 안내하고, 안내를 도움말 한 벌에 모으고, 터미널 없이도 시작하게 하는 방법을 정한다(M20). 배경은 [v1.0 비전 5.9절](../vision/VisionV1.md#59-처음-쓰는-경험과-도움말)에 있다. 전체 문서 목록은 [문서 인덱스](../../index.md)에서 확인한다.

## 1. 목표와 하지 않을 것

- 설정과 명령의 안내를 한 벌만 둔다. `projinit --help`, `projinit help <주제>`, `guide` skill, 플러그인의 안내 skill, README의 표가 모두 그 한 벌에서 나온다.
- README를 읽지 않아도 첫 안내와 도움말만으로 초기화부터 첫 작업 PR까지 갈 수 있게 한다.
- 터미널이 없는 사람도 Claude Code 웹에서 시작할 수 있게 한다.
- 하지 않을 것:
  - 명령 이름을 바꾸지 않는다. hook이 부르는 명령도 이름을 그대로 두고 도움말에서만 나눈다(3.2절).
  - 도움말을 프로젝트에 복사하지 않는다. 복사하면 갱신할 파일이 늘고 원본과 어긋난다. 프로젝트는 실행 명령으로 패키지 안의 원본을 읽는다.
  - 영어 도움말은 만들지 않는다. 언어 선택은 M21이다. 다만 주제 열쇠와 파일 구조는 언어를 더할 수 있게 둔다(2.1절).
  - 검사기마다의 메시지를 모두 다시 쓰지 않는다. 막혔을 때의 안내는 일괄 실행의 끝 줄과 검사 주제로 한다(6절).

## 2. 도움말 원본

### 2.1 위치와 주제

원본은 패키지 안의 `src/projinit/help/ko/<열쇠>.md`다. 주제마다 파일 하나다. `ko`는 언어 폴더다. 다른 언어는 옆 폴더에 둔다([언어 선택 설계 5.4절](Language.md#54-도움말과-readme)).

| 열쇠 | 제목 | 담는 것 |
| --- | --- | --- |
| `start` | 시작 | 초기화, 첫 작업(`/start`), 웹에서 시작, 초기화가 만드는 것 |
| `setup` | 설정 안내 | 첫 마일스톤 전에 묻는 설정의 표와 묻는 절차(5절) |
| `workflow` | 작업 방식 | PR 단위, 질문 시점, 자율 실행, 갱신 PR |
| `materials` | 자료 폴더 | `reference/`, `legacy/`, `private/`, 데이터 폴더, 비밀값의 자리 |
| `team` | 팀 | 리드·작업자·평가자, 비용, 역할과 칸 |
| `agents` | 지원 에이전트 | Claude Code와 Codex, 켜고 끄기 |
| `upgrade` | 갱신 | 새 버전으로 올리기, 사용자 수정 지키기 |
| `feedback` | 개선 보고 | 모드, 초안, 거르기, 보내기 |
| `rules` | 규칙 바꾸기 | 규칙 후보, 검토 대기 목록(`/review`), 규칙 변경 관문 |
| `memory` | 기억 | 사실·결정 목록, 사건 기록, 지난 결정 찾기 |
| `checks` | 검사 | 검사가 도는 때, 검사기마다 무엇을 보고 어떻게 고치는지 |
| `terms` | 용어 | 마일스톤, 태스크, PR, hook, skill 같은 낱말을 한 줄씩 |

- 열쇠는 영어 소문자다. 언어가 바뀌어도 `projinit help team`은 같다.
- 비전의 주제 아홉에 `setup`, `agents`, `rules`를 더했다. 설정 안내의 표에 있는 설정마다 주제가 있어야 "나중에 바꾸려면"이 가리킬 곳이 생기기 때문이다.

### 2.2 주제 파일의 형식

```markdown
# 팀

에이전트 여럿이 나눠 일하고 평가자가 검토한다. 비용이 약 2배다.

## 언제 쓰나
…
## 기본값
…
## 바꾸는 법
- 명령: `<projinit> team on`
- 말로: "팀으로 일하자"
## 더 알기
…
```

- 첫 줄은 `# <제목>`이고, 그다음 문단 하나가 한 줄 설명이다. 주제 목록과 설정 안내의 표가 이 문단을 쓴다.
- `setup`과 `terms`를 뺀 주제는 `## 언제 쓰나`, `## 기본값`, `## 바꾸는 법`을 차례로 둔다. `## 바꾸는 법`에는 `- 명령:`과 `- 말로:` 줄이 하나 이상씩 있다. 바꿀 것이 없는 주제(`memory`, `checks`)는 `## 기본값`과 `## 바꾸는 법` 대신 `## 쓰는 법`을 둔다. `## 더 알기`는 선택이다.
- `terms`는 `- **낱말**: 풀이` 줄의 목록이다.
- `checks`의 `## 검사기` 절은 검사기마다 `### <검사기 이름>` 아래에 무엇을 보는지와 고치는 법을 둔다.
- 실행 명령은 `<projinit>`으로 적는다. 보여 줄 때 프로젝트 안이면 그 프로젝트의 실행 명령(`[projinit] command`)으로, 밖이면 `projinit`으로 바꾼다.
- 마일스톤, PR, hook 같은 낱말은 주제에서 처음 쓸 때 괄호로 한 줄 풀거나 `terms`에 있는 낱말만 쓴다.

### 2.3 주제와 명령·설정의 연결

어느 주제가 어느 명령과 설정을 안내하는지는 코드의 표 하나가 가진다(8.1절의 `TOPICS`와 `COMMANDS`). 주제 파일에 적지 않는 까닭은 검사가 코드의 명령 표(`cli.py`)와 설정 표(`config.py`)와 바로 견줄 수 있어야 하기 때문이다.

- 주제: 열쇠, 그 주제가 안내하는 설정 키(`workflow.pr_unit`처럼 표와 키).
- 명령: 이름, 종류, 한 줄 설명, 주제 열쇠. 종류는 3.2절의 셋이다.

## 3. 명령

### 3.1 `projinit help`

- `projinit help`: 주제 목록을 열쇠, 제목, 한 줄 설명으로 보여 준다. 끝에 "`<projinit> help <주제>`로 자세히, `<projinit> status`로 지금 설정"을 적는다.
- `projinit help <주제>`: 그 주제의 글을 보여 준다. 프로젝트 안이면 끝에 `지금 값` 절을 더해 그 주제의 설정 키마다 지금 값을 보인다. 설정 파일이 없거나 읽지 못하면 그 절을 빼고 글만 보인다.
- `projinit help <명령>`: 주제 열쇠가 아니고 명령 이름이면 그 명령의 주제를 보여 준다.
- 모르는 이름이면 주제 목록을 표준 오류에 적고 종료 코드 1이다.
- `--root <폴더>`를 받는다. 출력은 마크다운 그대로다. 에이전트와 사람이 함께 읽기 때문이다.

### 3.2 `projinit --help`와 명령의 종류

| 종류 | 뜻 | 보이는 법 |
| --- | --- | --- |
| 사람 | 사람이 직접 치거나 에이전트에게 말로 시키는 명령 | 이름과 한 줄 설명을 한 줄씩, 맨 앞에 |
| 기록 | 에이전트가 작업 기록을 쓰는 명령 | "에이전트가 쓰는 명령" 아래에 이름과 한 줄 설명 |
| hook | hook과 CI가 부르는 명령 | "hook과 CI가 부르는 명령" 아래에 이름만 한 줄로 |

| 종류 | 명령 |
| --- | --- |
| 사람 | `init`, `upgrade`, `help`, `status`, `workflow`, `team`, `check`, `memory`, `rules`, `feedback`, `tasks`, `trace` |
| 기록 | `task`, `issue`, `event`, `fact`, `run`, `handoff`, `worktree` |
| hook | `commit-msg`, `commits`, `pr-order`, `context`, `team-board`, `team-guard`, `team-report` |

- `projinit --help`와 인자 없는 `projinit`은 위 순서로 한국어로 보여 주고 끝에 `projinit help`를 안내한다. argparse의 자동 목록은 쓰지 않는다.
- 모르는 명령이면 "모르는 명령"과 사람 명령 목록을 표준 오류에 적고 종료 코드 2다(지금과 같은 코드).
- 하위 명령 자신의 `--help`(`projinit team --help`)는 그대로 argparse가 만든다. 설명이 영어인 것은 M21에서 메시지를 언어별로 나눌 때 함께 옮긴다.

### 3.3 `projinit status`

지금 설정과 할 일을 한 화면에 보여 준다. 줄마다 끝에 그 줄의 도움말 주제를 적는다.

| 줄 | 보이는 것 | 읽는 곳 |
| --- | --- | --- |
| 버전 | 프로젝트의 ProjInit 버전, 새 버전 여부 | 설정의 `projinit.version`, 3.4절 |
| 에이전트 | 켠 에이전트 | `projinit.agents` |
| 지금 에이전트 | 이 명령을 돌린 에이전트, 목록에 없으면 경고와 더하는 명령 | 환경 변수([에이전트 지원 설계 8.7절](Agents.md#87-목록에-없는-에이전트-알리기-i78)) |
| 작업 방식 | PR 단위, 질문 시점, 갱신 PR | `[workflow]` |
| 팀 | 켬/끔, 역할 수와 칸 수 | `[team]` |
| 자료 폴더 | 폴더마다 자료 수 | 자료 폴더 |
| 개선 보고 | 모드, 보내지 않은 초안 수 | `[feedback]`, 초안 폴더 |
| 검토 대기 | 남은 항목 수 | 검토 대기 목록 |
| 진행 중 | 진행 중인 작업의 ID와 제목, 자율 실행 중인지 | 진행 중 기록 |

- `--json`이면 같은 값을 기계가 읽는 형식으로 낸다. `--root <폴더>`를 받는다.
- 초기화하지 않은 폴더면 그렇다고 알리고 `projinit help start`를 안내하며 종료 코드 1이다.
- 읽지 못한 줄은 "확인하지 못함"으로 두고 나머지를 보인다. 상태 보기는 무엇도 쓰지 않는다.

### 3.4 새 버전 여부

- `git ls-remote --tags <ProjInit 저장소>`로 가장 높은 `v<x.y.z>` 태그를 읽어 프로젝트의 버전과 견준다. 프로젝트의 것은 아무것도 보내지 않는다.
- 3초 안에 답이 없거나 실패하면 "새 버전 확인하지 못함"이다. `--offline`이면 묻지 않는다(갱신 PR 진단도 묻지 않는다).
- 결과를 저장하지 않는다. 상태 보기를 부를 때만 묻는다.

## 4. `guide` skill

Claude Code의 `/guide`, Codex의 `$guide`다. 이름이 `help`가 아닌 것은 Claude Code에 이미 `/help`가 있어서다(E213).

- 사용자가 ProjInit의 사용법이나 설정을 묻거나, "지금 설정 보여 줘", "설정 안내 다시 보여 줘"라고 하거나, skill을 직접 부를 때 쓴다.
- 절차:
  1. 주제 없이 불렸으면 `<projinit> help`와 `<projinit> status`를 실행해 주제 목록과 지금 상태를 짧게 보인다.
  2. 물은 것이 주제나 명령에 맞으면 `<projinit> help <주제>`를 실행해 그 글로 답한다. 글에 없는 것은 지어내지 않고 없다고 한다.
  3. "설정 안내"면 5절의 절차를 한다.
  4. 설정을 바꿔 달라고 하면 그 주제의 `## 바꾸는 법`에 있는 명령으로 바꾼다. 설정 파일을 직접 고치지 않는다.
- 플러그인의 `projinit-help` skill도 같은 원본을 쓴다. 프로젝트 밖에서도 돌아야 하므로 `uvx --from <ProjInit 저장소> projinit help <주제>`를 실행한다. 손으로 쓴 표는 지운다.

## 5. 첫 마일스톤 전의 설정 안내

### 5.1 때

- 첫 작업(`M0-T1`)에서 로드맵에 첫 마일스톤을 적은 뒤, `M0-T1`을 완료 처리하기 전이다. 그래서 고른 설정이 첫 커밋에 들어간다. 작업 관리 규칙 4.8절에 단계 하나로 넣는다.
- 그 뒤에는 사용자가 요청할 때만 한다("설정 안내 다시 보여 줘", `/guide`). 이미 쓰던 프로젝트도 갱신한 뒤 이 말로 한 번 볼 수 있다. 안내를 봤는지는 저장하지 않는다.

### 5.2 절차

에이전트가 `<projinit> help setup`을 실행해 표와 절차를 읽고 따른다.

1. 표를 보인다. 열은 설정, 쉬운 설명, 기본, 지금 값이다. 표의 줄은 비전 5.9.1절의 여덟 줄과 언어(M21) 한 줄이다. 언어는 초기화할 때 정해지므로 알리기만 한다([언어 선택 설계 2.4절](Language.md#24-언어를-바꾸려-할-때)).
2. **한 가지만** 묻는다: 모두 기본으로 둘지, 골라서 볼지. 고르겠다고 하면 볼 설정을 고르게 한다(여럿 고르기).
3. 고른 설정만 한 번에 하나씩 묻는다. 설정마다 쉬운 설명, 고를 수 있는 값, 권장을 보인다.
4. 답을 명령으로 적용한다.

   | 설정 | 적용 |
   | --- | --- |
   | 작업 방식 | `<projinit> workflow --pr-unit <값> --questions <값>` |
   | 팀 | `<projinit> team on` 뒤 `team-setup` skill |
   | 개선 보고 | `<projinit> feedback --mode <값>` |
   | 지원 에이전트 | `<projinit> init --refresh-common --agent claude --agent codex` |
   | 자료 폴더 | 넣을 자료가 있으면 어느 폴더에 넣는지 알리고, 넣은 뒤 [자료 폴더 규칙](../../procedural/MaterialRule.md)대로 읽고 목록 문서에 올린다 |
   | 갱신 | 묻지 않고 알리기만 한다 |
   | 언어 | 묻지 않고 알리기만 한다 |

5. 끝에 고른 값과, 설정마다 "나중에 바꾸려면"을 명령과 말 두 방법으로 보인다. 이 글은 주제의 `## 바꾸는 법`에서 온다.
6. 사건 기록에 `사용자 결정` 사건 하나로 고른 값을 적는다. 모두 기본이면 "설정 안내: 모두 기본"이다.

- `init --refresh-common --agent <이름>…`는 설정의 `projinit.agents`를 그 값으로 바꾸고 공통 파일을 다시 만든다(M20-T4). [set_agents](../../../src/projinit/init.py#set_agents)가 `[projinit]` 표의 `agents` 줄만 고친다. 새로 고른 에이전트의 파일은 다시 만들 때 더해진다. 팀을 켠 채로 Claude Code를 빼거나 `--dry-run`과 함께 쓰면 아무것도 쓰지 않고 종료 코드 1이다.
- 자율 실행 중이거나 질문 시점이 `batch`여도 첫 작업의 이 질문은 미루지 않는다. 첫 작업은 사용자와 함께 하는 일이기 때문이다.

## 6. 막혔을 때의 안내

- 일괄 실행(`projinit check`와 hook)이 실패로 끝나면 지금도 검사기마다 고치는 법 한 줄과 Claude에게 맡기는 말("검사 실패를 고쳐 줘")을 보인다. 여기에 `<projinit> help checks`에서 검사기마다의 설명을 볼 수 있다는 한 줄을 더한다.
- `checks` 주제의 `## 검사기` 절이 검사기마다 무엇을 보고 어떻게 고치는지를 담는다. 일괄 실행이 돌리는 검사기는 모두 이 절에 있어야 한다(7절).
- 검사기마다의 문장은 지금 것을 둔다.

## 7. 빠진 도움말 검사

도움말이 빠지는 것은 ProjInit에 기능을 더할 때다. 그래서 이 저장소의 단위 테스트(`tests/unit/test_help.py`)가 검사하고, 프로젝트의 검사기로는 두지 않는다.

1. 명령 표(`cli.py`의 하위 명령)의 이름마다 `COMMANDS`에 줄이 있고, 그 반대도 같다.
2. 종류가 사람인 명령마다 한 줄 설명과 주제가 있고, 그 주제 파일이 있다.
3. 설정 표의 키마다 그것을 안내하는 주제가 있다. 키 목록은 테스트가 손으로 적지 않고 설정을 읽는 코드의 [settings_keys](../../../src/projinit/config.py#settings_keys)에서 얻는다(M22-T1). 그래서 읽는 키를 더하고 도움말을 쓰지 않으면 테스트가 실패한다. 안내하지 않는 키(`projinit.source`처럼 사람이 바꾸지 않는 것)는 `UNGUIDED`에 까닭과 함께 적는다.
4. 주제 파일마다 2.2절의 형식을 지킨다. `TOPICS`의 열쇠와 언어마다의 도움말 폴더(`help/ko/`, `help/en/`)의 파일이 같다. 영어 주제의 절 이름은 `When to use`, `Default`, `How to change`, `How to use`, `More`, `Checkers`이고 줄 머리는 `- Command:`, `- Say:`다.
5. 일괄 실행이 돌리는 검사기마다 `checks` 주제에 절이 있다.
6. 템플릿의 skill마다(`template.py`의 skill 목록) `COMMANDS`나 주제 글 어딘가에서 이름이 나온다.
7. README의 도움말 구역이 원본과 같다(8.3절).

## 8. 구현 자리

### 8.1 M20-T2

- `src/projinit/help.py`: `TOPICS`, `COMMANDS`, `UNGUIDED`, 주제 읽기, 보여 주기, `main`.
- `src/projinit/help/ko/*.md`: 주제 글 열둘. `setup`의 표와 절차는 5절을 따른다.
- `cli.py`: `help` 하위 명령.
- 템플릿의 `guide` skill과 `template.py`의 skill 목록, 플러그인의 `projinit-help`.
- `tests/unit/test_help.py`: 7절의 1~6.

### 8.2 M20-T3

- `src/projinit/status.py`: 3.3절과 3.4절.
- `help.py`: `projinit --help`의 글(3.2절). `cli.py`가 이를 쓴다.
- `run_checks.py`: 실패했을 때의 도움말 안내 한 줄(6절).

### 8.3 README의 도움말 구역

README에서 원본과 같아야 하는 곳은 표시 사이에 둔다.

```markdown
<!-- projinit:help commands -->
…
<!-- /projinit:help -->
```

- 구역은 `commands`(사람 명령의 표), `topics`(주제 목록), `setup`(설정 안내의 표)이다.
- `uv run python -m projinit.help --readme README.md`가 구역을 다시 쓰고, `--check`면 다르면 종료 코드 1이다. 이 저장소의 개발 도구라 `projinit help`의 도움말에는 넣지 않는다.
- 구역 밖의 README는 손으로 쓴다. M20-T5가 README를 처음 쓰는 사람의 순서(무엇인가, 웹에서 시작, 터미널에서 시작, 설정, 도움말)로 다시 쓴다.

## 9. 웹에서 시작

### 9.1 시작 문장

README의 맨 앞쪽에 Claude Code 웹에 붙여 넣을 문장 하나를 둔다.

> 이 저장소를 ProjInit으로 초기화해 줘. `uvx --from git+https://github.com/qazcdesnu/ProjInit@v<버전> projinit init`을 실행하고, 끝나면 AGENTS.md를 읽고 첫 작업(/start)을 시작해 줘.

- 플러그인 없이도 된다. 문장에 실행 명령이 다 있다.
- 버전은 README의 다른 곳처럼 릴리스마다 고친다.
- 클라우드 세션의 제약(정해진 브랜치, PR은 REST API, 태그는 로컬)은 지금 규칙이 이미 다룬다([PR 규칙](../../procedural/PullRequestRule.md)). M20-T6이 빈 저장소에서 이 문장만으로 첫 작업 PR까지 가는지 확인하고, 막히는 곳을 이슈로 올려 고친다.

### 9.2 템플릿 저장소

공개 저장소 `qazcdesnu/projinit-template`을 만들고 GitHub의 템플릿 저장소로 표시한다(E214).

- 내용은 빈 폴더에 `projinit init`을 한 결과 그대로와, 다음 할 일을 적은 README다: Claude Code(웹이나 터미널)에서 이 저장소를 열고 `/start`라고 한다.
- 커밋은 하나다. 템플릿에서 만든 저장소는 그 커밋 하나가 있는 `main`에서 시작하므로, 첫 작업은 다른 작업처럼 작업 브랜치와 PR로 한다. 이것이 되는지 M20-T6이 확인한다.
- 릴리스마다 리드가 새 버전으로 다시 만들어 올린다([패키지 설계의 릴리스 절차](Package.md#11-릴리스-절차)). [`.github/template.sh`](../../../.github/template.sh)가 그 버전과 언어로 빈 폴더를 초기화하고 [`.github/template/README.ko.md`](../../../.github/template/README.ko.md)나 [`.github/template/README.en.md`](../../../.github/template/README.en.md)를 넣어 커밋 하나로 만든다. 영어 템플릿 저장소는 `qazcdesnu/projinit-template-en`이다([언어 선택 설계 5.5절](Language.md#55-템플릿-저장소)). 템플릿은 새 프로젝트의 작업이 아니므로 그 커밋은 hook을 건너뛴다.
- 저장소는 M20의 릴리스(0.14.0) 때 처음 만든다. 그 전의 버전으로 만들면 도움말과 설정 안내가 없는 템플릿이 되기 때문이다.
- 갱신 PR을 여는 CI는 `workflow --upgrade-pr`이 이미 한다. 템플릿 저장소도 이를 켠 채로 둔다.

## 10. 작업 나누기

| 작업 | 범위 | 역할 |
| --- | --- | --- |
| M20-T2 | 도움말 원본과 `help.py`, 주제 글, 테스트(8.1절) | core |
| M20-T2 | `cli.py`의 `help`, `guide` skill, skill 목록, 플러그인 skill, 작업 관리 규칙의 명령 표 | 리드 |
| M20-T3 | `status.py`, `--help`의 글, 실패했을 때의 안내 한 줄(8.2절) | core |
| M20-T3 | `cli.py`의 `status`와 `--help` | 리드 |
| M20-T4 | 작업 관리 규칙 4.8절, `start`·`guide` skill, `init --refresh-common --agent` | 리드 |
| M20-T5 | 시작 문장, 템플릿 저장소, README 구역과 다시 쓰기 | 리드 |
| M20-T6 | 처음 쓰는 사람의 사용과 웹만 쓰는 사용으로 확인하고 릴리스 | 리드 |

T3과 T4는 T2에 기댄다. T3과 T4는 서로 기대지 않는다. T5는 T2~T4에 기댄다.

## 11. 정한 것

공개 인터페이스라 미루지 않고 사용자가 정했다(E213, E214, E225).

1. 도움말 skill의 이름은 `guide`다(4절).
2. hook이 부르는 명령은 이름을 그대로 두고 도움말에서만 나눈다(3.2절).
3. 템플릿 저장소 `qazcdesnu/projinit-template`을 M20-T5에서 만든다(9.2절).
4. `status --json`은 화면의 줄마다 열쇠 하나인 객체이고 읽지 못한 줄은 `null`이다. 설정 파일을 읽지 못하면 오류를 알리고 종료 코드 1이다(3.3절, E225).

리드가 정한 것:

- 도움말을 프로젝트에 복사하지 않고 패키지에서 읽는다(1절).
- 주제 열쇠는 영어이고 비전의 아홉에 `setup`, `agents`, `rules`를 더했다(2.1절).
- 빠진 도움말 검사는 프로젝트의 검사기가 아니라 이 저장소의 단위 테스트다(7절).
- 설정 안내를 봤는지는 저장하지 않는다(5.1절).
- 새 버전 여부는 상태 보기를 부를 때만 `git ls-remote`로 묻고 저장하지 않는다(3.4절).

## 12. 구현

### 12.1 도움말 원본과 `projinit help` (M20-T2)

[src/projinit/help.py](../../../src/projinit/help.py)가 2절과 3.1절을 구현한다. 주제 글은 `src/projinit/help/ko/`와 `src/projinit/help/en/`에 있다.

- [HELP_DIR](../../../src/projinit/help.py#HELP_DIR): 원본 폴더. 언어 폴더는 [help_dir](../../../src/projinit/help.py#help_dir)가 지금 언어로 정한다([언어 선택 설계](Language.md#93-언어별-템플릿-폴더)). [topic_path](../../../src/projinit/help.py#topic_path)가 주제의 파일을 돌려준다.
- [TOPICS](../../../src/projinit/help.py#TOPICS): 주제 열쇠에서 그 주제가 안내하는 설정 키로 가는 표. 차례가 주제 목록의 차례다. `setup`은 설정 안내의 표에 지금 값을 채울 수 있게, 묻는 설정의 키와 알리기만 하는 언어(`projinit.language`)를 가진다. 그래서 한 키를 여러 주제가 안내할 수 있다.
- [Command](../../../src/projinit/help.py#Command), [COMMANDS](../../../src/projinit/help.py#COMMANDS): 명령의 이름, 종류([HUMAN](../../../src/projinit/help.py#HUMAN), [RECORD](../../../src/projinit/help.py#RECORD), [HOOK](../../../src/projinit/help.py#HOOK)), 한 줄 설명, 주제. 종류가 사람이 아닌 명령에도 주제를 두어 `help <명령>`이 늘 답한다.
- [UNGUIDED](../../../src/projinit/help.py#UNGUIDED): 어느 주제도 안내하지 않는 설정 키와 까닭.
- [COMMAND_MARK](../../../src/projinit/help.py#COMMAND_MARK): 주제 글에 적는 실행 명령 `<projinit>`. [run_command](../../../src/projinit/help.py#run_command)가 바꿀 말을 정한다. 프로젝트 안이면 강제 장치 검사기가 hook의 명령을 만들 때 쓰는 `check_hooks.projinit_command`의 값이고, 밖이거나 설정에서 만들 수 없으면 `projinit`이다.
- [read_topic](../../../src/projinit/help.py#read_topic): 주제 글을 적힌 그대로 읽는다. [topic_heading](../../../src/projinit/help.py#topic_heading)이 제목과 한 줄 설명을 돌려준다.
- [find_topic](../../../src/projinit/help.py#find_topic): 이름이 주제 열쇠면 그것을, 명령 이름이면 그 명령의 주제를, 둘 다 아니면 `None`을 돌려준다. 열쇠가 먼저다.
- [render_topic_list](../../../src/projinit/help.py#render_topic_list): 주제 목록을 열쇠, 제목, 한 줄 설명의 표로 만들고 끝에 다음에 볼 것을 적는다.
- [render_topic](../../../src/projinit/help.py#render_topic): 주제 글의 실행 명령을 바꾸고, 프로젝트 안이며 주제에 설정 키가 있으면 `## 지금 값` 절을 더한다. 값은 [setting_value](../../../src/projinit/help.py#setting_value)가 글로 바꾼다. 참과 거짓은 `true`와 `false`, 목록은 쉼표로 잇고 여덟을 넘으면 개수만, 빈 값은 `(비어 있음)`이다.
- [main](../../../src/projinit/help.py#main): `--root`(기본은 지금 폴더)에 설정 파일이 있고 읽히면 프로젝트 안으로 본다. 위 폴더는 찾지 않는다. 다른 명령과 같다.

[tests/unit/test_help.py](../../../tests/unit/test_help.py)가 7절의 1~6과 3.1절의 동작을 검사한다. 주제 글을 보는 검사(4~6과 2의 주제 파일)는 언어마다 그 언어를 지금 언어로 하고 돈다. 영어 절 이름과 줄 머리는 낱말 표의 `help_section_*`, `help_command_line`, `help_say_line`에서 읽는다([언어 선택 설계 9.9절](Language.md#99-도움말과-readme의-두-언어)). 설정 표의 키는 `config.py`의 `_KEYS`와 `workflow.stop_limit`, `[team]`의 키, `integrations.orca.enabled`다. `[template]`은 프로젝트가 키를 정하는 표라 넣지 않는다.

### 12.2 상태 보기와 명령 목록 (M20-T3)

[src/projinit/status.py](../../../src/projinit/status.py)가 3.3절과 3.4절을 구현한다.

- [cli.main](../../../src/projinit/cli.py#main): 인자가 없거나 `-h`, `--help`면 `usage()`를 출력하고 종료 코드 0이다. 모르는 명령이면 `unknown_command()`를 표준 오류에 적고 종료 코드 2다. 그 밖에는 남은 인자를 하위 명령에 그대로 넘긴다. argparse를 쓰지 않아 하위 명령의 `--help`는 하위 명령이 받는다.

- [StatusLine](../../../src/projinit/status.py#StatusLine): 줄 하나. 열쇠, 이름, 보일 글, `--json`의 값, 도움말 주제. 검토 대기와 진행 중의 주제는 `workflow`다.
- [read_status](../../../src/projinit/status.py#read_status): 아홉 줄을 차례로 읽는다. 한 줄을 읽다 어떤 예외가 나도 그 줄만 [unknown](../../../src/projinit/status.py#unknown)의 글(`확인하지 못함`)이고 값은 `null`이다.
  - 버전: 설정에 버전이 없으면(실행 명령을 지정한 프로젝트) 실행 중인 패키지의 버전이다. 새 버전은 `최신`, `새 버전 <x.y.z>이 있음`, `새 버전 확인하지 못함`, `--offline`이면 `새 버전은 묻지 않음`이다.
  - 작업 방식: PR 단위, 질문 시점, 갱신 PR. 갱신 PR이 켜져 있고 `--offline`이 아니면 갱신 PR이 실제로 돌 수 있는지 GitHub에 물어([upgrade_pr_problems](../../../src/projinit/workflow.py#upgrade_pr_problems), [긴 실행 설계 7.4절](LongRun.md#74-갱신-pr-진단-i75)) 문제 줄을 덧붙인다. `--json`의 `upgrade_pr_problems`는 문제 목록이고, 묻지 않았거나 확인하지 못했으면 `null`이다.
  - 지금 에이전트: 환경 변수로 알아본 에이전트([current_agent](../../../src/projinit/agent_env.py#current_agent)). 모르면 `모름(에이전트 밖에서 실행)`, 목록에 있으면 이름, 없으면 [unlisted_agent_note](../../../src/projinit/agent_env.py#unlisted_agent_note)의 경고다. `--json`의 `current_agent`는 `{"name": <에이전트 또는 null>, "listed": <참·거짓 또는 null>}`이다(I78).
  - 팀: 끄면 `끔`, 켜면 역할 수와 작업자 칸 수.
  - 자료 폴더: 폴더마다 파일 수(`.git` 안은 빼고).
  - 개선 보고: 모드와, 상태가 `초안`이나 `링크`인 초안의 수. git 저장소가 아니면 0이다.
  - 검토 대기: `[x]`가 아닌 항목의 수. 목록이 없으면 0이다.
  - 진행 중: 진행 중 기록(과 기록 조각)의 ID와 제목, 자율 실행 기록에 지금 실행이 있으면 그 상태와 범위. 인계가 쓰는 [ongoing_records](../../../src/projinit/handoff.py#ongoing_records)와 [current_run](../../../src/projinit/handoff.py#current_run)으로 읽는다.
- [render_status](../../../src/projinit/status.py#render_status): 줄마다 이름, 글, 괄호 안의 `<projinit> help <주제>` 차례로 만든다.
- [remote_tags](../../../src/projinit/status.py#remote_tags): 설정의 `source`(없으면 기본 출처)에서 `git+`를 뗀 주소로 `git ls-remote --tags`를 [REMOTE_TIMEOUT](../../../src/projinit/status.py#REMOTE_TIMEOUT)초 제한으로 부른다. 비밀번호를 묻지 않게 하고, 실패하면 `None`이다. [latest_version](../../../src/projinit/status.py#latest_version)이 가장 높은 `v<x.y.z>` 태그를 고른다.
- [main](../../../src/projinit/status.py#main): `--json`은 줄의 열쇠(`version`, `agents`, `current_agent`, `workflow`, `team`, `materials`, `feedback`, `reviews`, `ongoing`)에서 값으로 가는 객체 하나다. 설정 파일이 없으면 표준 오류에 알리고 1, 설정을 읽지 못하면 설정 오류를 알리고 1이다.

명령 목록과 실패했을 때의 안내:

- [usage](../../../src/projinit/help.py#usage): 3.2절의 글 전체. 사람 명령과 기록 명령은 이름과 한 줄 설명, hook 명령은 이름만 한 줄이다. 끝 줄이 `projinit help`를 안내한다.
- [unknown_command](../../../src/projinit/help.py#unknown_command): "모르는 명령: <이름>"과 사람 명령 목록, 같은 끝 줄.
- `COMMANDS`의 `status`는 주제가 `start`다.
- [summarize](../../../src/projinit/run_checks.py#summarize): 실패 요약의 끝, 맡기는 말 앞에 `<projinit> help checks`를 안내하는 줄을 한 번 둔다. 실행 명령은 부르는 쪽이 넘기고 기본은 `projinit`이다.

[tests/unit/test_status.py](../../../tests/unit/test_status.py)가 상태 보기를 검사한다. 원격을 묻는 `remote_tags`를 갈아 끼워 네트워크를 쓰지 않는다. `tests/unit/test_help.py`가 명령의 종류와 `usage`, `unknown_command`를 검사한다.

### 12.3 README의 도움말 구역 (M20-T5)

[src/projinit/help.py](../../../src/projinit/help.py)가 8.3절과 7절의 7을 구현한다.

- [README_REGIONS](../../../src/projinit/help.py#README_REGIONS): 구역 이름에서 그 글을 만드는 함수로 가는 표. `commands`는 사람 명령의 표(열: 명령, 하는 일), `topics`는 주제 목록의 표(`projinit help`가 보이는 것과 같은 표), `setup`은 `setup` 주제의 `## 설정` 절에 있는 표다.
- [readme_region](../../../src/projinit/help.py#readme_region): 구역 하나의 글. 언어를 받아 그 언어의 원본으로 만든다(주지 않으면 지금 언어). `<projinit>` 자리에는 `projinit`을 쓴다. 모르는 이름이면 [ReadmeError](../../../src/projinit/help.py#ReadmeError)다.
- [rewrite_readme](../../../src/projinit/help.py#rewrite_readme): 글과 언어를 받아 구역마다 여는 표시 줄과 닫는 표시 줄 사이를 원본의 글로 바꾼 글과, 달랐던 구역의 이름을 돌려준다. 표시는 줄 하나를 다 차지해야 한다. 표시 줄과 구역 밖은 그대로 둔다. 구역 안의 글은 줄 끝을 LF로 맞춘 뒤 원본과 견준다. Windows의 git이 README를 CRLF로 꺼내도 글이 같으면 같은 구역이고 그 구역은 고치지 않는다(I70). 다른 구역만 LF로 다시 쓴다. 닫기 전에 다른 구역이 열리거나 끝까지 닫지 않으면 `ReadmeError`다.
- [readme_main](../../../src/projinit/help.py#readme_main): `--readme <파일> [--check] [--language ko|en]`. 언어의 기본은 `ko`다. 다른 구역이 없으면 쓰지 않고 0이다. `--check`면 쓰지 않고 다른 구역의 이름을 표준 오류에 적으며 1이다. 아니면 LF로 쓰고 0이다. 읽지 못하거나 `ReadmeError`면 쓰지 않고 1이다.
- `--readme`는 `python -m projinit.help`로 부를 때만 받는다. `projinit help`가 부르는 `main`은 받지 않는다.

`tests/unit/test_help.py`가 위와, 저장소의 README의 구역이 원본과 같은지(7절의 7)를 검사한다. `README.md`는 영어, `README.ko.md`는 한국어 원본과 견준다([언어 선택 설계 5.4절](Language.md#54-도움말과-readme)). 표시가 없으면 통과한다.
