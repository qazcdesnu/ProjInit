# 팀 운영 상세 설계

이 문서는 한 Claude Code 세션(리드)이 일을 나눠 서브에이전트(작업자)에게 맡기고, 작업자의 보고를 검토해 받아들이는 리드·작업자 팀의 운영 방법을 정한다(M9, I27, I35). M9-T1의 확인 결과, [긴 자율 작업 설계](LongRun.md), [장기 메모리 설계](Memory.md)를 바탕으로 한다. 전체 문서 목록은 [문서 인덱스](../../index.md)에서 확인한다.

## 1. 목표와 원칙

- **정식 기능만 쓴다**: 실험 기능인 에이전트 팀이 아니라 사용자 정의 서브에이전트(`.claude/agents/*.md`)와 hook으로 만든다(사실·결정 목록 S2).
- **리드만 사용자와 대화하고 기록을 쓴다**: 서브에이전트는 사용자에게 묻지 못한다. 작업 관리 문서, 사건 기록, 사실·결정 목록, blackboard는 리드만 쓴다(S3).
- **작업자는 맡은 범위만 본다**: 작업자는 blackboard와 규칙, 자기 범위만 읽고 자기 범위만 쓴다. 다른 범위의 내용은 리드가 blackboard에 요약해 준다(S3).
- **기억이 아니라 장치로 지킨다**: 범위, 보고 형식, 커밋 금지는 hook이 막는다. hook이 막을 수 없는 Bash 읽기·쓰기는 규칙으로 지키고 리드가 보고를 검토할 때 확인한다.
- **팀은 Claude Code에서만 쓴다**: Codex는 지금처럼 혼자 일한다(E14).

## 2. 구성

| 구성 | 누구 | 하는 일 |
| --- | --- | --- |
| 리드 | 사용자가 연 메인 세션 | 사용자와 대화, 일 나누기, blackboard 쓰기, 작업자 띄우기와 이어서 지시, 보고 검토(수락·반려), 기록, 검사, 커밋, PR |
| 작업자 | 역할 정의로 띄운 서브에이전트 | 맡은 일을 자기 범위 안에서 하고, 정해진 형식으로 보고 |

- 리드는 Agent 도구로 작업자를 띄운다. 쓰기 범위가 겹치지 않는 작업자는 백그라운드로 함께 띄운다(E13). 같은 역할을 둘 띄우지 않는다.
- 끝난 작업자에게 고칠 점이나 다음 일을 줄 때는 `SendMessage`로 같은 작업자를 잇는다. 그래야 그 작업자의 맥락이 남는다.
- 리드가 이름 없는 내장 서브에이전트(탐색 등)를 쓰는 것은 막지 않는다. 그 서브에이전트는 아무것도 쓰지 못한다(4절).

## 3. 팀 설정

역할과 범위의 정본은 `projinit.toml`이다(E12). 역할 정의 파일과 hook은 projinit이 설정에서 만든다.

```toml
[team]
enabled = true
# 리드가 쓰는 곳. 기본값은 작업 관리 문서와 기록(아래 목록)
lead_paths = []
# 모든 작업자가 읽을 수 있는 곳. 기본값은 아래 목록
shared_read = []

[team.roles.backend]
description = "API 서버와 그 테스트"
paths = ["src/api/**", "tests/api/**", "knowledge/semantic/design/Api.md"]
read = []                # 자기 범위 밖에서 더 읽을 곳(선택)
model = ""               # 비우면 리드와 같은 모델
```

- 역할 이름은 영문 소문자·숫자·`-`다. 역할 정의 이름(`agent_type`)이 된다.
- `paths`는 저장소 루트 기준 glob이다. 역할끼리 겹쳐도 되지만, 겹치는 역할은 동시에 띄우지 않는다.
- 리드 쓰기 기본값: `knowledge/prospective/**`, `knowledge/episodic/**`, `knowledge/semantic/Facts.md`, `knowledge/index.md`. 리드가 코드와 설계를 직접 쓰지 않아야 일을 맡기게 된다. 프로젝트에 맞게 `lead_paths`로 더한다.
- 공통 읽기 기본값: `CLAUDE.md`, `knowledge/index.md`, `knowledge/procedural/**`, `knowledge/episodic/Board.md`, `projinit.toml`.
- 어느 역할에도 속하지 않는 파일(예: README)은 리드가 `lead_paths`에 넣거나 역할 하나에 맡긴다. 검사기가 그런 파일을 알려 준다(9절).
- 역할은 `projinit team` 명령으로 더하고 바꾼다(8절). 설정 파일을 손으로 고치지 않는다.

## 4. 범위 강제

PreToolUse hook 하나(`<projinit> team-guard`)가 도구 입력의 `agent_type`으로 누가 부르는지 가리고 경로를 검사한다. 막으면 종료 코드 2와 이유를 돌려주고, 이유는 그 에이전트에게 그대로 전달된다.

| 부르는 쪽 | Read·Grep·Glob | Edit·Write·NotebookEdit | Bash |
| --- | --- | --- | --- |
| 리드(`agent_type` 없음) | 모두 허용 | `lead_paths`만 | git 명령 허용. 그 밖은 규칙 |
| 역할 작업자 | 공통 읽기, 자기 `paths`, `read` | 자기 `paths`만 | git 쓰기 명령(`commit`, `push`, `checkout`, `switch`, `reset`, `rebase`, `merge`, `stash`, `add`)을 막는다. 그 밖은 규칙 |
| 역할이 아닌 서브에이전트 | 모두 허용 | 막는다 | 규칙 |
| 빈 `agent_type` | 검사하지 않는다(내부 서브에이전트) | 검사하지 않는다 | 검사하지 않는다 |

- 경로는 도구 입력의 `file_path`, `path`, `notebook_path`이고, Grep·Glob의 `path`가 없으면 프로젝트 루트로 본다. 작업자가 루트 전체를 찾는 것은 막고 자기 범위를 지정하라고 알린다.
- Bash의 파일 읽기·쓰기는 hook이 가려낼 수 없으므로 막지 않는다. 역할 정의 본문이 범위 밖을 Bash로 읽거나 쓰지 말라고 적고, 리드가 보고의 바꾼 파일과 `git status`를 대조한다(6절).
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
- 알림: 작업자의 PostToolUse hook(`<projinit> team-board`)이 blackboard 내용의 해시를 작업자별로 기억하고(`.projinit/team/seen/<agent_id>`, 커밋하지 않음), 바뀌었으면 바뀐 blackboard 전문을 그 작업자의 맥락에 넣는다. 작업자가 시작할 때(SubagentStart)도 넣는다.
- 형식 검사: 제목, 두 절, 맡긴 일 제목의 작업 ID와 역할(로드맵·이슈에 있는 ID, 설정에 있는 역할), 네 필드.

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

### 6.3 리드 검토

리드는 `team-review` skill로 보고를 검토해 수락하거나 반려한다. 기준은 [작업 관리 규칙의 사건 기록](../../procedural/TaskRule.md#414-사건-기록)의 반려 기준 다섯이고, 쓰는 기억은 [장기 메모리 설계 6절](Memory.md#6-팀-검토와의-연결-i35)이다.

1. 보고와 `git status`, `git diff`를 대조한다. 바꾼 파일이 보고와 같은지, 범위 밖 파일이 바뀌지 않았는지 본다.
2. 반려 기준을 차례로 본다: 다른 작업자의 보고와 충돌, 요청보다 지나치게 구체적, 지나치게 넓음, 기존 결정과 충돌(`recall`), 근거 없음(검사를 리드가 다시 돌린다).
3. 수락: 사건(보고, 수락)을 적고, blackboard의 그 절을 지우고, 리드가 일괄 검사를 통과시킨 뒤 보고의 바꾼 파일과 기록을 커밋한다.
4. 반려: 사건(보고, 반려, 기준, 고칠 점)을 적고, blackboard의 그 절에 고칠 점을 더하고, `SendMessage`로 같은 작업자에게 고치라고 한다.
5. `결과: 막힘`: 리드가 정할 수 있으면 정해 blackboard에 적고 잇는다. 사용자가 정할 것이면 [질문 시점](../../procedural/TaskRule.md#410-결정-미루기)대로 묻거나 미룬다.

## 7. 검사, 커밋, 브랜치

- **작업자가 일하는 중의 리드 Stop**: SubagentStart hook이 역할 작업자를 `.projinit/team/running/<agent_id>`에 적고, 그 작업자의 SubagentStop이 통과하면 지운다. 리드의 Stop hook은 일하는 작업자가 있으면 검사를 건너뛰고 통과한다. 작업자의 작업 중인 파일 때문에 리드가 막히지 않게 하기 위해서다. 한 시간 넘게 바뀌지 않은 항목은 멈춘 것으로 보고 무시한다.
- **작업자 종료 검사**: 보고 검사(6.2)만 한다. 일괄 검사는 다른 작업자의 작업 중인 파일까지 보므로 작업자 종료에서 돌리지 않는다.
- **커밋**: 리드만 한다. 작업자의 git 쓰기는 hook이 막는다(4절). 리드는 수락한 보고의 바꾼 파일과 기록만 스테이징한다. 동시에 일하는 다른 작업자의 파일이 섞이지 않게 하기 위해서다. pre-commit 검사는 작업 트리 전체를 보므로, 다른 작업자가 일하는 중에 커밋이 막히면 그 작업자의 보고를 기다린다.
- **브랜치와 PR**: 지금 규칙 그대로다. 작업자는 브랜치를 바꾸지 않는다.
- **자율 실행**: 리드가 자율 실행 범위를 따른다. 작업자의 막힘이 미룰 수 있는 결정이면 리드가 잠정 결정해 검토 대기에 남긴다(`batch`).

## 8. 켜고 끄기와 명령

| 명령 | 하는 일 |
| --- | --- |
| `projinit init --team` | 처음 초기화할 때 팀을 켠다. 역할 없이 `[team]`만 만든다. |
| `projinit team on`, `team off` | 이미 초기화한 프로젝트에서 팀을 켜고 끈다. 끄면 역할 정의와 팀 hook을 지운다. |
| `projinit team role add <이름> --paths <glob>… [--description …] [--read <glob>…]` | 역할을 더하거나 바꾼다. |
| `projinit team role remove <이름>` | 역할을 지운다. |
| `projinit team` | 설정과 역할, 어느 역할에도 속하지 않는 파일 수를 보여 준다. |

- 설정을 바꾸는 명령은 역할 정의와 hook을 다시 만든다(`init --refresh-common`과 같은 생성기). `upgrade`도 다시 만든다.
- 역할과 범위를 정하는 대화는 `team-setup` skill이다. 리드가 시스템 구조 문서를 읽고 역할 안을 내 사용자와 정한 뒤 명령으로 적는다.
- 만드는 파일: `.claude/agents/<역할>.md`(frontmatter `name`, `description`, `tools`, `model`; 본문은 프로젝트 루트, 범위, blackboard의 지위, 보고 형식, 금지 사항), `.claude/settings.json`의 팀 hook(PreToolUse, PostToolUse, SubagentStart, SubagentStop), `.claude/skills/team-review/`, `.claude/skills/team-assign/`, `.claude/skills/team-setup/`, 팀 규칙 문서 `knowledge/procedural/TeamRule.md`.
- `agents`에 `codex`가 있어도 Codex 파일은 바뀌지 않는다(E14). `claude`가 없으면 팀을 켜지 않는다.

## 9. 검사기

- 팀 설정: 역할 이름 형식, `paths`가 비지 않음, 어느 역할에도 속하지 않는 추적 파일(경고가 아니라 안내로 출력).
- 역할 정의: 설정의 역할마다 `.claude/agents/<역할>.md`가 생성한 내용과 같다(템플릿 일치 검사기에 더한다).
- blackboard 형식(5절).
- hook: 팀이 켜져 있으면 팀 hook 넷이 설정에 있다(강제 장치 검사기에 더한다).

## 10. 작업 나누기

| 태스크 | 범위 |
| --- | --- |
| M9-T2 | 3절 팀 설정과 `projinit team` 명령, 팀 규칙 문서, 팀 설정 검사 |
| M9-T3 | 5절 blackboard 형식과 검사, 알림 hook, `team-assign` skill |
| M9-T4 | 4절 역할 정의 생성과 일치 검사, 범위 강제 hook |
| M9-T5 | 6·7절 보고 검사 hook, `team-review` skill, 일하는 작업자 추적과 리드 Stop, 커밋 규칙 |
| M9-T6 | 8절 `init --team`, `team on/off`, refresh·upgrade, `team-setup` skill, Codex와의 관계 |
| M9-T7 | 실제 리드·작업자 팀으로 처음부터 끝까지 확인하고 릴리스 |
