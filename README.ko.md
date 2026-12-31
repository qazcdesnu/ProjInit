# ProjInit

[English](README.md)

ProjInit은 Claude Code, Codex, Antigravity가 글로 적힌 규칙대로 일하게 저장소를 꾸미고, 규칙을 지키는지 검사한다. 명령 하나나 문장 하나로 프로젝트를 시작하면, 에이전트가 함께 계획을 쓰고 작업 하나씩 일하며, hook과 git hook, CI가 어긴 규칙을 잡는다.

> 상태: 최신 릴리스는 `v1.2.1`이다. 진행 상황은 [로드맵](knowledge/prospective/Roadmap.md)에 있다.

## 왜 쓰나

코딩 에이전트는 규칙을 잊고, 세션이 바뀌면 지난 결정을 잃고, 문서와 코드를 어긋나게 둔다. ProjInit은 이것을 외부 서비스 없이 저장소 안에서 막는다.

- **규칙은 문서이고 기계가 지킨다.** 진입 문서 `AGENTS.md`에서 모든 규칙으로 이어진다. 에이전트가 문서를 고칠 때, 턴을 끝낼 때, 커밋할 때, PR을 열 때 검사가 돈다. 실패하면 고치는 법을 알려 준다. 사람이 검사를 기억할 필요가 없다.
- **문서가 먼저다.** 에이전트는 설계를 먼저 쓰고 그다음 코드를 쓴다. 문서는 코드의 심볼을, 코드는 `@doc:` 주석으로 근거 문서를 가리킨다(Python, JavaScript, TypeScript, Rust, C, C++, Go, Java).
- **작업에는 ID와 기록이 있다.** 모든 작업이 로드맵이나 이슈의 ID로 시작하고 끝난다. 작업 기록, 사건, 결정은 명령이 형식대로 쓰므로 새 세션이 멈춘 곳에서 이어 간다.
- **Claude Code, Codex, Antigravity에서 같은 규칙.** 모두 `AGENTS.md`를 읽고 같은 검사를 받는다. 하나로 시작해 나중에 다른 에이전트를 더할 수 있다.
- **새 버전을 따라간다.** `projinit upgrade`가 프로젝트를 새 버전으로 올리고, 규칙에 손댄 것은 그대로 살린다.

## 시작하기

터미널로 시작하려면 [uv](https://docs.astral.sh/uv/)와 git이 있어야 한다. 나머지 두 길은 GitHub 계정과 Claude Code만 있으면 된다. [필요한 것](#필요한-것)을 본다.

### 1. 템플릿 저장소로 시작하기

[projinit-template](https://github.com/qazcdesnu/projinit-template)에서 **Use this template**을 누른다. 이미 초기화된 저장소가 내 계정에 생긴다. 그 저장소를 Claude Code에서 열고 `/start`를 입력한다.

### 2. Claude Code 웹에 문장 하나 붙여 넣기

GitHub에 빈 저장소를 만들고 [Claude Code 웹](https://claude.ai/code)에서 열어 아래 문장을 붙여 넣는다.

```text
이 저장소를 ProjInit으로 초기화해 줘. `uvx --from git+https://github.com/qazcdesnu/ProjInit@v1.2.1 projinit init`을 실행하고, 끝나면 AGENTS.md를 읽고 첫 작업(/start)을 시작해 줘.
```

### 3. 터미널에서 시작하기

```sh
uvx --from git+https://github.com/qazcdesnu/ProjInit@v1.2.1 projinit init --root ~/my-project
cd ~/my-project
claude
```

그다음 `/start`를 입력한다(Codex는 `$start`). Codex는 사용자가 승인한 hook만 돌린다. 폴더를 신뢰한 뒤 'Hooks need review' 화면이 나오면 'Trust all and continue'를 고른다(ProjInit의 hook은 3개, 팀을 켜면 8개다. 남이 만든 저장소이거나 수가 다르면 'Review hooks'에서 명령을 먼저 본다). 화면을 지나쳤으면 `/hooks`를 입력하고 `t`를 누른다. Antigravity에서는 폴더를 열고 신뢰한 뒤(신뢰한 폴더에서만 hook이 돈다) `/start`를 입력한다. 처음 실행할 때는 ProjInit과 언어별 문법 패키지를 받느라 시간이 걸린다. 그다음부터는 캐시를 쓴다.

쓸 만한 옵션: Codex도 쓰려면 `--agent claude --agent codex`(Antigravity는 `--agent antigravity`, 쓰는 에이전트를 모두 준다), 원격 저장소가 이미 있으면 `--repository <주소>`. 없으면 나중에 `projinit.toml`의 `template.repository`를 고치고 `projinit init --refresh-common`을 실행한다. 언어는 컴퓨터의 언어 설정을 따르고, 정하려면 `--language ko|en`을 준다.

### `/start` 뒤에 일어나는 일

에이전트가 하나만 묻는다. 무엇을 만들고 싶은지다. 한두 문장이면 되고 모르는 것은 정하지 않아도 된다. 그다음 함께 제품 비전과 첫 로드맵을 쓴다.

첫 마일스톤을 시작하기 전에 아래 설정을 보여 주고 묻는다. "모두 기본으로"라고 하면 넘어가고, 고른 것만 하나씩 묻는다. 나중에 다시 보려면 "설정 안내 다시 보여 줘"라고 하거나 `/guide`를 입력한다.

<!-- projinit:help setup -->
| 설정 | 쉬운 설명 | 기본 |
| --- | --- | --- |
| 참고 자료 `reference/` | 개발 중에 계속 볼 자료(명세, 논문, 웹 페이지 저장본)를 두는 곳 | 비어 있음 |
| 기존 프로젝트 `legacy/` | ProjInit 없이 하던 프로젝트를 넣으면 그것을 보고 시작한다 | 비어 있음 |
| 로컬 자료 `private/` | 저장소에 올리면 안 되는 자료(계약서, 내부 문서)를 두는 곳. 커밋되지 않는다 | 비어 있음 |
| 작업 방식(PR 단위, 질문 시점) | 작업 하나마다 확인받을지, 마일스톤 끝까지 맡길지 정한다. | 작업마다, 바로 묻기 |
| 팀 | 에이전트 여럿이 나눠 일하고 평가자가 검토한다. 비용이 약 2배다. | 끔 |
| 개선 보고 | ProjInit 자체의 문제를 정리해 ProjInit 저장소에 보낸다. 승인해야만 보낸다. | 끔 |
| 지원 에이전트 | Claude Code, Codex, Antigravity 가운데 무엇을 쓸지 정한다. 나중에 더하거나 뺄 수 있다. | Claude Code만 |
| 갱신 | ProjInit 새 버전이 나오면 프로젝트의 규칙과 검사 장치를 새 버전으로 올린다. | - |
| 언어 | 문서와 기록, 명령의 메시지에 쓰는 언어. 초기화할 때 정해지고 나중에 바꿀 수 없다(`projinit.toml`의 `language`) | 초기화할 때 고른 값 |
<!-- /projinit:help -->

에이전트가 첫 작업을 커밋하고 PR을 연다.

## 초기화가 만드는 것

| 구분 | 파일 |
| --- | --- |
| 진입 문서 | `AGENTS.md`, 그것을 `@AGENTS.md`로 Claude Code에 가져오는 `CLAUDE.md` |
| 규칙 문서 | `knowledge/procedural/`: 문서 작업·코드 작업·포인터·작업 관리·커밋·PR·자료 폴더 규칙, 검증 도구 |
| 작업 문서 | `knowledge/index.md`, `knowledge/prospective/Roadmap.md`, `knowledge/prospective/Issue.md`, `knowledge/episodic/Ongoing.md`, `knowledge/episodic/Done.md` |
| 설정 | `projinit.toml` |
| 자동 검사 | `.claude/settings.json`의 hook(Codex는 `.codex/hooks.json`, Antigravity는 `.agents/hooks.json`), `.githooks/pre-commit`, `.githooks/commit-msg`, `.github/workflows/verify.yml`, `.github/pull_request_template.md` |
| skill | `.claude/skills/`의 `start`, `guide`, `workflow`, `review`, `facts`, `events`, `recall`, `feedback`(Codex와 Antigravity는 함께 쓰는 `.agents/skills/`), `team-setup` |
| 팀(켰을 때) | `.claude/agents/`의 평가자와 작업자 칸, 팀 hook, `team-assign`·`team-review` skill |

지식 저장소 `knowledge/`는 네 폴더다: `procedural/`(규칙), `semantic/`(사실과 설계), `episodic/`(작업 기록과 사건), `prospective/`(로드맵, 이슈, 검토 대기).

제품 비전이나 설계처럼 프로젝트 고유 문서는 만들지 않는다. `/start`로 시작하는 첫 작업에서 에이전트와 함께 쓴다. 자세한 구성은 [템플릿 구성 설계](knowledge/semantic/design/Templates.md)에 있다.

## 매일 쓰는 흐름

1. **작업을 맡긴다.** "M1-T2 해 줘"나 "다음 작업 진행해 줘"라고 한다. 에이전트는 `projinit task start`로 시작하고, 의존 작업이 끝나지 않았으면 명령이 거부한다.
2. **설계를 쓰고 코드를 쓴다.** 에이전트는 필요한 규칙만 읽고, 설계 문서를 쓰거나 고친 뒤 코드를 쓴다.
3. **검사는 알아서 돈다.** 문서를 고친 직후, 턴을 끝낼 때, 커밋할 때(pre-commit, commit-msg), PR에서(GitHub Actions).
4. **끝낸다.** `projinit task done`이 기록을 완료 목록으로 옮기고 작업의 완료 조건 명령을 돌린다. 이어진 코드만 바뀌고 글은 그대로인 문서 절(또는 그 반대)도 알려 준다.
5. **검토하고 병합한다.** 작업마다 브랜치가 하나이고, 커밋 제목은 작업 ID로 시작하고, PR이 하나다. 사람이 검토하고 병합한다.

새 세션은 기록에서 일을 이어받는다. 작업을 시작할 때 에이전트가 지난 결정과 사건을 스스로 찾는다(`recall`).

### 도움말과 지금 상태

안내는 모두 도움말 한 벌에 있다. 에이전트에게 물어도(`/guide`), 터미널에서 쳐도 같은 글이 나온다.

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
| `agents` | 지원 에이전트 | Claude Code, Codex, Antigravity 가운데 무엇을 쓸지 정한다. 나중에 더하거나 뺄 수 있다. |
| `upgrade` | 갱신 | ProjInit 새 버전이 나오면 프로젝트의 규칙과 검사 장치를 새 버전으로 올린다. |
| `feedback` | 개선 보고 | ProjInit 자체의 문제를 정리해 ProjInit 저장소에 보낸다. 승인해야만 보낸다. |
| `rules` | 규칙 바꾸기 | 되풀이된 문제에서 규칙 후보를 고르고, 사용자가 정한 것만 규칙에 넣는다. |
| `memory` | 기억 | 지난 결정과 사건, 작업 기록은 모두 저장소의 문서에 남고, 검색으로 찾는다. |
| `checks` | 검사 | 규칙을 지켰는지 자동으로 검사하고, 실패하면 고치는 법을 알려 준다. |
| `terms` | 용어 | ProjInit의 문서와 도움말에 나오는 낱말을 한 줄씩 푼다. |
<!-- /projinit:help -->

프로젝트 폴더에서는 `projinit` 자리에 그 프로젝트의 실행 명령을 쓴다. `projinit.toml`의 버전에 맞춘 `uvx --from git+https://github.com/qazcdesnu/ProjInit@v<버전> projinit`이고, 도움말이 보여 주는 명령에는 이미 들어가 있다.

## 자료 폴더

에이전트가 볼 자료는 아래 폴더에 둔다. 첫 작업에서 에이전트가 먼저 읽고, 세션을 시작할 때마다 hook이 어떤 자료가 있는지 알려 준다.

| 폴더 | 넣는 것 | 커밋 |
| --- | --- | --- |
| `reference/` | 계속 볼 자료: 조사 메모, 명세, 논문, API 문서, 웹 페이지 저장본 | 한다 |
| `legacy/<이름>/` | ProjInit 없이 하던 기존 프로젝트. 에이전트가 그것을 보고 시작하고, 넣은 뒤로는 고치지 않는다 | 한다 |
| `private/` | 커밋하면 안 되는 로컬 자료: 계약서, 내부 문서, 고객 데이터 샘플 | 안 한다 |
| `localdata/` | 프로그램이 만들거나 쓰는 데이터: 로컬 DB, 캐시, 실행 결과 | 안 한다 |
| 저장소 밖 | 비밀값: API 키, 비밀번호, 인증서, 토큰. 사용자 설정 폴더나 비밀 보관소에 둔다 | - |

예를 들어 명세 하나와 기존 프로젝트로 시작하려면:

```sh
mkdir -p ~/my-project/reference ~/my-project/legacy
cp ~/Downloads/payment-api.pdf ~/my-project/reference/
rsync -a --exclude .git --exclude node_modules ~/old-project/ ~/my-project/legacy/old-project/
uvx --from git+https://github.com/qazcdesnu/ProjInit@v1.2.1 projinit init --root ~/my-project
```

- 에이전트가 바로 읽는 형식은 텍스트, 마크다운, CSV, JSON, PDF, 이미지다. 워드·엑셀·파워포인트·한글 파일은 PDF나 마크다운, CSV로 바꿔 넣는다.
- 자료마다 무엇에 쓰는지는 에이전트가 `knowledge/semantic/Reference.md`에 정리한다. 에이전트가 웹에서 조사한 결과가 결정의 근거가 되면 `reference/research/`에 조사 메모로 남긴다.
- 자료는 언제든 더한다. 에이전트에게 "reference에 결제 API 명세 넣었어. 결제 기능 설계에 써 줘"처럼 맡기는 것이 가장 쉽다.
- `.gitignore`에 `/private/`와 `/localdata/`가 이미 있고, 그 안의 파일을 커밋하면 검사가 막는다. 문서는 `private/` 안을 링크하지 않는다.
- `private/`의 파일도 에이전트가 읽으면 모델로 전송된다. 비밀값은 넣지 않는다. 비밀값처럼 보이는 이름(`.env`, `*.pem`, `*.key` 등)이 있으면 검사와 갱신이 알린다. 다른 컴퓨터와 클라우드 세션에는 이 폴더가 없다.
- 폴더 이름은 `projinit.toml`의 `[paths]`에 있다. 앱 데이터를 다른 곳에 두려면 `data = "var/app-data"`, 데이터 폴더를 쓰지 않으려면 `data = ""`.

규칙은 [자료 폴더 규칙](knowledge/procedural/MaterialRule.md)에 있다.

## 긴 작업 맡기기

기본은 에이전트가 작업 하나를 끝내고 PR을 연 뒤 돌아오는 것이다. 마일스톤을 통째로 맡기려면 `/workflow`(Codex는 `$workflow`)나 아래 명령으로 두 설정을 바꾼다.

| 설정 | 값 | 뜻 |
| --- | --- | --- |
| PR 단위 `pr_unit` | `task` (기본) | 작업마다 브랜치 하나와 PR 하나. |
| | `milestone` | 마일스톤마다 브랜치 하나와 PR 하나. 에이전트가 마일스톤의 작업을 차례로 한다. |
| 질문 시점 `questions` | `now` (기본) | 정할 것이 생기면 바로 멈추고 묻는다. |
| | `batch` | 나중에 바꾸기 쉬운 결정은 권장안으로 정하고 계속한 뒤, PR 단위가 끝날 때 모아서 묻는다. |

```sh
projinit workflow                                      # 지금 값
projinit workflow --pr-unit milestone --questions batch
```

- "M2를 끝까지 진행해 줘"라고 맡긴다. 범위 안에 남은 작업이 있으면 Stop hook이 에이전트를 멈추지 않게 한다. 실행은 `knowledge/episodic/AutonomousRunLog.md`에 남는다.
- 미룬 결정(이름, 문구, 기본값)은 `knowledge/prospective/ReviewQueue.md`에 쌓인다. 외부 서비스, 비용, 지우기, 보안, 공개 인터페이스에 관한 결정은 미루지 않고 그 작업을 멈춘다.
- 범위가 끝나면 에이전트가 미룬 결정을 하나씩 묻는다. 직접 보려면 `/review`를 입력한다.
- 남은 작업이 모두 결정에 걸렸거나, 같은 검사 실패를 고치지 못하거나, `now`인데 물을 것이 생기면 에이전트는 멈추고 이유를 말한다. "이어서 진행해 줘"나 "여기서 멈춰"라고 답한다.
- PR 단위는 새 단위에 맞는 브랜치에서만 바뀌고, 맞지 않으면 명령이 이유를 알려 준다. 질문 시점은 언제든 바꾼다.

로드맵 작업 아래에 선택 필드를 적으면 기계가 순서와 완료를 판정한다.

```markdown
- [ ] M2-T3 결제 API 오류 처리
  - 의존: M2-T1
  - 쓰기 범위: `src/api/**`, `tests/api/**`
  - 완료 조건: `uv run pytest tests/api`
```

`projinit tasks --ready`가 지금 시작할 수 있는 작업을 보여 준다. 규칙은 [작업 관리 규칙](knowledge/procedural/TaskRule.md) 4.10~4.13절과 [PR 규칙](knowledge/procedural/PullRequestRule.md) 6절에 있다.

## 새 버전으로 올리기

프로젝트 폴더에서 새 버전의 갱신을 실행한다.

```sh
uvx --from git+https://github.com/qazcdesnu/ProjInit@v<새 버전> projinit upgrade --dry-run   # 바뀔 것만 보여 준다
uvx --from git+https://github.com/qazcdesnu/ProjInit@v<새 버전> projinit upgrade
```

그다음 에이전트에게 "ProjInit 업데이트를 작업으로 등록해 커밋해 줘"라고 한다. "ProjInit 새 버전으로 올려 줘"라고 통째로 맡겨도 된다.

- 커밋하지 않은 변경이 있으면 거부한다. 먼저 커밋하거나 `git stash -u`로 치워 두고, 갱신을 커밋한 뒤 `git stash pop`으로 되돌린다.
- 진입 문서, 규칙 문서, skill, PR 양식, `.claude/settings.json`은 고쳐도 된다. 갱신이 그 수정을 새 판 위에 다시 얹는다(3-way 병합, 기준본은 `.projinit/base/`). git hook, CI(`verify.yml`), 팀 역할 정의는 검사를 강제하는 장치라 고치지 않는다.
- 수정과 새 판이 부딪치면 그 파일을 두고 `.projinit/questions.md`에 질문을 남긴다. 답할 때까지 검사가 막고, 에이전트가 질문마다 묻고 고친다.
- 갱신은 문서 인덱스(`knowledge/index.md`)를 고치지 않는다. 새 판에 문서가 생기면 더할 줄을 알려 준다.
- 오래된 프로젝트도 옮겨 준다. 0.4 이하는 `docs/`를 `knowledge/`로, 0.8 이하는 진입 문서를 `AGENTS.md`로 바꾼다.

**갱신 PR.** 새 버전이 나오면 GitHub Actions가 갱신 PR을 연다(`.github/workflows/projinit-upgrade.yml`, 기본으로 켜짐). 저장소 Settings → Actions → General에서 "Allow GitHub Actions to create and approve pull requests"를 켜야 열린다. 그 PR 브랜치에서 "이 갱신 PR을 정리해 줘"라고 맡긴다. 끄려면 `projinit workflow --upgrade-pr off`.

### 1.x 안에서 지키는 것

1.0부터 다음은 1.x 안에서 깨지지 않는다.

- `projinit.toml`의 설정 키와 뜻(`[feedback]`, `[team]` 포함)
- `knowledge/`의 네 폴더와 공통 문서의 경로(`Board.md` 포함, `TeamRule.md` 제외)
- 기록 형식: 작업 ID, 진행 중·완료 기록, 작업 기록 조각(`knowledge/episodic/tasks/<ID>.md`)과 `task fold`, 사건 기록, 사실·결정 목록, blackboard(`Board.md`)의 맡긴 일 기본 형식
- 포인터 문법: 문서에서 심볼로 가는 링크, `@doc:`, `@stub:`
- 사람이 쓰는 명령(`team`, `init --team` 포함), 기록 명령(`task`, `issue`, `event`, `fact`, `run`), hook이 부르는 명령(`check`, `commits`, `commit-msg`, `pr-order`, `context`)의 이름, 옵션, 종료 코드, `--json` 출력
- 갱신은 사용자 문서를 고치지 않고, 사용자가 고친 관리 파일을 잃지 않는다
- 개선 보고는 기본 `off`이고, 자동으로 보내지 않으며, 보내기 전에 글 전체를 보여 준다

약속하지 않는 것: 팀의 내부 구현(역할 본문, 평가 방식, 보고 문구, 내부 팀 hook `team-board`·`team-guard`·`team-report`, `TeamRule.md`), Orca 결합, 메시지와 도움말의 문장, 파이썬 함수와 모듈, 규칙 문서의 문장(경로와 절 번호는 지킨다).

약속한 이름을 바꿔야 하면 새 이름을 더하고 옛 이름은 1.x 내내 받는다. 설정은 `upgrade`가 새 이름으로 옮긴다. 지우는 것은 2.0에서만 한다. 공개 표면을 저장해 둔 목록과 테스트가 견주므로 실수로 사라지지 않는다. 자세한 것은 `projinit help upgrade`와 [호환성 약속 설계](knowledge/semantic/design/Compatibility.md)에 있다.

## 클라우드에서 쓰기

Claude Code 웹과 모바일 앱의 클라우드 세션에서도 그대로 쓴다. 규칙과 기억이 모두 저장소에 있기 때문이다. 다른 점은 다음과 같다.

- 클라우드 세션은 `claude/…` 브랜치에서 일한다. 이런 브랜치는 브랜치 이름 검사를 건너뛰고 PR 제목으로 작업 ID를 확인한다. 다른 이름을 정해 주는 환경이면 `[workflow] host_branches`에 패턴을 더한다.
- 새로 클론한 저장소에는 git hook 경로가 없는데, 세션 시작 hook이 설정해 준다.
- 클라우드의 GitHub 프록시가 `gh pr create`를 막으므로, 에이전트가 `gh api`로 PR을 만들거나 세션 화면의 Create PR을 쓴다.
- 클라우드에서는 태그를 push할 수 없다. 태그와 릴리스는 자기 컴퓨터에서 만든다.
- `private/`는 클라우드에 없다.
- 팀은 저장소 하나로 연 세션에서만 돈다.

## 팀으로 일하기

> 기본은 꺼져 있다. 켜면 Claude Code, Codex, Antigravity 가운데 쓰는 에이전트 모두에서 돈다. 혼자 할 때보다 비용이 약 2배 든다. 작고 순서가 정해진 일은 혼자가 낫다.

세션 하나(리드)가 일을 나눠 서브에이전트(작업자)에게 맡기고, 평가 서브에이전트(평가자)가 작업자의 보고를 검토한 뒤 리드가 받아들여 커밋한다.

**큰 마일스톤에만 쓴다.** 혼자 몇 분에 끝나는 과제로 세 번 견줬더니 품질은 같고 비용은 팀이 1.9~2.6배였다([팀 설계](knowledge/semantic/design/Team.md) 11절).

"팀으로 일하자"라고 하면 된다(`/team-setup`). 리드가 역할과 범위를 정해 팀을 켜고 무엇을 정했는지 알린다. **처음 켰을 때만 세션을 한 번 다시 연다.** 작업자 칸과 팀 hook은 세션을 시작할 때 읽히기 때문이다. Codex에서는 팀 hook을 `/hooks`에서 한 번 승인한다. 그다음 "M2 진행해 줘"라고 한다.

- 리드는 맡긴 일을 `knowledge/episodic/Board.md`에 적고, 쓰기 범위가 겹치지 않는 작업자를 함께 띄운다. 그래서 팀을 켜면 PR 단위가 `milestone`이 된다.
- hook이 작업자를 역할의 범위 안에 두고 git 쓰기를 막는다. 커밋은 리드만 한다.
- 역할과 범위는 리드가 바꾸고 까닭을 알린다. 바꾸고 싶으면 "프론트엔드를 화면과 스타일 둘로 나눠"처럼 말한다.

직접 바꿀 때는 명령을 쓰거나 `projinit.toml`의 `[team]`을 고친다.

```sh
projinit team role add core --paths "src/core/**" "tests/core/**" --description "계산 함수"
projinit team set --slots 6   # 작업자 칸 수(기본 4)
projinit team on              # 끄려면 team off. 처음부터 켜려면 init --team
projinit team                 # 지금 스펙과 칸마다 배정된 역할
```

규칙은 [팀 규칙](knowledge/procedural/TeamRule.md)에 있다.

## Orca와 함께 쓰기

[Orca](https://github.com/stablyai/orca)는 작업마다 git worktree를 하나씩 만들어 Claude Code와 Codex를 나란히 돌리는 데스크톱 앱이다. ProjInit은 Orca가 worktree를 만들고 지울 때 강제 장치를 점검하고, 여러 worktree의 기록이 병합할 때 부딪치지 않게 한다. Orca 결합은 1.x 호환성 약속에 들지 않는다.

**1. Orca를 깔고 원하지 않는 것을 끈다.** `brew install --cask stablyai/orca/orca`로 깐다(이름만 `orca`인 Homebrew 패키지는 다른 도구다). Orca는 처음 띄우자마자 묻지 않고 다음을 한다.

| Orca가 하는 일 | 끄는 법 |
| --- | --- |
| `~/.claude/settings.json`과 `~/.codex`에 자기 hook과 상태줄을 쓰고, Codex 설정에는 그 hook을 신뢰한다고 적는다 | Orca 안에서 띄운 에이전트의 상태를 알리는 hook이고, Orca 밖의 세션에서는 아무것도 하지 않는다. ProjInit의 hook과 함께 돈다. 원하지 않으면 `orca agent hooks off` 또는 Settings → Agents → Agent status hooks로 끈다. 끄면 상태 표시가 화면 읽기로 바뀐다 |
| 에이전트를 권한 확인 없이 띄운다(Claude Code는 Bypass Permissions 모드). ProjInit의 hook은 그대로 돌지만 위험한 명령도 묻지 않고 실행한다 | Settings에서 에이전트 권한을 에이전트 자신의 설정을 따르게 바꾼다(`agentPermissionDefault`를 `own`으로). 그러면 `.claude/settings.local.json` 같은 프로젝트 권한 설정을 따르고, 그 파일을 `.worktreeinclude`에 적으면 새 worktree로 복사된다 |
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

**3. 작업마다 worktree를 만든다.** Orca 앱에서 만들거나 명령으로 만든다. 명령은 Orca 앱(또는 `orca open`)이 떠 있어야 돈다. worktree 이름이 브랜치 이름이 되므로 `<작업 ID 소문자>-<설명>`으로 짓는다.

```bash
orca repo add --path "$PWD"
orca worktree create --repo path:"$PWD" --name m1-t1-login --setup run
```

서로 같은 파일을 고치지 않는 작업만 나란히 맡긴다. 첫 코드 작업처럼 구조 문서와 테스트 명령을 정하는 작업은 먼저 끝내고 병합한다. 아니면 두 에이전트가 구조를 따로 정해 병합에서 부딪친다.

**4. 각 worktree의 에이전트에게 작업을 맡긴다.** "로드맵의 M1-T1을 규칙대로 끝내고 커밋해 줘"처럼 말한다.

- worktree에서는 기록 명령이 작업별 기록 조각(`knowledge/episodic/tasks/<작업 ID>.md`)만 쓴다. 로드맵과 완료 기록은 병합 뒤에 고친다.
- 커밋할 때 pre-commit과 commit-msg가 메인 checkout과 똑같이 검사한다.
- Codex를 샌드박스(`workspace-write`)로 돌리면 딸린 worktree의 git 폴더가 작업 폴더 밖에 있어 커밋이 막힌다. 그때는 Codex가 남긴 변경을 사람이나 Claude Code가 커밋한다. 같은 까닭으로 `uv run`으로 부르는 기록 명령도 실패하므로 설치된 `projinit`을 직접 부른다.

**5. PR을 병합하고 기록을 합친다.** PR을 하나씩 병합한 뒤 메인 checkout에서 `projinit task fold`로 조각을 로드맵과 완료 기록에 합치고 커밋한다. 병합한 결과가 검사를 통과하지 못하면(예: 두 에이전트가 다른 import 방식을 골랐다) pre-commit이 병합 커밋을 막으므로 병합에서 맞춘다.

**6. 끝난 worktree를 지운다.** Orca 앱에서 지우거나 `orca worktree rm --worktree path:<폴더> --run-hooks`로 지운다. `--run-hooks`가 있어야 archive 점검이 돈다.

## 그 밖의 기능

**플러그인: 말로 쓰기.** ProjInit 저장소는 플러그인 마켓이기도 하다. `projinit` 플러그인을 설치하면 터미널 없이 말로 초기화하고 갱신하고 설정을 묻는다. 검사는 각 프로젝트에 들어가므로 플러그인이 없는 사람도 같은 검사를 받는다.

```text
/plugin install projinit --marketplace qazcdesnu/ProjInit
```

Codex에서는 `codex plugin marketplace add qazcdesnu/ProjInit` 뒤 `codex plugin add projinit@projinit`. skill은 `projinit-init`, `projinit-upgrade`, `projinit-help`다.

**지난 결정 찾기.** 모든 것이 저장소의 문서에 남는다. 이렇게 찾는다.

```sh
projinit memory search "검색 색인 임베딩" --kind semantic
```

낱말마다 그 말로 시작하는 말을 찾으므로 `색인`으로 `색인은`도 찾는다. 뜻으로 찾지는 않는다. 설치할 색인이나 임베딩 모델이 없다.

**문서와 코드가 어긋나지 않게.** `projinit trace`가 문서 절과 `@doc:` 주석 사이의 링크를 따라간다.

```sh
projinit trace src/app.py#login                                # 이 함수의 근거 문서 절
projinit trace knowledge/semantic/design/Auth.md#2-로그인        # 이 절을 구현한 심볼
projinit trace --all --json                                    # 모든 포인터
```

**프로젝트에서 배우는 규칙.** 막힌 일, 멈춤 상한, 갱신 뒤 다시 고친 파일, 반려된 작업자는 `.git/projinit/signals.jsonl`에 신호로 쌓인다. 이 컴퓨터에만 있다.

```sh
projinit rules usage             # 규칙 절마다 도운 일, 막은 일, 우회
projinit rules candidates --add  # 되풀이된 문제를 검토 대기의 규칙 후보로
```

후보는 `/review`로 사용자가 정한다. 관문이 규칙 문서가 늘어나는 빠르기를 제한하고, 정한 후보 없이 규칙 내용을 지우는 것을 막는다.

**ProjInit 개선 보고.** ProjInit 자체의 문제가 되풀이되면 에이전트가 ProjInit 저장소에 보낼 글로 정리한다. 기본은 끔이다.

```sh
projinit feedback --mode batch   # off(기본), batch(PR 단위가 끝날 때 모아서), now
```

에이전트가 초안을 거르고(이메일, 키 모양, 절대 경로, 프로젝트 이름) 글 전체를 보여 준 뒤 승인받아야 보낸다.

## 명령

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

명령마다의 옵션은 `projinit <명령> --help`로 본다. 에이전트는 `task`, `issue`, `event`, `fact`, `run`으로 기록을 쓰고, 이 명령들은 형식을 지키며 검사가 실패하면 되돌린다. 검사 항목과 설정 파일 형식은 [검증 도구](knowledge/procedural/VerificationTools.md)에 있다.

## 필요한 것

- [uv](https://docs.astral.sh/uv/): ProjInit과 검사를 실행한다
- git
- [Claude Code](https://code.claude.com/), Codex, [Antigravity](https://antigravity.google/) 가운데 하나
- GitHub CLI `gh`: PR을 만들 때(선택)

macOS, Ubuntu, Windows에서 쓴다. 세 운영체제에서 초기화부터 첫 커밋까지를 CI로 확인한다. Windows에서는:

- [Git for Windows](https://gitforwindows.org/)가 있어야 한다. git hook, 완료 조건, 검사 명령이 그 안의 `sh`로 돈다.
- 첫 커밋 때 hook에 실행 권한이 없다는 안내가 나오면 `git update-index --chmod=+x .githooks/pre-commit .githooks/commit-msg`를 한 번 실행한다.
- Windows의 Claude Code, Codex, Antigravity가 hook을 부르는 것까지는 아직 확인하지 않았다.

## ProjInit 개발하기

ProjInit도 자신이 만드는 규칙 체계로 개발한다. [진입 문서](AGENTS.md), [문서 인덱스](knowledge/index.md), [제품 비전](knowledge/semantic/ProductVision.md)에서 시작한다.

```sh
git clone git@github.com:qazcdesnu/ProjInit.git
cd ProjInit
git config core.hooksPath .githooks
uv sync
uv run projinit check
```

`projinit check`는 단위 테스트(`tests/unit/`)와, 실제 프로젝트를 만들어 규칙을 일부러 깨뜨려 보는 시나리오 테스트(`tests/scenario/`)를 돌린다. 공통 규칙 문서는 `src/projinit/templates/<언어>/`(`ko`, `en`)가 원본이다. 공통 규칙을 바꾸려면 템플릿을 고친 뒤 `uv run projinit init --refresh-common`을 실행한다. 구조는 [시스템 구조](knowledge/semantic/Architecture.md)에 있다.
