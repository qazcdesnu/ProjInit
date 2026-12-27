# ProjInit

[English](README.md)

ProjInit은 **Claude Code와 Codex 프로젝트를 초기화하는 도구**다. 빈 저장소에 문서와 코드 두 축의 규칙 체계를 깔아 주고, 거기서 Claude Code를 열어 `/start`를 입력하면 Claude가 만들 프로젝트를 물어보며 첫 작업을 시작한다. 어떤 프로젝트에서든 같은 방식으로 일하는 것이 목적이다. 터미널 없이 Claude Code 웹에서도 쓴다.

> 상태: 최신 릴리스는 `v0.15.0`이다. 진행 상황은 [로드맵](knowledge/prospective/Roadmap.md)에 있다.

## 무엇을 해 주나

초기화한 프로젝트에서는 다음이 처음부터 갖춰져 있다.

- **문서 우선**: 문서를 먼저 쓰고 그 지시에 따라 코드를 쓴다. 진입 문서 `AGENTS.md`에서 모든 규칙 문서로 이어진다. Claude Code는 `CLAUDE.md`의 `@AGENTS.md` 줄로 같은 문서를 읽는다.
- **문서 ↔ 코드 포인터**: 문서는 코드의 심볼을, 코드는 근거 문서를 가리킨다. 개발 언어와 무관하다(Python, JavaScript, TypeScript, Rust, C, C++, Go, Java).
- **작업 ID와 기록**: 모든 작업이 로드맵·이슈의 ID로 시작하고 끝나며, 진행 중·완료 기록이 남는다.
- **커밋과 PR 규칙**: 커밋 제목은 작업 ID로 시작하고, 작업마다 브랜치를 만들어 PR로 합친다. 긴 작업을 맡길 때는 `/workflow`(Codex는 `$workflow`)로 PR 단위를 `milestone`으로, 질문 시점을 `batch`로 바꿔 마일스톤 끝까지 혼자 진행하고 질문은 끝에서 모아 받을 수 있다.
- **자료 폴더**: 개발 중 참고하는 자료는 `reference/`에, ProjInit 없이 작업하던 기존 프로젝트는 `legacy/`에, 저장소에 올리면 안 되는 자료는 `private/`에 둔다. 세션을 시작할 때마다 참고 자료를 Claude에게 알려 주고, 기존 프로젝트는 넣은 뒤 고치지 못하게, 로컬 자료는 커밋되지 않게 검사한다.
- **자동 검사**: Claude가 문서를 고친 직후(빠른 검사), 턴을 끝낼 때(Stop hook), 커밋할 때(pre-commit, commit-msg), PR을 열 때(GitHub Actions) 규칙을 검사한다. 실패하면 고치는 법을 함께 알려 준다. 사람이 검사를 기억할 필요가 없다.
- **기록 명령**: 작업 기록, 이슈, 사건, 사실·결정을 에이전트가 `projinit task`·`issue`·`event`·`fact` 명령으로 쓴다. 번호나 형식을 외우지 않아도 되고, 틀리게 쓰면 명령이 되돌린다.

## 시작하기

### 웹에서 시작하기 (터미널 없이)

GitHub에 빈 저장소를 만들고 [Claude Code 웹](https://claude.ai/code)에서 그 저장소를 연 뒤, 아래 문장을 붙여 넣는다.

```text
이 저장소를 ProjInit으로 초기화해 줘. `uvx --from git+https://github.com/qazcdesnu/ProjInit@v0.15.0 projinit init`을 실행하고, 끝나면 AGENTS.md를 읽고 첫 작업(/start)을 시작해 줘.
```

Claude가 초기화하고, 어떤 걸 만들고 싶은지 묻는다. 한두 문장이나 떠오르는 생각만 말해도 되고, 모르는 것은 정하지 않아도 된다. 대화하며 제품 비전과 첫 로드맵을 쓰고, 설정을 안내한 뒤 PR을 연다.

저장소를 만드는 것부터 건너뛰려면 [템플릿 저장소](https://github.com/qazcdesnu/projinit-template)의 **Use this template** 버튼을 누른다. 이미 초기화된 저장소가 내 계정에 만들어진다. 그 저장소를 Claude Code에서 열고 `/start`라고 하면 된다.

### 터미널에서 시작하기

```sh
uvx --from git+https://github.com/qazcdesnu/ProjInit@v0.15.0 projinit init --root ~/my-project
cd ~/my-project
claude
```

처음 실행할 때는 ProjInit과 언어별 문법 패키지를 받느라 시간이 걸린다. 그다음부터는 캐시를 쓴다.

Claude Code가 열리면 `/start`를 입력한다(Codex는 `$start`). 그 뒤는 웹에서 시작할 때와 같다.

원격 저장소가 이미 있으면 `--repository <주소>`로 알려 준다. 없으면 나중에 `projinit.toml`의 `template.repository`를 고치고 `projinit init --refresh-common`을 실행한다.

### 처음에 묻는 설정

첫 작업에서 로드맵을 쓴 뒤, 첫 마일스톤을 시작하기 전에 Claude가 아래 설정을 보여 주고 묻는다. "모두 기본으로"라고 하면 한 번에 넘어가고, 고른 것만 하나씩 묻는다. 나중에 다시 보려면 "설정 안내 다시 보여 줘"라고 하거나 `/guide`를 입력한다.

<!-- projinit:help setup -->
| 설정 | 쉬운 설명 | 기본 |
| --- | --- | --- |
| 참고 자료 `reference/` | 개발 중에 계속 볼 자료(명세, 논문, 웹 페이지 저장본)를 두는 곳 | 비어 있음 |
| 기존 프로젝트 `legacy/` | ProjInit 없이 하던 프로젝트를 넣으면 그것을 보고 시작한다 | 비어 있음 |
| 로컬 자료 `private/` | 저장소에 올리면 안 되는 자료(계약서, 내부 문서)를 두는 곳. 커밋되지 않는다 | 비어 있음 |
| 작업 방식(PR 단위, 질문 시점) | 작업 하나마다 확인받을지, 마일스톤 끝까지 맡길지 정한다. | 작업마다, 바로 묻기 |
| 팀 | 에이전트 여럿이 나눠 일하고 평가자가 검토한다. 비용이 약 2배다. | 끔 |
| 개선 보고 | ProjInit 자체의 문제를 정리해 ProjInit 저장소에 보낸다. 승인해야만 보낸다. | 끔 |
| 지원 에이전트 | Claude Code만 쓸지, Codex도 함께 쓸지 정한다. | Claude Code만 |
| 갱신 | ProjInit 새 버전이 나오면 프로젝트의 규칙과 검사 장치를 새 버전으로 올린다. | - |
| 언어 | 문서와 기록, 명령의 메시지에 쓰는 언어. 초기화할 때 정해지고 나중에 바꿀 수 없다(`projinit.toml`의 `language`) | 초기화할 때 고른 값 |
<!-- /projinit:help -->

### 도움말과 지금 상태

안내는 모두 도움말 한 벌에 있다. Claude에게 물어도(`/guide`), 터미널에서 쳐도 같은 글이 나온다.

```sh
projinit help            # 주제 목록
projinit help team       # 주제 하나: 무엇인지, 언제 쓰는지, 기본값, 바꾸는 법
projinit status          # 지금 설정과 할 일을 한 화면에
```

<!-- projinit:help topics -->
| 주제 | 제목 | 설명 |
| --- | --- | --- |
| `start` | 시작 | 폴더를 초기화하고 첫 작업을 시작한다. |
| `setup` | 설정 안내 | 첫 마일스톤을 시작하기 전에 에이전트가 설정을 보여 주고 묻는다. |
| `workflow` | 작업 방식 | 작업 하나마다 확인받을지, 마일스톤 끝까지 맡길지 정한다. |
| `materials` | 자료 폴더 | 에이전트가 볼 자료를 넣는 폴더 셋이다: `reference/`, `legacy/`, `private/`. |
| `team` | 팀 | 에이전트 여럿이 나눠 일하고 평가자가 검토한다. 비용이 약 2배다. |
| `agents` | 지원 에이전트 | Claude Code만 쓸지, Codex도 함께 쓸지 정한다. |
| `upgrade` | 갱신 | ProjInit 새 버전이 나오면 프로젝트의 규칙과 검사 장치를 새 버전으로 올린다. |
| `feedback` | 개선 보고 | ProjInit 자체의 문제를 정리해 ProjInit 저장소에 보낸다. 승인해야만 보낸다. |
| `rules` | 규칙 바꾸기 | 되풀이된 문제에서 규칙 후보를 고르고, 사용자가 정한 것만 규칙에 넣는다. |
| `memory` | 기억 | 지난 결정과 사건, 작업 기록은 모두 저장소의 문서에 남고, 검색으로 찾는다. |
| `checks` | 검사 | 규칙을 지켰는지 자동으로 검사하고, 실패하면 고치는 법을 알려 준다. |
| `terms` | 용어 | ProjInit의 문서와 도움말에 나오는 낱말을 한 줄씩 푼다. |
<!-- /projinit:help -->

프로젝트 폴더에서는 `projinit` 자리에 그 프로젝트의 실행 명령을 쓴다. `projinit.toml`의 버전에 맞춘 `uvx --from git+https://github.com/qazcdesnu/ProjInit@v<버전> projinit`이고, 도움말이 보여 주는 명령에는 이미 들어가 있다.

## 필요한 것

- [uv](https://docs.astral.sh/uv/) — ProjInit과 검사기를 실행한다.
- git
- [Claude Code](https://code.claude.com/)
- GitHub CLI `gh` — PR을 만들 때 (선택)

macOS, Ubuntu, Windows에서 쓸 수 있다. 세 운영체제에서 설치부터 첫 커밋까지를 CI로 확인한다. Windows에서는 다음을 알아 둔다.

- [Git for Windows](https://gitforwindows.org/)가 있어야 한다. git hook과 완료 조건, 프로젝트의 검사 명령이 그 안의 `sh`로 돈다.
- 첫 커밋 때 hook에 실행 권한이 없다는 안내가 나오면 `git update-index --chmod=+x .githooks/pre-commit .githooks/commit-msg`를 한 번 실행한다. 다른 운영체제와 CI에서도 hook이 돌게 하기 위해서다.
- Windows의 Claude Code와 Codex가 hook을 부르는 것까지는 아직 확인하지 않았다.

## 자세히

### 터미널 없이 말로 쓰기(플러그인)

ProjInit 저장소는 Claude Code와 Codex의 플러그인 마켓이기도 하다. 플러그인 `projinit`을 설치하면 터미널 명령 대신 말로 초기화·갱신하고 설정을 물어볼 수 있다.

```text
/plugin install projinit --marketplace qazcdesnu/ProjInit
```

Codex에서는 `codex plugin marketplace add qazcdesnu/ProjInit` 뒤 `codex plugin add projinit@projinit`로 설치한다.

| skill | 하는 일 |
| --- | --- |
| `projinit-init` | 지금 폴더를 초기화한다("이 폴더를 ProjInit으로 초기화해 줘") |
| `projinit-upgrade` | 바뀔 것을 먼저 보여 주고 새 버전으로 올린다("ProjInit 새 버전으로 올려 줘") |
| `projinit-help` | 명령과 설정을 도움말 원본(`projinit help <주제>`)으로 안내한다 |

검사 hook과 절차 skill은 플러그인이 아니라 각 프로젝트 저장소에 들어간다. 그래서 플러그인을 설치하지 않은 사람도 같은 검사를 받는다.

### 참고 자료와 함께 시작하기

개발에 앞서 모은 자료(조사 메모, 명세, 논문, 외부 API 문서, 디자인 시안, 샘플 데이터 등)가 있으면 프로젝트 폴더의 `reference/`에 넣고 시작한다. 파일을 넣기만 하면 되고, 목록 정리는 Claude가 한다.

```sh
mkdir -p ~/my-project/reference
cp ~/Downloads/payment-api.pdf ~/notes/research.md ~/my-project/reference/
uvx --from git+https://github.com/qazcdesnu/ProjInit@v0.15.0 projinit init --root ~/my-project
cd ~/my-project
claude
```

`/start`를 입력하면 Claude가 자료를 먼저 읽고 무엇을 알게 됐는지 알려 준 뒤, 그 내용에서 출발해 제품 비전과 첫 로드맵을 함께 쓴다. 자료마다 무엇이고 어디에 쓰는지는 참고 자료 목록(`knowledge/semantic/Reference.md`)에 정리한다. 자료에서 정한 내용은 프로젝트 문서에 옮겨 적고 근거로 자료를 링크한다.

Claude Code 세션이 시작될 때마다 hook이 `reference/`에 어떤 자료가 있는지(목록 항목과 아직 목록에 없는 자료) Claude에게 알려 준다. 그래서 Claude가 자료를 잊지 않고, 작업을 시작할 때 관련 자료를 찾아 읽은 뒤 무엇을 참고했는지 작업 기록에 남긴다.

- Claude가 바로 읽는 형식은 텍스트·마크다운·CSV·JSON, PDF, 이미지다. 워드·엑셀·파워포인트·한글 파일은 PDF나 마크다운, CSV로 바꿔 넣는다.
- 웹 페이지는 PDF나 마크다운으로 저장해 넣는다. 자주 바뀌는 페이지는 주소만 알려 주면 목록에 출처로 적는다.
- 자료가 많으면 주제별 하위 폴더로 나눈다. 무엇에 쓸 자료인지 한 줄씩 알려 주면 Claude가 더 잘 고른다.
- 자료는 저장소에 커밋된다. 비밀 정보는 넣지 말고, 공개 저장소라면 공개해도 되는 자료만 넣는다.

Claude가 웹 검색이나 외부 API로 조사한 결과가 답이나 결정의 근거가 되면, 시키지 않아도 `reference/research/`에 조사 메모로 저장한다. 조사한 날짜와 출처, 확인한 것과 추정한 것을 나눠 적는다.

개발 중에도 언제든 자료를 더한다. 목록에 올리지 않아도 되므로 넣고 바로 커밋할 수 있다. 커밋 메시지에는 작업 ID가 필요하니 Claude에게 "reference에 결제 API 명세 넣었어. 결제 기능 설계에 써 줘"처럼 맡기는 것이 가장 쉽다. 어디에 쓸지 알려 주면 목록에 올리고, 알려 주지 않아도 다음 세션부터 Claude가 그 자료가 있다는 것을 안다.

### 로컬에서만 볼 자료

계약서, 내부 문서, 고객 데이터 샘플처럼 저장소에 올리면 안 되지만 작업할 때는 봐야 하는 자료는 `private/`에 넣는다. 초기화와 갱신이 `.gitignore`에 `/private/`를 미리 넣어 두므로, 폴더를 만들어 넣기만 하면 된다.

```sh
mkdir -p ~/my-project/private
cp ~/Documents/contract.pdf ~/my-project/private/
```

- `private/`는 커밋되지 않는다. `.gitignore`의 그 줄을 지웠거나 파일을 강제로 git에 올리면 커밋할 때 검사기가 막는다.
- 문서는 `private/` 안을 링크하지 않는다(선택 링크도 안 된다). 다른 컴퓨터와 CI에는 그 파일이 없고, 링크에 파일 이름이 남기 때문이다. 근거를 적어야 하면 경로만 글자로 적는다.
- 목록 문서도 두지 않는다. 대신 세션을 시작할 때 hook이 로컬 자료의 경로를 Claude에게 알려 준다. Claude는 자료에서 정한 것 중 공개해도 되는 결정만 문서에 옮긴다.
- 저장소에 올라가지 않을 뿐, Claude가 읽으면 그 내용은 모델로 전송된다. API 키, 비밀번호, 인증서처럼 Claude도 보면 안 되는 비밀은 넣지 않는다.
- 다른 컴퓨터에서 클론하면 `private/`는 비어 있다. 필요하면 따로 옮겨 둔다.

### 기존 프로젝트로 시작하기

ProjInit 없이 작업하던 프로젝트가 있으면, 새 폴더의 `legacy/<이름>/`에 복사한 뒤 초기화한다. 기존 프로젝트의 `.git`과 의존성·빌드 산출물(`node_modules/`, `.venv/` 등)은 빼고 넣는다.

```sh
mkdir -p ~/my-project/legacy
rsync -a --exclude .git --exclude node_modules ~/old-project/ ~/my-project/legacy/old-project/
uvx --from git+https://github.com/qazcdesnu/ProjInit@v0.15.0 projinit init --root ~/my-project
```

`/start`를 입력하면 Claude가 기존 프로젝트를 먼저 읽고, 이해한 내용에서 출발해 제품 비전과 첫 로드맵을 함께 쓴다. 기존 프로젝트는 그 뒤로 아카이브가 되어 고치지 않는다. 참고 자료와 함께 넣어도 되며, 그러면 둘 다 먼저 읽는다. 규칙은 [자료 폴더 규칙](knowledge/procedural/MaterialRule.md)에 있다.

### 긴 작업 맡기기

작업 하나씩 확인하는 대신 마일스톤 하나를 통째로 맡길 수 있다. 작업 방식은 두 가지 설정으로 정한다.

| 설정 | 값 | 뜻 |
| --- | --- | --- |
| PR 단위 `pr_unit` | `task` (기본) | 작업마다 브랜치 하나와 PR 하나. 작업 하나를 끝내면 Claude가 돌아온다. |
| | `milestone` | 마일스톤마다 브랜치 하나와 PR 하나. 마일스톤의 태스크를 차례로 끝내고 마일스톤이 닫히면 PR을 연다. |
| 질문 시점 `questions` | `now` (기본) | 정할 것이 생기면 바로 멈추고 묻는다. |
| | `batch` | 나중에 바꾸기 쉬운 결정은 권장안으로 정하고 계속한 뒤, PR 단위가 끝날 때 모아서 묻는다. |

기본값은 예전 방식 그대로다. 그래서 이전 버전에서 `upgrade`로 올려도 설정을 바꾸지 않으면 일하는 방식은 달라지지 않는다. `projinit.toml`에 `[workflow]` 표가 없어도 기본값을 쓴다.

1. `/workflow`(Codex는 `$workflow`)로 PR 단위를 `milestone`, 질문 시점을 `batch`로 바꾼다. 지금 값과 뜻을 보여 주고 무엇을 바꿀지 묻는다.
2. "M2를 끝까지 진행해 줘"처럼 맡긴다. 범위를 말하지 않으면 PR 단위의 끝(작업 하나 또는 마일스톤)까지다. 작업 하나보다 긴 범위는 `knowledge/episodic/AutonomousRunLog.md`에 적히고, 범위 안에 남은 작업이 있으면 Stop hook이 Claude를 멈추지 않게 한다.
3. 진행 중 생긴 결정 가운데 이름·문구·기본값처럼 나중에 바꾸기 쉬운 것은 권장안으로 정하고 `knowledge/prospective/ReviewQueue.md`에 남긴 채 계속한다. 외부 서비스·비용·지우기·보안처럼 미루면 안 되는 결정은 그 작업만 멈춘다.
4. 범위가 끝나면 Claude가 남긴 결정을 하나씩 묻는다. 나중에 직접 보려면 `/review`(Codex는 `$review`)를 입력한다. 다른 안을 고르면 고치는 일이 이슈로 등록된다. 검토하지 않은 결정이 있어도 PR은 병합할 수 있다.

**터미널에서 바꾸기.** Claude 없이 바꾸려면 프로젝트 폴더에서 `workflow` 명령을 쓴다. 값 없이 실행하면 지금 값을 보여 준다. `projinit.toml`을 손으로 고치지 말고 이 명령을 쓴다. 명령은 값과 브랜치가 맞는지 확인한다.

```sh
uvx --from git+https://github.com/qazcdesnu/ProjInit@v0.15.0 projinit workflow
uvx --from git+https://github.com/qazcdesnu/ProjInit@v0.15.0 projinit workflow --pr-unit milestone --questions batch
```

PR 단위는 새 단위에 맞는 작업 브랜치에서만 바뀐다. 맞지 않는 브랜치에서는 명령이 거부하고 이유를 알려 준다. 바꾼 설정은 커밋해야 하니 Claude에게 "작업 방식 바꾼 거 커밋해 줘"라고 맡기면 된다.

**멈췄을 때.** 남은 작업이 모두 미루면 안 되는 결정에 걸렸거나, 같은 검사 실패를 고치지 못하거나, `now`인데 물을 것이 생기면 Claude는 범위 안이라도 멈추고 이유를 보고한다. 질문에 답하고 "이어서 진행해 줘"라고 하면 남은 범위를 계속한다. 그만두고 싶으면 "여기서 멈춰"라고 하면 된다. 실행 상태는 `knowledge/episodic/AutonomousRunLog.md`에 남는다.

**도중에 바꿀 때.**
- 마일스톤 중간에 `milestone`으로 바꾸면 지금 태스크 브랜치에서 그 마일스톤의 나머지 태스크를 모두 하고 마일스톤 PR을 연다.
- `milestone`으로 일하다가 그때까지 한 것을 먼저 병합하고 싶으면, 남은 태스크를 다음 마일스톤으로 옮겨 지금 마일스톤을 닫아 달라고 맡긴다. 그러면 마일스톤 PR이 열린다.
- 질문 시점은 언제든 바꿀 수 있고 바로 적용된다. 이미 쌓인 검토 항목은 그대로 남는다.

규칙은 작업 관리 규칙의 [결정 미루기](knowledge/procedural/TaskRule.md#410-결정-미루기), [자율 실행](knowledge/procedural/TaskRule.md#411-자율-실행), [모아서 검토](knowledge/procedural/TaskRule.md#413-모아서-검토)와 PR 규칙의 [PR 단위](knowledge/procedural/PullRequestRule.md#6-pr-단위)에 있다.

### 팀으로 일하기

> 팀은 **실험 기능**이라 1.0 호환성 약속에 들지 않는다. 동작과 설정이 바뀔 수 있다.

Claude Code 세션 하나(리드)가 일을 나눠 서브에이전트(작업자)에게 맡기고, 평가 서브에이전트(평가자)가 작업자의 일을 검토한 뒤 리드가 받아들이게 할 수 있다. Codex는 지금처럼 혼자 일한다.

Claude Code에서 "팀으로 일하자"라고 하면 된다(`/team-setup`). 리드가 시스템 구조와 할 일을 보고 역할과 범위를 정해 팀을 켜고, 무엇을 정했는지 알려 준다. 사용자에게 묻지 않는다. 처음 켰을 때만 **Claude Code 세션을 한 번 다시 연다.** 작업자 칸과 팀 hook은 세션을 시작할 때 읽히기 때문이다. 그 뒤로는 혼자 일할 때처럼 "M2 진행해 줘"라고 하면 리드가 일을 나눠 맡긴다.

- **작은 마일스톤은 혼자가 낫다.** 혼자 몇 분에 끝나는 과제로 세 번 견줬더니 결과의 품질은 같고 비용은 팀이 1.9~2.6배였다([측정과 해석](knowledge/semantic/design/Team.md#11-팀과-혼자-비교-i42)). 더 큰 과제에서는 아직 재지 않았다.
- **팀 구성은 리드가 바꾼다.** 팀 스펙의 정본은 `projinit.toml`의 `[team]`이고 리드가 직접 고친다. `.claude/` 안의 파일은 스펙에 맞춰 자동으로 다시 만들어진다. 일하다가 맡길 역할이 없거나 범위가 맞지 않으면 리드가 역할을 더하거나 범위를 바꾸고, 무엇을 왜 바꿨는지 알린다(사건 기록에 `사용자에게 알림`으로 남는다). 답을 기다리지 않는다.
- **세션을 다시 열지 않아도 된다.** 작업자는 미리 만든 작업자 칸(기본 `worker-1` ~ `worker-4`)에 역할을 배정해 띄운다. 범위 강제와 보고 검사 hook이 부를 때마다 스펙을 읽으므로, 세션 중에 역할을 더하거나 바꿔도 바로 쓴다. 칸 수(`slots`)를 늘린 것만 다음 세션부터 적용된다.
- **독립인 작업은 함께 맡긴다.** 리드는 맡길 때마다 서로 기대지 않고 쓰기 범위가 겹치지 않는 작업을 함께 골라 작업자를 동시에 띄운다. 그래서 팀을 켜면 PR 단위가 마일스톤(`milestone`)으로 바뀌어, 함께 시작한 작업이 마일스톤 브랜치 하나와 PR 하나에 들어간다. 커밋은 작업마다 따로다. 로드맵의 태스크가 앞 태스크에 기대게 쓰여 있으면 차례로 한다.
- **바꾸고 싶으면 말로 시킨다.** "프론트엔드를 화면과 스타일 둘로 나눠", "backend가 docs도 쓰게 해"처럼 말하면 리드가 그대로 바꾼다.

직접 바꿀 때는 명령을 쓰거나 `projinit.toml`의 `[team]`을 고친다.

```sh
projinit team role add core --paths "src/core/**" "tests/core/**" --description "계산 함수"
projinit team role add cli --paths "src/cli/**" "tests/cli/**" --read "src/core/**"
projinit team set --slots 6   # 작업자 칸 수(기본 4)
projinit team on              # 끄려면 projinit team off. 처음부터 켜려면 init --team
projinit team                 # 지금 스펙과 칸마다 배정된 역할
```

```toml
[team.roles.cli]
description = "명령줄"
paths = ["src/cli/**", "tests/cli/**"]
read = ["src/core/**"]
slot = "worker-2"   # 비우면 빈 칸을 받고, 리드가 고친 뒤 hook이 칸을 적어 고정한다
```

이전 버전에서 팀을 켠 프로젝트는 `projinit upgrade`를 하면 역할마다 있던 `.claude/agents/<역할>.md`가 작업자 칸으로 바뀐다. 역할 설정은 그대로 쓴다.

켜면 이렇게 동작한다.

- **맡기기:** 리드는 마일스톤을 시작할 때 역할을 정하고, `knowledge/episodic/Board.md`(blackboard)에 맡긴 일을 적고 작업자를 띄운다. 맡긴 일의 범위는 역할의 쓰는 곳 안에서 할 일로 적는다. 쓰는 곳이 겹치지 않는 작업자는 함께 일한다. 사용자와 이야기하는 중인 주제에 걸린 일은 답이 정해진 뒤에 맡긴다.
- **범위:** 작업자는 blackboard와 규칙, 자기 범위만 읽고 쓴다. 범위 밖 읽기·쓰기와 git 쓰기는 hook이 막는다. 조사가 필요한 일은 작업자가 웹 검색과 웹 페이지 읽기로 직접 하고, 보고에 출처를 적는다.
- **보고와 평가:** 작업자의 보고는 hook이 형식을 검사하고, 평가자가 반려 기준으로 검토한다. 완료 조건을 다 채우지 못한 보고는 반려한다. 문서 몇 줄 같은 작은 변경은 간단히 평가한다. 평가자는 보고에 사용자에게 묻지 않고 들어간 공개 인터페이스 같은 결정을 찾아 올리고, 리드는 받아들이기 전에 사용자에게 묻는다. 리드는 평가를 받아 수락해 커밋하거나 반려해 고치게 하고, 그 과정을 사건 기록에 남긴다.
- **커밋:** 리드만 하고, 수락하면 바로 한다. 다른 작업자가 일하는 중이면 커밋 검사가 스테이징한 내용만 보므로 그 작업자를 기다리지 않는다.

규칙은 [팀 규칙](knowledge/procedural/TeamRule.md)에 있다.

### 클라우드에서 쓰기

Claude Code를 클라우드(웹, 모바일 앱의 클라우드 세션)에서 실행해도 그대로 쓴다. 규칙과 기억이 모두 저장소에 있기 때문이다. 다만 클라우드 세션은 다음이 다르다.

- **브랜치는 세션이 정한 것을 쓴다.** 클라우드 세션은 `claude/…` 브랜치에서 일하고 다른 이름으로 push하지 못한다. 이런 브랜치는 브랜치 이름 검사를 건너뛰고 PR 제목으로 작업 ID를 확인한다. 다른 이름을 정해 주는 환경이면 `projinit.toml`의 `[workflow] host_branches`에 패턴을 더한다.
- **git hook 설정은 세션이 시작할 때 자동으로 한다.** 새로 클론한 저장소에는 `core.hooksPath`가 없어 커밋 검사가 돌지 않는데, 세션 시작 hook이 설정해 준다.
- **PR은 REST API로 만든다.** 클라우드의 GitHub 프록시는 `gh pr create`를 막는다(403). Claude가 `gh api`로 PR을 만들거나, 세션 화면의 Create PR 버튼을 쓴다.
- **태그와 릴리스는 자기 컴퓨터에서 만든다.** 프록시가 태그 push를 막는다.
- **로컬 자료(`private/`)는 클라우드에 없다.** 커밋하지 않는 폴더라서다.
- **팀은 저장소 하나로 연 세션에서만 쓴다.** Claude 프로젝트 안에서 열었거나 저장소 여럿을 연 세션에서는 저장소의 hook이 실리지 않아 범위 강제와 보고 검사가 돌지 않는다.

### 지난 결정 찾기

작업 기록이 쌓이면 에이전트가 지난 결정과 사건을 검색으로 찾는다. 작업을 시작할 때 `recall` skill이 사실·결정 목록(`knowledge/semantic/Facts.md`)을 읽고 관련 기록을 찾으므로 따로 맡길 것은 없다. 직접 찾을 때는 이렇게 한다.

```sh
projinit memory search "검색 색인 임베딩" --kind semantic
```

semantic(사실·결정, 설계)과 episodic(사건, 작업 기록)을 찾아 파일과 줄, ID를 보여 준다. 낱말마다 그 말로 시작하는 말을 찾으므로 `색인`으로 `색인은`도 찾는다. 뜻이 같은 다른 말은 찾지 않는다. 임베딩 모델이나 저장하는 색인 없이 검색할 때마다 문서에서 바로 찾으므로 설치할 것이 없다.

### 작업에 의존·범위·완료 조건 적기

로드맵의 태스크나 이슈 줄 아래에 선택 필드를 적으면, 기계가 작업의 순서와 완료를 판정한다.

```markdown
- [ ] M2-T3 결제 API 오류 처리
  - 의존: M2-T1
  - 쓰기 범위: `src/api/**`, `tests/api/**`
  - 완료 조건: `uv run pytest tests/api`
```

- `task start`는 의존 작업이 끝나지 않았으면 시작하지 않고, `task done`은 완료 조건 명령이 실패하면 완료하지 않는다. 팀 작업자가 끝낼 때도 완료 조건을 돌려, 실패하면 리드를 거치지 않고 되돌린다.
- `projinit tasks --ready [--json]`은 지금 시작할 수 있는 작업(의존이 끝났고, 진행 중인 작업과 쓰기 범위가 겹치지 않는 것)을 보여 준다.
- 자율 실행 중에는 진척 없이 멈추려 할 때 `workflow.stop_limit`번(기본 3)까지 이어 가게 하고, 새 세션이나 맥락 압축 뒤에는 `projinit handoff`의 내용(진행 중 작업, 마지막 진행 기록, 다음 작업)이 시작 안내에 들어간다.

### Orca와 함께 쓰기

[Orca](https://github.com/stablyai/orca)는 작업마다 git worktree를 하나씩 만들어 Claude Code와 Codex를 나란히 돌리는 데스크톱 앱이다. ProjInit은 Orca가 worktree를 만들고 지울 때 강제 장치를 점검하고, 여러 worktree의 기록이 병합할 때 부딪치지 않게 한다. Orca가 없어도 검사 결과는 같다.

**1. Orca를 깔고 먼저 끌 것을 끈다.** `brew install --cask stablyai/orca/orca`로 깐다(이름만 `orca`인 Homebrew 패키지는 다른 도구다). Orca는 처음 띄우자마자 묻지 않고 다음을 한다. 원하지 않으면 끈다.

| Orca가 하는 일 | 끄는 법 |
| --- | --- |
| `~/.claude/settings.json`과 `~/.codex`에 자기 hook과 상태줄을 쓰고, Codex 설정에는 그 hook을 신뢰한다고 적는다 | Orca 안에서 띄운 에이전트의 상태를 알리는 hook이고, Orca 밖의 세션에서는 아무것도 하지 않는다. ProjInit의 hook과 함께 돈다. 원하지 않으면 `orca agent hooks off` 또는 Settings → Agents → Agent status hooks로 끈다. 끄면 상태 표시가 화면 읽기로 바뀐다 |
| 에이전트를 권한 확인 없이 띄운다(Claude Code는 Bypass Permissions 모드). ProjInit의 hook은 그대로 돌지만 위험한 명령도 묻지 않고 실행한다 | Settings에서 에이전트 권한을 에이전트 자신의 설정을 따르게 바꾼다(설정 값 `agentPermissionDefault`를 `own`으로). 그러면 `.claude/settings.local.json` 같은 프로젝트 권한 설정을 따르고, 그 파일을 `.worktreeinclude`에 적으면 새 worktree로 복사된다 |
| 사용 통계를 보낸다 | Settings → Privacy → Share anonymous usage data, 또는 환경 변수 `ORCA_TELEMETRY_DISABLED=1` |
| 깔린 Claude Code와 에이전트 CLI를 자동으로 업데이트한다 | Settings의 Check for agent CLI updates |
| 결과물을 공개 링크로 올릴 수 있게 켜 둔다 | Settings의 Allow publishing public artifact links |

모바일·클라우드 기능은 코드를 밖으로 보낸다. ProjInit은 그 기능에 기대지 않는다.

**2. 프로젝트에서 Orca 결합을 켠다.** `projinit.toml`에 다음을 넣고 `projinit init --refresh-common`으로 파일을 다시 만든 뒤 커밋한다.

```toml
[integrations.orca]
enabled = true
```

- `orca.yaml`이 생긴다. Orca가 worktree를 만들 때 `projinit worktree setup`이 hook과 실행 명령을 점검하고, 지울 때 `projinit worktree archive`가 끝내지 않은 작업을 알린다. Orca가 처음 한 번 이 명령의 승인을 묻는다.
- `.worktreeinclude`가 생긴다. git이 무시하는 파일 가운데 새 worktree로 복사할 것(예: `private/`)을 한 줄에 하나씩 적는다.
- PR 단위는 `task`로 둔다. worktree마다 브랜치와 PR이 따로 나오기 때문이다.

**3. 작업마다 worktree를 만든다.** Orca 앱에서 저장소를 더하고 새 worktree를 만들거나, 명령으로 만든다. 명령은 Orca 앱(또는 `orca open`)이 떠 있어야 돈다. worktree 이름이 브랜치 이름이 되므로 `<작업 ID 소문자>-<설명>`으로 짓는다.

```bash
orca repo add --path "$PWD"
orca worktree create --repo path:"$PWD" --name m1-t1-login --setup run
```

- 서로 같은 파일을 고치지 않는 작업을 나란히 맡긴다. 프로젝트의 첫 코드 작업처럼 구조 문서와 테스트 명령을 정하는 작업은 먼저 끝내고 병합한 뒤 나머지를 나눈다. 아니면 두 에이전트가 구조를 따로 정해 병합에서 부딪친다.

**4. 각 worktree에서 에이전트에게 작업을 맡긴다.** "로드맵의 M1-T1을 규칙대로 끝내고 커밋해 줘"처럼 말한다.

- worktree에서는 기록 명령이 작업별 기록 조각(`knowledge/episodic/tasks/<작업 ID>.md`)만 쓴다. 로드맵과 완료 기록은 병합 뒤에 고친다.
- 커밋할 때 pre-commit과 commit-msg가 메인 checkout과 똑같이 검사한다.
- Codex를 샌드박스(`workspace-write`)로 돌리면 딸린 worktree의 git 폴더가 작업 폴더 밖에 있어 커밋이 막힌다. 그때는 Codex가 남긴 변경을 사람이나 Claude Code가 그 worktree에서 커밋한다. 같은 까닭으로 `uv run`으로 부르는 기록 명령도 실패하므로 설치된 `projinit` 실행 파일을 직접 부른다.

**5. PR을 병합하고 기록을 합친다.** PR을 하나씩 병합한 뒤 메인 checkout에서 `projinit task fold`로 조각을 로드맵과 완료 기록에 합치고 커밋한다. 병합한 결과가 검사를 통과하지 못하면(예: 두 에이전트가 다른 import 방식을 골랐다) pre-commit이 병합 커밋을 막으므로 병합에서 맞춘다.

**6. 끝난 worktree를 지운다.** Orca 앱에서 지우거나 `orca worktree rm --worktree path:<폴더> --run-hooks`로 지운다. `--run-hooks`가 있어야 archive 점검이 돌아 끝내지 않은 작업을 알린다.

알려진 문제: 작업 기록 조각만 있을 때 사건 기록이 이전 마일스톤에 적히고(I73), `task fold` 뒤 사건 기록의 조각 링크가 깨진다(I74). 다음 릴리스에서 고친다.

### 문서와 코드가 어긋나지 않게

문서의 링크와 코드의 `@doc:` 주석으로 이어진 문서 절과 심볼은 `projinit trace`로 물을 수 있다.

```sh
uvx --from git+https://github.com/qazcdesnu/ProjInit@v0.15.0 projinit trace src/app.py#login      # 이 함수의 근거 문서 절
uvx --from git+https://github.com/qazcdesnu/ProjInit@v0.15.0 projinit trace knowledge/semantic/design/Auth.md#2-로그인   # 이 절을 구현한 심볼
uvx --from git+https://github.com/qazcdesnu/ProjInit@v0.15.0 projinit trace --all --json   # 모든 포인터
```

작업을 완료하면(`task done`) 그 작업에서 심볼만 바뀌고 이어진 문서 절은 그대로인 포인터(또는 그 반대)를 "다시 볼 문서 절"로 알려 준다. 막지는 않는다. 완료 절차에는 바뀐 동작을 설계·규칙 문서에 반영했는지 적는 정본 병합 단계가 있고, 설계·규칙 문서가 대체된 결정(`S<n>`)을 인용하면 검사가 잡는다.

### 규칙이 프로젝트에서 배우게

검사에 막힌 일, 자율 실행의 멈춤 상한, 갱신 뒤 다시 고친 파일, 작업자 자동 반려는 git 폴더 안(`.git/projinit/signals.jsonl`)에 신호로 쌓인다. 커밋되지 않고 이 컴퓨터에만 있다.

```sh
projinit rules usage            # 규칙 절마다 도운 일, 막은 일, 우회
projinit rules candidates --add # 되풀이된 문제에서 규칙 후보를 골라 검토 대기 목록에 올린다
```

규칙 후보는 `/review`로 사용자가 정한다. 바꾸기로 한 규칙을 고친 커밋은 메시지에 `규칙 후보: R<n>`을 적는다. 규칙 문서를 바꾸는 커밋은 규칙 변경 관문이 본다. 규칙 문서가 기준본의 1.5배를 넘은 뒤 더 늘리거나 한 커밋이 4KB 넘게 늘리는 것, 규칙 문서와 검사 설정을 한 커밋에서 함께 바꾸는 것을 막는다. 명령, 경로, 링크, 절 번호를 지우거나 `<!-- projinit: 보호 -->` 절을 바꾸는 것은 결정된 규칙 후보를 가리킬 때만 통과한다.

ProjInit 자체의 문제가 되풀이되면 개선 보고를 보낼 수 있다. 기본은 끔이다.

```sh
projinit feedback --mode batch  # off(기본), batch(PR 단위가 끝날 때 모아서), now
```

에이전트가 `feedback` skill로 초안을 다듬고 거르기 검사(이메일, 키 모양, 절대 경로, 프로젝트 이름)를 통과시킨 뒤, 보낼 글 전체를 보여 주고 승인받아야 보낸다. `gh`가 있으면 ProjInit 저장소에 이슈를 만들고, 없으면 내용을 채운 이슈 작성 링크를 준다.

### 이미 초기화한 프로젝트를 새 버전으로

그 프로젝트 폴더에서 새 버전으로 갱신 명령을 실행한다.

```sh
uvx --from git+https://github.com/qazcdesnu/ProjInit@v<새 버전> projinit upgrade
```

설정의 버전을 바꾸고 공통 규칙 문서와 자동 검사 장치를 새 버전으로 다시 만든다. 커밋하지 않은 변경이 있으면 진행 중인 작업과 섞이지 않도록 거부한다. 검사 때문에 그 변경을 커밋할 수 없으면 `git stash -u`로 치워 두고 갱신한 뒤, 갱신을 커밋하고 `git stash pop`으로 되돌린다. 이 명령은 커밋하지 않으므로, 끝나면 Claude Code에서 "ProjInit 업데이트를 작업으로 등록해 커밋해 줘"라고 맡긴다. Claude가 바뀐 규칙을 알려 주고 커밋한다. Claude에게 갱신 자체를 맡겨도 된다.

0.4.0 이하에서 올리면 문서 폴더 `docs/`를 지식 저장소 `knowledge/`의 네 폴더(`procedural/` 규칙, `semantic/` 사실·설계, `episodic/` 작업 기록, `prospective/` 로드맵·이슈)로 먼저 옮긴다. 문서 안의 링크, 진입 문서·README·`reference/` 문서의 링크, 코드의 `@doc:` 포인터, 설정의 `paths.docs` 키와 주석의 옛 경로도 함께 고친다. 옮긴 파일도 바뀐 파일로 알린다. 그 밖의 파일(주석, 설정 파일 등)에 남은 옛 경로 `docs/…`는 고치지 않고 파일과 줄을 알려 준다.

갱신은 프로젝트의 문서 인덱스(`knowledge/index.md`)를 고치지 않는다. 새 버전에 생긴 문서(예: 팀 규칙, 사실·결정 목록)를 인덱스가 링크하지 않으면 붙일 줄을 알려 준다.

0.8 이하에서 올리면 진입 문서가 `AGENTS.md`로 바뀌고(`CLAUDE.md`는 `@AGENTS.md`로 가져오는 파일이 된다), Claude Code의 `/start`, `/workflow`, `/review` 명령 파일은 같은 이름의 skill로 바뀐다(0.9.0). `CLAUDE.md`를 손으로 고쳤다면 질문이 남으니, 그 수정을 `AGENTS.md`로 옮길지 정한다.

`--dry-run`을 붙이면 아무것도 바꾸지 않고 바뀔 것만 보여 준다(`init --refresh-common --dry-run`도 같다).

공통 규칙 문서, 진입 문서, skill과 명령, PR 양식, `.claude/settings.json`은 프로젝트에 맞게 고쳐도 된다(0.8.0부터). 갱신은 그 수정을 새 템플릿 위에 다시 얹는다(3-way 병합). ProjInit이 마지막으로 쓴 판은 `.projinit/base/`에 두고 함께 커밋한다. git hook, CI(`verify.yml`), 팀 역할 정의는 검사를 강제하는 장치라 고정이다.

갱신이 사용자 수정을 다시 고치거나 지워야 하면(충돌, 고친 고정 파일, 누가 썼는지 모르는 파일) 그 파일은 그대로 두고 `.projinit/questions.md`에 질문을 남긴다. 질문이 남아 있으면 검사가 막으므로, Claude에게 정리를 맡기면 질문마다 묻고 답대로 고친다.

새 버전이 나오면 GitHub Actions가 갱신 PR을 열어 준다(`.github/workflows/projinit-upgrade.yml`, 기본으로 켜짐). 저장소 Settings → Actions → General에서 "Allow GitHub Actions to create and approve pull requests"를 켜야 PR이 열린다. 그 PR 브랜치에서 Claude에게 "이 갱신 PR을 정리해 줘"라고 맡긴다. 끄려면 `projinit workflow --upgrade-pr off`.

### 초기화가 만드는 것

| 구분 | 파일 |
| --- | --- |
| 진입 문서 | `AGENTS.md`, Claude Code가 그것을 가져오는 `CLAUDE.md` |
| 공통 규칙 문서 | `knowledge/procedural/`의 문서 작업·코드 작업·포인터·작업 관리·커밋·PR·자료 폴더 규칙, 검증 도구 |
| 작업 관리 문서 | `knowledge/index.md`, `knowledge/prospective/Roadmap.md`, `knowledge/episodic/Ongoing.md`, `knowledge/episodic/Done.md`, `knowledge/prospective/Issue.md` |
| 설정 | `projinit.toml` |
| 자동 검사 장치 | `.claude/settings.json`(Stop hook, 세션 시작 안내 hook), `.githooks/pre-commit`, `.githooks/commit-msg`, `.github/workflows/verify.yml`, `.github/pull_request_template.md` |
| 팀(켰을 때) | `.claude/agents/`의 평가자와 작업자 칸(`worker-1` ~ `worker-4`), `.claude/settings.json`의 팀 hook, `team-assign`·`team-review` skill |
| 첫 작업 skill | `.claude/skills/start/SKILL.md` (`/start`) |
| 작업 방식 skill | `.claude/skills/workflow/SKILL.md` (`/workflow`) |
| 검토 skill | `.claude/skills/review/SKILL.md` (`/review`) |
| 절차 skill | `.claude/skills/`의 `facts`(사실·결정 목록 정리), `events`(사건 기록), `recall`(지난 결정 찾기), `feedback`(ProjInit 개선 보고를 승인받고 보내기), `guide`(도움말과 설정 안내), `team-setup`(팀 구성을 리드가 정하고 알리기, Claude Code만). Codex를 켜면 `.agents/skills/`에 같은 본문으로 |

제품 비전, 시스템 구조, 상세 설계 같은 프로젝트 고유 문서는 만들지 않는다. `/start`로 시작하는 첫 작업에서 사용자와 함께 쓴다. 자세한 구성은 [템플릿 구성 설계](knowledge/semantic/design/Templates.md)에 있다.

### 명령

`projinit --help`가 사람이 쓰는 명령, 에이전트가 쓰는 명령, hook과 CI가 부르는 명령을 나눠 보여 준다. 사람이 쓰는 명령은 다음과 같다.

<!-- projinit:help commands -->
| 명령 | 하는 일 |
| --- | --- |
| `projinit init` | 폴더를 초기화하거나 공통 파일을 다시 만든다 |
| `projinit upgrade` | 초기화한 프로젝트를 새 ProjInit 버전으로 올린다 |
| `projinit help` | 주제별 도움말을 보여 준다 |
| `projinit status` | 지금 설정과 할 일을 한 화면에 보여 준다 |
| `projinit workflow` | 작업 방식(PR 단위, 질문 시점, 갱신 PR)을 보거나 바꾼다 |
| `projinit team` | 팀을 켜고 끄고, 역할과 작업자 칸을 보거나 바꾼다 |
| `projinit check` | 모든 검사와 프로젝트의 테스트를 한 번에 돌린다 |
| `projinit memory` | 지난 결정과 사건, 작업 기록을 찾는다 |
| `projinit rules` | 규칙의 쓰임을 세고 규칙 후보를 고른다 |
| `projinit feedback` | 개선 보고 모드를 바꾸고 초안을 다루고 보낸다 |
| `projinit tasks` | 작업의 상태와 지금 시작할 수 있는 작업을 보여 준다 |
| `projinit trace` | 문서 절과 코드를 잇는 포인터를 묻는다 |
<!-- /projinit:help -->

명령마다의 옵션은 `projinit <명령> --help`로 본다. 에이전트가 쓰는 기록 명령(`task`, `issue`, `event`, `fact`, `run`)은 작업 관리 기록을 형식대로 쓰고, 쓴 뒤 검사가 실패하면 되돌린다.

검사 항목과 설정 파일 형식은 [검증 도구](knowledge/procedural/VerificationTools.md)에 있다.

## 규칙 체계

규칙은 모두 지식 저장소 `knowledge/`의 `procedural/` 폴더에 있고, [`AGENTS.md`](AGENTS.md)에서 [문서 인덱스](knowledge/index.md)를 거쳐 찾아간다. 주요 문서는 다음과 같다.

- [문서 작업 규칙](knowledge/procedural/DocumentationRule.md), [코드 작업 규칙](knowledge/procedural/CodeRule.md), [포인터 규약](knowledge/procedural/Traceability.md)
- [작업 관리 규칙](knowledge/procedural/TaskRule.md), [커밋 규칙](knowledge/procedural/CommitRule.md), [PR 규칙](knowledge/procedural/PullRequestRule.md)
- [자료 폴더 규칙](knowledge/procedural/MaterialRule.md)
- [검증 도구](knowledge/procedural/VerificationTools.md)

## ProjInit 개발하기

ProjInit도 자신이 만드는 규칙 체계를 그대로 따르며 개발한다([제품 비전](knowledge/semantic/ProductVision.md)).

```sh
git clone git@github.com:qazcdesnu/ProjInit.git
cd ProjInit
git config core.hooksPath .githooks
uv sync
uv run projinit check
```

테스트는 단위 테스트(`tests/unit/`)와, 실제 프로젝트를 만들어 규칙을 하나씩 일부러 깨뜨려 보는 시나리오 테스트(`tests/scenario/`) 두 종류다. `projinit check`가 둘 다 실행한다.

공통 규칙 문서는 `src/projinit/templates/ko/`가 원본이다. 공통 규칙을 바꿀 때는 템플릿을 고친 뒤 `uv run projinit init --refresh-common`으로 이 저장소의 문서에 반영한다. 구조와 개발 언어 규칙은 [시스템 구조](knowledge/semantic/Architecture.md)에 있다.
