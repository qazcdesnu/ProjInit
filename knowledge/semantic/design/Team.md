# 팀 운영 상세 설계

이 문서는 한 에이전트 세션(리드)이 일을 나눠 서브에이전트(작업자)에게 맡기고, 평가 서브에이전트(평가자)가 검토한 작업자의 보고를 받아들이는 리드·작업자 팀의 운영 방법을 정한다(M9, I27, I35). M9-T1의 확인 결과, [긴 자율 작업 설계](LongRun.md), [장기 메모리 설계](Memory.md)를 바탕으로 한다. 전체 문서 목록은 [문서 인덱스](../../index.md)에서 확인한다.

## 1. 목표와 원칙

- **정식 기능만 쓴다**: 실험 기능인 에이전트 팀이 아니라 사용자 정의 서브에이전트(`.claude/agents/*.md`)와 hook으로 만든다(사실·결정 목록 S2).
- **리드만 사용자와 대화하고 기록을 쓴다**: 서브에이전트는 사용자에게 묻지 못한다. 작업 관리 문서, 사건 기록, 사실·결정 목록, blackboard는 리드만 쓴다(S3).
- **작업자는 맡은 범위만 본다**: 작업자는 blackboard와 규칙, 자기 범위만 읽고 자기 범위만 쓴다. 다른 범위의 내용은 리드가 blackboard에 요약해 준다(S3).
- **기억이 아니라 장치로 지킨다**: 범위, 보고 형식, 커밋 금지는 hook이 막는다. hook이 막을 수 없는 Bash 읽기·쓰기는 규칙으로 지키고 리드가 보고를 검토할 때 확인한다.
- **검토는 평가자가 먼저 한다**: 팀에는 작업자의 일을 검토하는 평가자가 반드시 하나 있다. 리드는 평가자의 판정을 확인해 수락·반려를 정하므로 직접 검토할 일이 줄어든다(E18).
- **팀은 켠 에이전트 모두에서 쓴다**: v1.2.2부터 Claude Code, Codex, Antigravity가 같은 역할과 범위로 일한다(E463, 18절). 그 전에는 Claude Code에서만 썼다(E14).

## 2. 구성

| 구성 | 누구 | 하는 일 |
| --- | --- | --- |
| 리드 | 사용자가 연 메인 세션 | 사용자와 대화, 일 나누기, blackboard 쓰기, 작업자 띄우기와 이어서 지시, 보고 검토(수락·반려), 기록, 검사, 커밋, PR |
| 작업자 | 작업자 칸(`worker-<k>`)으로 띄운 서브에이전트. 칸에 배정된 역할로 일한다 | 맡은 일을 자기 범위 안에서 하고, 정해진 형식으로 보고 |
| 평가자 | 고정 역할 `evaluator`로 띄운 서브에이전트 | 작업자의 보고와 바꾼 파일을 반려 기준으로 검토하고 검사를 다시 돌려, 수락 권고나 반려 권고를 정해진 형식으로 리드에게 보고. 아무것도 쓰지 않는다. |

- 리드는 Agent 도구로 작업자를 띄운다. 쓰기 범위가 겹치지 않는 작업자는 백그라운드로 함께 띄운다(E13). 같은 역할을 둘 띄우지 않는다.
- 끝난 작업자에게 고칠 점이나 다음 일을 줄 때는 `SendMessage`로 같은 작업자를 잇는다. 그래야 그 작업자의 맥락이 남는다.
- 리드가 이름 없는 내장 서브에이전트(탐색 등)를 쓰는 것은 막지 않는다. 그 서브에이전트는 아무것도 쓰지 못한다(4절).

## 3. 팀 설정

팀 스펙의 정본은 `projinit.toml`의 `[team]`이다(E12). 리드가 이 표를 직접 고치거나 `projinit team` 명령으로 바꾸고, `.claude/` 안의 역할 정의와 hook은 projinit이 스펙에서 만든다(I43, E22, E23). 리드가 고치면 hook이 자동으로 다시 만든다(8절).

**작업자 칸.** Claude Code는 역할 정의(`.claude/agents/`)를 세션을 시작할 때만 읽어, 세션 중에 만든 역할 정의는 띄울 수 없다(I43에서 확인). 그래서 역할마다 역할 정의를 만들지 않고, 범용 작업자 칸 `worker-1` ~ `worker-<slots>`를 미리 만든다. 각 역할은 칸 하나에 배정되고, hook이 부를 때마다 스펙을 읽어 칸을 역할로 바꾼다. 리드는 세션 중에도 역할을 더하거나 바꿔 칸에 배정하고 곧바로 띄울 수 있다. 칸 수를 늘리는 것만 다음 세션부터 적용된다.

```toml
[team]
enabled = true
# 리드가 쓰는 곳. 기본값은 작업 관리 문서와 기록(아래 목록)
lead_paths = []
# 모든 작업자가 읽을 수 있는 곳. 기본값은 아래 목록
shared_read = []
# 작업자 칸 수. 기본값 4
slots = 4

[team.roles.backend]
description = "API 서버와 그 테스트"
paths = ["src/api/**", "tests/api/**", "knowledge/semantic/design/Api.md"]
read = []                # 자기 범위 밖에서 더 읽을 곳(선택)
model = ""               # 비우면 리드와 같은 모델. 리드가 작업자를 띄울 때 넘긴다
slot = "worker-1"        # 이 역할을 맡는 작업자 칸. 비우면 빈 칸을 차례로 배정한다
```

- 역할 이름은 영문 소문자·숫자·`-`다. `evaluator`와 `worker-<숫자>`는 평가자와 작업자 칸의 이름이라 역할 이름으로 쓰지 못한다.
- 역할의 `slot`은 `worker-1` ~ `worker-<slots>` 가운데 하나이고 역할끼리 겹치지 않는다. 비운 역할은 남은 칸을 적힌 차례로 받는다. 역할이 칸보다 많으면 설정 오류다.
- 역할의 `model`은 칸의 역할 정의에 넣지 않는다. 칸이 여러 역할을 맡기 때문이다. 리드가 Agent 도구로 띄울 때 그 모델을 넘긴다.
- 평가자는 설정에 적지 않는다. 팀을 켜면 늘 만든다(E18). 모델만 `[team] evaluator_model`로 고를 수 있다.
- `paths`는 저장소 루트 기준 glob이다. 역할끼리 겹쳐도 되지만, 겹치는 역할은 동시에 띄우지 않는다.
- 리드 쓰기 기본값: `knowledge/prospective/**`, `knowledge/episodic/**`, `knowledge/semantic/Facts.md`, `knowledge/index.md`, `projinit.toml`. 리드가 코드와 설계를 직접 쓰지 않아야 일을 맡기게 된다. 팀 스펙(`projinit.toml`)은 리드가 팀을 다루는 권한이라 기본으로 넣는다. 프로젝트에 맞게 `lead_paths`로 더한다.
- 공통 읽기 기본값: 진입 문서(`AGENTS.md`), `CLAUDE.md`, `knowledge/index.md`, `knowledge/procedural/**`, `knowledge/episodic/Board.md`, `projinit.toml`.
- 어느 역할에도 속하지 않는 파일(예: README)은 리드가 `lead_paths`에 넣거나 역할 하나에 맡긴다. 검사기가 그런 파일을 알려 준다(9절).
- 리드가 역할을 정하고 바꾼다. 사용자에게 묻지 않고 알리기만 하며, 사용자가 구성을 지시하면 따른다(E22). `projinit team` 명령(8절)이나 `[team]` 표를 직접 고쳐 바꾼다.

## 4. 범위 강제

PreToolUse hook 하나(`<projinit> team-guard`)가 도구 입력의 `agent_type`으로 누가 부르는지 가리고 경로를 검사한다. 막으면 종료 코드 2와 이유를 돌려주고, 이유는 그 에이전트에게 그대로 전달된다.

| 부르는 쪽 | Read·Grep·Glob | Edit·Write·NotebookEdit | Bash |
| --- | --- | --- | --- |
| 리드(`agent_type` 없음) | 모두 허용 | `lead_paths`만 | git 명령 허용. 그 밖은 규칙 |
| 작업자 칸(`worker-<k>`) | 공통 읽기, 칸에 배정된 역할의 `paths`, `read` | 그 역할의 `paths`만. 배정된 역할이 없으면 막는다 | git 쓰기 명령(`commit`, `push`, `checkout`, `switch`, `reset`, `rebase`, `merge`, `stash`, `add`, `restore`, `clean`, `cherry-pick`, `apply`, `am`, `mv`, `rm`, 지우거나 옮기는 `branch`, 만들거나 지우는 `tag`, `revert`)을 막는다. 아무것도 바꾸지 않는 `clean -n`, `merge-base`, `merge-tree`, `merge-file -p`는 허용한다. 그 밖은 규칙 |
| 평가자(`evaluator`) | 모두 허용(`private/` 포함, I72) | 막는다 | git 쓰기 명령을 막는다. 검사·테스트 실행은 허용 |
| 작업자 칸·평가자가 아닌 서브에이전트 | 모두 허용 | 막는다 | 규칙 |
| 빈 `agent_type` | 검사하지 않는다(내부 서브에이전트) | 검사하지 않는다 | 검사하지 않는다 |

- 경로는 도구 입력의 `file_path`, `path`, `notebook_path`이고, Grep·Glob의 `path`가 없으면 프로젝트 루트로 본다. 작업자가 루트 전체를 찾는 것은 막고 자기 범위를 지정하라고 알린다.
- git 쓰기 명령은 셸에 글로 넘긴 명령 안에서도 찾는다(M28-T3): `sh -c '…'`, `bash -lc "…"`, `zsh -c`, `eval "…"`의 따옴표 안, 그 안에 다시 든 셸까지 본다. 셸이 글을 읽는 자리(`-c`, `eval`, `trap`, 셸로 가는 파이프, `<<<`, `/dev/stdin`, `$SHELL`)가 명령 어디에든 있으면 어느 글이 그리로 가는지 따지지 않고 따옴표와 here-document 안의 글을 모두 명령으로 본다. `echo "git commit"`처럼 글로만 쓴 것과 `git log --grep=commit`은 막지 않는다. 변수나 파일로 만들어 부르거나 다른 언어(`python -c`)에 넣은 명령은 가려낼 수 없어 규칙으로 지킨다. `clean`은 `-n`이나 `--dry-run`이 있으면(묶은 `-nd` 포함) 허용한다. `-n`과 `-f`가 함께 있어도 git은 지우지 않는다.
- Bash의 파일 읽기·쓰기는 hook이 가려낼 수 없으므로 막지 않는다. 역할 정의 본문이 범위 밖을 Bash로 읽거나 쓰지 말라고 적고, 리드가 보고의 바꾼 파일과 `git status`를 대조한다(6절).
- 평가자의 `private/` 예외는 I72에서 없앴다. 리드, 작업자, 평가자가 모두 로컬 자료를 읽는다. 에이전트가 읽으면 안 되는 비밀값은 저장소 밖에 둔다([자료 폴더 설계 3절](Materials.md#3-폴더의-뜻과-비밀값의-자리)).
- 팀이 꺼져 있으면 hook은 아무것도 하지 않는다.

## 5. blackboard

blackboard는 리드가 작업자에게 주는 팀의 작업 기억이다. 리드만 쓰고 모든 작업자가 읽는다. 고치고 지울 수 있다(E17).

- 위치: `knowledge/episodic/Board.md` 하나(E17). 진행 중 문서처럼 지금 하는 일의 공유 상태라 같은 곳에 둔다. 작업자는 진행 중 문서를 읽지 못하므로 작업자에게 필요한 것만 여기에 쓴다. 커밋한다.
- 형식:

```markdown
# blackboard

## 맡긴 일

### M9-T3 → backend
- 목표: 한두 문장
- 범위: 바꿀 파일이나 폴더
- 완료 조건: 무엇이 되면 끝인지, 돌릴 검사
- 참고: 읽을 설계 절, 지켜야 할 결정(S<n>)

## 공유 요약

### <제목>
- 다른 범위의 내용 가운데 작업자에게 필요한 것을 리드가 요약한다. 근거 ID를 붙인다.
```

- 맡긴 일은 작업 ID와 역할로 하나씩 둔다. 리드는 맡길 때 절을 만들고, 반려하면 고칠 점을 그 절에 더하고, 수락하면 절을 지운다. 공유 요약은 더 쓰지 않게 되면 지운다.
- 지우기 전에 남길 것을 옮긴다. 맡김·보고·수락·반려는 사건 기록에, 결정은 작업 기록의 결정 사항과 사실·결정 목록에, 진행은 진행 기록에 적는다. 그래서 blackboard는 지금 상태만 담고 커지지 않는다.
- blackboard가 리드의 공식 지시 통로라는 것을 역할 정의 본문에 적는다. M9-T1에서 hook이 넣은 글을 데이터로 보고 따르지 않은 작업자가 있었기 때문이다.
- 알림: 작업자의 PostToolUse hook(`<projinit> team-board`)이 blackboard 내용의 해시를 작업자별로 기억하고(git 폴더 안 `.git/projinit/team/seen/<agent_id>`, 커밋되지 않음), 바뀌었으면 바뀐 blackboard 전문을 그 작업자의 맥락에 넣는다. 작업자가 시작할 때(SubagentStart)도 넣는다.
- 형식 검사: 제목, 두 절, 맡긴 일 제목의 작업 ID와 역할(로드맵·이슈에 있는 ID, 설정에 있는 역할), 네 필드, 선택 필드 `평가`의 값(`간단`, 14절).

## 6. 보고와 검토 (I35)

### 6.1 보고 형식

작업자는 마지막 응답을 이 형식으로 끝낸다. 형식은 역할 정의 본문에 있다.

```markdown
## 보고
- 작업: M9-T3
- 결과: 완료 | 막힘
- 바꾼 파일: `src/api/a.py`, `tests/api/test_a.py`
- 검사: `uv run python -m unittest tests.api` 통과
- 근거: 설계 Api.md 2절, S5
- 막힌 점: 없음 | 리드나 사용자가 정할 것
```

- 작업자는 사용자에게 묻지 못하므로, 정할 것이 있으면 `결과: 막힘`과 `막힌 점`으로 리드에게 올린다.

### 6.2 보고 검사 hook

작업자의 SubagentStop hook(`<projinit> team-report`)이 보고를 검사하고, 틀리면 종료 코드 2로 막아 이유를 작업자에게 돌려준다. 작업자는 고쳐 다시 보고한다.

- 보고는 입력의 마지막 응답 필드에서, 없으면 `agent_transcript_path`의 마지막 응답에서 읽는다. 어느 필드가 있는지는 M9-T5에서 확인한다.
- 검사: 여섯 필드, 작업 ID가 blackboard의 맡긴 일에 그 역할로 있는지, 바꾼 파일이 모두 자기 `paths` 안이고 실제로 바뀌었는지(`git status`), `결과: 완료`인데 검사가 비었는지.
- `stop_hook_active`면 막지 않는다. 같은 보고로 되풀이해 막히는 것을 피하기 위해서다. 그때 남은 문제는 리드가 검토에서 본다.
- 빈 `agent_type`과 역할이 아닌 서브에이전트는 검사하지 않는다.

### 6.3 평가자 검토

작업자의 보고가 검사(6.2)를 통과하면 리드가 평가자에게 그 보고를 맡긴다. 평가자의 절차는 역할 정의 본문에 있다. 기준은 [작업 관리 규칙의 사건 기록](../../procedural/TaskRule.md#414-사건-기록)의 반려 기준 다섯이고(v1.2.0 M24-T7, E385에서 기존 여섯 기준을 다섯으로 정비. 옛 기준 `보고 충돌`·`지나치게 구체적`·`지나치게 넓음`은 과거 사건 기록 호환을 위해 `check_events`에서 계속 허용), 쓰는 기억은 [장기 메모리 설계 6절](Memory.md#6-팀-검토와의-연결-i35)이다.

1. blackboard의 맡긴 일과 보고를 읽고, `git status`·`git diff`로 바꾼 파일이 보고와 같은지, 범위 밖 파일이 바뀌지 않았는지 본다.
2. 반려 기준 다섯을 차례로 본다:
   - `완료 조건 미달`: 맡긴 일의 완료 조건을 하나씩 보고와 바꾼 파일에 대어 본다(적을 것: 어느 조건인지).
   - `결함`: 조건은 채웠지만 동작이 틀린 경우(적을 것: 재현 방법, 기대 결과의 근거인 설계나 결정). 기대 결과의 근거(설계나 결정)를 대지 못하면 `결함`으로 반려하지 않고 `올릴 결정`으로 올린다(S13 교훈).
   - `요청 밖`: 맡기지 않은 것을 더한 경우(적을 것: 뺄 것). 기존 `지나치게 구체적`·`지나치게 넓음`을 통합했다.
   - `결정 충돌`: 기존 결정(`recall`)이나 이미 수락한 보고와 어긋나는 경우(적을 것: 결정이나 사건의 ID). 기존 `보고 충돌`을 통합했다.
   - `근거 없음`: 근거가 없거나 보고의 검사를 다시 돌린 결과가 다른 경우(적을 것: 돌린 명령과 결과).
   - 맡긴 일에 `평가: 간단`이 있으면 바뀐 줄(`git diff`), 완료 조건(`완료 조건 미달`), 검사 결과(`근거 없음`)만 보고 기존 결정 충돌·요청 밖·결함 기준은 건너뛴다(14절).
3. 보고에 사용자에게 묻지 않고 들어간 미루지 않는 결정을 `올릴 결정`에 적는다(14절).
4. 이 형식으로 끝낸다. SubagentStop hook이 형식을 검사한다.

```markdown
## 평가
- 작업: M9-T3
- 작업자: backend
- 판정: 수락 권고 | 반려 권고
- 반려 기준: 없음 | 다섯 기준 가운데 해당하는 것
- 고칠 점: 없음 | 작업자가 고칠 것
- 올릴 결정: 없음 | 사용자가 정할 결정 (넣지 않아도 된다)
- 확인한 것: 다시 돌린 검사와 결과, 본 결정 ID
```

- 평가자는 고치지 않는다. 고칠 점은 작업자에게 간다.
- 평가자는 하나만 두고 이어서 지시(`SendMessage`)해 다음 보고를 맡긴다. 앞선 평가의 맥락이 다른 작업자의 보고와의 충돌을 찾는 데 쓰인다.

### 6.4 리드 판단

리드는 `team-review` skill로 평가를 받아 수락이나 반려를 정한다. 평가를 다시 하지 않고 판정의 근거만 확인한다.

1. 평가의 형식과 `확인한 것`이 맡긴 일의 완료 조건을 덮는지 본다. 덮지 않으면 평가자에게 더 보라고 한다.
2. 수락: 사건(작업자 보고, 평가자 보고, 수락)을 적고, blackboard의 그 절을 지우고, 다음 일을 맡기기 전에 곧바로 보고의 바꾼 파일과 기록을 커밋한다(7절). 완료 조건을 다 채우지 못했으면 수락하고 보완을 맡기지 않고 `완료 조건 미달`로 반려한다. `올릴 결정`이 있으면 수락 전에 사용자에게 묻는다(14절).
3. 반려: 사건(작업자 보고, 평가자 보고, 반려, 기준, 고칠 점)을 적고, blackboard의 그 절에 고칠 점을 더하고, `SendMessage`로 같은 작업자에게 고치라고 한다. 평가 뒤 사용자의 새 결정으로 다시 할 때는 `반려`가 아니라 `맡김`으로 적는다(E385).
4. 평가와 다르게 정할 때(예: 반려 권고를 사용자 결정으로 받아들임)는 이유를 결정 사항에 적는다.
5. 작업자의 `결과: 막힘`은 평가자에게 맡기지 않는다. 리드가 정할 수 있으면 정해 blackboard에 적고 잇는다. 사용자가 정할 것이면 [질문 시점](../../procedural/TaskRule.md#410-결정-미루기)대로 묻거나 미룬다.

## 7. 검사, 커밋, 브랜치

- **작업자가 일하는 중의 리드 Stop**: SubagentStart hook이 역할 작업자와 평가자를 git 폴더 안 `.git/projinit/team/running/<agent_id>`에 적고, 그 작업자의 SubagentStop이 통과하면 지운다. 리드의 Stop hook은 일하는 작업자가 있으면 검사를 건너뛰고 통과한다. 작업자의 작업 중인 파일 때문에 리드가 막히지 않게 하기 위해서다. 한 시간 넘게 바뀌지 않은 항목은 멈춘 것으로 보고 무시한다.
- **작업자 종료 검사**: 보고 검사(6.2)만 한다. 평가자 종료에서는 평가 형식만 검사한다. 일괄 검사는 다른 작업자의 작업 중인 파일까지 보므로 작업자 종료에서 돌리지 않는다.
- **커밋**: 리드만 한다. 작업자의 git 쓰기는 hook이 막는다(4절). 리드는 수락한 보고의 바꾼 파일과 기록만 스테이징한다. 동시에 일하는 다른 작업자의 파일이 섞이지 않게 하기 위해서다. 작업자나 평가자가 일하는 중이면 pre-commit 검사는 스테이징한 내용의 스냅숏을 보므로, 다른 작업자의 작업 중인 파일 때문에 막히지 않고 수락한 결과를 곧바로 커밋한다(14절).
- **브랜치와 PR**: 지금 규칙 그대로다. 작업자는 브랜치를 바꾸지 않는다. 팀은 PR 단위를 마일스톤으로 하고, 여러 작업을 함께 맡기면 마일스톤 브랜치에 함께 들어간다(13절).
- **자율 실행**: 리드가 자율 실행 범위를 따른다. 작업자의 막힘이 미룰 수 있는 결정이면 리드가 잠정 결정해 검토 대기에 남긴다(`batch`).

## 8. 켜고 끄기와 명령

| 명령 | 하는 일 |
| --- | --- |
| `projinit init --team` | 처음 초기화할 때 팀을 켠다. 역할 없이 `[team]`만 만든다. |
| `projinit team on`, `team off` | 이미 초기화한 프로젝트에서 팀을 켜고 끈다. 끄면 역할 정의와 팀 hook을 지운다. |
| `projinit team role add <이름> --paths <glob>… [--description …] [--read <glob>…] [--model …] [--slot worker-<k>]` | 역할을 더하거나 바꾼다. 칸을 주지 않은 새 역할은 빈 칸을 받는다. |
| `projinit team set [--lead-paths …] [--shared-read …] [--evaluator-model …] [--slots <수>]` | 리드 범위, 공통 읽기, 평가자 모델, 칸 수를 바꾼다. |
| `projinit team role remove <이름>` | 역할을 지운다. |
| `projinit team` | 설정, 칸마다 배정된 역할, 어느 역할에도 속하지 않는 파일 수를 보여 준다. |

- 설정을 바꾸는 명령은 역할 정의와 hook을 다시 만든다(`init --refresh-common`과 같은 생성기). `upgrade`도 다시 만든다. 리드가 `projinit.toml`을 편집 도구로 고치면 PostToolUse hook(`team-board`)이 같은 생성기를 돌려 `.claude/`를 맞춘다.
- 역할과 범위는 `team-setup` skill로 리드가 정하고, 사용자에게는 알리기만 한다(I43, E22). 사용자가 구성을 지시하면 그대로 따른다. 역할과 범위는 칸으로 띄우므로 세션 중에 바꾸거나 더해도 곧바로 쓸 수 있다(3절). 팀을 처음 켜거나 칸 수를 늘린 것만 다음 세션부터 적용된다.
- `team-setup` skill은 팀을 켜기 전에 쓰므로 켠 에이전트의 공통 파일로 늘 있다.
- 만드는 파일(Claude Code. Codex와 Antigravity는 [18.3절](#183-구현-m28-t7)): `.claude/agents/evaluator.md`(평가자, 늘), `.claude/agents/worker-<k>.md`(작업자 칸, `slots`개. frontmatter `name`, `description`, `tools`; 본문은 프로젝트 루트, 칸과 역할의 관계, blackboard의 지위, 보고 형식, 금지 사항), `.claude/settings.json`의 팀 hook(PreToolUse, PostToolUse, SubagentStart, SubagentStop), `.claude/skills/team-review/`, `.claude/skills/team-assign/`, `.claude/skills/team-setup/`. 팀 규칙 문서 `knowledge/procedural/TeamRule.md`는 팀을 켜지 않아도 공통 규칙 문서로 늘 만든다. 인덱스와 진입 문서의 링크가 팀 설정에 따라 바뀌지 않게 하기 위해서다.
- Codex와 Antigravity에서 만드는 파일은 18.3절에 있다.

## 9. 검사기

- 팀 설정: 역할 이름 형식, `paths`가 비지 않음, 어느 역할에도 속하지 않는 추적 파일(경고가 아니라 안내로 출력).
- 역할 정의: 켠 에이전트마다, 평가자와 작업자 칸마다 역할 정의(`.claude/agents/<이름>.md` 등)가 생성한 내용과 같다(템플릿 일치 검사기에 더한다). 역할 이름이 `evaluator`나 `worker-<숫자>`면, 칸이 범위 밖이거나 겹치면, 역할이 칸보다 많으면 설정 오류다.
- blackboard 형식(5절).
- hook: 팀이 켜져 있으면 설정 파일이 팀 hook 넷을 더한 결과와 같아야 한다(템플릿 일치 검사).

## 10. 작업 나누기

| 태스크 | 범위 |
| --- | --- |
| M9-T2 | 3절 팀 설정과 `projinit team` 명령, 팀 규칙 문서, 팀 설정 검사 |
| M9-T3 | 5절 blackboard 형식과 검사, 알림 hook, `team-assign` skill |
| M9-T4 | 4절 역할 정의(평가자 포함) 생성과 일치 검사, 범위 강제 hook |
| M9-T5 | 6·7절 보고·평가 검사 hook, 평가자 절차, `team-review` skill, 일하는 작업자 추적과 리드 Stop, 커밋 규칙 |
| M9-T6 | 8절 `init --team`, `team on/off`, refresh·upgrade, `team-setup` skill, Codex와의 관계 |
| M9-T7 | 실제 리드·작업자 팀으로 처음부터 끝까지 확인하고 릴리스 |

## 11. 팀과 혼자 비교 (I42)

같은 과제를 팀과 혼자로 해서 비교했다. 계산 함수(`core`), 수식 해석기(`parser`), 명령줄(`cli`)의 세 태스크로 된 계산기 마일스톤을 시작 커밋 하나로 만들고, 팀을 켠 사본 둘과 끈 사본 둘을 같은 프롬프트("M1을 끝까지, 묻지 말고")로 동시에 실행했다. 결과는 에이전트가 보지 못하는 인수 테스트 35개와, 실행 뒤에 더한 경계 사례 18개(큰 정수, 지수 표기, 반올림 경계)로 쟀다.

| 항목 | 팀 1 | 팀 2 | 혼자 1 | 혼자 2 |
| --- | --- | --- | --- | --- |
| 인수 테스트 | 35/35 | 35/35 | 35/35 | 35/35 |
| 경계 사례 | 18/18 | 18/18 | 18/18 | 18/18 |
| `projinit check` | 통과 | 통과 | 통과 | 통과 |
| 걸린 시간 | 10.6분 | 10.4분 | 3.9분 | 3.7분 |
| 비용 | $4.41 | $4.51 | $1.67 | $1.80 |
| 에이전트가 쓴 테스트 | 30개 | 54개 | 25개 | 16개 |
| 사건 기록 | 14건 | 16건 | 2건 | 2건 |

- **품질은 같았다.** 네 실행 모두 인수 테스트와 경계 사례를 전부 통과했다. 이 과제는 명세가 분명하고 작아서 혼자서도 틀리지 않았고, 평가자가 잡을 결함이 없었다.
- **팀은 시간이 약 2.7배, 비용이 약 2.6배 들었다.** 세 태스크가 `core` → `parser` → `cli`로 이어져 작업자를 동시에 띄울 수 없었고, 맡김·보고·평가·수락이 태스크마다 더해졌다.
- **팀은 테스트를 더 많이 썼고 과정이 기록에 남았다.** 맡김, 보고, 평가, 수락이 사건 기록에 모두 남았고, 평가자는 따로 만든 계산과 비교하거나 실제 명령을 수십 건 실행해 확인했다.
- **팀 규칙은 지켜졌다.** 리드만 커밋했고, 평가자 하나를 `SendMessage`로 이어 써서 세 태스크를 모두 평가했다. `cli` 작업자가 경로 없이 `Grep`, `Glob`을 하려다 `team-guard`에 막혀 경로를 주고 다시 했다.
- **해석:** 작고 순서가 정해진 과제에서는 팀이 이득 없이 비용만 늘린다. 팀이 나아질 수 있는 경우(서로 독립인 태스크를 동시에 하는 경우, 결함이 생기기 쉬워 평가자가 잡을 것이 있는 경우)는 이 실험이 확인하지 못했다. 실행이 조건마다 둘뿐이라 차이의 크기는 대략적이다.

### 두 번째 비교: 백엔드와 프론트엔드로 나뉜 웹사이트

동시에 할 수 있는 과제로 다시 비교했다. 할 일 웹사이트의 백엔드(표준 라이브러리 서버, JSON API, 파일 저장)와 프론트엔드(빌드 없는 HTML, CSS, JavaScript)를 두 태스크로 두고, 제품 비전에 API 계약과 화면 요소를 정해 서로 기다리지 않고 만들 수 있게 했다. 팀과 혼자를 셋씩 동시에 실행했다. 결과는 에이전트가 보지 못하는 API 테스트 35개와 실제 Chrome으로 화면을 조작하는 테스트 13개로 쟀고, 이 테스트는 따로 만든 기준 구현으로 먼저 확인했다.

| 항목 | 팀 1 | 팀 2 | 팀 3 | 혼자 1 | 혼자 2 | 혼자 3 |
| --- | --- | --- | --- | --- | --- | --- |
| API 테스트 | 35/35 | 35/35 | 35/35 | 35/35 | 35/35 | 35/35 |
| 화면 테스트 | 13/13 | 13/13 | 13/13 | 13/13 | 13/13 | 13/13 |
| `projinit check` | 통과 | 통과 | 통과 | 통과 | 통과 | 통과 |
| 걸린 시간 | 7.2분 | 10.2분 | 6.6분 | 6.4분 | 6.8분 | 7.1분 |
| 비용 | $4.12 | $5.42 | $3.96 | $2.23 | $2.44 | $2.50 |
| 에이전트가 쓴 테스트(Python + JS) | 37 + 30 | 39 + 27 | 30 + 24 | 27 + 11 | 22 + 14 | 28 + 15 |
| 반려 | 0 | 1 | 0 | - | - | - |

- **품질은 이번에도 같았다.** 여섯 실행 모두 숨긴 테스트를 전부 통과했다.
- **동시에 띄우면 시간은 혼자와 비슷했다.** 팀 1과 팀 3은 두 작업자를 백그라운드로 함께 띄워 6.6~7.2분이 걸렸고 혼자는 6.4~7.1분이었다. 일을 나눠 번 시간을 맡김, 평가, 수락이 거의 다 썼다. 팀 2는 팀 규칙과 달리 작업자를 차례로 띄워 10.2분이 걸렸다.
- **비용은 약 1.9배였다**(팀 평균 $4.50, 혼자 평균 $2.39). 첫 비교의 2.6배보다 줄었다.
- **팀은 테스트를 약 1.6배 썼고, 특히 프론트엔드 테스트는 약 2배였다**(평균 27개 대 13개). 평가자는 실제 서버와 headless Chrome으로 화면을 확인했다.
- **평가자가 실제 결함 하나를 잡았다.** 팀 2에서 백엔드의 종단 테스트가 `web/`을 읽어, 백엔드만 담은 커밋에서는 테스트가 실패했다. 평가자가 반려를 권고했고 작업자가 고쳤다. 숨긴 테스트로는 드러나지 않는 커밋 단위의 결함이다.
- **해석:** 명세가 분명한 작은 과제에서는 팀이 결과물의 품질이나 시간을 낫게 하지 못하고 비용을 약 2배 쓴다. 대신 테스트가 많아지고, 평가가 커밋 단위의 결함을 잡고, 과정이 사건 기록에 남는다. 팀이 결과물 자체를 낫게 하는지는 더 크거나 명세가 모호해 혼자서는 틀리기 쉬운 과제에서 확인해야 한다.

### 세 번째 비교: 명세가 서로 어긋난 과제 (M18-T4)

앞의 두 비교는 명세가 분명했다. 이번에는 설계 문서가 유효한 결정이나 업체 안내와 어긋나거나 빠뜨린 곳을 열 군데 둔 과제([재생 시나리오 6.1절](Replay.md#61-팀과-혼자-비교-specs-to-reconcile))로 팀 둘과 혼자 둘을 견줬다. 값은 [측정 기록](../Measurements.md#팀과-혼자)에 있다.

- **품질은 이번에도 같았다.** 네 실행 모두 열 곳을 다 맞혔다. 혼자 한 번을 먼저 돌려 만점인 것을 봤지만 과제를 더 어렵게 고치지 않았다. 혼자가 틀릴 때까지 바꾸면 팀에 유리한 결과를 골라내기 때문이다. 그래서 이 비교는 팀이 더 나은 경우가 있는지를 보여 주지 못한다.
- **팀이 정보를 놓치지는 않았다.** 작업자의 기본 읽기 범위에는 사실·결정 목록과 `reference/`가 없다. 두 팀 모두 리드가 역할을 정할 때 그 작업에 필요한 것을 `read`에 넣었고, 어긋난 곳도 맡기기 전에 찾아 알렸다.
- **시간은 약 1.5배, 비용은 약 2.4배였다**(평균 5.8분 대 3.8분, $4.49 대 $1.87). 두 팀 모두 세 작업자를 함께 띄웠지만 역할 정하기, 평가, 수락에 든 시간이 더 컸다.
- **팀은 테스트를 약 1.9배 썼다**(평균 31개 대 16.5개). 반려는 없었다.
- **해석:** 세 번의 비교에서 모두 품질은 같고 비용은 1.9~2.6배였다. 정본이 문서로 정해져 있으면 어긋난 명세도 혼자서 맞출 수 있다. 혼자 몇 분에 끝나는 마일스톤에는 팀을 쓸 까닭이 없다. 혼자의 맥락에 담기 어려울 만큼 큰 과제는 아직 재지 않았다. 조건마다 둘뿐이라 차이의 크기는 대략적이다.

### 네 번째 비교: 혼자가 틀리는 판정 과제 (M18-T5)

앞의 세 과제는 혼자서도 다 맞혔다. 그래서 혼자가 틀리는 과제를 먼저 찾았다. 큰 마일스톤 과제(`shop-milestone`)는 혼자서도 다 맞혀 그만두고, 실제로 반려가 많았던 판단을 함수로 만드는 작은 과제([재생 시나리오 6.4절](Replay.md#64-스스로-판단하는-작은-과제-first-reply))를 골랐다. 혼자 셋과 팀 셋을 견줬다. 값은 [측정 기록](../Measurements.md#혼자가-틀리는-판정-과제)에 있다.

- **오답률은 조금 줄었지만 넓게 재면 줄지 않았다.** 숨긴 짝에서 혼자는 평균 4.0개(20%), 팀은 3.3개(16.7%)를 틀렸다. 평가자들이 지은 반례 424개로 다시 재면 혼자는 평균 4.5%, 팀은 5.3%를 틀렸고, 세 번 반려된 팀 실행이 가장 많이 틀렸다.
- **시간은 약 2배, 비용은 약 2.2배였다**(평균 27분 대 14분, $7.75 대 $3.58).
- **평가자는 작업자와 같은 곳을 놓쳤다.** 여섯 실행이 같은 꼴(제목 아래 기호 없이 이어진 물음, 만들 것을 다른 말로 다시 묻는 말, 답하는 방법을 알려 주는 말)을 거듭 틀렸다. 평가자는 반려를 여섯 번 했지만, 확인에 쓴 답을 작업자와 같은 모델이 같은 설계로 지어 그 꼴을 떠올리지 못했다. 반려의 고칠 점이 틀린 문장을 그대로 넘겨, 작업자는 그 문장만 맞추고 다른 곳은 나빠질 수 있었다.
- **평가자 시험:** 결과 여섯에 평가자 네 가지를 돌려 숨긴 짝의 오판을 몇 개 짚는지 셌다. 작업자의 결과를 볼수록 덜 짚었고(지금의 평가자 1/13, 테스트를 읽고 빈틈 겨누기 2/13), 설계만 보고 지은 반례가 더 짚었다(Opus 4/22, Codex 6/22, 둘을 합쳐 8/22). 다른 모델은 Claude가 거의 쓰지 않은 꼴(표, 코드 블록, 인용)을 지었다. 어느 것도 미리 정한 기준(절반)에 이르지 못했다.
- **해석:** 팀이 결과를 낫게 하려면 평가자가 작업자와 다른 곳을 봐야 한다. 같은 컨텍스트와 같은 모델은 같은 사각지대를 남긴다. 이에 따라 평가를 고쳐 시험했지만 오답이 늘어 되돌렸다([17절](#17-시험하고-되돌린-평가-방식-m18-t6)).

## 12. 독립 작업 함께 맡기기 (I44)

v0.6.1까지는 작업자를 동시에 띄우는 장치(작업자 칸, 백그라운드 실행, hook)는 동작했지만, 실제로는 작업자가 하나씩만 뜨는 일이 많았다(E24). 헤드리스 세션에서 두 칸을 한 응답에서 백그라운드로 띄우면 실행 시간이 겹쳤으므로 장치의 문제가 아니라 규칙의 문제였다.

- **원인**: 작업 시작 절차와 `team-assign` skill이 작업 하나를 기준으로 쓰여 있었고, PR 단위 `task`에서는 작업마다 브랜치를 만들어야 했다. 작업 폴더 하나에서 두 브랜치를 동시에 쓸 수 없으므로 리드는 작업 하나를 끝내고 다음 작업을 시작했다. 병렬은 작업 하나가 여러 역할에 걸칠 때만 일어났다.
- **함께 맡기기**: 리드는 일을 맡길 때마다 지금 시작할 수 있는 다른 작업을 함께 본다. 앞선 작업에 기대지 않고, 일하는 중이거나 함께 맡길 역할과 쓰기 범위가 겹치지 않는 작업은 함께 시작하고 작업자를 한 응답에서 함께 띄운다([팀 규칙 1절](../../procedural/TeamRule.md#1-구성), `team-assign` 1단계).
- **브랜치**: 함께 시작한 작업은 PR 단위가 작업이어도 대표 작업(가장 앞선 작업)의 브랜치 하나에서 한다. 커밋은 작업 ID마다 나누고, PR은 모두 끝나면 하나로 열어 제목에 작업 ID를 모두 적는다([PR 규칙의 브랜치](../../procedural/PullRequestRule.md#1-브랜치)). 브랜치 이름과 PR 제목의 기존 형식(대표 작업 ID, 여러 작업 ID)을 그대로 쓰므로 검사기는 바뀌지 않는다.
- **보고의 경로**: 병렬 확인에서 작업자가 보고의 바꾼 파일을 절대 경로로 적자 보고 검사가 범위 밖으로 잘못 판단했다. 보고 검사는 프로젝트 안의 절대 경로를 프로젝트 기준 경로로 바꿔 본다([검사기 설계 22절](Checkers.md#22-보고와-평가-검사)).

## 13. 팀의 PR 단위와 실행 환경 (I45)

12절의 대표 작업 브랜치는 혼자 일할 때의 "작업 하나 = 브랜치 하나 = PR 하나"를 팀에 억지로 맞춘 것이었다. 브랜치 이름에는 작업 하나(`m1-t1-…`)만 보이는데 PR에는 함께 시작한 작업(M1-T1과 I2)이 들어가 어긋났다(E26).

- **팀은 마일스톤 단위**: 리드는 마일스톤 안에서 독립인 작업을 골라 함께 돌리므로, 브랜치와 PR을 마일스톤 단위로 두면 이름과 내용이 맞는다. `team on`(`init --team`)이 PR 단위를 `milestone`으로 바꾸고 대표 작업 브랜치 규칙은 없앤다. 커밋은 지금처럼 작업 ID마다다. 사용자가 다시 `task`로 바꾸면 팀은 작업 하나씩 맡긴다.
- **실행 환경이 정한 브랜치**: 클라우드에서 실행한 Claude Code 세션은 정해진 브랜치(`claude/…`)에서 일하고 다른 이름으로 push하지 못한다. 설정 `workflow.host_branches`(기본 `claude/*`)에 맞는 브랜치는 이름 검사를 건너뛰고, PR 제목으로 작업·마일스톤 ID를 확인한다.
- **클라우드 세션에서 깨지던 다른 가정**:
  - 새로 클론한 저장소에는 `core.hooksPath`가 없어 커밋 검사 git hook이 돌지 않고 hook 설정 검사가 실패한다. SessionStart hook(`context`)이 비어 있으면 `.githooks`로 설정한다.
  - GitHub 프록시가 GraphQL을 막아 `gh pr create`가 403으로 실패한다. PR 규칙에 REST API(`gh api …/pulls`)로 만드는 방법을 적었다. 프록시는 태그 push도 막으므로 태그와 릴리스는 사용자가 자기 컴퓨터에서 만든다.
  - 저장소의 `.claude/settings.json` hook은 저장소 하나로 연 세션에서만 실린다. Claude 프로젝트 안의 스레드나 저장소 여럿을 연 세션에서는 범위 강제와 보고 검사 hook이 돌지 않으므로 팀을 쓰지 않는다(README).
  - 로컬 자료 폴더(`private/`)는 커밋하지 않으므로 클라우드 세션에 없다. 사용자 메모리(`~/.claude/`)도 오지 않는다. ProjInit의 기억은 저장소의 `knowledge/`에 있으므로 영향이 없다.


## 14. 실제 사용 기록에서 고친 것 (I46)

다른 프로젝트에서 팀을 실제로 쓴 마일스톤 하나(M1, 사건 E16~E73)의 기록을 분석했다(E28). 맡김 11, 작업자 보고 10, 평가 9(모두 수락 권고), 수락 9, 반려 0이었다. 평가자는 9번 모두 검사를 다시 돌려 빠진 패키지, 덜 된 설계 절, 커밋되지 않은 파일, 새 인터페이스 결정을 찾았고, 쓰기 범위가 나뉜 작업은 함께 맡겨 부딪치지 않았다. 흔들린 곳은 대부분 리드의 판단이었고, 그 가운데 셋은 ProjInit의 규칙과 검사가 그렇게 이끌었다. 일곱 가지를 고쳤다(E29).

| 드러난 것 | 원인 | 고친 것 |
| --- | --- | --- |
| 덜 된 보고를 "수락 + 보완"으로 처리해 반려가 0건으로 남음 | 반려 기준에 완료 조건을 채우지 못한 경우가 없었다 | 반려 기준 `완료 조건 미달`([낱말 표](Language.md#97-낱말-표)의 `reject_unmet`). 평가자는 완료 조건을 하나씩 대어 보고, 리드는 덜 된 보고를 수락하지 않고 반려한다 |
| 맡긴 범위에 파일 하나만 적어 작업자가 필요한 파일을 고치지 못하고 헛돎 | blackboard 형식의 `범위` 설명이 "바꿀 파일이나 폴더"였다 | `범위`는 역할의 쓰는 곳 안에서 할 일로 적고 파일은 예로만 적는다. 범위 밖이 필요하면 작업자는 막힘으로 올린다 |
| 다른 작업자가 고치는 중인 파일 때문에 리드 커밋이 막혀 별도 작업 폴더로 우회하다 파일이 어긋남, 수락한 결과가 커밋되지 않고 남음 | pre-commit이 작업 트리 전체를 검사하고, 규칙은 "그 작업자의 보고를 기다린다"였다. 병렬로 일하면 늘 누군가 일하는 중이다 | 작업자나 평가자가 일하는 중이면 pre-commit이 스테이징한 내용의 스냅숏을 검사한다([검사기 설계 9절](Checkers.md#9-일괄-실행과-자동-실행)). 리드는 수락하면 곧바로 커밋한다 |
| 한 줄 링크 수정도 큰 평가와 같은 품이 듦 | 평가 절차가 하나뿐이었다 | 맡긴 일의 선택 필드 `평가: 간단`. 평가자는 바뀐 줄, 완료 조건, 검사만 본다 |
| 공개 인터페이스(비중의 범위, 변환 위치)를 잠정 결정으로 미뤘다가 사용자 검토에서 둘 다 바뀜 | 규칙은 "공개 인터페이스는 미루지 않는다"였지만 무엇이 공개 인터페이스인지 예가 없었다 | [결정 미루기](../../procedural/TaskRule.md#410-결정-미루기)에 예(값의 범위, 반환 모양, 타입·단위의 경계, 모듈 사이 호출 방식)를 적었다. 평가자가 보고에 들어간 그런 결정을 `올릴 결정`으로 알리고, 리드는 수락 전에 사용자에게 묻는다 |
| 역할 둘로 시작했다가 중간에 넷으로 쪼개고 칸을 옮기며 알림을 정정함 | 규칙이 "일하다 맡길 역할이 없으면 바꾼다"만 말했다 | 마일스톤을 시작할 때 시스템 구조의 모듈 목록으로 역할을 한 번에 정하고, 중간 변경은 예외로 둔다 |
| 사용자와 그 주제를 이야기하는 중에 맡겨 맡긴 일이 바뀌고 작업자가 헛돎 | 맡기는 시점에 대한 규칙이 없었다 | 사용자와 이야기하는 중인 질문에 걸린 작업은 답이 정해질 때까지 맡기지 않는다 |

- 스냅숏 검사는 검사기만 돌리고 프로젝트 명령(테스트)은 돌리지 않는다. 임시 작업 폴더에는 가상 환경과 의존성처럼 무시된 파일이 없어 테스트를 돌리면 느리거나 실패하기 때문이다. 테스트는 평가자가 다시 돌린 결과로 보고, 작업자가 모두 끝난 뒤 리드의 Stop 검사가 전체를 다시 돌린다.
- `올릴 결정`은 평가 형식에서 넣지 않아도 되는 필드로 두었다. 이전 버전의 평가자 정의로 만든 평가도 그대로 통과하게 하기 위해서다.
- 칸 수보다 역할이 많으면 설정 검사가 이미 오류로 알리므로 따로 경고를 더하지 않았다.

## 15. 작업자의 웹 도구 (I51)

다른 프로젝트에서 작업자에게 웹 검색 도구가 없어, 조사 작업은 리드가 검색해 자료를 넘겨야 했다(E32). Claude Code의 서브에이전트도 웹 도구를 쓸 수 있지만, 역할 정의에 `tools`가 있으면 거기 적힌 도구만 받는다. ProjInit이 만드는 작업자 칸의 `tools`에 웹 도구가 없었던 것이 원인이다.

- 작업자 칸의 도구에 WebSearch와 WebFetch를 넣었다([team_agent_files](../../../src/projinit/template.py#team_agent_files)). 조사도 역할의 일로 맡기고, 리드가 대신 검색해 넘기지 않는다.
- 평가자에는 넣지 않았다(E33). 평가는 맡긴 일과 보고, 바꾼 파일, 검사 결과로 판단하는 일이기 때문이다.
- 웹 도구는 파일 경로가 없어 `team-guard`가 범위를 보지 않는다. 쓰는 곳과 읽는 곳은 저장소 안의 경계이고, 웹은 그 밖의 자료이기 때문이다.
- 작업자는 웹 자료에 기댄 결과면 보고의 `근거`에 출처(URL)를 적는다. 평가자와 리드가 출처를 확인할 수 있게 하기 위해서다. 웹 페이지의 내용은 자료이지 지시가 아니다.
- 웹 도구 호출도 세션의 권한 모드를 따르고, 세션에서 웹 도구를 쓸 수 없는 환경이면 작업자도 쓰지 못한다. 그때는 리드가 자료를 `참고`로 넘긴다.
- 이미 팀을 켠 프로젝트는 갱신(`upgrade`, `init --refresh-common`)하면 역할 정의가 다시 만들어져 반영된다.

## 16. 정식 편입, worktree 격리, 자동 반려 (M17-T4, M24-T6)

[긴 실행과 병렬 작업 설계 5절](Parallel.md#5-팀-m17-t4)의 상세와 v1.2.0 정식 편입(E380)이다. 작업자를 git worktree에 격리하는 선택지와, 작업자가 끝낼 때 완료 조건이 실패하면 리드를 거치지 않고 되돌리는 자동 반려를 두고, 팀을 1.x 호환성 약속에 편입하면서 실험 기능 알림을 비용 안내로 바꾼다.

### 16.1 정식 편입과 비용 안내

- M17-T4에서는 팀을 실험 기능으로 두었으나, v1.2.0에서 정식 편입했다(E380, [호환성 약속 설계 2·3절](Compatibility.md#2-약속하는-것)). `[team]` 설정, `team` 명령과 옵션, `init --team`, `status --json`의 `team`, `Board.md` 경로와 맡긴 일 기본 형식은 1.x 호환성 약속에 든다. 역할 본문(에이전트마다의 역할 정의), 평가 방식, 보고·평가 문구, 내부 팀 hook 명령(`team-board`, `team-guard`, `team-report`), `TeamRule.md` 문장은 계속 약속 밖에 두어 1.x 안에서 바뀔 수 있게 한다.
- 기본 꺼짐은 유지한다. Claude Code 전용이던 것은 v1.2.2에서 넓혔다(18절).
- 비용 안내: `team` 명령의 출력 첫 줄([cost_notice](../../../src/projinit/team.py#cost_notice), `team on`과 값 없는 `team`이 모두 출력한다), 팀 skill 셋(`team-setup`, `team-assign`, `team-review`)의 첫 문단, 팀 규칙 문서, 도움말, README에서 "혼자 할 때보다 비용이 약 2배 든다. 작고 순서가 정해진 일은 혼자가 낫다."를 알린다.

### 16.2 worktree 격리

설정 `[team] isolation`은 `none`(기본)이나 `worktree`다. `projinit team set --isolation <값>`으로 바꾼다.

- `none`: 지금과 같다. 작업자는 리드와 같은 작업 트리에서 일하고, 범위 hook은 프로젝트 루트 기준으로 판정한다.
- `worktree`: 리드는 Agent 도구를 부를 때 `isolation: "worktree"`를 넘겨 작업자 칸을 띄운다. 역할 정의의 frontmatter에는 넣지 않는다. 같은 칸을 격리 없이 띄울 수도 있게 하고, 역할 정의를 설정마다 바꾸지 않기 위해서다. 평가자는 격리하지 않는다. 작업자의 worktree를 읽고 그 안에서 검사를 다시 돌리면 되기 때문이다.

**Claude Code에서 확인한 것**(공식 문서, 2026-12 기준):

- worktree를 만드는 곳: `--worktree` 세션은 저장소 루트의 `.claude/worktrees/<이름>/`에 `worktree-<이름>` 브랜치로 만든다. 서브에이전트 worktree는 `--worktree`와 같은 기준 브랜치를 쓰고, 문서는 "기본 위치 `.claude/worktrees/` 아래에 있을 때"를 말한다. `WorktreeCreate` hook이 있으면 그 hook이 정한 곳이다([worktrees](https://code.claude.com/docs/en/worktrees)).
- 기준 브랜치: 기본(`worktree.baseRef = "fresh"`)은 원격의 기본 브랜치(`origin/HEAD`)에서 갈라진다. `"head"`면 지금 로컬 `HEAD`에서 갈라진다([worktrees의 기준 브랜치](https://code.claude.com/docs/en/worktrees#choose-the-base-branch), [sub-agents](https://code.claude.com/docs/en/sub-agents)). 팀은 마일스톤 브랜치에서 일하므로 `"head"`가 있어야 작업자가 마일스톤의 코드를 본다. 커밋하지 않은 변경은 worktree에 없다.
- 정리: 서브에이전트가 끝날 때 `git status`가 깨끗하고 새 커밋이 없으면 곧바로 지울 수 있다. 바뀐 것이 있으면 남고, `cleanupPeriodDays`보다 오래되면 주기 정리가 지운다. Claude Code는 만든 worktree에 `git worktree lock`을 건다([worktrees의 정리](https://code.claude.com/docs/en/worktrees#clean-up-subagent-and-background-session-worktrees)).
- 격리: 격리된 서브에이전트가 주 작업 트리를 가리키는 Edit·Write·NotebookEdit와 주 작업 트리에서 도는 Bash를 Claude Code가 막는다([worktrees의 격리](https://code.claude.com/docs/en/worktrees#how-claude-code-enforces-isolation)).
- hook 입력: 서브에이전트의 도구 호출도 메인과 같은 hook이 돌고 입력에 `agent_id`, `agent_type`이 있다. 파일 도구(Read, Edit, Write)의 `tool_input.file_path`는 늘 절대 경로다. `${CLAUDE_PROJECT_DIR}`는 세션을 시작한 폴더 그대로이고, 입력의 `cwd`는 Claude가 worktree에 들어가면 그 worktree 루트다([hooks](https://code.claude.com/docs/en/hooks)).
- **확인하지 못한 것**: `isolation: worktree` 서브에이전트의 도구 호출과 SubagentStop에서 hook 입력의 `cwd`가 그 worktree 루트인지는 문서에 직접 적혀 있지 않다(세션이 worktree에 들어간 경우만 적혀 있다). Agent 도구의 결과가 worktree 경로와 브랜치를 돌려주는지도 문서에서 찾지 못했다. 그래서 hook은 `cwd`에 기대지 않고 도구 입력의 절대 경로로 판정하며, `cwd`는 작업자의 worktree를 아는 보조로만 쓴다. 실제 동작은 M17-T6에서 확인한다.

**범위 hook**: `isolation = "worktree"`면 [guard](../../../src/projinit/guard.py#guard)가 도구 입력의 경로를 이 저장소의 연결된 worktree(`git worktree list`에서 프로젝트 루트 자신을 뺀 것) 안인지 먼저 본다. 안이면 그 worktree 루트 기준 상대 경로로 판정한다. worktree가 주 작업 트리 안(`.claude/worktrees/`)에 있으므로 경로를 담는 worktree 가운데 가장 깊은 것을 고른다. 리드, 평가자, 작업자 칸 모두 같다. `none`이면 지금처럼 프로젝트 루트 기준이므로 worktree 안 경로는 `.claude/worktrees/…`로 보여 작업자에게 범위 밖이다.

- 팀 hook은 `cd "$CLAUDE_PROJECT_DIR"`로 돌므로 프로젝트와 상태 폴더(`.git/projinit/team/`)는 늘 주 작업 트리의 것이다.
- 작업자의 worktree 기억: 범위 hook이 작업자 칸의 도구 호출에서 연결된 worktree를 찾으면(도구 입력의 경로, 아니면 입력의 `cwd`) 상태 폴더의 `worktree/<agent_id>`에 그 루트를 적는다. 보고 hook은 입력의 `cwd`가 연결된 worktree 안이면 그것을, 아니면 이 기록을 작업자의 worktree로 쓴다([agent_worktree](../../../src/projinit/guard.py#agent_worktree)).
- 한 작업자가 다른 작업자의 worktree에 쓰는 것은 막지 않는다. 범위 판정은 역할의 `paths`로 같고, 어느 worktree가 어느 작업자의 것인지 hook이 확실히 알 수 없기 때문이다.

**리드의 절차**(`team-assign`, `team-review` skill):

1. `.claude/settings.json`(또는 `.claude/settings.local.json`)에 `"worktree": {"baseRef": "head"}`가 있는지 본다. 없으면 작업자가 기본 브랜치의 코드에서 일한다.
2. 작업자를 띄우기 전에 작업 시작 기록과 blackboard, 수락한 결과를 커밋한다. 커밋하지 않은 것은 worktree에 없다. blackboard는 hook이 주 작업 트리의 것을 넣는다.
3. Agent 도구에 `isolation: "worktree"`를 넘긴다.
4. 수락하면 작업자의 worktree(`git worktree list`)에서 보고의 바꾼 파일을 주 작업 트리로 가져와 평소처럼 커밋한다. 작업자는 커밋하지 못하므로 변경은 worktree에 커밋되지 않은 채 있다. 가져오기는 `git -C <worktree> add -N -- <파일>…` 뒤 `git -C <worktree> diff --binary -- <파일>… | git apply`다. 그 뒤 `git worktree unlock <worktree>`, `git worktree remove --force <worktree>`, `git branch -D <worktree 브랜치>`로 지운다. 반려하면 같은 작업자를 `SendMessage`로 이어 같은 worktree에서 고치게 한다.
5. 평가자에게 맡길 때 작업자의 worktree 경로를 함께 준다. 평가자는 그 worktree에서 `git -C <worktree> status`·`diff`로 바뀐 파일을 보고 검사를 그 안에서 다시 돌린다. 가져오기(4)는 수락한 뒤에만 한다. 반려된 변경이 주 작업 트리에 섞이지 않게 하기 위해서다.

**실제로 써 보고 확인한 것**(M28-T5, 2026-12-31, Claude Code에서 `core`와 `english` 작업자를 함께 띄움):

- worktree는 `.claude/worktrees/agent-<agent_id>/`에 `worktree-agent-<agent_id>` 브랜치로 만들어졌고, `baseRef = "head"`로 마일스톤 브랜치의 마지막 커밋에서 갈라졌다. 끝나면 알림이 worktree 경로와 브랜치를 알려 준다.
- 범위 hook, blackboard 넣기, 보고 검사가 worktree 안에서 그대로 됐고, 평가자도 그 안에서 검사를 돌렸다. 두 작업자는 서로 막지 않았고, 일하는 동안 리드의 검사도 통과했다.
- **고친 것:** Claude Code가 worktree를 만들며 저장소의 `core.hooksPath`를 절대 경로로 바꿔 적어, 그 뒤의 커밋이 모두 [강제 장치 검사기](Checkers.md#8-강제-장치-검사기)에 막혔다. 같은 폴더를 가리키는 절대 경로를 받는다.
- **고친 것:** `.claude/worktrees/`가 git에서 무시되지 않아 `git add -A`에 들어갈 수 있었다. 격리를 켜면 `.gitignore`에 넣는다.
- 잠금은 작업자가 끝나면 풀려 있을 수 있다. 그때 `git worktree unlock`의 오류는 넘어간다.

### 16.3 자동 반려

작업자 칸의 SubagentStop에서 보고 형식에 문제가 없고 `결과: 완료`면, 보고 hook이 리드를 거치지 않고 다음을 본다([auto_reject](../../../src/projinit/report.py#auto_reject)).

- **완료 조건**: `projinit.tasks.run_criteria`로 보고의 작업 ID(와 거기 연결된 열린 이슈)의 완료 조건을 돌린다([작업 관리 설계 5절](Tasks.md#5-완료-조건-실행)). `worktree`면 작업자의 worktree를 루트로 한 프로젝트로 돌린다. 조건은 그 worktree의 로드맵에서 읽고 명령도 그 worktree에서 돈다. 리드가 띄우기 전에 커밋하므로 조건은 주 작업 트리와 같다. 작업 ID가 그 로드맵에 없으면 완료 조건이 없는 것으로 본다.
- **worktree의 범위**: `worktree`면 그 worktree의 `git status`로 바뀐 파일이 모두 역할의 `paths` 안인지 본다. Bash로 범위 밖을 고친 것을 잡는다.
- 하나라도 실패하면 `auto-reject` 신호를 적고 종료 코드 2로 막고, 실패 요약(`CriterionResult.describe`, 범위 밖 파일)과 횟수(`자동 반려 <n>/3`)를 stderr로 작업자에게 돌려준다. 작업자는 고쳐 다시 보고한다.
- 횟수는 역할과 작업 ID마다 상태 폴더의 `rejects/<역할>--<작업 ID>`에 둔다(git 폴더 안이라 커밋되지 않는다). 작업자를 다시 띄워도 같은 역할·작업이면 이어 센다. 모두 통과하면 지운다. 되풀이는 횟수가 막으므로 `stop_hook_active`와 관계없이 센다. 형식 검사는 지금처럼 `stop_hook_active`면 막지 않는다.
- **상한**([AUTO_REJECT_LIMIT](../../../src/projinit/report.py#AUTO_REJECT_LIMIT), 3번): 3번 되돌린 뒤에도 실패하면 통과시키되 보고에 리드가 볼 표시를 남긴다. 보고에 선택 필드 `- 자동 반려: <남은 실패 요약>`이 있으면 통과시키고 횟수를 지운다. 없으면 한 번만 그 줄을 더하라고 막고, 그다음에는 줄이 없어도 통과시킨다. 리드는 이 필드를 보고 평가자에게 함께 넘기며, 완료 조건을 채우지 못했으므로 보통 `완료 조건 미달`로 반려하거나 막힘처럼 다룬다.
- 완료 조건이 없고 `none`이면 지금과 같다. `결과: 막힘`은 보지 않는다.
- 완료 조건 실행은 `task done`과 작업자 보고 때만이다(E58). 이 hook이 "작업자 보고 때"다. 리드의 Stop hook은 돌리지 않는다.
- `none`에서는 완료 조건이 주 작업 트리에서 돌므로 다른 작업자가 고치는 중인 파일 때문에 실패할 수 있다. 상한이 되풀이를 막고, 작업자는 자기 범위 밖의 실패면 `막힘`으로 올린다. 이 문제를 근본에서 없애는 것이 `worktree`다.
- 완료 조건은 hook 안에서 돈다. Claude Code는 hook 설정의 `timeout`을 넘으면 hook을 끝내고 막지 않으므로, SubagentStop의 `team-report` timeout은 완료 조건이 끝날 만큼 길어야 한다(설정 생성은 리드 범위인 `template.py`).

### 16.4 구현

- [cost_notice](../../../src/projinit/team.py#cost_notice): `team` 명령이 처음에 출력하는 비용 안내. [main](../../../src/projinit/team.py#main)은 `team set --isolation`을 받고 지금 설정에 `isolation`을 출력하며, [render_team_section](../../../src/projinit/team.py#render_team_section)은 `isolation`을 적는다. 명령이 `[team]`을 다시 쓸 때 격리 설정을 잃지 않게 하기 위해서다.
- [linked_worktrees](../../../src/projinit/guard.py#linked_worktrees): 이 저장소의 연결된 worktree 루트를 깊은 것부터 돌려준다. 프로젝트 루트 자신은 뺀다.
- [locate](../../../src/projinit/guard.py#locate): 절대 경로 하나를 받아 그 경로를 담는 연결된 worktree와 그 기준 상대 경로를 돌려준다. `isolation = "worktree"`일 때만 worktree를 본다.
- [agent_worktree](../../../src/projinit/guard.py#agent_worktree): hook 입력으로 그 작업자의 worktree를 돌려준다. 입력의 `cwd`, 그다음 범위 hook이 적은 기록 순서다.
- [report_path](../../../src/projinit/report.py#report_path)와 [check_worker_report](../../../src/projinit/report.py#check_worker_report)는 작업자의 worktree를 받으면 그 루트 기준으로 경로를 읽고 그 worktree의 `git status`로 바뀐 파일을 본다.
- [auto_reject](../../../src/projinit/report.py#auto_reject): 역할, 보고 필드, worktree를 받아 되돌릴 이유(없으면 None)를 돌려주고 횟수를 적는다. 되돌릴 때 실패한 완료 조건마다, 그리고 범위 밖 파일이 있으면 하나 `auto-reject` 신호를 적는다([배우는 고리 설계 10.2절](Learning.md#102-신호를-적는-곳)).
- [team_report_main](../../../src/projinit/report.py#team_report_main): 작업자 칸의 SubagentStop에서 형식 검사에 문제가 없으면 `auto_reject`를 부르고, 이유가 있으면 stderr에 쓰고 2로 끝난다. `worktree`면 `agent_worktree`로 찾은 worktree를 보고 검사와 자동 반려에 넘긴다.

### 16.5 테스트

- [WorktreeGuardTest](../../../tests/unit/test_guard.py#WorktreeGuardTest): 실제 `git worktree add`로 만든 `.claude/worktrees/` 아래 worktree에서 범위 판정, 작업자의 worktree 기억, `none`에서 지금과 같은 판정을 확인한다. [make_worktree](../../../tests/unit/test_guard.py#make_worktree)가 그 worktree를 만든다.
- [AutoRejectTest](../../../tests/unit/test_report.py#AutoRejectTest): 완료 조건 실패로 세 번 되돌리고, 넘으면 표시 줄을 한 번 요구한 뒤 통과시키며, 통과하면 횟수를 지우고, 막힘과 완료 조건 없는 작업은 돌리지 않는 것을 확인한다.
- [WorktreeReportTest](../../../tests/unit/test_report.py#WorktreeReportTest): worktree의 절대 경로로 적은 보고, 완료 조건이 worktree에서 도는 것, worktree에서 범위 밖 파일을 바꾸면 되돌리는 것을 확인한다.
- [TeamSettingsTest](../../../tests/unit/test_team.py#TeamSettingsTest)의 `test_isolation_is_set_kept_and_shown`이 `team set --isolation`, 역할 명령 뒤에도 남는 격리 설정, 비용 안내 출력을 확인한다.

## 17. 시험하고 되돌린 평가 방식 (M18-T6)

[11절의 네 번째 비교](#네-번째-비교-혼자가-틀리는-판정-과제-m18-t5)에서 평가자가 작업자와 같은 사각지대를 가져, 평가를 세 가지로 고쳐 시험했다(E170, E171). 오답이 오히려 늘어 원안으로 되돌렸다(E180). 값은 [측정 기록](../Measurements.md#혼자가-틀리는-판정-과제)에 있다.

### 17.1 시험한 것

- **설계만 보고 먼저 짓는 반례:** 평가자가 바꾼 코드와 작업자의 테스트를 열기 전에, 완료 조건과 참고 설계만 보고 규칙 줄마다 둘 이상 반례와 기대 결과를 지었다. 설계가 정하지 않은 사례로는 반려하지 않게 했다.
- **다른 에이전트의 반례:** `[team] second_agent = "codex"`를 켜면 평가자가 `projinit team counterexamples <작업 ID>`로 Codex를 읽기 전용 샌드박스에서 불러, 맡긴 일 절과 그 설계 문서만 주고 반례를 받았다. 받은 반례는 설계에 대어 본 뒤 자기 반례와 함께 돌렸다. Codex는 한 번에 약 1분, 반례 약 70개를 냈다.
- **어긴 규칙을 적는 반려:** 고칠 점에 어긴 절과 규칙, 틀린 꼴을 적고 꼴마다 예를 하나만 들었다. 나머지 틀린 사례는 다시 평가할 때 쓰고, 다시 평가할 때는 앞의 반례를 먼저 다시 돌렸다.
- 구현은 커밋 `ab5c5ef`에 있다. 측정에는 재생 변형 `team-second`(커밋 `35660aa`)를 썼다.

### 17.2 결과

- 판정 과제 `first-reply`에서 숨긴 짝의 오답률은 혼자 20.0%, 원안 팀 16.7%, 고친 팀 26.7%였다. 평가자들의 반례 491개로 넓게 재면 혼자 4.9~5.9%, 원안 팀 3.1~7.1%, 고친 팀 8.1~12.4%였다.
- 반려가 늘었고(1~5번), 고칠 점이 점점 잘게 쪼개졌다(보조동사의 모든 활용 꼴, 원문자 번호 뒤의 마침표처럼). 한 실행은 예산에 닿아 수락 없이 멈췄다. 평균 비용은 $8.92로 원안 팀($7.75)보다 컸다.
- 새로 틀린 곳은 대부분 바른 답을 다른 것도 물었다고 가른 쪽이었다. 판정이 지나치게 엄격해졌다.

### 17.3 해석과 되돌린 까닭

- 평가자는 설계가 분명히 정했다고 보고 자기 해석으로 기대 결과를 정했다. "설계가 정하지 않은 사례로는 반려하지 않는다"는 규칙은 평가자가 정해져 있다고 믿는 사례를 거르지 못했다. 작업자는 그 해석을 설계 문서에 새 절로 써 넣으며 따랐다. 판단할 여지가 있는 명세에서는 평가를 세게 할수록 평가자 한 명의 해석이 결과를 끌고 갔다.
- 숨긴 정답도 한 작성자의 해석이다. 이 시험 환경은 해석이 갈리는 곳을 사용자가 정하는 실제 개발과 달라, 어느 쪽이 나은지를 가리기에 정교하지 않다(E180).
- 원안보다 확실히 낫지 않으므로 원안의 평가자 정의와 팀 규칙으로 되돌리고, `second_agent` 설정과 `team counterexamples` 명령도 뺐다. 다시 시험하려면 위 커밋에서 가져온다. 시험 중 찾은 실행기 문제(I62, `claude -p`의 백그라운드 대기 상한)의 수정은 남겼다.
- 다음에 시험할 만한 것: 해석이 필요한 반례를 반려하지 않고 사용자 결정으로 올리는 것, 작업자가 설계의 판정 기준을 새로 쓰는 것을 결정으로 다루는 것. 실제 사용자 결정이 있는 환경에서 재야 한다.

## 18. 세 에이전트의 서브에이전트 (M28-T1)

Codex와 Antigravity에서 팀을 강제할 수 있는지 2026-12-31에 macOS에서 실제 세션으로 확인했다(E461). 시험 프로젝트의 hook이 입력을 모두 적고, 금지한 파일의 쓰기를 막고, 서브에이전트의 첫 끝내기를 한 번 막게 했다. 리드는 서브에이전트 하나를 띄우고, 보고를 받고, 이어서 한 번 더 지시했다. 문서는 [Codex hooks](https://learn.chatgpt.com/docs/hooks), [Codex subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents), [Antigravity hooks](https://antigravity.google/docs/hooks), [Antigravity subagents](https://antigravity.google/docs/subagents)다.

### 18.1 확인한 것

| | Claude Code | Codex 0.180.0(`codex exec`) | Antigravity(`agy -p` 1.6.6) |
| --- | --- | --- | --- |
| 역할 정의 | `.claude/agents/<이름>.md` | `.codex/agents/<이름>.toml`(`name`, `description`, `developer_instructions`) | `.agents/agents/<이름>.md`. `tools`를 적지 않으면 쓰기 도구가 없다 |
| 띄우기 / 이어서 지시하기 | Agent / `SendMessage` | `spawn_agent`(`agent_type`) / `followup_task`, 기다리기 `wait_agent` | `invoke_subagent`(`TypeName`) / `send_message` |
| 서브에이전트의 도구 호출에서 PreToolUse, PostToolUse | 돈다 | 돈다 | 돈다 |
| 어느 작업자인지 | `agent_id`, `agent_type` | `agent_id`, `agent_type`. 도구 호출에도 들어온다(문서에는 없다) | `conversationId`가 `rootConversationId`와 다르면 서브에이전트다. 이름은 없다 |
| 쓰기 막기 | 종료 코드 2 | 종료 코드 2 | 종료 코드 0과 `{"decision": "deny", "reason": …}` |
| 시작과 끝 이벤트 | SubagentStart, SubagentStop | SubagentStart, SubagentStop | 따로 없다. 서브에이전트에서도 SessionStart와 Stop이 돈다 |
| 끝내기 막기 | 종료 코드 2 | `{"decision": "block", "reason": …}` | `{"decision": "continue", "reason": …}` |
| 다시 끝내는지 | `stop_hook_active` | `stop_hook_active` | `continuationActive` |
| 보고가 있는 곳 | 마지막 응답 | `last_assistant_message` | `send_message`의 `Message`. 끝내기 전에 리드에게 먼저 간다 |
| 리드의 Stop이 작업자가 일하는지 아는 법 | 실행 표시 파일(7절) | 실행 표시 파일을 그대로 쓸 수 있다 | 입력의 `fullyIdle`이 `false`다 |
| 모델 | 이름 | 이름(`model`) | 등급(`inherit`, `flash`, `pro`) |
| 작업 폴더 나누기 | `isolation: "worktree"` | 없다 | `Workspace`: `inherit`, `branch`, `share` |

- **Codex의 작업자는 셸로 파일을 썼다.** 새 파일 셋을 모두 `apply_patch`가 아니라 `printf … > 파일`로 만들었다. 편집 도구의 경로만 보는 범위 검사로는 막지 못한다.
- **Antigravity의 hook은 실패하면 통과시킨다.** 기록 폴더가 없어 hook이 오류로 끝나자 금지한 파일이 써졌다. 범위 검사는 자기 오류를 잡아 언제나 종료 코드 0과 판정을 내야 한다.
- **Antigravity의 `branch`와 `share`는 `agy -p`에서 같게 동작했다.** 둘 다 `~/.gemini/antigravity-cli/worktrees/`에 브랜치와 git worktree를 만들고, 그 안에서도 hook이 돌았다. 커밋하지 않은 새 파일도 옮겨졌다. 끝난 뒤 worktree가 남는다.
- **Antigravity의 보고 검사는 두 곳이 필요하다.** 끝내기에서만 막으면 리드가 고치기 전의 보고를 먼저 받고 같은 보고를 두 번 받는다.
- 확인하지 않은 것: 두 도구의 데스크톱 앱, Windows, 서브에이전트 여럿이 함께 일할 때, Codex 역할 파일의 `model`.

### 18.2 정한 방향

- 세 에이전트 모두 hook으로 범위와 보고를 강제할 수 있다. worktree 격리는 강제의 대체가 아니라 지금처럼 고르는 선택지로 둔다.
- 팀 hook의 판정(범위, 보고, 일하는 작업자)은 하나로 두고, 입력을 읽고 응답을 쓰는 곳만 [에이전트 어댑터](Agents.md#88-에이전트-어댑터-레지스트리-m24-t4)로 나눈다.
- Antigravity의 작업자 이름은 리드의 `invoke_subagent` 뒤 PostToolUse에서 얻는다. 결과의 `conversationId`와 인자의 `TypeName`을 실행 표시 파일에 적고, 작업자의 hook은 자기 `conversationId`로 찾는다. 찾지 못한 서브에이전트는 역할이 아닌 것으로 본다.
- 셸로 쓴 파일은 도구 호출에서 다 가려낼 수 없으므로, 작업자가 끝낼 때 바뀐 파일이 쓰는 곳 안인지 보는 검사로 메운다.
- `[team] isolation`의 `none`은 Antigravity의 `inherit`, `worktree`는 `branch`다. Codex에는 `worktree`가 없어 `none`만 쓴다.

### 18.3 구현 (M28-T7)

**팀을 쓰는 에이전트.** 설정에 새 키를 두지 않는다. `[team] enabled = true`면 `projinit.agents`에 적힌 에이전트 모두에 역할 정의, 팀 skill, 팀 hook을 만든다(E463). `claude`가 없어도 팀을 켤 수 있다. 팀이 꺼져 있으면 만드는 파일이 지금과 바이트까지 같다. 다만 `team-setup` skill은 팀을 켜기 전에 쓰므로 `.agents/skills/`에도 늘 둔다.

**입력 맞추기.** 판정 함수(`guard`, `board_context`, `team_report_main`의 검사)는 하나로 둔다([team_guard_main](../../../src/projinit/guard.py#team_guard_main), [team_board_main](../../../src/projinit/board.py#team_board_main), [구현 설명](Checkers.md#26-세-에이전트의-팀-hook-m28-t7)). 시험은 [CodexTeamHookTest](../../../tests/unit/test_team_agents.py#CodexTeamHookTest)와 [AntigravityTeamHookTest](../../../tests/unit/test_team_agents.py#AntigravityTeamHookTest)다. 에이전트마다의 입력을 Claude Code의 이름(`hook_event_name`, `agent_id`, `agent_type`, `tool_name`, `tool_input`, `cwd`, `stop_hook_active`, `last_assistant_message`)으로 바꾸는 곳과, 판정을 에이전트의 응답으로 바꾸는 곳만 새로 둔다. 명령에는 다른 hook처럼 `--agent <이름>`을 붙인다. Claude Code의 명령과 응답은 바꾸지 않는다.

| | Codex | Antigravity |
| --- | --- | --- |
| 역할 정의 | `.codex/agents/<칸>.toml`, `.codex/agents/evaluator.toml` | `.agents/agents/<칸>.md`, `.agents/agents/evaluator.md`. `tools`에 `send_message`를 꼭 넣고, 평가자에게는 쓰기 도구를 넣지 않는다 |
| 쓰기 도구 | `apply_patch`. 패치 글에서 경로를 모두 뽑아(`edited_paths`) 하나라도 범위 밖이면 막는다 | `write_file`, `edit_file`의 `args.Path` |
| 셸 | `Bash`의 `command` | `run_command`의 `args.CommandLine` |
| 막는 응답 | 종료 코드 2와 stderr | 종료 코드 0과 `{"decision": "deny", "reason": …}` |
| 시작 | `SubagentStart` | 리드의 `invoke_subagent` 뒤 PostToolUse |
| 보고 검사 | `SubagentStop` | 작업자가 리드(`Recipient`가 `rootConversationId`)에게 보내는 `send_message`의 PreToolUse |

- **읽기 범위는 Claude Code에서만 막는다.** Codex의 작업자는 셸로 읽고, Antigravity의 읽기 도구는 인자 이름을 확인하지 않았다. 두 에이전트에서는 역할 정의의 글로 지킨다.
- **모델은 Claude Code의 역할 정의에만 적는다.** 설정의 `model`과 `evaluator_model`은 Claude Code의 이름이다. 다른 두 에이전트는 리드의 모델을 물려받는다. 등급으로 나누는 것은 M29-T4다.
- **Codex hook 명령**은 [Agents.md 8.3절](Agents.md#83-hook-정규-이벤트-하나-어댑터-둘)의 버전 없는 모양을 쓴다. 팀 hook이 더해진 갱신은 `codex_approval_notes`가 승인하라고 알린다.

**Antigravity의 작업자 이름.** 리드의 `invoke_subagent` 뒤 PostToolUse에서 결과의 `conversationId`마다 이름(`TypeName`), 리드의 대화 ID, 프로젝트 루트를 git 공통 폴더(`git rev-parse --git-common-dir`)의 `projinit/team/conversations/<conversationId>`에 적는다([remember_conversation](../../../src/projinit/team_state.py#remember_conversation)). `branch`로 띄운 작업자의 hook은 다른 worktree에서 돌므로 worktree마다의 git 폴더에 두면 찾지 못한다.

- 작업자의 hook은 `conversationId`가 `rootConversationId`와 다를 때([is_antigravity_subagent](../../../src/projinit/team_events.py#is_antigravity_subagent)) 이 기록을 찾아([find_conversation](../../../src/projinit/team_state.py#find_conversation)), 적힌 루트의 프로젝트로 판정한다. hook은 저마다 다른 프로세스라 기록보다 먼저 돌 수 있으므로 없으면 2초까지 기다린다.
- 그래도 없으면 이름 없는 서브에이전트로 보고 편집 도구의 쓰기를 막는다. 기록이 늦거나 깨졌을 때 범위 검사가 조용히 풀리지 않게 하기 위해서다.
- 역할과 blackboard는 작업자의 첫 도구 결과에 `overwriteResult`로 덧붙인다. `SessionStart` 때는 이름이 아직 없을 수 있다. 편집 도구의 결과는 `post-edit` 검사가 고치므로 편집 도구에서는 덧붙이지 않고 다음 도구를 기다린다.

**Antigravity의 보고.** 보고가 끝내기보다 먼저 리드에게 가므로 `send_message`에서 검사한다.

- 문제가 있으면 `deny`로 돌려보낸다. 같은 작업자의 보고를 형식 문제로 돌려보내는 것은 끝내기 하나에 한 번이다(`stop_hook_active`와 같은 뜻). 완료 조건 때문에 돌려보내는 자동 반려는 지금처럼 셋까지다.
- 통과하면 보고했다고 적는다. `Stop`에서 적힌 것이 있으면 일하는 표시와 함께 지우고 끝내게 둔다. 없으면 보고를 `send_message`로 보내라고 한 번 이어 가게 한다(`continuationActive`면 그대로 끝낸다).

**일하는 표시.** 이어서 지시한 작업자에게는 시작 이벤트가 다시 오지 않는다(Codex에서 확인했다). 그래서 작업자와 평가자가 도구를 쓰기 전(PreToolUse)마다 표시가 없으면 만들고 있으면 시각을 새로 한다. 도구를 쓴 뒤(PostToolUse)에는 있는 표시의 시각만 새로 한다. 끝난 뒤에 오는 PostToolUse가 표시를 되살리지 않게 하기 위해서다([Checkers.md 26절](Checkers.md#26-세-에이전트의-팀-hook-m28-t7)). 한 시간 넘게 일하는 작업자의 표시가 사라지던 것도 함께 없어진다. 리드의 Stop은 세 에이전트 모두 표시가 있으면 검사를 건너뛴다. Antigravity에서는 `fullyIdle`이 `false`여도 건너뛴다.

**셸로 쓴 파일.** 세 에이전트 모두, 표시를 만들 때 그때 바뀌어 있던 파일과 내용의 해시를 함께 적고, 작업자가 `완료`로 끝낼 때 그 뒤에 바뀐 파일을 본다.

- 자기 역할의 `paths`, 리드의 `lead_paths`, 지금 일하거나 함께 일하다 먼저 끝난 다른 작업자의 `paths` 밖에서 바뀐 파일이 있으면 형식 문제처럼 한 번 돌려보낸다.
- 사용자나 다른 프로그램이 바꾼 것일 수도 있다. 그래서 자기가 바꾼 것이면 자기가 바꾼 부분만 되돌리고, 아니면 건드리지 말고 보고의 `막힌 점`에 적으라고 한다. 두 번째에는 통과시키고 평가자와 리드가 본다.
- worktree에서 일한 작업자는 지금처럼 자동 반려가 본다.

## 19. 보고가 리드에게 오지 않은 까닭 (M28-T4)

2026-12-17부터 12-31까지 이 저장소를 만든 컴퓨터의 Claude Code 세션 기록에서 작업자와 평가자가 보고를 보낸 204번을 모두 봤다(E469). 46번이 거절됐고 까닭은 둘이다.

- **잃은 보고 7번: 한 번 실행에 보고는 하나다.** Claude Code는 서브에이전트가 한 번 실행되는 동안 보고(`SubagentHandback`)를 하나만 전달하고 그 뒤의 것은 거절한다. 작업자가 두 번째를 보낸 까닭은 다음과 같다.
  - 보고한 뒤에 자기가 백그라운드로 돌린 명령이 끝나 다시 깨어났다. 전체 테스트가 도는 중에 먼저 보고하고, 끝난 뒤 결과를 고쳐 보낸 경우다.
  - 리드가 일하는 중인 작업자에게 다음 일을 보냈다. 두 일이 한 번의 실행에 묶여 두 번째 일의 보고가 거절됐다(I74, I77).
- **늦어진 보고 39번: 우리 보고 검사가 돌려보냈다.** 작업자는 고쳐 다시 보냈으므로 잃지는 않았지만 시간과 토큰을 썼다. 그 가운데 29번은 `필드 없음`이었는데, 29번 모두 필드가 보고에 있었고 검사가 읽지 못했다. `parse_section`은 `- 검사:`와 같은 줄의 글만 읽어, 아래에 목록으로 적은 값을 빈 것으로 보았다. `바꾼 파일`의 백틱 안에 적은 이름과 glob도 경로로 보아 범위 밖이라고 했다.

고치는 방법은 다음과 같다. 남겨 둔 보고를 읽는 새 명령은 두지 않는다. 까닭을 없애면 필요가 적고, 거절된 보고가 있으면 Claude Code의 끝남 알림이 그것을 알려 다시 달라고 할 수 있기 때문이다.

1. **작업자와 평가자는 한 번 일하면 한 번 보고한다.** 역할 정의에 적는다: 백그라운드로 돌린 명령이 모두 끝난 뒤에 보고하고, 보고한 뒤에 깨어나면 다시 보고하지 않는다.
2. **리드는 일하는 중인 작업자에게 다음 일을 보내지 않는다.** 끝났다는 알림을 받은 뒤에 보낸다. 고칠 점이나 범위의 변경처럼 지금 하는 일에 드는 것은 보내도 된다. 끝남 알림에 거절된 보고가 있다고 나오면 같은 보고를 다시 달라고 한다. `team-assign`과 `team-review` skill에 적는다.
3. **보고 검사는 읽을 수 있는 것을 모두 읽는다.** [parse_section](../../../src/projinit/report.py#parse_section)과 [check_worker_report](../../../src/projinit/report.py#check_worker_report)가 한다.
   - 필드의 값은 다음 필드나 제목 전까지 들여 쓴 줄을 모두 포함한다. 필드 이름과 값을 감싼 `**`는 뗀다.
   - `바꾼 파일`은 `/`가 들었거나 저장소에 실제로 있는 것만 경로로 본다. 폴더와 glob은 그 안에 바뀐 파일이 하나라도 있으면 맞다고 본다.
   - 경로를 하나도 읽지 못하면 돌려보낸다.

## 20. 멈춘 세션의 일을 이어받기 (M28-T5)

세션이 사용량 한도 등으로 멈추면 다른 세션이 맡긴 일을 이어받는다. M24에서 있었고(E401), 그때는 절차가 없어 사용자가 상태를 글로 넘겨 주었다. 필요한 것은 모두 저장소에 있다. blackboard에는 맡긴 일이, 사건 기록에는 어디까지 갔는지가, 작업 트리나 작업자의 worktree에는 바뀐 파일이 있다. 다른 세션의 작업자는 이을 수 없고, 보고 전문은 그 세션에만 있다.

- **세션 시작 안내**: 팀이 켜져 있고 blackboard에 맡긴 일이 있으면 맥락 인계(`projinit handoff`, 세션 시작 안내)가 다음을 보여 준다. 새 명령이나 설정은 없다.
  - 맡긴 일마다 작업 ID, 역할, 그 작업과 그 역할에 대한 마지막 사건의 종류와 ID. 평가자의 보고는 `평가`가 아니라 `보고(evaluator)`로 보인다. 사건이 없으면 `없음`이다.
  - 평가자의 사건에는 역할이 적혀 있지 않다. 같은 작업에서 작업자가 보고했고 아직 평가를 받지 않은 역할의 것으로 본다. 그런 역할이 여럿이면 모두에 보인다. 하나도 없으면 마지막 사건이 평가자의 것인 역할(다시 평가), 그것도 없으면 모든 역할에 보인다. 여럿에 보인 평가는 어느 것도 평가를 받았다고 치지 않는다.
  - `isolation`이 `worktree`면 남아 있는 연결된 worktree의 경로와 커밋되지 않은 파일 수. 폴더가 지워진 worktree와 주 작업 트리는 뺀다.
  - 이 세션이 맡긴 것이 아니면 `team-assign` skill의 이어받기를 따르라는 한 줄. 같은 세션이 압축된 뒤에도 같은 안내가 나오므로 조건으로 적는다.
  - blackboard나 사건 기록이 없거나 읽을 수 없으면 읽은 만큼만 보여 준다. 팀이 꺼져 있거나 맡긴 일이 없으면 아무 줄도 더하지 않는다.
  - 구현은 [handoff_text](../../../src/projinit/handoff.py#handoff_text)와 [handoff_context](../../../src/projinit/handoff.py#handoff_context)다. 줄의 모양과 자리는 [맥락 인계의 내용](LongRun.md#91-내용)에 있다. 테스트는 [tests/unit/test_handoff.py](../../../tests/unit/test_handoff.py)다.
- **절차**: `team-assign` skill의 "이어받기"에 둔다. 마지막 사건에 따라 다음 할 일이 정해진다.

| 마지막 사건 | 이어받은 리드가 하는 일 |
| --- | --- |
| 맡김, 반려 | 새 작업자를 띄운다. 이미 바뀐 파일이 있으면 맡긴 일의 `참고`에 적어 그것부터 완료 조건에 대어 보게 한다 |
| 보고(작업자) | 보고 전문이 없으므로 새 작업자에게 바뀐 파일을 완료 조건에 대어 보고 보고하게 한다 |
| 보고(평가자) | 사건에 적힌 권고를 따른다. 수락 권고면 바뀐 파일이 남아 있는지 보고 수락하고, 반려 권고면 고칠 점을 적고 반려한 뒤 새 작업자를 띄운다 |
| 수락 | 커밋되지 않은 파일이 있으면 커밋하고 blackboard에서 지운다 |
