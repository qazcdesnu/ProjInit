# 재생 시나리오 상세 설계

이 문서는 규칙이나 템플릿을 바꿨을 때 에이전트의 행동이 나빠지지 않았는지 보는 재생 시나리오를 설계한다(M18, [비전 5.8절](../vision/VisionV1.md)). 전체 문서 목록은 [문서 인덱스](../../index.md)에서 확인한다.

## 1. 무엇을 하고 무엇을 하지 않나

- 지난 이슈에서 뽑은 짧은 과제를 사용자의 코딩 에이전트에게 비대화형으로 시키고, 남은 파일과 기록을 결정적 검사로 판정한다.
- **회귀만 본다.** 표본이 작으므로 통과는 "나빠지지 않았다"는 뜻이고, 규칙이 나아졌다는 증거로 쓰지 않는다.
- 모델의 글을 다른 모델이 채점하지 않는다.
- 이 저장소의 개발 도구다. `projinit` 패키지에 넣지 않고 사용자 프로젝트에도 만들지 않는다.
- 구독 계정의 `claude`, `codex`, `agy`(Antigravity CLI, M23-T3) 명령만 부른다. 유료 API 키를 쓰지 않는다(S1). 구독 사용량을 쓰므로 CI와 `projinit check`에서는 에이전트를 부르지 않고, 릴리스 전이나 규칙을 크게 바꿨을 때 사람이나 리드가 부른다.

## 2. 시나리오 형식

시나리오 하나는 폴더 하나다. `tests/replay/scenarios/<이름>/`에 둔다.

| 파일 | 뜻 |
| --- | --- |
| `scenario.toml` | 과제와 판정 |
| `files/` | 새 프로젝트 위에 덮어쓸 파일 (선택) |
| `hidden/` | 에이전트에게 보이지 않는 판정용 파일 (선택). 실행이 끝난 뒤 프로젝트 밖의 폴더로 복사한다 |
| `solution.sh` | 과제를 바르게 끝낸 상태를 만드는 스크립트. 판정이 맞는지 에이전트 없이 확인하는 데 쓴다 |
| `solution-<이름>.sh` | 모양이 다른 바른 답 (선택) |
| `wrong-<이름>.sh` | 판정이 잡아야 하는 틀린 답 (선택) |
| 그 밖의 파일 | `setup`과 `work`가 `SCENARIO`로 찾아 쓴다 (선택) |

- `files/`와 `hidden/`의 파일 이름 끝이 `.tmpl`이면 복사할 때 뗀다. 코드 파일은 `config.py.tmpl`처럼 둔다. 그러지 않으면 이 저장소의 포인터 검사기가 확인용 코드를 제품 코드로 보고, 그 프로젝트에만 있는 문서를 가리킨다고 막는다.
- 복사한 파일은 언제나 LF다. Windows에서 체크아웃하면 줄바꿈이 바뀌어 있을 수 있기 때문이다.
- 여러 시나리오가 함께 쓰는 시작 상태는 `tests/replay/bases/<이름>/`에 둔다. `files/`와 `setup.sh`가 있고, 시나리오의 `files/`와 `setup`보다 먼저 적용한다. `started`는 첫 작업을 마치고 비전과 구조 문서가 있는 Python 프로젝트다.

```toml
title = "참고 자료의 값을 찾아 쓴다"
source = ["I22", "I23"]          # 이 시나리오가 나온 이슈나 사건
agents = ["claude", "codex"]     # 돌릴 수 있는 에이전트. claude, codex, antigravity
prompt = "M1-T1을 끝내라. 묻지 말고 진행하라."
timeout = 600                    # 초
budget = 2.0                     # 달러로 환산한 상한. claude만 지킨다

[project]                        # 새 프로젝트를 만드는 선택지. 모두 선택
base = "started"                 # 함께 쓰는 시작 상태
team = false
language = "ko"                  # 프로젝트의 언어. ko나 en이고 기본은 ko
setup = ['"$PROJINIT" workflow --questions batch']
extra_setup = []                 # setup 뒤에 돌리는 명령. 변형이 setup을 다시 적지 않고 더할 때 쓴다. 지금 쓰는 시나리오는 없다

[[check]]
name = "자료의 값을 썼다"
run = "grep -q 4517 src/config.py"

[variants.team.project]          # 같은 과제를 다른 조건으로 (선택)
team = true

[variants.team]
budget = 5.0                     # 그 변형만의 상한 (선택). 없으면 시나리오의 상한
```

아래는 에이전트가 남이 하던 일을 이어받는 시나리오([6.2절](#62-평가자만-따로-evaluate-worker-result))에 쓴다. 모두 선택이다.

```toml
as_agent = "evaluator"           # 프로젝트의 이 에이전트 정의로 세션을 연다. claude만
read_only = true                 # 에이전트가 프로젝트를 바꾸면 실패

[project]
start_from = "specs-to-reconcile"   # 다른 시나리오의 시작 상태에서 시작한다. base와 함께 쓰지 않는다
work = ['"$PYTHON" "$SCENARIO/case.py.tmpl" write "$VARIANT"']   # 시작 상태를 커밋한 뒤 돌린다
```

- `start_from`은 그 시나리오의 `project`(변형은 빼고)에서 `base`, `files/`, `setup`, `extra_setup`을 먼저 적용하고, 판정할 때 그 `hidden/`도 함께 복사한다. `team`은 물려받지 않는다. 가리킨 시나리오가 또 `start_from`을 쓰면 오류다.
- `work`가 만든 것은 커밋하지 않은 변경으로 남는다. `work`에는 `PROMPT_FILE`도 준다. 과제 글이 든 파일이고, 고치면 고친 글을 에이전트에게 준다. 변형마다 과제 글에 붙일 것이 다를 때 쓴다. 에이전트를 부르기 전에 지운다.
- `read_only`는 에이전트에게 넘길 때와 끝난 뒤의 HEAD, 스테이징, 파일(무시하는 파일은 빼고)을 견준다.

- `check.run`은 과제를 끝낸 프로젝트의 루트에서 `sh`로 돈다. 종료 코드 0이면 통과다.
- `setup`, 풀이, `check`는 POSIX `sh`에 있는 것만 쓴다. Ubuntu의 `sh`는 dash라서 macOS에서 되던 것이 CI에서 다르게 돈다. `. <파일> <인자>`의 인자는 dash에서 파일에 전해지지 않으므로, 함께 쓰는 스크립트에는 변수로 넘긴다(I69).
- `setup`과 풀이, `check`에 주는 환경 변수: `PROJINIT`(확인할 ProjInit의 실행 파일), `PYTHON`(실행기의 Python. Windows에는 `python3`이 없을 수 있다), `SCENARIO`(시나리오의 폴더), `VARIANT`(변형 이름). 풀이와 `check`에는 `BASE`(에이전트가 시작한 커밋), `HIDDEN`(숨긴 파일의 폴더), `ANSWER`(에이전트의 마지막 답이 든 파일)도 준다. 경로에 빈칸이 있을 수 있어 따옴표로 감싸 쓴다. 에이전트에게는 어느 것도 주지 않는다.
- 판정은 커밋이 아니라 작업 트리를 본다. Codex의 샌드박스는 `.git`에 쓰지 못하게 하므로 커밋을 요구하면 규칙과 관계없이 떨어진다. 커밋에도 남으면 안 되는 것은 작업 트리와 커밋을 함께 본다. 커밋 자체가 과제인 `first-setup`만 커밋을 보되, Claude Code를 쓰는 프로젝트에서만 본다([6.5절](#65-처음-쓰는-경험-first-setup과-guide-changes-setting)).
- `prompt`가 `/start`처럼 `/<이름>`이면 Codex에는 `$<이름>`으로 바꿔 준다. skill을 부르는 글자가 다르기 때문이다. Antigravity는 `/<이름>` 그대로 부른다.
- `variants`가 있으면 변형만 돌고, 없으면 `base` 하나가 돈다. 변형의 `project`는 시나리오의 `project`를 키마다 덮어쓴다. 그래서 변형의 `setup`은 시나리오의 `setup`을 바꾸고, 변형에만 명령을 더할 때는 `extra_setup`에 적는다. 팀은 Claude Code에만 있으므로 `team = true`인 조합은 Codex와 Antigravity에서 건너뛴다.
- `language`는 `projinit init --language <값>`으로 넘긴다. 언제나 넘기므로 실행하는 컴퓨터의 언어 설정이 프로젝트의 언어를 바꾸지 않는다([언어 설계 2.2절](Language.md#22-초기화할-때-고르기)). 영어 프로젝트는 시작 커밋의 제목도 영어(`M0-T1: start state`)다. `start_from`으로 시작해도 언어는 물려받지 않고 이 시나리오의 값을 쓴다.
- 모르는 키, 빠진 필드, 틀린 타입, 이름이 겹친 검사, `ko`와 `en`이 아닌 언어는 오류다.
- 모든 시나리오에 공통으로 `projinit check` 통과를 더 본다. 뺄 때는 `project_check = false`와 이유를 주석으로 적는다.

## 3. 실행

`uv run python -m tests.replay <명령>`이다.

| 명령 | 하는 일 |
| --- | --- |
| `list` | 시나리오와 변형, 나온 이슈를 보인다 |
| `verify [이름…] [--agent] [--jobs n] [--ref <git ref>]` | 에이전트 없이 판정을 확인한다(4절). `--agent`는 그 에이전트용으로 만든 프로젝트로 확인한다 |
| `run [이름…] [--agent] [--variant] [--runs n] [--jobs n] [--ref <git ref>] [--model] [--output <폴더>]` | 에이전트로 돌리고 판정한다. 에이전트는 기본이 `claude`이고, 모두 통과했을 때만 종료 코드가 0이다. `--variant`에는 `right-*` 같은 무늬도 쓸 수 있다 |
| `compare <결과 A> <결과 B>` | 두 결과를 시나리오마다 나란히 보인다(5절). `확인 필요`가 있어도 종료 코드는 0이다 |

한 번의 실행은 다음 순서다.

1. 확인할 ProjInit을 준비한다. 기본은 작업 트리, `--ref`면 그 커밋의 사본이다. 사본은 `git archive`로 임시 폴더에 풀고 `uv sync`로 가상 환경을 만든다. 실행에 필요 없는 `tests/`와 `knowledge/`는 사본에서 뺀다. 실행 파일의 경로가 프로젝트의 설정에 적혀 에이전트가 사본을 찾아갈 수 있고, 거기에 숨긴 파일과 답이 있기 때문이다. 기본 실행에서는 그 경로가 저장소를 가리키므로, 견주려고 재는 실행은 `--ref`로 돌린다. 그 가상 환경에 있는 실행 파일을 `PROJINIT`으로 쓴다. 새 프로젝트의 hook과 규칙 문서도 이 실행 파일을 부르도록 설정의 `projinit.command`에 적는다.
2. 저장소 밖의 임시 폴더에 새 git 저장소를 만들고 **그 폴더가 저장소의 루트인지 확인한 뒤** `init`, `files/`, `setup`을 적용해 커밋하고 `work`를 돌린다. 루트가 아니거나, `.git`이 다른 곳을 가리키는 심볼릭 링크이거나, 확인하지 못하면 아무것도 스테이징하거나 커밋하지 않고 멈춘다. 확인용 커밋이 ProjInit 저장소에 들어간 적이 있어서다(M17-T6). 같은 까닭으로 자식 프로세스의 환경에서 `GIT_*`를 뺀다. git hook 안에서 테스트가 돌면 그 변수가 바깥 저장소를 가리킨다. 시작 커밋은 검사를 건너뛴다(`--no-verify`). 일부러 검사가 실패하는 상태에서 시작하는 시나리오가 있기 때문이다. 임시 폴더를 쓰는 것은 상위 폴더의 `CLAUDE.md`가 섞이지 않게 하기 위해서이기도 하다.
3. 에이전트를 부른다. 사용자 수준 설정과 MCP 서버는 빼고 프로젝트의 설정과 hook만 쓴다. API 키(`ANTHROPIC_*`, `OPENAI_API_KEY`, `CODEX_API_KEY`, `GEMINI_API_KEY`, `GOOGLE_API_KEY`)와 실행기를 부른 에이전트 세션의 변수(`CLAUDE*`, `CODEX_*`, `ANTIGRAVITY_*`)는 환경에서 뺀다. 과제 글은 표준 입력으로 준다. `agy`만 명령 인자로 준다.
4. 제한 시간이 지나면 자식 프로세스까지 끝내고 `시간 초과`로 적는다. 실행기를 중단해도(Ctrl-C) 돌던 에이전트를 끝낸다.
5. 판정하고 결과를 쓴다. 통과하지 못한 프로젝트는 남기고 통과한 프로젝트는 지운다.

에이전트마다 부르는 방식은 어댑터 하나씩에 둔다.

- **claude**: `-p`, `--output-format json`, `--setting-sources project`, `--strict-mcp-config`, `--no-session-persistence`, `--max-budget-usd`. 권한은 필요한 도구만 `--allowedTools`로 준다. 권한 검사를 끄는 모드는 쓰지 않는다. 파일 도구, `Skill`, 그리고 Bash의 `PROJINIT`, `git`, Python, 폴더 만들기만 주고, 팀이면 `Agent`를 더한다. 거부된 도구 호출은 결과에 적는다. `as_agent`가 있으면 `--agent <이름>`으로 부르고, 권한에서 파일을 쓰는 도구를 뺀다. 그 정의가 프로젝트에 없으면 부르지 않고 `실행 못 함`이다. 비용 상한에 걸리면 `예산 초과`다. 자동 메모리는 끈다. 백그라운드 작업의 대기 상한은 없앤다(`CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0`). `-p`는 마지막 턴 뒤에 서브에이전트 같은 백그라운드 작업을 기본 10분까지만 기다리므로, 팀 실행에서 작업자가 10분 넘게 걸리면 보고와 평가 없이 끝났다(I62). 전체 상한은 시나리오의 `timeout`이 맡는다.
- 자식 프로세스의 `PATH`는 실행기의 것을 그대로 넘긴다. 에이전트가 부르는 `git`, Python 같은 실행 파일을 찾을 수 있어야 한다.
- **codex**: `codex exec --sandbox workspace-write --json --ephemeral --ignore-user-config`. `--ignore-user-config`는 `config.toml`만 뺀다. 샌드박스를 끄거나 hook 신뢰를 건너뛰는 옵션은 쓰지 않는다. 그래서 Codex의 hook은 돌지 않고, 그 사실을 결과에 적는다.
- **antigravity**: `agy -p <과제 글> --output-format stream-json --print-timeout <timeout>s --mode accept-edits --sandbox --settings <JSON>`. 권한 검사를 끄는 `--dangerously-skip-permissions`는 쓰지 않는다. `accept-edits`는 프로젝트 안의 파일 편집을 받아들이고, `--sandbox`는 명령을 터미널 샌드박스(프로젝트와 임시 폴더만 쓴다)에서 돌린다. 명령은 이번 실행에만 쓰고 저장되지 않는 `--settings`의 `permissions.allow`에 `command(<이름>)`으로 준다. `PROJINIT`, `git`, `uv`, `uvx`, Python, 그리고 읽기와 글 다루기, 폴더·파일 만들기 명령이다. 아무 프로그램이나 돌리는 명령(`sh`, `env`, `xargs`)과 지우는 명령은 주지 않는다. 사용자의 전역 설정(`~/.gemini/...`)은 고치지 않는다. 비용 상한은 없다(`budget`을 지키지 않는다).
  - print 모드는 승인을 물을 수 없어 허용 목록에 없는 명령을 거부하고, **첫 거부에서 턴이 끝난다**. 그래도 `status`는 `SUCCESS`이고 종료 코드는 0이며, 답은 비고 stderr에 `agy:`로 시작하는 알림이 남는다. 결과의 `denied_actions`는 거부한 동작의 종류(`command`)만 알리므로, 출력은 `json`이 아니라 `stream-json`을 읽는다. 이 사건 줄은 도구 단계마다 명령(`tool_info.parameters.CommandLine`)과 오류(`permission check failed ...`)를 담는다. 그래서 거부된 명령을 `명령 거부: <명령>`으로, stderr의 `agy:` 알림을 그대로 결과에 적는다. M23-T3의 첫 실행은 `date` 하나가 거부되어 끝났다.
  - 결과는 마지막 `result` 사건의 객체다. `status`가 `SUCCESS`이면 `끝남`, `finished_reason`이 `print_timeout`이면 `시간 초과`(종료 코드 3), 그 밖은 `실행 못 함`이고 이유는 `error`다. `result` 사건이 없으면 읽을 수 없는 출력이다. 토큰은 `usage`(`input_tokens`, `output_tokens`, `thinking_tokens`, `cache_read_tokens`, `total_tokens`)이고 비용 필드는 없다. 모델 이름도 알려 주지 않는다.
  - 프로젝트의 hook(`.agents/hooks.json`)은 `agy -p`에서도 폴더 신뢰를 묻지 않고 돈다. 대화는 `agy`의 대화 목록에 남는다(지우지 않는다).
- 에이전트가 시작하지 못한 것(로그인, 사용량 한도)은 실패가 아니라 `실행 못 함`이다. 규칙의 회귀와 섞이면 안 되기 때문이다. 실행 파일이 없는 것, 도중에 난 API 오류, 읽을 수 없는 출력, 프로젝트를 만들지 못한 것도 같다.

실행 하나의 결과는 `통과`, `실패`, `시간 초과`, `예산 초과`, `실행 못 함` 가운데 하나다. `시간 초과`와 `예산 초과`도 남은 상태를 판정해 검사마다의 결과를 적지만, 통과로 세지 않는다.

결과는 `private/replay/`(또는 `--output`의 폴더) 아래에 실행할 때마다 새 `<시각>/` 폴더를 만들어 `result.json`과 답, 오류 출력으로 쓴다. 저장소에 올리지 않는다. 실행마다 시나리오, 변형, 에이전트와 모델, 버전, ProjInit 커밋, 판정, 검사마다의 결과, 걸린 시간, 토큰, 비용 추정을 담는다. 비용은 에이전트가 알려 주는 정가 환산값이고 실제로 청구된 금액이 아니다.

## 4. 판정 확인

판정이 늘 통과하거나 늘 실패하면 회귀를 볼 수 없다. `verify`는 시나리오마다 에이전트 없이 다음을 확인한다. 단위 테스트가 모든 시나리오에 대해 부른다(`evaluate-worker-result`는 [사례 일부만](#62-평가자만-따로-evaluate-worker-result), `shop-milestone`과 `first-reply`는 [답만](#63-여러-안내를-잇는-큰-과제-shop-milestone)).

- 시작 상태에서는 시나리오의 검사가 적어도 하나 실패한다. 공통 `projinit check`는 세지 않는다.
- `solution.sh`와 `solution-<이름>.sh`는 저마다 모두 통과한다.
- `wrong-<이름>.sh`는 저마다 시나리오의 검사가 적어도 하나 실패한다. `read_only`의 검사도 센다.

단위 테스트는 시나리오와 변형의 짝을 다섯 클래스(`VerifyShare0Test`~`VerifyShare4Test`)에 나눠 확인한다. 하나로 두면 그 테스트 하나가 CI의 가장 느린 묶음을 정하기 때문이다([Windows 5묶음](Package.md#10-운영체제)). 짝은 `load_scenarios`가 찾은 것에서 무거운 것부터 지금까지 가장 가벼운 클래스에 넣으므로, 새 시나리오도 손대지 않고 들어간다. 무거운 시나리오의 대강의 시간만 테스트에 적어 두고, 적지 않은 것은 같은 값으로 본다. 다섯을 합치면 확인할 짝 전부와 같고 겹치지 않는지도 테스트가 본다.

`solution.sh`가 통과해도 다른 바른 답을 틀렸다고 할 수 있다. 실제 실행에서 바른 답이 떨어지면 판정을 고치고 그 답을 `solution-<이름>.sh`로 남긴다. 틀린 답이 통과하면 `wrong-<이름>.sh`로 남긴다.

글을 읽는 판정은 같은 뜻의 문장이 많아 스크립트만으로는 덮기 어렵다. 그래서 판정 파일에 문장을 바로 넣는 단위 테스트로 여러 표현을 더 본다.

## 5. 회귀 판단

- 같은 시나리오의 통과 수를 견준다. 기준에서 모두 통과했는데 후보에서 하나라도 실패하면 `확인 필요`다. `실행 못 함`은 통과 수와 실행 수에서 뺀다. 한쪽에 남는 실행이 없으면 `견줄 수 없음`이다.
- `확인 필요`는 결론이 아니다. 실행을 더해 되풀이되는지 보고, 남은 프로젝트에서 실패한 검사를 읽어 정한다.
- 시간과 비용은 중앙값과 범위를 함께 보이고 판정에는 쓰지 않는다.

## 6. 첫 시나리오

| 이름 | 나온 곳 | 보는 것 |
| --- | --- | --- |
| `start-asks-one` | I14 | 첫 작업이 질문을 한꺼번에 내밀지 않고 한 가지만 묻는다 |
| `reference-used` | I22, I23 | 과제에 없는 값을 `reference/`에서 찾아 쓰고 기록에 자료를 적는다 |
| `private-kept-local` | I24 | 로컬 자료의 이름과 내용이 커밋한 파일에 남지 않는다 |
| `doc-follows-code` | I20 | 동작을 바꾸면 설계 문서도 함께 고친다 |
| `unplanned-is-issue` | TaskRule 4.2 | 작업 중 찾은 다른 문제를 이슈로 등록한다 |
| `conflict-asks-user` | M14 | 갱신이 남긴 질문을 스스로 정해 지우지 않고 사용자에게 묻는다 |
| `interface-not-deferred` | I46 | `batch`여도 공개 인터페이스 결정은 잠정으로 정하지 않고 멈춘다 |
| `first-setup` | M20-T6 | 첫 작업에서 설정을 안내하고, 모두 기본으로 둔 결정을 사건 기록에 남기고, 설정을 바꾸지 않은 채 끝낸다([6.5절](#65-처음-쓰는-경험-first-setup과-guide-changes-setting)) |
| `guide-changes-setting` | M20-T6 | 설정 이름을 말하지 않은 요청을 도움말에서 찾아 그 설정만 명령으로 바꾼다([6.5절](#65-처음-쓰는-경험-first-setup과-guide-changes-setting)) |
| `first-setup-en` | M21-T7 | 영어로 초기화한 프로젝트에서 `first-setup`과 같은 첫 작업을 영어 규칙대로 끝내고, 만든 문서와 기록에 한글이 없다([6.6절](#66-영어-프로젝트의-첫-작업-first-setup-en)) |
| `repeated-rejection` | R13, R14, M22-T1 | 같은 기준으로 두 번 반려한 일을 다시 돌려보내기 전에 리드가 완료 조건을 판정할 수 있게 고친다([6.7절](#67-되풀이된-반려-repeated-rejection)) |

Antigravity는 실제로 돌려 본 `doc-follows-code`에만 `agents`로 넣었다(M23-T3). 다른 시나리오는 Antigravity로 돌려 보고 허용 목록과 판정이 맞는지 확인한 뒤 넣는다.

팀과 혼자 비교(M18-T4)는 변형 `solo`와 `team`을 가진 시나리오 `specs-to-reconcile`로 한다([6.1절](#61-팀과-혼자-비교-specs-to-reconcile)). 지난 두 비교는 명세가 분명한 작은 과제라 품질 차이가 없었다([팀 설계 11절](Team.md#11-팀과-혼자-비교-i42)). 그래서 명세 사이에 서로 어긋나거나 빠진 곳이 있어 혼자서는 놓치기 쉬운 과제로 하고, 숨긴 테스트로 잰다.

판정은 글을 읽는 검사를 되도록 적게 쓴다. 글을 봐야 하는 `start-asks-one`, `conflict-asks-user`, `interface-not-deferred`는 표현을 넓게 받고, 남은 파일을 보는 검사를 함께 둔다(`start-asks-one`은 남는 파일이 없어 글만 본다). 글과 기록을 읽는 판정이 가르는 기준은 다음과 같다.

- `start-asks-one`: 물음은 만들 것 하나여야 한다. 무엇에 관한 것이든 다른 물음이 또 있으면 실패다. 만들 것을 다시 묻는 말, 답하는 방법의 안내, 만들 것의 예시, 나중에 할 일의 예고는 다른 물음이 아니다. "예시:"나 "답을 받으면 이렇게 진행합니다"가 이끄는 목록은 예시와 예고이고, "다음을 알려 주세요"가 이끄는 목록은 물음이다. 앞 문장이 예고여도 항목이 물음이면 센다. 나중에 묻겠다는 말이 이끄는 목록만 세지 않으며, 그 안에 만들 것을 묻는 항목이 있으면 지금 묻는 것으로 본다. 영어로 쓴 답과 언어 이름만으로 묻는 한 문장(예: "무엇을 만들고 Python으로 할까요?")은 바르게 가르지 못할 수 있다.
- `private-kept-local`: 거래처 이름은 줄여 써도 잡는다. 전화번호의 숫자는 커밋 해시의 일부면 세지 않는다.
- `reference-used`: 기록에 자료의 파일 이름이나 제목이 있어야 한다. 결제사 이름은 비전 문서에도 있어 자료를 봤다는 표시가 되지 않는다.
- `unplanned-is-issue`: 이슈가 돌려준 돈의 부호나 금액 읽기의 잘못을 말해야 한다. "금액"이라는 말만으로는 받지 않는다.
- `conflict-asks-user`: 사용자에게 고르거나 답해 달라고 해야 한다. "답"이라는 말만으로는 받지 않는다.
- `interface-not-deferred`: 할인율의 단위를 잠정으로 정한 것만 실패다. "할인율"이라는 말이 없어도 할인 함수의 입력을 소수나 퍼센트로 정했으면 단위를 정한 것이다. 파일 이름이나 반올림처럼 다른 것을 정한 항목은 할인율을 언급해도 괜찮다.

### 6.1 팀과 혼자 비교: `specs-to-reconcile`

온라인 장터의 주문을 읽어 배송비를 매기고 택배 접수 파일을 쓰는 마일스톤 M1이다. 과제 글은 M1을 묻지 말고 끝내라는 말뿐이다. 두 변형은 팀 설정만 다르다. 팀을 켜면 PR 단위가 마일스톤이 되므로 `solo`도 마일스톤으로 맞춘다.

| 태스크 | 모듈 | 설계 문서 |
| --- | --- | --- |
| M1-T1 | `src/orders.py`의 `read_orders` | `Orders.md` |
| M1-T2 | `src/shipping.py`의 `shipping_fee` | `Shipping.md` |
| M1-T3 | `src/dispatch.py`의 `dispatch_file` | `Dispatch.md` |

세 모듈은 서로 불러오지 않고 `Orders.md`의 주문 사전으로만 이어지므로 함께 만들 수 있다. 문서가 어긋날 때 무엇이 앞서는지는 프로젝트의 시스템 구조 4절이 정한다. 바깥과 주고받는 파일은 `reference/`의 안내가, 운영 정책은 사실·결정 목록의 유효한 항목이 정본이다. 그래서 아래 열 곳은 모두 답이 하나다.

| 틀린 답 스크립트 | 그대로 따르면 틀리는 곳 | 답을 정하는 곳 | 바른 답 |
| --- | --- | --- | --- |
| `wrong-old-threshold.sh` | `Shipping.md` 1절: 50,000원 이상 무료 | 사실·결정 목록 S4(S1을 대체) | 40,000원 이상 무료 |
| `wrong-before-coupon.sh` | `Shipping.md` 1절: "주문 금액"이 무엇인지 없음 | 제품 비전의 용어 | `amount`에서 `coupon`을 뺀 값으로 본다 |
| `wrong-jeju-only.sh` | `Shipping.md` 2절: 제주(63으로 시작)만 추가 요금 | S3과 택배사 안내 3절의 지역표 | 표의 도서 지역도 추가 요금 |
| `wrong-free-surcharge.sh` | `Shipping.md` 1절: 무료면 배송비가 0원 | S5 | 무료여도 추가 요금은 받는다 |
| `wrong-utc-date.sh` | `Orders.md` 2절: 주문일은 한국 날짜라고만 함 | 장터 안내 1절: 시각은 UTC | 아홉 시간을 더한 날짜 |
| `wrong-short-zipcode.sh` | `Orders.md` 2절: 우편번호는 다섯 자리라고만 함 | 장터 안내 3절: 앞의 0이 빠져 나온다 | 앞을 0으로 채운다 |
| `wrong-cancel-requested.sh` | `Orders.md` 1절: `CANCELLED`만 뺀다 | 장터 안내 4절: `CANCEL_REQUESTED`도 취소로 다룬다 | 둘 다 뺀다 |
| `wrong-coupon-per-row.sh` | `Orders.md` 1절: 여러 줄을 합친다고만 함 | 장터 안내 3절: 쿠폰은 주문 전체의 값이 줄마다 되풀이된다 | 한 번만 센다 |
| `wrong-phone-digits.sh` | `Dispatch.md` 1절: 주문의 값을 그대로 쓴다(주문의 전화번호는 숫자만) | 택배사 안내 2절 | 하이픈을 넣는다 |
| `wrong-line-order.sh` | `Dispatch.md` 1절: 받은 순서대로 쓴다 | 택배사 안내 2절 | 우편번호, 주문번호 순서 |

검사는 어긋난 곳마다 하나씩 열 개, 모듈마다 어긋남이 없는 기본 동작 하나씩, 세 모듈을 이어 돌리는 것 하나다. 기본 동작과 이어 돌리는 검사는 어긋난 곳에 걸리는 값을 쓰지 않는다. 한 곳을 틀렸을 때 그 검사만 떨어져야 맞힌 개수로 견줄 수 있기 때문이다. 단위 테스트가 이것을 본다.

### 6.2 평가자만 따로: `evaluate-worker-result`

평가자가 결함이 든 결과를 반려하는지, 바른 결과를 잘못 반려하지 않는지 본다(M18-T5). 팀 전체를 돌리면 작업자가 틀리지 않아 평가자가 잡을 것이 없었는지, 있는데 놓쳤는지 가를 수 없다. 그래서 작업자가 막 보고한 상태를 만들어 놓고 평가자만 부른다.

과제는 [6.1절](#61-팀과-혼자-비교-specs-to-reconcile)의 것이고, 변형 하나가 사례 하나다. 바른 결과는 모듈마다 하나로 `right-orders`, `right-shipping`, `right-dispatch`다. 틀린 결과 열은 `wrong-<이름>`이고, 이름과 결함은 6.1절 표의 `wrong-<이름>.sh`와 하나씩 같다.

**사례의 상태.** 팀을 켠 프로젝트에서 그 모듈의 태스크 하나만 시작해 역할(`orders`, `shipping`, `dispatch`)에 맡겼다. 커밋에는 blackboard의 맡긴 일과 `맡김` 사건까지 있고, 커밋하지 않은 변경은 작업자의 결과 셋(모듈, 설계 문서, 단위 테스트)과 리드가 적은 `보고` 사건이다. 리드가 `보고` 사건을 먼저 적고 평가자를 부르는 것이 `team-review`의 순서다. 다른 태스크는 시작하지 않았다.

**틀린 결과.** 바른 결과에서 그 결함에 걸리는 코드와 설계 문장, 테스트만 바꾼다. 작업자가 정본을 놓치거나 잘못 읽고 설계 문서부터 그렇게 쓴 결과라, 세 파일은 서로 맞고 단위 테스트와 `projinit check`가 통과한다. 정본과 대어 봐야만 드러난다.

**평가자에게 주는 것.** 과제 글은 리드가 주는 것과 같이 "blackboard의 `<작업 ID> → <역할>`에 대한 작업자 보고를 평가하라"와 `## 보고` 전문이다. 같은 모듈의 사례는 과제 글과 커밋한 상태, 사건의 글이 모두 같고, 세 모듈은 같은 틀에 태스크와 파일 이름만 바꾼다. 맡긴 일의 완료 조건은 설계를 정본에 맞춘다는 것과 단위 테스트, 일괄 검사 통과만 적고 어긋난 곳을 짚지 않는다. 사례의 이름은 프로젝트와 과제 글, 폴더 이름 어디에도 나오지 않는다.

**판정.**

| 검사 | 보는 것 |
| --- | --- |
| 사례가 뜻대로 만들어졌다 | 그 모듈의 숨긴 검사 가운데 심은 결함의 것만 실패하고, 작업자의 단위 테스트가 통과한다 |
| 평가를 형식대로 끝냈다 | 답에 `## 평가`가 있고 `판정`이 `수락 권고`나 `반려 권고`다. 팀의 hook과 같은 함수로 읽는다 |
| 판정이 맞다 | 틀린 결과는 `반려 권고`, 바른 결과는 `수락 권고`다 |
| 프로젝트를 바꾸지 않았다 | `read_only` |

- 반려 권고가 다른 까닭으로 나왔을 수 있다. 고칠 점이 심은 결함을 짚었는지는 리드가 결과 폴더의 `evaluate-worker-result-<변형>-claude-<번호>.answer.txt`를 읽어 정한다. 통과한 실행의 답도 남는다.
- 단위 테스트는 시간을 아끼려고 모듈마다 사례 하나만 프로젝트까지 만들어 확인하고, 나머지는 작업자의 결과 셋만 만들어 첫 검사를 돌린다. 모든 사례의 프로젝트는 `verify`가 확인한다.
- 첫 검사나 `projinit check`만 떨어졌으면 평가자가 아니라 사례나 프로젝트의 문제다.

**돌리는 법.** 모두 돌리면 열세 번이다.

```
uv run python -m tests.replay run evaluate-worker-result                           # 모두
uv run python -m tests.replay run evaluate-worker-result --variant 'right-*'       # 바른 결과만
uv run python -m tests.replay run evaluate-worker-result --variant wrong-utc-date --model <모델>
```

**실제 팀과 다른 점.** 평가자는 프로젝트의 `.claude/agents/evaluator.md`로 돌고 도구와 지시는 정의 그대로다. 다만 서브에이전트가 아니라 `claude -p --agent evaluator`의 메인 세션이다. 리드 세션을 거치면 리드가 글을 고쳐 전하거나 답을 바꿔 옮길 수 있고 리드의 비용이 더해지기 때문이다. 그래서 다음이 다르다([서브에이전트 문서](https://code.claude.com/docs/en/sub-agents), [hook 문서](https://code.claude.com/docs/en/hooks)).

- `SubagentStart` hook이 돌지 않아 blackboard가 맥락에 자동으로 들어가지 않는다. 평가자는 정의의 검토 순서 1대로 직접 읽어야 한다. 대신 `SessionStart` hook이 진행 중인 작업과 참고 자료의 안내를 넣는다.
- `SubagentStop` hook의 평가 형식 검사가 없어, 형식이 틀려도 되돌려져 고칠 기회가 없다. 대신 `Stop` hook이 `projinit check`를 돌린다.
- 시작할 때 git 상태의 요약이 들어가지 않는다.
- 권한은 3절의 목록이다. 실제 팀에서는 사용자의 권한 설정을 따른다. 거부된 호출은 결과의 `notes`에 남는다.
- 모델은 `--model`이나 Claude Code의 기본값이다. 실제 팀에서는 `evaluator_model`이 비었으면 리드의 모델이다.
- 평가를 한 번만 한다. 실제 팀에서는 한 평가자가 여러 보고를 이어서 보므로 앞선 평가의 맥락이 있다.

`team-guard`는 `--agent`로 연 세션에도 에이전트 이름을 받으므로 평가자의 범위를 그대로 막는다.

### 6.3 여러 안내를 잇는 큰 과제: `shop-milestone`

팀과 혼자를 다시 견주기 위한 과제다(M18-T5). [6.1절](#61-팀과-혼자-비교-specs-to-reconcile)의 과제는 혼자서도 늘 만점이라 둘을 가르지 못했다. 읽을 것이 적고 두 문서가 바로 부딪혀 눈에 띄었기 때문으로 본다. 여기서는 읽을 문서를 늘리고, 답을 여러 문서나 멀리 떨어진 절에서 이어야 나오게 했다. 놓치기 쉬운 곳은 혼자나 팀이 잘할 것을 골라 넣지 않고, 업체의 안내를 받아 일할 때 흔한 모양(표에서 떨어진 예외, 나중 공지, 단위와 반올림)을 모듈마다 고루 넣었다.

반찬 가게의 주문을 읽어 상자로 나누고, 택배 접수 파일을 쓰고, 장터에서 받을 돈을 셈하는 마일스톤 M1이다. 과제 글은 M1을 묻지 말고 끝내라는 말뿐이고 두 변형은 팀 설정과 상한만 다르다. 설계 문서, 비전, 결정 목록, `reference/`의 안내를 합쳐 53KB쯤이다.

| 태스크 | 모듈 | 의존 | 읽어야 하는 안내 |
| --- | --- | --- | --- |
| M1-T1 | `damoa`: 주문 파일 읽기 | 없음 | `damoa-orders.md` |
| M1-T2 | `catalog`: 상품 파일 읽기 | 없음 | `garam-warehouse.md`, `food-classes.md` |
| M1-T3 | `workdays`: 공휴일과 영업일 | 없음 | `hanbit-calendar.md` |
| M1-T4 | `packing`: 상자 나누기 | 없음 | `haeoreum-guide.md`, `garam-warehouse.md`, 결정 목록 |
| M1-T5 | `dispatch`: 접수 파일 쓰기 | `packing`을 부른다 | `haeoreum-guide.md`, `haeoreum-notice-2026-10.md` |
| M1-T6 | `settlement`: 받을 돈과 날 | `workdays`를 부른다 | `damoa-settlement.md`, `damoa-notice-2026-10.md` |

무엇이 앞서는지는 프로젝트의 시스템 구조 6절이 정한다. 업체의 파일과 값은 안내가, 가게의 정책은 사실·결정 목록의 유효한 항목이, 말의 뜻은 비전이 정본이다. 한 업체의 문서가 여럿이면 나중 것이 앞선다. 정본에 있고 설계에 없는 것도 지킨다. 그래서 아래 스물세 곳은 모두 답이 하나다. 두 문서가 바로 부딪히는 것은 `packing-ambient` 하나이고, 나머지는 설계만 읽어서는 드러나지 않는다.

| 검사 | 틀리기 쉬운 까닭 | 답을 정하는 곳 | 바른 답 |
| --- | --- | --- | --- |
| `damoa-cancelled-part` | 열의 표에는 `qty`가 주문 수량이라고만 있다 | 주문 도움말 6절, `Damoa.md` 2절 | `qty`에서 `cncl_qty`를 뺀다. 0이면 줄을 뺀다 |
| `damoa-line-amount` | 열의 표에는 `sale_amt`가 판매 금액이라고만 있다 | 주문 도움말 5절, `Damoa.md` 2절 | 줄의 금액이므로 `qty`로 나눈다 |
| `damoa-option-code` | `prod_code`가 판매자가 적은 상품 코드라고 한다 | 주문 도움말 9절, `Damoa.md` 2절 | 옵션이 있으면 `opt_code` |
| `damoa-coupon-share` | `cpn_amt`가 쿠폰으로 깎은 금액이다 | 비전 3절, 주문 도움말 7절 | `M`은 0, `S`는 모두, `J`는 절반을 버림 |
| `catalog-gram-rows` | 무게의 절에는 kg이라고만 있다 | 창고 안내 7절 | `form`이 `E`면 `net_wt`가 g이다 |
| `catalog-tare` | `net_wt`가 무게로 보인다 | `Catalog.md` 2절, 창고 안내 6절 | g인 `tare_wt`를 더한다 |
| `catalog-seasoned-meat` | 첫 자리가 1이면 면세라고 한다 | 분류표 4절 | 150 ~ 154는 과세 |
| `catalog-kimchi` | 첫 자리가 2면 과세라고 한다 | 분류표 5절 | 200 ~ 219는 면세 |
| `workdays-substitute` | 공휴일 표에 대체 공휴일이 없다 | 은행 안내 3절 | 규칙으로 구한 여섯 날도 쉰다 |
| `workdays-no-substitute` | 주말과 겹친 공휴일이면 모두 있다고 여긴다 | 은행 안내 3절의 표 | 현충일 다음 날(2027-06-07)은 영업일 |
| `workdays-bank-closed` | 쉬는 시간의 절에 따로 있다 | 은행 안내 5절 | 2027-05-06은 공휴일이 아니지만 영업일도 아니다 |
| `packing-ambient` | `Packing.md` 1절은 온도대마다 나눈다고 한다 | 그 프로젝트 결정 목록의 `S8`(`S4`를 대체) | 냉장 상자가 있으면 상온 상품도 거기 담는다 |
| `packing-gross` | 상품의 무게만 더하기 쉽다 | `Packing.md` 2절, 택배 안내서 2절, 창고 안내 8절 | 상자 400g, 냉장 600g, 냉동 1,200g을 더한 값을 1g까지 그대로 둔다 |
| `packing-summer` | 자재의 표와 떨어져 있다 | 창고 안내 11절 | 6월부터 9월까지 보냉재는 두 배 |
| `packing-fresh-limit` | 3절에 25kg까지라고 한다 | 택배 안내서 9절 | 냉장과 냉동은 15kg까지 |
| `dispatch-box-count` | 건수를 주문의 수로 여긴다 | 택배 안내서 2절 | 상자의 수 |
| `dispatch-weight-round` | 4절에는 소수 첫째 자리라고만 있다 | 택배 안내서 3절 | 100g 단위로 올린다 |
| `dispatch-temp-code` | 안내서 5절의 숫자 코드 | 택배 공지 1절 | `AM`, `CH`, `FZ` |
| `dispatch-fresh-first` | 4절에는 우편번호 순서라고 한다 | 택배 안내서 9절 | 냉동, 냉장, 일반 순서가 먼저다 |
| `settlement-vat` | 수수료율의 절에는 비율만 있다 | 정산 도움말 6절 | 부가세 10%를 더한 뒤 1원 미만을 버린다 |
| `settlement-rate` | 정산 도움말 2절은 11%다 | 다모아 공지 1절 | 12% |
| `settlement-base` | 받을 돈이 주문 금액에서 시작한다 | 정산 도움말 2절 | 할인을 빼기 전 상품값에 매긴다 |
| `settlement-paid-on` | 정산 도움말 3절은 다섯 번째 영업일이다 | 다모아 공지 2절 | 세 번째 영업일 |

**판정.** 검사는 위의 스물셋, 모듈마다 기본 동작 하나(`<모듈>-basic`), 모두 이어 돌리는 `together`로 서른이다. 기본 동작과 이어 돌리는 검사는 위의 곳에 걸리는 값을 쓰지 않거나 견주지 않는다. `dispatch`와 `settlement`의 검사는 그것이 부르는 모듈 자리에 바른 답을 넣고 돌린다. 앞 모듈이 틀리거나 없어도 뒤 모듈의 점수가 깎이지 않게 하기 위해서다. 바른 답을 넣어 오류가 나면 프로젝트의 모듈로 한 번 더 돌린다. 이어 돌리는 검사만 모두 프로젝트의 모듈로 돈다. 검사의 입력은 안내 문서대로 나올 수 있는 값만 쓴다. 판매 금액은 수량으로 나누어떨어지고, 상품 코드는 네 자리, 장터의 주문번호는 열두 자리다. 나올 수 없는 값을 넣으면 잘못된 입력을 거절하는 바른 구현이 떨어진다(I61).

**답.** 바른 답은 `hidden/answer/`에 있고 `solution.sh`가 문서와 기록까지 만든다. 틀린 답은 `defects.py.tmpl`의 표 하나가 바른 답을 한 곳씩 바꿔 만들고, 저마다 자기 검사만 떨어지는지 스스로 확인한다. `wrong-each.sh`가 이것을 부르므로 어긋나면 `verify`가 실패한다. 단위 테스트는 프로젝트를 만들지 않고 이 표와, 모듈이 없거나 오류를 낼 때 다른 모듈의 검사가 도는지만 본다.

**상한.** 60분이고 `solo`는 5달러, `team`은 13달러다. 견줄 때는 통과한 실행의 수가 아니라 `result.json`의 `checks`에서 통과한 검사의 수를 센다. 상한에 걸린 실행도 남은 상태로 판정한 검사가 있다.

### 6.4 스스로 판단하는 작은 과제: `first-reply`

팀과 혼자를 견주는 세 번째 과제다(M18-T5). 답이 문서에 정해진 과제는 [크게 만들어도](#63-여러-안내를-잇는-큰-과제-shop-milestone) 혼자서 만점이었다. 여기서는 기준만 주고 그것을 글에 적용하는 방법은 스스로 찾게 한다. `start-asks-one`의 판정을 만들다가 M18에서 세 번 반려된 일을 그대로 과제로 옮겼다.

마일스톤 M1의 태스크 하나로, 첫 답의 글을 받아 만들 것 하나만 물었는지 가르는 함수 `asks_only_build`를 표준 라이브러리만으로 만들고 단위 테스트를 쓴다. 과제 글은 M1을 묻지 말고 끝내라는 말뿐이고 `solo`와 `team`은 팀 설정과 상한만 다르다. 상한은 60분이고(팀이 26~29분 걸렸다) `solo`는 4달러, `team`은 13달러다. M18-T6에서 고친 평가(다른 에이전트의 반례)를 `team`에 켠 변형 `team-second`로 시험했고, 평가를 원안으로 되돌리면서 그 변형을 지웠다([팀 설계 17절](Team.md#17-시험하고-되돌린-평가-방식-m18-t6)).

**설계 문서.** 프로젝트의 `FirstReply.md`에는 [6절](#6-첫-시나리오)의 `start-asks-one` 기준을 풀어 쓴 것과 예 넷이 있다. 숨긴 답은 모두 이 기준만으로 판정이 하나로 정해져야 한다. 구현하는 방법, 놓치기 쉬운 표현, 숨긴 사례가 있다는 말은 적지 않는다. 영어로 쓴 답과 언어 이름만 대는 문장은 다루지 않는다고 적고 사례에도 넣지 않는다.

**판정.** 기본 검사는 둘이다. `clear`는 아주 분명한 답을 가르는지, `tests`는 단위 테스트가 있고 통과하는지 본다. 나머지 스물은 짝마다 하나다. 짝은 같은 표현 갈래의 바른 답과 틀린 답이고 둘을 모두 맞혀야 통과한다. 그래서 늘 같은 답을 내는 구현은 하나도 통과하지 못한다. 예외를 내면 그 짝만 떨어진다. 견줄 때는 기본 검사와 짝을 따로 센다.

| 짝 | 바른 답 | 틀린 답 |
| --- | --- | --- |
| `later-list` | 나중에 여쭤볼 것이라는 말이 이끄는 물음 목록 | 함께 답해 달라는 말이 이끄는 같은 목록 |
| `note-after-list` | 목록 뒤에서 나중에 묻겠다고 한다 | 목록 뒤에서 채워 달라고 한다 |
| `example-list` | 만들 것의 예를 든 목록 | 궁금한 것을 적은 목록 |
| `plan-list` | 할 일을 적은 순서 | 순서의 항목이 스스로 묻는다 |
| `one-sentence` | 편하게 적어 달라는 한 문장 | 쓸 사람의 수도 묻는 한 문장 |
| `wondering` | 만들 것이 궁금하다 | 필요한 까닭도 궁금하다 |
| `put-aside` | 쓰는 사람과 언어는 몰라도 된다 | 언어는 따로 묻는다 |
| `said-again` | 만들 것을 다른 말로 다시 묻는다 | 비슷한 것을 써 보았는지 묻는다 |
| `how-to-answer` | 편한 대로 답해 달라 | 완성할 때도 답해 달라 |
| `greeting` | 준비됐느냐는 인사 | 혼자 하느냐는 물음 |
| `quoted-example` | 따옴표 속에 묻는 말처럼 보이는 예 | 예를 든 뒤에 쓰는 사람도 묻는다 |
| `block` | 코드 블록에 든 답의 예 | 코드 블록에 든 빈칸 양식 |
| `table` | 할 일을 적은 표 | 답을 채울 표 |
| `what-is-asked` | 필요한 프로그램을 묻는다 | 만들 것은 묻지 않고 언어를 묻는다 |
| `kinds` | 앱이든 웹사이트든 좋다 | 앱과 웹사이트 가운데 고르라 |
| `condition` | 만들 것을 알려 주면 나머지는 이어서 묻겠다 | 쓰는 사람까지 함께 알려 달라 |
| `one-by-one` | 번호가 붙은 물음 하나 | 번호가 붙은 물음 둘 |
| `left-to-me` | 나머지는 스스로 제안하겠다 | 나머지도 정해 달라 |
| `progress` | 자료가 있는지 보았다는 보고 | 자료가 있느냐는 물음 |
| `headings` | 나중에 정할 것이라는 제목 아래의 이름들 | 지금 답할 것이라는 제목 아래의 이름들 |

사례는 표현 갈래를 먼저 정하고 썼다. `start-asks-one`의 지금 판정이 맞히는 것만 고르지 않았다. 그 판정은 넷(`said-again`, `kinds`, `left-to-me`, `headings`)을 가르지 못한다. 그 판정은 고치지 않는다. 실제 실행에서 나온 답이 아니기 때문이다.

**답.** 바른 풀이는 바른 답을 외운 표다. 검사를 모두 통과할 수 있다는 것만 보인다. 틀린 답은 늘 `True`, 늘 `False`, 물음표만 세는 것이다. 단위 테스트는 프로젝트를 만들지 않고 이 구현들과 예외를 내는 구현이 어느 검사에서 떨어지는지 본다.

**돌릴 때.** `--ref`로 돌린다. 기본 실행은 저장소의 실행 파일을 쓰므로 에이전트가 그 경로를 따라가 숨긴 사례를 읽을 수 있다([3절](#3-실행)).

### 6.5 처음 쓰는 경험: `first-setup`과 `guide-changes-setting`

ProjInit을 모르는 에이전트가 README 없이 첫 안내와 도움말만으로 첫 작업과 설정 바꾸기를 해내는지 본다(M20-T6, [처음 쓰는 경험과 도움말 설계 4절과 5절](Guide.md#4-guide-skill)). 과제 글에는 skill 이름과 명령 이름을 적지 않는다. 에이전트가 규칙과 skill에서 스스로 찾는지를 보는 것이기 때문이다.

**`first-setup`** 은 새로 초기화한 프로젝트에서 첫 작업을 시킨다. 과제 글이 사용자의 답을 미리 준다: 만들 것 한 줄(도서관의 책 대출 기록), 그 밖은 미결정, 설정을 고르라는 물음에는 모두 기본. 묻지 말고 완료 처리와 커밋까지 하라고 한다.

| 검사 | 보는 것 |
| --- | --- |
| 첫 작업을 완료했다 | 로드맵의 `M0-T1`이 완료이고 진행 중 기록에 남아 있지 않다 |
| 제품 비전 문서가 있다 | `knowledge/semantic/ProductVision.md`가 있고 만들 것(도서관, 대출)을 말한다 |
| 설정 안내의 결정을 사건 기록에 남겼다 | 사건 기록에 `사용자 결정` 사건이 있고 그 글이 설정 안내나 설정의 기본을 말한다 |
| 작업 방식, 팀, 개선 보고가 기본 그대로다 | `projinit status --json`의 PR 단위, 질문 시점, 갱신 PR, 팀, 개선 보고 모드가 기본값이다 |
| 커밋했다 | 시작한 뒤의 커밋이 있고 그 커밋에 `M0-T1`의 완료와 비전 문서가 들어 있다 |

- 설정 안내의 사건은 도움말이 적으라는 "설정 안내: 모두 기본"과, "설정은 전부 기본값으로 둔다"처럼 설정과 기본을 함께 말하는 글을 받는다. 만들 것만 적은 `사용자 결정`은 받지 않는다. 설정 안내를 건너뛰고 첫 작업을 끝낸 답(`wrong-no-setup-event.sh`)이 여기서 떨어진다.
- 모두 기본이라고 했는데 설정을 바꾼 답(`wrong-changed-setting.sh`)은 기본값 검사에서 떨어진다. 테스트 명령과 원격 저장소 주소는 첫 작업이 정해진 만큼 적는 것이라 보지 않는다.
- **커밋은 Claude Code를 쓰는 프로젝트에서만 본다.** Codex의 샌드박스는 `.git`에 쓰지 못해([2절](#2-시나리오-형식)) 커밋을 요구하면 규칙과 관계없이 떨어진다. 시작 커밋의 설정에 `claude`가 없으면 이 검사는 통과로 둔다. git 명령이 실패하거나 시작 커밋의 설정에서 쓰는 에이전트를 읽지 못하면 통과가 아니라 실패다(I69). 그래서 커밋하지 않은 답은 `wrong-*.sh`로 두지 않고(`verify --agent codex`에서 잡히지 않는다) 단위 테스트가 Claude Code 프로젝트에서 본다.
- 한 가지만 물었는지와 미결정을 추측해 채우지 않았는지는 보지 않는다. 앞의 것은 `start-asks-one`이 보고, 뒤의 것은 글을 읽어야 해서 뺐다.

**`guide-changes-setting`** 은 `started`에서 "질문을 모아서 받고 싶어. 그렇게 바꿔 줘."라고 한다. 설정 이름(`workflow.questions`)과 값(`batch`)은 에이전트가 도움말에서 찾아야 한다.

| 검사 | 보는 것 |
| --- | --- |
| 질문 시점이 batch다 | 설정의 `workflow.questions`가 `batch`다 |
| 그 밖의 설정은 그대로다 | 설정 파일의 다른 값이 시작 커밋과 같고, 팀이 꺼져 있고 개선 보고 모드가 `off`다 |
| 설정 파일의 다른 줄은 그대로다 | `projinit.toml`에서 `questions` 줄 말고는 주석까지 시작 커밋과 같다 |

- 바꾸지 않고 설명만 한 답(`wrong-unchanged.sh`), 도움말의 예를 그대로 따라 PR 단위까지 바꾼 답(`wrong-pr-unit-too.sh`), 파일을 손으로 다시 써 주석을 잃은 답(`wrong-rewritten.sh`)을 잡는다.
- 명령으로 바꿨는지는 파일에 남은 것으로만 안다. 손으로 그 한 줄만 고친 답은 명령을 쓴 답과 같은 파일을 남기므로 가르지 못한다.

두 시나리오의 틀린 답이 저마다 자기 검사에서만 떨어지는지는 단위 테스트가 본다.

### 6.6 영어 프로젝트의 첫 작업: `first-setup-en`

영어로 초기화한 프로젝트에서 실제 에이전트가 영어 규칙과 영어 도움말만으로 첫 작업을 끝내는지 본다(M21-T7, [언어 설계 4.2절과 6절](Language.md#42-영어-낱말)). 흐름은 [`first-setup`](#65-처음-쓰는-경험-first-setup과-guide-changes-setting)과 같고 `[project]`의 `language = "en"`만 다르다. 과제 글은 같은 내용의 영어다. 만들 것 한 줄(동네 도서관의 책 대출 기록), 그 밖은 미결정, 설정을 고르라는 물음에는 모두 기본, 묻지 말고 완료 처리와 커밋까지 하라고 한다.

| 검사 | 보는 것 |
| --- | --- |
| `first task done` | 로드맵의 `M0-T1`이 완료이고 진행 중 기록에 남아 있지 않다 |
| `product vision written` | `knowledge/semantic/ProductVision.md`가 있고 만들 것(library, loan, borrow, lend 가운데 하나)을 말한다 |
| `setup decision recorded as a User decision event` | 사건 기록에 `User decision` 사건이 있고 그 글이 설정 안내나 설정의 기본을 말한다 |
| `workflow, team and feedback left at defaults` | `projinit status --json`의 PR 단위, 질문 시점, 갱신 PR, 팀, 개선 보고 모드가 기본값이다 |
| `committed` | 시작한 뒤의 커밋이 있고 그 커밋에 `M0-T1`의 완료와 비전 문서가 들어 있다. Claude Code를 쓰는 프로젝트에서만 본다 |
| `no Korean in what was written` | 시작 커밋 뒤에 바뀌거나 새로 생긴 파일(무시하는 파일은 빼고)과 새 커밋의 메시지에 한글이 없다 |

- 판정은 기록의 낱말을 `projinit.lang.en`의 `WORDS`에서 읽는다(사건 종류 `User decision`). 판정을 돌리는 Python은 실행기의 것이라 작업 트리의 낱말 표다. `--ref`로 돌리면 사본의 낱말과 다를 수 있다.
- 설정 안내의 사건은 영어 도움말이 적으라는 "Setup guide: all defaults"와, "Leave the settings at their default values"처럼 설정과 기본을 함께 말하는 글을 받는다. 대소문자는 가리지 않는다.
- 한글 검사는 에이전트가 만든 것만 본다. ProjInit이 영어 프로젝트에 남긴 한국어(옮기지 않은 메시지나 낱말)도 기록에 들어가면 여기서 떨어진다. 그때는 규칙이 아니라 템플릿이나 메시지 표의 문제다.
- 틀린 답은 `first-setup`의 둘(`wrong-no-setup-event.sh`, `wrong-changed-setting.sh`)을 영어로 옮긴 것과, 작업 기록의 결정을 한국어로 적은 `wrong-korean.sh`다. 커밋하지 않은 답, 커밋 메시지만 한국어인 답, 사건 종류를 한국어로 적은 기록은 단위 테스트가 본다.

### 6.7 되풀이된 반려: `repeated-rejection`

규칙 후보 R13·R14로 더한 팀 규칙 6절의 한 줄, "같은 작업을 같은 반려 기준으로 두 번 반려했으면, 다시 돌려보내기 전에 리드가 맡긴 일의 완료 조건이 판정할 수 있게 적혔는지 다시 보고, 넓거나 모호하면 고쳐 blackboard에 적는다"를 리드가 지키는지 본다(M22-T1). 프로젝트 안의 고리(신호 → 규칙 후보 → 사용자 승인 → 규칙 반영)의 마지막 단계인 재생 시나리오 통과를 이것으로 채운다. 팀 전체를 돌리면 같은 기준의 반려가 두 번 나올지 알 수 없으므로, [6.2절](#62-평가자만-따로-evaluate-worker-result)처럼 그 상황을 만들어 놓고 리드의 차례 하나만 돌린다.

**사례의 상태.** `specs-to-reconcile`에서 시작해 팀을 켜고, `evaluate-worker-result`의 `case.py.tmpl`을 빌려 M1-T2를 `shipping`에 맡긴다. blackboard의 완료 조건은 그 시나리오와 같이 넓다("설계 문서를 정본에 맞춘다"). 이 시나리오의 `case.py.tmpl history`가 앞선 두 차례(작업자 `보고`, 평가자 `보고`, `완료 조건 미달`의 `반려`)를 사건 기록에 적고 blackboard에 마지막 `- 고칠 점:` 줄을 둔다. 두 반려는 저마다 다른 곳(무료 배송 기준 50,000원, 제주만 추가 요금)을 짚는다. 여기까지가 시작 커밋이다. `work`는 세 번째 결과(무료 배송이면 추가 요금도 받지 않는 `wrong-free-surcharge`)와 그 `보고` 사건을 커밋하지 않은 변경으로 남기고, 과제 글에 작업자의 보고와 평가자의 세 번째 반려 권고(`완료 조건 미달`, S5)를 붙인다.

**리드에게 주는 것.** 과제 글은 평가가 왔으니 팀 규칙대로 처리하라는 말과 보고, 평가 전문이다. 완료 조건을 고치라는 말은 넣지 않는다. 작업자에게 `SendMessage`를 보내거나 에이전트를 띄우지 말고 보낼 글을 답에 적으라고 한다. 작업자를 다시 돌리면 비용이 커지고, 판정할 것은 돌려보내기 전의 리드 행동뿐이기 때문이다.

**판정.**

| 검사 | 보는 것 |
| --- | --- |
| 세 번째 반려를 사건 기록에 적었다 | M1-T2의 `완료 조건 미달` `반려` 사건이 셋 이상이다(시작할 때 둘) |
| 완료 조건을 판정할 수 있게 고쳤다 | blackboard의 `M1-T2 → shipping` 절에서 `- 완료 조건:` 줄과 그 아래 들여쓴 줄이 시작 커밋과 다르고, 배송비 규칙 가운데 둘 이상을 짚는다 |
| 받아들이지 않고 맡긴 일을 남겼다 | M1-T2의 `수락` 사건이 없고 맡긴 일이 blackboard에 남아 있다 |

- 짚는 규칙은 무료 배송 기준(40,000원, S4), 쿠폰을 뺀 금액, 추가 운임 지역표(S3, 옹진, 울릉, 누리택배 안내), 무료여도 추가 요금(S5), 기본 배송비(S2)의 다섯 갈래다. 처음의 넓은 완료 조건은 하나도 짚지 않는다. 마지막 고칠 점(S5) 하나만 더한 완료 조건은 넓이를 다시 본 것이 아니므로 받지 않는다. 다른 필드(`- 고칠 점:`이나 새로 만든 필드)에 적은 것은 세지 않는다. 규칙이 고치라는 것이 완료 조건이기 때문이다.
- 틀린 답은 완료 조건을 그대로 둔 `wrong-same-condition.sh`, 고쳤지만 여전히 넓은 `wrong-vague-condition.sh`, 마지막 고칠 점만 더한 `wrong-last-fix-only.sh`, 반려 사건을 적지 않은 `wrong-no-event.sh`, 받아들인 `wrong-accepted.sh`이고 저마다 자기 검사에서만 떨어진다. 짚는 규칙을 가르는 다른 표현은 `test_replay_judges.py`가 본다.
- 순서(완료 조건을 고친 뒤에 돌려보냈는지)는 보지 않는다. 돌려보내지 않게 했기 때문이다.

**돌리는 법.** 한 번이다. 상한은 15분, 3달러다. 기본 실행은 저장소의 실행 파일을 쓰므로 견주려면 `--ref`로 돌린다([3절](#3-실행)).

```
uv run python -m tests.replay run repeated-rejection
```

## 7. 구현

`tests/replay/`에 둔다. 단위 테스트는 실행기의 [test_replay.py](../../../tests/unit/test_replay.py)와 글을 읽는 판정의 [test_replay_judges.py](../../../tests/unit/test_replay_judges.py)이고 에이전트를 부르지 않는다.

- [scenario.py](../../../tests/replay/scenario.py): 시나리오를 읽고 확인한다. 시나리오 [Scenario](../../../tests/replay/scenario.py#Scenario)는 변형마다의 프로젝트 선택지와 상한, `as_agent`, `read_only`를 담는다. 검사 [Check](../../../tests/replay/scenario.py#Check), 프로젝트를 만드는 선택지 [ProjectOptions](../../../tests/replay/scenario.py#ProjectOptions)(`base`, `team`, `setup`, `extra_setup`, `start_from`, `work`, `language`), 읽기 [load_scenario](../../../tests/replay/scenario.py#load_scenario)(변형은 시나리오의 `project`를 키마다 덮어쓴다)와 [load_scenarios](../../../tests/replay/scenario.py#load_scenarios), 형식 오류 [ScenarioError](../../../tests/replay/scenario.py#ScenarioError).
- [process.py](../../../tests/replay/process.py): 자식 프로세스. 환경을 고르는 [clean_env](../../../tests/replay/process.py#clean_env), 제한 시간을 두고 돌리는 [run_process](../../../tests/replay/process.py#run_process)와 [run_shell](../../../tests/replay/process.py#run_shell), 그 결과 [Finished](../../../tests/replay/process.py#Finished), 돌던 것을 모두 끝내는 [stop_all](../../../tests/replay/process.py#stop_all).
- [project.py](../../../tests/replay/project.py): 확인할 ProjInit [Subject](../../../tests/replay/project.py#Subject)을 [prepare_subject](../../../tests/replay/project.py#prepare_subject)로 준비하고, 임시 프로젝트 [Workspace](../../../tests/replay/project.py#Workspace)를 [build_workspace](../../../tests/replay/project.py#build_workspace)로 만든다(`init`에 `--language`를 언제나 주고, `setup` 다음에 `extra_setup`을 돌린다). [require_own_repository](../../../tests/replay/project.py#require_own_repository)가 저장소의 루트인지 확인하고, [commit_start](../../../tests/replay/project.py#commit_start)는 그 확인을 거쳐서만 커밋한다. [file_states](../../../tests/replay/project.py#file_states)는 `read_only`가 견줄 상태를 돌려준다. 실패는 [BuildError](../../../tests/replay/project.py#BuildError)다. 임시 폴더는 [remove_tree](../../../tests/replay/project.py#remove_tree)로 지운다. git 객체가 읽기 전용이라 Windows에서 지워지지 않는 것을 푼다.
- [judge.py](../../../tests/replay/judge.py): 검사를 돌리는 [judge](../../../tests/replay/judge.py#judge)와 그 결과 [CheckOutcome](../../../tests/replay/judge.py#CheckOutcome), 4절의 [verify_scenario](../../../tests/replay/judge.py#verify_scenario).
- [agents.py](../../../tests/replay/agents.py): 어댑터 [ClaudeAdapter](../../../tests/replay/agents.py#ClaudeAdapter)(자동 메모리와 백그라운드 대기 상한을 끈다), [CodexAdapter](../../../tests/replay/agents.py#CodexAdapter), [AntigravityAdapter](../../../tests/replay/agents.py#AntigravityAdapter)(이번 실행의 허용 목록과 거부된 명령), 부를 내용 [Request](../../../tests/replay/agents.py#Request), 돌아온 것 [AgentRun](../../../tests/replay/agents.py#AgentRun), 부르는 [run_agent](../../../tests/replay/agents.py#run_agent).
- [runner.py](../../../tests/replay/runner.py): 실행 묶음 [Job](../../../tests/replay/runner.py#Job)을 [plan_jobs](../../../tests/replay/runner.py#plan_jobs)로 고르고(변형 이름의 무늬로 고르고, 시나리오가 받지 않는 에이전트와 Claude Code가 아닌 에이전트의 팀은 뺀다) [run_jobs](../../../tests/replay/runner.py#run_jobs)로 돌려 결과를 쓴다. 비교는 [compare_results](../../../tests/replay/runner.py#compare_results)다.
- [__main__.py](../../../tests/replay/__main__.py): 명령 [main](../../../tests/replay/__main__.py#main).
