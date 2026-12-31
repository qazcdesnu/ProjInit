# 긴 자율 작업 설계

이 문서는 사용자가 더 긴 작업을 맡기면 에이전트가 정해진 범위까지 스스로 이어 가고, 그 사이에 생긴 사용자 검토 사항은 남겨 두었다가 모아서 검토받는 방법을 정한다(M10). PR 단위 설정(I28), 모아서 검토(I29), 자율 진행 범위(I30)를 다룬다. 지금의 작업 흐름은 [작업 관리 규칙](../../procedural/TaskRule.md#4-작업-흐름)에, 브랜치와 PR은 [PR 규칙](../../procedural/PullRequestRule.md)에 있다. 전체 문서 목록은 [문서 인덱스](../../index.md)에서 확인한다.

## 1. 목표와 원칙

- **기본은 지금과 같다**: 설정을 바꾸지 않은 프로젝트는 지금처럼 태스크마다 PR을 만들고, 태스크 하나를 끝내면 멈춘다.
- **길게 맡길수록 사용자를 덜 부른다**: 자율 범위 안에서는 되돌리기 쉬운 결정을 잠정적으로 정하고 계속한다. 결정은 검토 대기에 남겨 나중에 모아서 받는다.
- **되돌리기 어려운 결정은 미루지 않는다**: 그런 결정에 걸린 작업만 멈추고, 걸리지 않은 작업을 계속한다.
- **잠정 결정은 그대로 써도 된다**: 잠정 결정은 권장안이므로, 검토 전에도 병합할 수 있다. 검토에서 사용자가 다른 안을 고르면 고치는 일을 이슈로 등록해 처리한다. 병합 전에 고쳐도 되고, 병합한 뒤에 고쳐도 된다.
- **기억이 아니라 장치로 지킨다**: 범위 안에서 멈추지 않는 것, 검토 대기 항목이 빠짐없이 보이는 것을 hook과 검사기로 강제한다.

## 2. PR 단위 (I28)

[설정](../../procedural/VerificationTools.md#11-설정)에 새 표 `[workflow]`를 둔다.

```toml
[workflow]
pr_unit = "task"         # PR 단위: task(태스크마다) 또는 milestone(마일스톤마다)
```

| | `task` (기본) | `milestone` |
| --- | --- | --- |
| 작업 브랜치 | 작업마다 하나: `m10-t2-pr-unit` | 마일스톤마다 하나: `m10-long-run` |
| 커밋 | 작업 ID로 (지금과 같음) | 작업 ID로 (지금과 같음). 한 브랜치에 그 마일스톤 태스크들의 커밋이 차례로 쌓인다. |
| PR 제목 | `M10-T2: <요약>` | `M10: <요약>` |
| PR을 여는 때 | 작업을 완료 처리한 뒤 | 마일스톤이 닫힌 뒤. 그 전에는 초안 PR로 연다. |
| 마일스톤 도중의 이슈 | 이슈마다 브랜치 | 핫픽스(`H`)를 포함해 그 마일스톤 브랜치에서 처리한다. `main` 반영은 마일스톤 PR이 병합될 때다. 마일스톤 밖에서 생긴 이슈는 이슈 브랜치를 쓴다. |

- 브랜치를 쌓는 규칙과 PR 번호 순서 병합, PR 순서 검사는 그대로다. 단위만 커진다.
- 마일스톤 ID(`M10`)는 브랜치 이름과 PR 제목에만 쓴다. 커밋 제목에는 지금처럼 쓰지 않는다.
- 검사: 마일스톤 단위에서 브랜치 이름의 ID는 로드맵에 있는 마일스톤이어야 하고, PR 제목의 ID는 브랜치의 마일스톤과 같아야 한다. 태스크 단위에서는 마일스톤 브랜치를 쓰지 않는다. 마일스톤 단위에서는 태스크 브랜치를 쓰지 않되, 마일스톤 중간에 단위를 바꿔 이어 쓰는 태스크 브랜치는 예외다(7.1). 브랜치에 든 커밋의 ID는 검사하지 않는다. 브랜치를 쌓으면 앞 PR의 커밋이 함께 들어가기 때문이다.

## 3. 자율 진행 범위 (I30)

### 3.1 범위와 질문 시점

- 에이전트가 혼자 이어 가는 범위의 기본값은 **PR 단위의 끝**이다. PR 단위가 `task`면 작업 하나, `milestone`이면 그 마일스톤의 끝이다. 거기서 PR을 열고 모아 둔 질문을 묻기 때문이다. 기본값을 따로 설정하지 않는다.
- 사용자가 작업을 맡길 때 끝 지점을 말하면("M10-T4까지", "M10 끝까지") 그 실행에서만 기본값을 덮어쓴다.
- 질문 시점은 [설정](../../procedural/VerificationTools.md#11-설정)의 `workflow.questions`로 정한다.

```toml
[workflow]
pr_unit = "task"         # PR 단위: task, milestone
questions = "now"        # 질문 시점: now(생길 때마다 멈추고 물음), batch(PR 단위가 끝날 때 모아서 물음)
```

| `pr_unit` | `questions` | 동작 |
| --- | --- | --- |
| `task` | `now` | 기본. 작업 하나를 하고 멈춘다. 물을 것이 생기면 바로 묻는다. |
| `milestone` | `batch` | 마일스톤 끝까지 혼자 이어 간다. 미룰 수 있는 결정은 잠정 결정하고, 끝에서 모아서 묻는다. 그다음 PR을 연다. |
| `milestone` | `now` | 마일스톤 끝까지 이어 가되, 물을 것이 생기면 바로 멈추고 묻는다. |
| `task` | `batch` | 작업 하나가 끝날 때마다 모아 둔 질문을 묻는다. |

`batch`여도 미룰 수 없는 결정은 그 작업만 멈추고 다른 작업을 이어 간다. 남은 작업이 모두 그런 결정에 걸리면 끝까지 기다리지 않고 그때 묻는다. `now`여도 사용자가 그때그때 나중에 보겠다고 한 결정은 미룬다.

### 3.2 자율 실행 기록

범위가 작업 하나보다 길면 에이전트는 시작할 때 범위를 **자율 실행 기록** `knowledge/episodic/AutonomousRunLog.md`에 적는다. 진행 중 문서(`Ongoing.md`)와 헷갈리지 않도록 이름에 자율 실행(autonomous run)을 드러낸다. 진행 중 문서는 작업 하나의 상세를, 자율 실행 기록은 여러 작업에 걸친 실행의 범위와 상태만 적는다. 필요할 때 만든다.

```markdown
# 자율 실행 기록

## 지금 실행

- 범위: M10-T4 ~ M10
- 시작일: 2026-12-10
- 상태: 진행

## 지난 실행

- 2026-12-09 ~ 2026-12-09, M9-T1 ~ M9-T1: 마침
```

- `범위`는 `<시작 태스크 ID> ~ <끝 태스크 ID 또는 마일스톤 ID>`다. 로드맵의 순서로 시작부터 끝까지의 태스크가 범위다. 끝이 마일스톤이면 그 마일스톤의 마지막 태스크까지이며, 나중에 그 마일스톤에 더한 태스크도 들어간다.
- `상태`는 `진행`이나 `멈춤`이다. `멈춤`이면 `멈춘 이유`를 적는다. 사용자가 다시 맡기면 `진행`으로 바꾼다.
- 범위를 마치거나 사용자가 그만두게 하면 지금 실행을 지난 실행의 한 줄로 옮기고, 지금 실행에는 `없음`만 남긴다.

### 3.3 멈추지 않게 하기

- Stop hook은 검사가 모두 통과한 뒤 자율 실행 기록을 읽는다. 지금 실행이 `진행`이고 범위 안에 끝나지 않은(`[x]`가 아닌) 태스크가 남았으면, 남은 태스크를 알려 주며 턴 종료를 막는다.
- 범위 안의 태스크가 모두 끝났는데 지금 실행이 그대로 `진행`이면, 실행을 지난 실행으로 옮기고 `batch`면 모아 둔 검토를 하라고 알리며 막는다.
- 남은 태스크가 있으면 진척 없이 [반복 상한](#8-반복-상한-m17-t3)번까지 막고, 그다음은 허용한다. 에이전트가 정말 멈춰야 할 때 갇히지 않게 하기 위해서다. 멈춰야 하면 자율 실행 기록의 상태를 `멈춤`으로 바꾸고 이유를 적어야 한다. 마무리하라는 안내는 한 번만 막는다.

### 3.4 범위 안이라도 멈추는 때

- 남은 작업이 모두 미룰 수 없는 결정(4.1)에 걸렸을 때.
- `questions`가 `now`인데 물을 것이 생겼을 때.
- 같은 검사 실패를 고치지 못하고 되풀이할 때.
- 사용자가 멈추라고 할 때.

멈출 때는 자율 실행 기록의 상태를 `멈춤`으로 바꾸고 이유를 적은 뒤 사용자에게 보고한다.

### 3.5 범위 끝에서

- `batch`면 모아 둔 검토 대기 항목을 하나씩 묻는다(4.4).
- PR 단위가 `milestone`인데 범위 끝이 마일스톤 중간이면 초안 PR로 둔다.

## 4. 모아서 검토 (I29)

### 4.1 미룰 수 있는 결정

| 미룬다 (잠정 결정하고 계속) | 미루지 않는다 (그 작업만 멈춤) |
| --- | --- |
| 이름, 문구, 내부 구조, 기본값처럼 나중에 바꾸기 쉬운 것 | 기술 스택, 외부 서비스와 비용, 데이터가 쌓이는 저장 구조, 공개 인터페이스 |
| 둘 중 무엇을 골라도 나머지 작업이 크게 바뀌지 않는 것 | 지우기, 되돌릴 수 없는 외부 동작(배포, 전송, 결제) |
| 규칙·설계 문서가 이미 방향을 정해 둔 것의 세부 | 범위를 늘리거나 줄이는 것, 보안과 권한 |

판단이 어려우면 미루지 않는 쪽으로 본다.

### 4.2 검토 대기 문서

검토 대기 항목은 `knowledge/prospective/ReviewQueue.md`(검토 대기 목록)에 `R<n>` ID로 적는다. 검토하는 사람은 사용자다. 에이전트는 잠정 결정을 적어 두기만 하고, 승인이나 변경은 사용자가 정한다. 이슈와 같은 한 줄 형식이다.

```markdown
- [ ] R3 인증 토큰 만료 시간
  - 작업: M10-T3
  - 잠정 결정: 1시간
  - 다른 선택지: 15분, 24시간
  - 미룬 이유: 설정 값이라 나중에 바꾸기 쉽다
- [ ] R4 결제 대행사 선택
  - 작업: M11-T2
  - 멈춤: 외부 서비스와 비용이라 미루지 않는다. M11-T2만 멈추고 다른 작업을 계속했다
- [x] R1 오류 메시지 문구
  - 작업: M10-T2
  - 잠정 결정: 그대로
  - 검토: 2026-12-11 승인
```

- `[ ]`는 검토 대기, `[x]`는 검토됨이다. 검토된 항목에는 `검토:` 줄에 날짜와 결과(승인, 변경 → 연결 이슈)를 적는다.
- `멈춤:` 항목은 미루지 않은 결정이다. 그 작업은 검토될 때까지 시작하지 않는다.
- 진행 중·완료 기록의 결정 사항에는 `R<n>`을 적어 잇는다.

### 4.3 검사

- 형식, 번호, 작업 ID 참조는 작업 관리 검사기가 본다.
- `멈춤:` 항목이 검토되지 않았는데 그 작업이 `[~]`나 `[x]`이면 문제다.
- PR 검사는 검토 대기 항목 때문에 실패하지 않는다. 잠정 결정은 권장안이라 검토 전에도 병합할 수 있다(사용자 결정). 대신 PR 본문의 확인 필요에 그 PR이 담은 작업(항목의 `작업:` 줄)에 걸린 미검토 항목을 모두 적는다.

### 4.4 모아서 검토하는 절차

- 사용자가 Claude Code에서 `/review`, Codex에서 `$review`를 입력하면 시작한다. 자율 실행이 끝날 때도 제안한다.
- 검토 대기 항목을 **하나씩** 보여 주고 고르게 한다. 질문 목록을 한꺼번에 내밀지 않는다([첫 작업](../../procedural/TaskRule.md#48-첫-작업)과 같은 원칙).
- 승인이면 `[x]`와 `검토:` 줄만 적는다. 변경이면 고칠 일을 이슈로 등록하고 `검토:` 줄에 그 이슈를 적는다. 그 이슈를 바로 처리할지는 사용자에게 묻는다. 관련 PR이 아직 병합되지 않았으면 고친 뒤 병합해도 되고, 병합한 뒤 고쳐도 된다.
- 검토 결과는 검토를 처리하는 작업 하나(경량 이슈)로 커밋한다.
- `멈춤` 항목은 잠정 결정이 없으므로 승인·변경이 아니라 사용자가 고른 안을 `결정` 필드에 적고 결과를 `결정`으로 한다. 그 뒤 걸려 있던 작업을 시작할 수 있다.
- 명령 파일은 Claude의 `.claude/skills/review/SKILL.md`(`/review`, M15-T3 전에는 `.claude/commands/review.md`)와 Codex의 `.agents/skills/review/SKILL.md`(`$review`)다. 둘의 본문은 같고, 템플릿 테스트가 확인한다. `$review`는 암묵 호출을 막지 않는다.

## 5. 리드·작업자 팀과의 관계

M9의 리드·작업자 팀은 이 설계 위에 선다([로드맵](../../prospective/Roadmap.md)의 M9-T8). 검토 대기 문서와 자율 실행 기록은 작업 관리 문서이므로 리드만 쓴다. 작업자는 결정이 필요하면 보고에 적고, 리드가 미룰지 판단해 검토 대기에 올린다.

## 6. 작업 나누기

| 태스크 | 범위 |
| --- | --- |
| M10-T2 | `workflow.pr_unit`, 마일스톤 브랜치·PR 제목 규칙과 검사기, PR 규칙 문서 |
| M10-T3 | `knowledge/prospective/ReviewQueue.md` 형식, 작업 관리 검사기의 검토 대기 검사, PR 본문의 미검토 항목 |
| M10-T4 | `workflow.questions`, 자율 실행 기록, Stop hook의 범위 강제, 작업 관리 규칙 |
| M10-T5 | `/review`·`$review` 명령과 검토 절차 |
| M10-T6 | 실제로 긴 작업을 맡겨 확인하고 릴리스 |
| M10-T7 | `/workflow`·`$workflow` 명령과 설정 변경 CLI로 PR 단위와 질문 시점을 바꾼다 |

## 7. 작업 방식 명령 (I31)

PR 단위와 질문 시점은 사용자가 정하는 작업 방식이다. 바꿀 때마다 `projinit.toml`을 손으로 고치게 하지 않고 명령으로 바꾼다.

### 7.1 CLI

```sh
projinit workflow [--root <폴더>]
projinit workflow [--root <폴더>] [--pr-unit task|milestone] [--questions now|batch] [--upgrade-pr on|off]
```

- 바꿀 값을 주지 않으면 지금 값과 고를 수 있는 값을 보여 준다.
- 값을 주면 설정 파일의 `[workflow]` 표에서 그 키의 줄만 바꾼다. 줄이 없으면 표 끝에, 표가 없으면 파일 끝에 더한다. 다른 줄과 주석은 그대로 둔다. 쓴 뒤 설정을 다시 읽어 확인하고, 실패하면 원래 내용으로 되돌린다.
- PR 단위를 바꿀 때 지금 브랜치가 작업 브랜치(태스크·이슈·마일스톤 브랜치)인데 새 단위의 [브랜치 규칙](../../procedural/PullRequestRule.md#6-pr-단위)과 맞지 않으면 거부한다. 그 브랜치의 PR이 CI의 브랜치 검사에서 실패하기 때문이다. 새 단위의 브랜치를 먼저 만들고 그 위에서 바꾼다.
- `--upgrade-pr`은 `workflow.upgrade_pr`을 `true`·`false`로 쓰고, 관리 파일을 다시 만들어([refresh_actions](../../../src/projinit/init.py#refresh_actions)) 갱신 PR 워크플로를 만들거나 지운 뒤 바뀐 파일을 출력한다. 켤 때는 갱신 PR이 실제로 돌 수 있는지 GitHub에 묻고 문제를 알리며, 묻지 못했으면 저장소 설정에서 Actions의 PR 만들기를 켜라는 안내([upgrade_pr_hint](../../../src/projinit/workflow.py#upgrade_pr_hint))를 출력한다(7.4절)([안전한 갱신 설계 10절](Upgrade.md#10-갱신-pr-워크플로)).
- 마일스톤 중간(같은 마일스톤에 앞선 완료 태스크가 있음)의 태스크 브랜치는 `milestone`에서 그 마일스톤의 브랜치로 이어 쓸 수 있다(I32). 그래서 작업 도중에 `milestone`으로 바꾸면 그 브랜치에서 마일스톤의 나머지 태스크를 모두 하고 마일스톤 PR(`M<n>: <요약>`)을 연다. 이 브랜치의 PR도 CI가 마일스톤 PR로 검사한다.

### 7.2 에이전트 명령

| 에이전트 | 파일 | 부르는 법 |
| --- | --- | --- |
| claude | `.claude/skills/workflow/SKILL.md`(M15-T3 전에는 `.claude/commands/workflow.md`) | `/workflow`, `/workflow --pr-unit milestone` |
| codex | `.agents/skills/workflow/SKILL.md` | `$workflow` |

- 둘 다 같은 일을 한다. 지금 값을 CLI로 보고, 인자가 없으면 바꿀 항목과 값을 사용자에게 묻고, CLI로 바꾸고, [작업 관리 규칙](../../procedural/TaskRule.md#412-작업-방식-바꾸기)대로 커밋한다.
- 명령 본문은 진입 문서와 무관한 지시라 둘이 같다(Claude 명령은 인자 `$ARGUMENTS`를 받는 줄만 다르다). 템플릿 테스트가 3단계 지시가 같은지 확인한다.
- Codex skill은 `$start`와 달리 암묵 호출을 막지 않는다. 사용자가 "PR을 마일스톤 단위로 하자"처럼 말해도 쓰이는 것이 맞기 때문이다.

### 7.3 구현

[src/projinit/workflow.py](../../../src/projinit/workflow.py)가 `projinit workflow`를 구현한다.

- [set_workflow_value](../../../src/projinit/workflow.py#set_workflow_value): 설정 문서 내용, 키, 값을 받아 `[workflow]` 표의 그 키 줄을 `<키> = "<값>"`으로 바꾼 내용을 돌려준다. 키 줄이 없으면 표의 마지막 내용 줄 뒤에, 표가 없으면 문서 끝에 `[workflow]` 표를 더한다. 다른 줄은 바꾸지 않는다.
- [branch_problem](../../../src/projinit/workflow.py#branch_problem): 지금 브랜치 이름을 git에서 읽어, 작업 브랜치(태스크·이슈·마일스톤 브랜치 형식)면 새 PR 단위로 [브랜치 검사](Checkers.md#10-커밋-메시지-검사기)를 해 첫 문제를 돌려준다. git 저장소가 아니거나 작업 브랜치가 아니면(`main` 등) `None`이다.
- [main](../../../src/projinit/workflow.py#main): `--root`, `--pr-unit`, `--questions`를 받는다. 값이 없으면 `pr_unit = <값> (task, milestone)`, `questions = <값> (now, batch)` 두 줄을 출력한다. 값이 있으면 PR 단위가 바뀔 때 `branch_problem`을 보고 거부(종료 코드 1)하고, 아니면 설정 파일을 고쳐 쓴 뒤 다시 읽는다. 다시 읽다 설정 오류가 나면 원래 내용으로 되돌리고 종료 코드 1이다. 성공하면 바뀐 값을 출력한다. 설정 파일이 없으면 만든다.

테스트는 [tests/unit/test_workflow.py](../../../tests/unit/test_workflow.py)와 시나리오 테스트다.

### 7.4 갱신 PR 진단 (I75)

갱신 PR(`workflow.upgrade_pr`)을 켜도 GitHub에서 실제로 돌려면 두 가지가 더 필요하다. 갱신 워크플로(`.github/workflows/projinit-upgrade.yml`)가 기본 브랜치에 있어야 하고(예약 실행은 기본 브랜치의 워크플로만 돈다), 저장소 설정에서 Actions의 PR 만들기가 켜져 있어야 한다. 설정만 켜져 있고 둘 중 하나가 빠진 프로젝트가 실제로 있었다(E333). 그래서 사람이 부르는 명령이 GitHub에 물어 알린다.

- 묻는 곳: `status`(`--offline`이 아닐 때), `upgrade`, `workflow`(값을 볼 때와 `--upgrade-pr on`으로 켤 때). 셋 다 `upgrade_pr`이 켜져 있을 때만 묻는다. 세션 시작, `check`, git hook은 네트워크를 쓰지 않으므로 묻지 않는다.
- 알리기만 한다. 저장소 설정을 바꾸지 않고, 종료 코드도 바꾸지 않는다. 문제마다 무엇이 빠졌고 어떻게 고치는지 한 줄로 알린다.
- 물을 수 없으면 조용히 건너뛴다. `origin` 원격이 없으면 `gh`를 부르지도 않는다. `origin`이 GitHub인지는 `gh`가 가린다. 주소에 `github.com`이 없는 SSH 별칭 호스트(`git@github-<이름>:<owner>/<repo>.git`)도 GitHub이기 때문이다(E347). GitHub가 아닌 원격이면 `gh repo view`가 네트워크 없이 바로 실패해 건너뛴다. `gh`가 없거나, 로그인되지 않았거나, 네트워크가 안 되거나, [GH_TIMEOUT](../../../src/projinit/workflow.py#GH_TIMEOUT)초 안에 답이 없으면 그 확인을 건너뛴다. 권한 조회는 저장소 관리자만 되므로, 권한이 없어 실패해도 건너뛴다.

[src/projinit/workflow.py](../../../src/projinit/workflow.py)가 구현한다.

- [gh](../../../src/projinit/workflow.py#gh): 프로젝트 폴더에서 `gh`를 부른다. 입력을 묻지 않게 하고, `gh`가 없거나 시작하지 못하거나 제한 시간을 넘으면 `None`이다. 테스트는 이 함수를 바꿔 끼운다.
- [upgrade_pr_problems](../../../src/projinit/workflow.py#upgrade_pr_problems): `git remote get-url origin`이 없으면 `None`이다. `gh repo view --json nameWithOwner,defaultBranchRef`로 저장소와 기본 브랜치를 읽고, 두 가지를 묻는다.
  - `gh api repos/<저장소>/contents/.github/workflows/projinit-upgrade.yml?ref=<기본 브랜치>`: 성공이면 있음, 404면 [missing_workflow_problem](../../../src/projinit/workflow.py#missing_workflow_problem)의 줄, 다른 실패면 건너뜀.
  - `gh api repos/<저장소>/actions/permissions/workflow`의 `can_approve_pull_request_reviews`: `false`면 [pr_permission_problem](../../../src/projinit/workflow.py#pr_permission_problem)의 줄, 실패하거나 값이 없으면 건너뜀.
  - 문제 줄의 목록을 돌려준다. 저장소를 읽지 못했거나 두 확인을 모두 건너뛰었으면 `None`이고, 확인해서 문제가 없으면 빈 목록이다.
- `workflow`의 [main](../../../src/projinit/workflow.py#main)은 설정 줄 뒤에 문제 줄을 출력한다. 켤 때 확인하지 못했으면(`None`) 전처럼 [upgrade_pr_hint](../../../src/projinit/workflow.py#upgrade_pr_hint)를 출력한다.
- `upgrade`는 [upgrade_pr_notes](../../../src/projinit/upgrade.py#upgrade_pr_notes)로 갱신 뒤 설정의 `upgrade_pr`이 켜져 있으면 문제 줄을 다음 할 일 안내 앞에 출력한다.
- `status`는 작업 방식 줄에 문제 줄을 덧붙이고, `--json`의 `workflow.upgrade_pr_problems`에 목록(묻지 않았거나 확인하지 못했으면 `null`)을 낸다([도움말과 상태 보기 설계 3.3절](Guide.md#33-projinit-status)).

테스트는 [tests/unit/test_workflow.py](../../../tests/unit/test_workflow.py)의 `UpgradePrProblemsTest`다. `gh`를 바꿔 끼워 두 조건 각각의 실패와 성공, `gh`가 없을 때, `origin`이 없을 때(gh를 부르지 않음), SSH 별칭 호스트의 `origin`(gh에 맡김)을 본다.

## 8. 반복 상한 (M17-T3)

전체 약속은 [긴 실행과 병렬 작업 설계 3절](Parallel.md#3-완료-판정과-반복-상한-m17-t3)에 있다. 한 번만 막으면 에이전트가 태스크 하나를 끝낸 뒤 다시 멈출 때 막지 못하고, 끝없이 막으면 정말 막힌 에이전트가 갇힌다. 그래서 진척이 없을 때만 횟수를 센다.

### 8.1 판정

Stop hook은 검사를 먼저 돌린다.

| 검사 | 자율 실행 | 동작 |
| --- | --- | --- |
| 실패 | 보지 않음 | 첫 시도는 막고, 이미 막힌 뒤(`stop_hook_active`)는 경고와 함께 허용한다. 횟수는 바꾸지 않는다. |
| 통과 | 없음, `멈춤`, 범위가 풀리지 않음 | 허용한다. 이 세션의 횟수를 지운다. 그래서 `멈춤`에서 다시 이어 가면 처음부터 센다. |
| 통과 | `진행`, 남은 태스크 있음 | 진척 없이 `workflow.stop_limit`번까지 막는다. `stop_hook_active`는 보지 않는다. 그다음은 허용하고, 상태를 `멈춤`으로 바꾸라고 `systemMessage`로 알린다. |
| 통과 | `진행`, 남은 태스크 없음 | 마무리하라고 한 번 막는다. 같은 턴에서 마지막 태스크를 끝낸 경우에도 한 번 막는다. 새 턴이면 다시 한 번 막는다. |

- 진척은 남은 태스크 ID 목록이나 `HEAD` 커밋이 앞의 막기 때와 달라진 것이다. 달라지면 0부터 다시 센다. 사용자가 새로 말한 것만으로는 진척이 아니다.
- `systemMessage`는 사용자에게만 보이고 에이전트에게는 가지 않는다. 그래서 마지막으로 막을 때의 안내에, 더 나아갈 수 없으면 지금 상태를 `멈춤`으로 바꾸라고 미리 적는다.
- Claude Code는 도구를 부르지 않은 채 Stop hook이 이어서 8번 막으면 스스로 턴을 끝낸다([Claude Code hooks](https://code.claude.com/docs/en/hooks)). `stop_limit`을 8보다 크게 해도 그때는 8번이 상한이다.
- Codex도 같은 종료 코드와 `stop_hook_active`를 쓴다. 허용할 때는 표준 출력이 늘 JSON이다([Codex hooks](https://learn.chatgpt.com/docs/hooks)).

### 8.2 횟수의 저장

- 위치는 git 폴더 안의 `projinit/stop.json`이다. git 폴더는 `git rev-parse --git-dir`로 찾으므로 딸린 worktree는 자기 git 폴더(`.git/worktrees/<이름>/`)에 따로 둔다.
- 내용은 세션 ID를 키로 하는 JSON 객체다. 값은 `left`(남은 태스크 ID 목록), `head`(커밋), `count`(막은 횟수)다. 마지막에 쓴 세션 20개만 남긴다.
- 파일이 없거나 깨졌으면 빈 것으로 보고 새로 쓴다. 임시 파일에 쓴 뒤 바꿔 놓아 반쯤 쓰인 파일을 남기지 않는다.
- 세션 ID가 없거나, git 저장소가 아니거나, 파일을 쓸 수 없으면 횟수를 셀 수 없다. 이때는 `stop_hook_active`로 한 번만 막는다. 횟수를 잃은 채 계속 막으면 세션이 갇히기 때문이다.

### 8.3 구현

[src/projinit/run_checks.py](../../../src/projinit/run_checks.py)에 둔다. 일괄 실행의 나머지는 [검사기 설계 9절](Checkers.md#9-일괄-실행과-자동-실행)에 있다.

- [RunProgress](../../../src/projinit/run_checks.py#RunProgress): 진행 중인 자율 실행의 범위(`span`)와 남은 태스크 ID(`left`).
- [run_progress](../../../src/projinit/run_checks.py#run_progress): `Project`를 받아 `RunProgress`를 돌려준다. 기록이 없거나, 실행이 없거나 `진행`이 아니거나, 범위가 풀리지 않으면 `None`이다.
- [autonomous_run_reminder](../../../src/projinit/run_checks.py#autonomous_run_reminder): `run_progress`의 결과를 막을 때의 안내 문장으로 바꾼다.
- [count_stop](../../../src/projinit/run_checks.py#count_stop): 루트, 세션 ID, 남은 태스크 목록을 받아 횟수를 하나 올려 쓰고 올린 값을 돌려준다. 진척이 있거나 `restart`가 참이면 1이다. 셀 수 없으면 `None`이다.
- [clear_stop](../../../src/projinit/run_checks.py#clear_stop): 세션의 횟수를 지운다. 실패해도 조용히 넘어간다.
- 횟수 파일의 위치와 읽기·쓰기는 [state_file](../../../src/projinit/local_state.py#state_file), [read_state](../../../src/projinit/local_state.py#read_state), [write_state](../../../src/projinit/local_state.py#write_state)가 맡는다([검사기 설계 9.1절](Checkers.md#91-통과한-프로젝트-명령을-다시-쓰기-m27-t1)과 함께 쓴다).
- [autonomous_run_response](../../../src/projinit/run_checks.py#autonomous_run_response): 검사가 통과한 뒤의 Stop 응답을 만든다. 막을 때는 종료 코드 2와 표준 오류, 상한에 닿아 놓아 줄 때는 종료 코드 0과 `systemMessage` JSON이고, 자율 실행 때문에 할 말이 없으면 `None`이다. 상한에 닿아 놓아 줄 때 `stop-limit` 신호를 적는다([배우는 고리 설계 10.2절](Learning.md#102-신호를-적는-곳)).

테스트는 [tests/unit/test_run_checks.py](../../../tests/unit/test_run_checks.py)다.

## 9. 맥락 인계 (M17-T3)

새 세션이나 압축 뒤의 세션이 하던 일을 잇는 데 필요한 것은 이미 기록에 있다. 인계 문서를 따로 쓰지 않고 기록에서 계산한다([긴 실행과 병렬 작업 설계 4절](Parallel.md#4-맥락-인계-m17-t3)).

### 9.1 내용

```text
맥락 인계(기록에서 계산함):
- 브랜치: m2-payment
- 맡긴 일: M2-T3 → backend, 마지막 사건: E41 보고(evaluator)
- 이 세션이 맡긴 일이 아니면 `team-assign` skill의 이어받기를 따른다.
- worktree: .claude/worktrees/agent-a1, 커밋되지 않은 파일 3개
- 자율 실행: M2-T1 ~ M2, 상태 진행, 남은 태스크 M2-T3, M2-T4
- 진행 중: M2-T3 결제 API 오류 처리
  - 마지막 진행 기록: 2026-12-18: 재시도까지 구현
  - 결정: 재시도는 3번
- 미검토 항목: R4 결제 대행사 선택(M2-T4, 멈춤)
- 다음에 시작할 수 있는 작업: M2-T5 환불
```

- 진행 중인 작업은 진행 중 기록과, [기록 조각](Orca.md#4-작업별-기록-조각) 가운데 상태가 `진행`인 것이다. 조각은 딸린 worktree에서 기록 명령이 쓰고, 병합한 뒤 합치기 전에는 주 작업 트리에도 있으므로 어디서든 조각 폴더에 있으면 보인다. 같은 작업의 진행 중 기록이 있으면 그 기록만 보인다. 읽을 수 없는 조각은 뺀다(작업 관리 검사기가 보고한다). 조각이 없는 프로젝트는 진행 중 기록만 보므로 전과 같다.
- 맡긴 일 줄부터 worktree 줄까지는 팀이 켜져 있고 blackboard에 맡긴 일이 있을 때만 나온다. worktree 줄은 `isolation`이 `worktree`일 때만이고 8개까지다. 무엇을 보여 주는지는 [팀 운영 설계 20절](Team.md#20-멈춘-세션의-일을-이어받기-m28-t5)이 정한다. 길어서 자를 때 먼저 잘리지 않도록 브랜치 바로 뒤에 둔다.
- 해당하는 것이 없는 줄은 뺀다. 진행 중인 작업이 없으면 `- 진행 중: 없음`이다. 자율 실행이 `멈춤`이면 멈춘 이유를 함께 적는다.
- 진행 기록은 작업마다 마지막 하나, 결정은 마지막 세 개다. 들여 쓴 아래 줄은 그 항목에 이어 붙인다. 링크는 표시 이름만 남긴다. 기록 문서 기준의 상대 경로라 밖에서는 맞지 않기 때문이다.
- 다음에 시작할 수 있는 작업은 `projinit tasks --ready --json`의 `result`다. 그 모듈이 없거나 실패하면 줄을 뺀다.
- 길이: 작업은 5개, 검토 항목과 다음 작업은 8개까지이고 넘으면 남은 수를 적는다. 글 한 토막은 200자, 목록에 적는 검토 항목과 다음 작업의 제목은 60자, 전체는 2,000자까지이며 넘으면 줄 단위로 자르고 잘렸다고 적는다. Claude Code는 hook 출력이 10,000자를, Codex는 약 2,500토큰을 넘으면 파일로 빼고 일부만 맥락에 넣기 때문이다.

### 9.2 세션 시작 안내에 넣기

- [세션 시작 안내](Checkers.md#16-세션-시작-안내)는 진행 중인 작업(진행 중 기록이나 `진행` 조각)이 있거나 자율 실행이 있을 때(`멈춤` 포함), 또는 팀이 켜져 있고 blackboard에 맡긴 일이 있을 때만 이 내용을 넣는다. SessionStart hook은 새 세션, 이어 열기, 지우기, 압축 뒤에 모두 돈다.
- 자료 목록보다 앞에 둔다. 자료가 많아 출력이 잘려도 인계가 남게 하기 위해서다.
- 안내 하나를 만들다 실패해도 나머지 안내는 출력한다.

### 9.3 구현

[src/projinit/handoff.py](../../../src/projinit/handoff.py)가 `projinit handoff`를 구현한다.

- [MAX_CHARS](../../../src/projinit/handoff.py#MAX_CHARS): 전체 길이의 상한 2,000자.
- [ready_tasks](../../../src/projinit/handoff.py#ready_tasks): `Project`를 받아 시작할 수 있는 작업의 `<ID> <제목>` 목록을 돌려준다. 알 수 없으면 빈 목록이다.
- [handoff_text](../../../src/projinit/handoff.py#handoff_text): `Project`를 받아 9.1의 글을 돌려준다.
- [handoff_context](../../../src/projinit/handoff.py#handoff_context): 진행 중인 작업이나 자율 실행, 맡긴 일이 있으면 `handoff_text`, 없으면 빈 문자열이다.
- [main](../../../src/projinit/handoff.py#main): `--root`를 받아 `handoff_text`를 출력한다. 설정 오류면 종료 코드 1이다.
- [session_context.main](../../../src/projinit/session_context.py#main): `handoff_context`를 git hook 안내 뒤, 자료 안내 앞에 출력한다.

테스트는 [tests/unit/test_handoff.py](../../../tests/unit/test_handoff.py)와 [tests/unit/test_session_context.py](../../../tests/unit/test_session_context.py)다.
