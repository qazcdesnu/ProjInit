# 완료

이 문서는 끝난 작업의 상세 기록이다. 최신 기록이 맨 위에 온다. 기록 형식은 [작업 관리 규칙](TaskRule.md#5-기록-형식)을 따르며, 할 일 목록은 [로드맵](Roadmap.md)과 [이슈](Issue.md)에 있다. 닫힌 마일스톤의 기록은 [작업 관리 규칙](TaskRule.md#47-완료-기록-보관)에 따라 보관 문서로 옮긴다. 보관 문서: [M0 규칙 체계 정비](Done-M0.md), [M1 검사기 패키지](Done-M1.md), [M2 초기화](Done-M2.md), [M3 갱신](Done-M3.md), [M4 첫 적용](Done-M4.md), [M5 갱신](Done-M5.md), [M6 자료 폴더](Done-M6.md), [M7 테스트 체계](Done-M7.md), [M8 Codex 지원](Done-M8.md). 전체 문서 목록은 [문서 인덱스](index.md)에서 확인한다.

## M10-T5 모아서 검토하는 명령과 검토 결과를 반영하는 절차

- 시작일: 2026-12-11
- 완료일: 2026-12-11
- 근거 문서: [긴 자율 작업 설계](design/LongRun.md#44-모아서-검토하는-절차)
- 참고 자료: 없음
- 관련 이슈: I29

### 계획
- 작업 관리 규칙 템플릿에 4.13 모아서 검토를 더하고, 6.8 검토 대기 목록에 멈춤 항목의 검토 결과(`결정`)를 더한다.
- `/review` 명령과 `$review` skill 템플릿을 만들고 공통 파일에 넣는다.
- 작업 관리 검사기의 `check_reviews`가 `결정` 결과를 검사하게 한다.
- PR 규칙 6절에 마일스톤 도중에 먼저 병합하고 싶을 때의 방법(남은 태스크를 다음 마일스톤으로 옮김)을 적는다.
- 단위·시나리오·템플릿 테스트를 더한다.

### 진행 기록
- 2026-12-11: 사용자가 M10을 끝까지 진행하라고 했다. 범위 M10-T5 ~ M10을 자율 실행 기록에 적고 시작했다. 이 저장소는 작업 트리의 코드로 hook을 돌리므로 버전을 올리지 않고 M10-T4의 Stop hook 범위 강제를 그대로 쓴다.
- 2026-12-11: `milestone`에서 마일스톤 도중 `task`로 바꾸는 검사는 만들지 않기로 했다. 사용자가 강제로 멈추는 것은 자율 실행 기록의 멈춤으로 처리되고, 먼저 병합하고 싶으면 남은 태스크를 다음 마일스톤으로 옮기면 되기 때문이다. 그 방법을 PR 규칙에 한 줄 적는다.
- 2026-12-11: 작업 관리 규칙 템플릿에 4.13 모아서 검토를 더하고 6.8에 멈춤 항목의 `결정` 결과를 더했다. `/review` 명령과 `$review` skill 템플릿을 만들어 공통 파일에 넣고, PR 규칙 6절에 마일스톤 도중 먼저 병합하는 방법을 적었다.
- 2026-12-11: `check_reviews`가 멈춤 항목은 `결정` 결과와 `결정` 필드를, 잠정 결정 항목은 승인·변경을 요구하게 했다. 새 함수가 없어 목업 단계 없이 고쳤다. Stop hook의 범위 끝 안내가 4.13을 가리키게 했다. 시나리오 테스트 2개와 템플릿 테스트 1개를 더했다.

### 결정 사항
- 없음
- 멈춤 항목에는 잠정 결정이 없으므로 승인·변경 대신 사용자가 고른 안을 `결정` 필드에 적고 결과를 `결정`으로 한다.
- 검토는 멈춤 항목부터 보인다. 그 결정을 기다리는 작업이 있기 때문이다.
- `$review` skill은 암묵 호출을 막지 않는다. 사용자가 말로 검토하자고 해도 쓰여야 한다.

### 변경 파일
- `src/projinit/check_tasks.py`, `src/projinit/run_checks.py`, `src/projinit/template.py`
- `src/projinit/templates/.claude/commands/review.md`, `src/projinit/templates/.agents/skills/review/SKILL.md`
- `src/projinit/templates/docs/TaskRule.md`, `src/projinit/templates/docs/PullRequestRule.md`
- `.claude/commands/review.md`, `docs/TaskRule.md`, `docs/PullRequestRule.md`(공통 파일 다시 만듦)
- `docs/design/LongRun.md`, `docs/design/Agents.md`, `docs/design/Templates.md`, `docs/design/Checkers.md`
- `tests/unit/test_init.py`, `tests/unit/test_template.py`, `tests/scenario/test_task_rules.py`
- `docs/AutonomousRunLog.md`, `docs/index.md`, `docs/Roadmap.md`, `docs/Issue.md`, `docs/Ongoing.md`, `docs/Done.md`

### 결과
- `/review`(Codex는 `$review`)가 검토 대기 항목을 멈춤 항목부터 하나씩 보이고, 결과를 승인·변경·결정으로 적은 뒤 커밋한다. 변경은 이슈로 등록한다.
- 작업 관리 검사기가 멈춤 항목과 잠정 결정 항목의 검토 결과 형식을 구분해 검사한다.

### 검증
- `uv run projinit check`: 모든 검사와 테스트 통과.


## I32 마일스톤 중간에 PR 단위를 milestone으로 바꾸기

- 시작일: 2026-12-11
- 완료일: 2026-12-11
- 근거 문서: [긴 자율 작업 설계](design/LongRun.md#2-pr-단위-i28)
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- PR 규칙 템플릿 6절, 작업 관리 규칙 4.12, 검증 도구 10·11절, 설계(LongRun 2·7절, Checkers 10절)에 이어 쓰는 태스크 브랜치를 적는다.
- `check_branch`와 `check_pr_title`을 고친다. `projinit workflow`는 `check_branch`를 쓰므로 함께 바뀐다.
- 단위·시나리오 테스트를 고치고 더한다.

### 진행 기록
- 2026-12-11: 사용자가 마일스톤 중간 태스크에서 PR 단위를 milestone으로 바꾸면 그 마일스톤의 나머지 태스크를 모두 하고 PR을 올릴 수 있도록 CI 검사를 고치자고 했다. M10-T7은 끝났으므로 이슈로 등록했다.
- 2026-12-11: PR 규칙 템플릿 6절의 "단위를 바꾸면 열린 작업 브랜치를 모두 병합한 뒤 다음 작업부터" 줄을 이어 쓰는 브랜치 규칙으로 바꾸고, 작업 관리 규칙 4.12, 검증 도구 10·11절, 설계를 고쳐 커밋했다.
- 2026-12-11: `check_branch`가 마일스톤 중간의 태스크 브랜치를 허용하고, `check_pr_title`이 그 브랜치의 PR을 마일스톤 PR로 검사하게 했다. 단위 테스트 1개와 시나리오 테스트 1개를 더하고, 마일스톤 첫 태스크 브랜치는 여전히 막히는지 기존 테스트를 고쳤다.

### 결정 사항
- `milestone`에서도 태스크 브랜치를 이어 쓸 수 있다. 같은 마일스톤에 그 태스크보다 앞선 완료(`[x]`) 태스크가 있을 때, 곧 마일스톤 중간일 때만이다. 새 마일스톤은 마일스톤 브랜치로 시작한다.
- 이어 쓰는 태스크 브랜치의 PR은 마일스톤 PR이다. 제목은 `M<n>: <요약>`이고, 그 마일스톤이 브랜치의 태스크의 마일스톤과 같아야 한다.

### 변경 파일
- `src/projinit/check_commits.py`
- `src/projinit/templates/docs/PullRequestRule.md`, `src/projinit/templates/docs/TaskRule.md`, `src/projinit/templates/docs/VerificationTools.md`
- `docs/PullRequestRule.md`, `docs/TaskRule.md`, `docs/VerificationTools.md`(공통 문서 다시 만듦)
- `docs/design/LongRun.md`, `docs/design/Checkers.md`
- `tests/unit/test_check_commits.py`, `tests/scenario/test_commit_rules.py`
- `docs/Issue.md`, `docs/Ongoing.md`, `docs/Done.md`

### 결과
- 마일스톤 중간의 태스크 브랜치(예: M10-T1~T4가 끝난 뒤의 `m10-t7-…`)에서 `projinit workflow --pr-unit milestone`이 된다. 그 브랜치에서 마일스톤의 나머지 태스크를 하고 `M10: <요약>` 제목으로 PR을 올리면 CI의 PR 검사를 통과한다. 그 브랜치에 태스크 제목(`M10-T7: …`)을 쓰면 실패한다.
- 마일스톤 첫 태스크의 브랜치처럼 앞선 완료 태스크가 없으면 여전히 마일스톤 브랜치를 써야 한다.

### 검증
- `uv run projinit check`: 모든 검사와 테스트 통과.


## M10-T7 작업 방식을 바꾸는 명령과 설정 변경 CLI

- 시작일: 2026-12-11
- 완료일: 2026-12-11
- 근거 문서: [긴 자율 작업 설계](design/LongRun.md#7-작업-방식-명령-i31)
- 참고 자료: 없음
- 관련 이슈: I31

### 계획
- 설계에 작업 방식 명령 절을 더한다: `projinit workflow` CLI, `/workflow`·`$workflow`, PR 단위를 바꿀 수 있는 브랜치.
- 작업 관리 규칙 템플릿에 4.12 작업 방식 바꾸기를, 검증 도구 템플릿 11절에 명령을 적는다. 템플릿·에이전트·패키지 설계에 새 공통 파일과 명령을 적는다.
- `src/projinit/workflow.py`와 템플릿 파일을 목업으로 만든 뒤 구현한다.
- 단위 테스트와 시나리오 테스트를 더한다.

### 진행 기록
- 없음
- 2026-12-11: 설계 7절, 작업 관리 규칙 템플릿 4.12, 검증 도구 템플릿 11절, `/workflow` 명령과 `$workflow` skill 템플릿을 쓰고 `workflow.py`를 목업으로 커밋했다. 새 공통 파일 때문에 init 테스트의 기대 목록을 고쳤다.
- 2026-12-11: `set_workflow_value`, `branch_problem`, `main`을 구현하고 단위 테스트 9개(템플릿 1개 포함)와 시나리오 테스트 1개를 더했다. README에 작업 방식 명령을 적었다.

### 결정 사항
- 없음
- 설정 파일은 TOML 라이브러리로 다시 쓰지 않고 `[workflow]` 표의 그 키 줄만 바꾼다. 사용자가 단 주석과 줄 순서를 지키기 위해서다.
- PR 단위는 지금 작업 브랜치가 새 단위와 맞지 않으면 바꾸지 않는다. 그 브랜치의 PR이 CI 브랜치 검사에서 실패하기 때문이다. `main`처럼 작업 브랜치가 아니면 허용한다.
- `$workflow` skill은 암묵 호출을 막지 않는다. 사용자가 말로 작업 방식을 바꾸자고 해도 쓰이는 것이 맞다.

### 변경 파일
- `src/projinit/workflow.py`, `src/projinit/cli.py`, `src/projinit/template.py`
- `src/projinit/templates/.claude/commands/workflow.md`, `src/projinit/templates/.agents/skills/workflow/SKILL.md`
- `src/projinit/templates/docs/TaskRule.md`, `src/projinit/templates/docs/VerificationTools.md`
- `.claude/commands/workflow.md`, `docs/TaskRule.md`, `docs/VerificationTools.md`(공통 파일 다시 만듦)
- `docs/design/LongRun.md`, `docs/design/Agents.md`, `docs/design/Templates.md`, `docs/design/Package.md`, `README.md`
- `tests/unit/test_workflow.py`, `tests/unit/test_template.py`, `tests/unit/test_init.py`, `tests/scenario/test_commit_rules.py`
- `docs/Roadmap.md`, `docs/Issue.md`, `docs/Ongoing.md`, `docs/Done.md`

### 결과
- `projinit workflow`가 작업 방식 설정을 보여 주고, `--pr-unit`, `--questions`로 `[workflow]` 표의 그 줄만 바꾼다. 지금 작업 브랜치와 맞지 않는 PR 단위로는 바꾸지 않는다.
- init이 Claude에는 `/workflow` 명령을, Codex에는 `$workflow` skill을 만든다. 인자가 없으면 지금 값을 보여 주고 사용자에게 물은 뒤 CLI로 바꾸고 커밋한다.

### 검증
- `uv run projinit check`: 모든 검사와 테스트 통과.
- 이 저장소에서 `uv run projinit workflow`가 지금 값(`task`, `now`)을 보여 주는 것을 확인했다.


## M10-T4 자율 진행 범위와 질문 시점, 자율 실행 기록, Stop hook의 범위 강제

- 시작일: 2026-12-10
- 완료일: 2026-12-10
- 근거 문서: [긴 자율 작업 설계](design/LongRun.md#3-자율-진행-범위-i30)
- 참고 자료: 없음
- 관련 이슈: I30

### 계획
- 설계 3절을 사용자와 정한 대로 고친다: 자율 범위 기본값은 PR 단위의 끝, `workflow.autonomy` 대신 질문 시점 `workflow.questions`(`now`, `batch`).
- 작업 관리 규칙에 4.10 결정 미루기의 조건을 `questions`로 바꾸고, 4.11 자율 실행과 6.9 자율 실행 기록(`docs/AutonomousRunLog.md`) 형식을 더한다. 설정과 Stop hook 설명을 검증 도구에 적는다.
- 검사기 설계를 쓰고 목업을 만든 뒤 구현한다: 설정 `questions`, 자율 실행 기록 읽기와 검사, 범위 안의 남은 작업, Stop hook의 범위 강제.
- 단위 테스트와 시나리오 테스트를 더한다.

### 진행 기록
- 2026-12-10: 사용자가 질문을 PR 단위가 끝날 때까지 미룰지, 생길 때마다 멈추고 물을지도 `/workflow`에서 고르게 하자고 했다. `workflow.questions`(`now`, `batch`)를 더하고, 자율 범위의 기본값은 따로 설정하지 않고 PR 단위의 끝으로 하자고 제안했고 사용자가 받아들였다.
- 2026-12-10: 설계 3절을 범위 기본값(PR 단위의 끝), 질문 시점, 자율 실행 기록 형식, Stop hook 강제, 멈추는 때로 다시 썼다. 작업 관리 규칙 템플릿에 4.11 자율 실행과 6.9 자율 실행 기록을 더하고 4.10의 미루는 조건을 `workflow.questions`로 바꿨다. 검증 도구 템플릿과 설정 템플릿에 `questions`를 더했다.
- 2026-12-10: 설정 `questions`는 템플릿에 키를 넣자 설정 검사가 모르는 키로 실패해, 목업 단계에서 바로 구현했다. 자율 실행 기록 읽기·검사와 Stop hook 안내를 목업으로 커밋한 뒤 구현하고 단위·시나리오 테스트를 더했다.

### 결정 사항
- `workflow.autonomy`는 만들지 않는다. 자율 범위의 기본값은 PR 단위의 끝이고, 사용자가 요청할 때 말한 범위가 그 실행에서만 덮어쓴다(사용자 결정).
- 질문 시점 `workflow.questions`: `now`(기본, 바로 물음), `batch`(PR 단위가 끝날 때 모아서 물음). 사용자가 그때그때 나중에 보겠다고 하는 경우는 `now`에서도 미룬다(사용자 결정).
- Stop hook은 검사가 실패하면 실패 요약을 먼저 돌려주고, 검사가 모두 통과했을 때만 자율 실행 안내로 막는다. 두 경우 모두 두 번째 종료는 허용한다.
- 자율 실행 기록이 형식이 틀리거나 범위가 로드맵에서 풀리지 않으면 Stop hook은 막지 않는다. 그 문제는 작업 관리 검사기가 보고한다.

### 변경 파일
- `src/projinit/config.py`, `src/projinit/check_tasks.py`, `src/projinit/run_checks.py`
- `src/projinit/templates/docs/TaskRule.md`, `src/projinit/templates/docs/index.md`, `src/projinit/templates/docs/VerificationTools.md`, `src/projinit/templates/projinit.toml`
- `docs/TaskRule.md`, `docs/index.md`, `docs/VerificationTools.md`(공통 문서 다시 만듦)
- `docs/design/LongRun.md`, `docs/design/Checkers.md`, `docs/design/Package.md`
- `tests/unit/test_config.py`, `tests/unit/test_run_checks.py`, `tests/scenario/test_task_rules.py`
- `docs/Roadmap.md`, `docs/Issue.md`, `docs/Ongoing.md`, `docs/Done.md`

### 결과
- `[workflow] questions`로 질문 시점(`now`, `batch`)을 고른다. 자율 범위의 기본값은 PR 단위의 끝이고, 사용자가 맡길 때 말한 범위가 그 실행에서만 덮어쓴다.
- 범위가 작업 하나보다 길면 `docs/AutonomousRunLog.md`에 지금 실행을 적고, 작업 관리 검사기가 형식을 검사한다.
- Stop hook이 범위 안에 남은 태스크가 있으면 이어 가라고, 다 끝났으면 기록을 옮기고 PR과 검토를 하라고 한 번 막는다.

### 검증
- `uv run projinit check`: 모든 검사와 테스트 통과.


## M10-T3 검토 대기 목록과 미룬 결정의 기록 형식, 검사기

- 시작일: 2026-12-10
- 완료일: 2026-12-10
- 근거 문서: [긴 자율 작업 설계](design/LongRun.md#4-모아서-검토-i29)
- 참고 자료: 없음
- 관련 이슈: I29

### 계획
- 작업 관리 규칙에 결정을 미루는 기준과 검토 대기 목록(`docs/ReviewQueue.md`)의 형식을 적는다. 인덱스 템플릿에 선택 링크로 넣고, PR 규칙과 PR 템플릿의 확인 필요에 미검토 항목을 적게 한다.
- 작업 관리 검사기에 검토 대기 목록 읽기와 검사(형식, 번호, 필드, 작업 ID, 멈춘 작업의 시작, 항목 보존, `R<n>` 참조)를 더한다. 검사기 설계를 먼저 쓰고 목업을 만든 뒤 구현한다.
- 단위 테스트와 시나리오 테스트를 더한다.

### 진행 기록
- 2026-12-10: 사용자가 PR 단위를 바꿀 때마다 `projinit.toml`을 손으로 고치게 두지 말고 명령으로 만들라고 했다. 작업 방식 설정(PR 단위, 자율 범위 기본값)을 함께 바꾸는 `/workflow`·`$workflow` 명령과 설정 변경 CLI를 제안했고, 사용자가 받아들였다. I31로 등록하고 M10-T7을 더했다. M10-T4 다음, M10-T6 전에 한다.
- 2026-12-10: 작업 관리 규칙 템플릿에 4.10 결정 미루기와 6.8 검토 대기 목록을, 인덱스 템플릿에 검토 대기 목록 선택 링크를, PR 규칙과 PR 템플릿의 확인 필요에 미검토 항목을 적었다. 새 형식 절을 6.7로 넣었더니 보관 기록의 `TaskRule.md#67-커밋-메시지` 링크가 깨져, 커밋 메시지 절을 6.7에 두고 검토 대기 목록을 6.8로 옮겼다.
- 2026-12-10: 작업 관리 검사기에 `REVIEW_DOC`, `ReviewItem`, `parse_reviews`, `check_reviews`, `check_review_preservation`을 목업으로 커밋한 뒤 구현하고, `check_references`가 `R<n>` 참조도 보게 했다. 시나리오 테스트 8개를 더했다.

### 결정 사항
- 결정을 미루는 것은 자율 실행 중이거나 사용자가 나중에 보겠다고 했을 때만이다. 그 밖에는 지금처럼 바로 묻는다.
- 검토 대기 목록은 처음부터 만들지 않고, 미룬 결정이 처음 생길 때 만든다. 인덱스와 작업 관리 규칙은 선택 링크로 가리킨다.
- 이미 쓰는 절 번호를 바꾸지 않는다. 완료 기록의 링크가 그 번호의 앵커를 가리키기 때문이다.

### 변경 파일
- `src/projinit/check_tasks.py`
- `src/projinit/templates/docs/TaskRule.md`, `src/projinit/templates/docs/index.md`, `src/projinit/templates/docs/PullRequestRule.md`, `src/projinit/templates/.github/pull_request_template.md`
- `docs/TaskRule.md`, `docs/index.md`, `docs/PullRequestRule.md`, `.github/pull_request_template.md`(공통 파일 다시 만듦)
- `docs/design/Checkers.md`
- `tests/scenario/test_task_rules.py`
- `docs/Roadmap.md`, `docs/Issue.md`, `docs/Ongoing.md`, `docs/Done.md`

### 결과
- 자율 실행 중이거나 사용자가 나중에 보겠다고 하면, 에이전트가 미룰 수 있는 결정을 잠정적으로 정하고 `docs/ReviewQueue.md`에 남긴 뒤 계속한다. 미룰 수 없는 결정은 `멈춤` 항목으로 남기고 그 작업만 멈춘다.
- 작업 관리 검사기가 검토 대기 목록의 형식, 번호, 필드, 작업 ID, 멈춘 작업을 검토 전에 시작한 것, 항목 삭제, `R<n>` 참조를 검사한다.

### 검증
- `uv run projinit check`: 모든 검사와 테스트 통과.


## M10-T2 PR 단위 설정과 마일스톤 브랜치·PR 제목 규칙, 검사기

- 시작일: 2026-12-10
- 완료일: 2026-12-10
- 근거 문서: [긴 자율 작업 설계](design/LongRun.md#2-pr-단위-i28)
- 참고 자료: 없음
- 관련 이슈: I28

### 계획
- 설정에 `[workflow] pr_unit`(`task`, `milestone`, 기본 `task`)을 더한다. 패키지 구성 설계, 검증 도구, 설정 템플릿에 적는다.
- PR 규칙에 PR 단위 절을 더하고, 마일스톤 단위의 브랜치 이름(`m<n>-<설명>`)·PR 제목(`M<n>: <요약>`)·PR을 여는 때·마일스톤 도중의 이슈와 핫픽스를 적는다. 커밋 규칙과 작업 관리 규칙의 브랜치·PR 문장을 맞춘다.
- 검사기 설계에 `PR_UNITS`, `Config.pr_unit`, `check_branch`의 PR 단위 인자, `check_pr_title`을 적고 목업을 만든 뒤 구현한다. 단위 테스트와 시나리오 테스트를 더한다.

### 진행 기록
- 2026-12-10: 설계 2절의 "브랜치의 커밋은 그 마일스톤의 태스크나 이슈 ID만 써야 한다" 검사는 하지 않기로 했다. 브랜치를 쌓으면 PR에 앞 PR(다른 마일스톤)의 커밋이 함께 들어가 이 검사가 늘 틀린다.
- 2026-12-10: PR 규칙(6절 PR 단위, 브랜치, 단위와 시점, 제목), 커밋 규칙, 작업 관리 규칙, 검증 도구, 설정 템플릿, 패키지 구성 설계, 검사기 설계를 고치고 `init --refresh-common`으로 공통 문서를 다시 만들었다. 설정 템플릿에 `[workflow]`가 생기자 설정 검사가 이 키를 몰라 테스트가 실패해, 설정 읽기(`PR_UNITS`, `Config.pr_unit`)는 목업 단계에서 함께 구현했다. `check_pr_title`은 목업으로 커밋한 뒤 구현했다.
- 2026-12-10: `check_branch`에 PR 단위를 받게 하고 `check_pr_title`을 구현했다. 단위 테스트 2개, 설정 테스트 1개, 시나리오 테스트 3개를 더했다. README의 커밋과 PR 규칙 설명에 PR 단위를 적었다.

### 결정 사항
- 마일스톤 단위에서도 마일스톤 밖에서 생긴 이슈는 이슈 브랜치(`i<n>-…`, `h<n>-…`)를 쓴다. 태스크 브랜치(`m<n>-t<m>-…`)는 쓰지 않는다. 태스크 단위에서는 마일스톤 브랜치를 쓰지 않는다.
- `m<n>-t<m>-…`는 언제나 태스크 브랜치로 본다. 마일스톤 브랜치의 설명을 `t<숫자>`로 시작하지 않는다.

### 변경 파일
- `src/projinit/config.py`, `src/projinit/check_commits.py`
- `src/projinit/templates/docs/PullRequestRule.md`, `src/projinit/templates/docs/CommitRule.md`, `src/projinit/templates/docs/TaskRule.md`, `src/projinit/templates/docs/VerificationTools.md`, `src/projinit/templates/projinit.toml`
- `docs/PullRequestRule.md`, `docs/CommitRule.md`, `docs/TaskRule.md`, `docs/VerificationTools.md`(공통 문서 다시 만듦)
- `docs/design/Checkers.md`, `docs/design/Package.md`, `docs/design/LongRun.md`, `README.md`
- `tests/unit/test_check_commits.py`, `tests/unit/test_config.py`, `tests/scenario/test_commit_rules.py`
- `docs/Roadmap.md`, `docs/Issue.md`, `docs/Ongoing.md`, `docs/Done.md`

### 결과
- `projinit.toml`의 `workflow.pr_unit`을 `milestone`으로 두면 마일스톤마다 브랜치(`m<n>-<설명>`) 하나와 PR(`M<n>: <요약>`) 하나로 일한다. PR 검사가 단위에 맞는 브랜치 이름과 PR 제목을 확인한다. 기본은 지금과 같은 `task`다.

### 검증
- `uv run projinit check`: 모든 검사와 테스트 통과.


## M10-T1 긴 자율 작업 상세 설계

- 시작일: 2026-12-10
- 완료일: 2026-12-10
- 근거 문서: [제품 비전](ProductVision.md#3-핵심-요구사항)
- 참고 자료: 없음
- 관련 이슈: I28, I29, I30

### 계획
- PR 단위(태스크·마일스톤)를 고르는 설정과, 마일스톤 단위일 때의 브랜치 이름·PR 제목·PR 순서 규칙을 정한다(I28).
- 자율 진행 범위를 정하는 방법, 범위 안에서 멈추지 않고 이어 가는 강제, 범위 안이라도 멈추는 조건을 정한다(I30).
- 미룰 수 있는 결정의 기준, 검토 대기 항목의 문서와 형식, 모아서 검토하는 절차와 결과 반영을 정한다(I29).
- 상세 설계 문서 `docs/design/LongRun.md`를 쓰고 인덱스에 링크한다. 사용자와 쟁점을 정한 뒤 M10-T2 이후의 범위를 확정한다.

### 진행 기록
- 2026-12-10: 사용자가 M10을 M9보다 먼저 하기로 했다. 커밋 규칙, PR 규칙, 커밋 메시지 검사기, PR 순서 검사기, 설정 형식을 읽고 설계 초안을 쓰기 시작했다.
- 2026-12-10: 설계 초안의 쟁점 셋을 물었다. 자율 실행 기록의 위치와 핫픽스 처리가 정해졌다. 검토 대기 항목이 남은 PR을 막을지에 대해 사용자가 누가 검토하는지 물어, 설계 문서에 검토하는 사람이 사용자라고 적었다.
- 2026-12-10: 사용자가 미검토 항목이 남아도 병합할 수 있게 하라고 했다. 잠정 결정은 권장안이므로 그대로 써도 되고, 검토에서 다른 안을 고르면 이슈로 등록해 병합 전이나 뒤에 고친다. 설계를 확정하고, I28·I29·I30의 연결 작업을 각 기능을 끝내는 태스크(M10-T2, M10-T5, M10-T4)로 옮겼다.

### 결정 사항
- 없음
- 자율 실행 기록은 진행 중 문서와 따로 두고, 헷갈리지 않게 `docs/AutonomousRunLog.md`로 이름 짓는다. 같은 이유로 검토 대기 문서는 `docs/ReviewQueue.md`로 한다(사용자 결정, 이름은 제안).
- PR 단위가 마일스톤이면 핫픽스도 그 마일스톤 브랜치에서 처리한다(사용자 결정).
- 검토 대기 항목은 병합을 막지 않는다. PR 본문의 확인 필요에 미검토 항목을 모은다(사용자 결정).
- 이슈의 연결 작업을 설계 태스크가 아니라 기능을 끝내는 태스크로 둔다. 설계만 끝났을 때 이슈가 완료로 보이지 않게 하기 위해서다.

### 변경 파일
- `docs/design/LongRun.md`, `docs/index.md`
- `docs/Roadmap.md`, `docs/Issue.md`, `docs/Ongoing.md`, `docs/Done.md`

### 결과
- 긴 자율 작업 설계를 확정했다([긴 자율 작업 설계](design/LongRun.md)). PR 단위 설정(`workflow.pr_unit`), 자율 진행 범위와 자율 실행 기록(`docs/AutonomousRunLog.md`), Stop hook의 범위 강제, 미룰 수 있는 결정의 기준, 검토 대기 목록(`docs/ReviewQueue.md`)과 `/review` 절차를 정했다.
- M10-T2~T6의 범위를 설계 문서 6절로 나눴다.

### 검증
- `uv run projinit check`: 모든 검사와 테스트 통과.


## M9-T1 실제 에이전트 팀으로 hook과 팀원 식별을 확인하고 팀 운영 상세 설계

- 시작일: 2026-12-10
- 완료일: 2026-12-10
- 근거 문서: [제품 비전](ProductVision.md#3-핵심-요구사항)
- 참고 자료: 없음
- 관련 이슈: I27

### 계획
- 임시 폴더에 에이전트 팀을 켠 확인용 프로젝트를 만든다. 모든 hook 이벤트(SessionStart, Stop, SubagentStop, PreToolUse, TaskCreated, TaskCompleted, TeammateIdle)가 입력 JSON과 실행 환경을 기록하게 한다.
- 사용자가 리드 세션을 열어 팀원 둘을 역할 정의(`.claude/agents/`)로 띄우고, 각자 태스크 하나를 끝내게 한다.
- 기록으로 다음을 확인한다: 팀원에게 어떤 hook이 실행되는지, hook 입력에서 리드와 팀원을 구분할 수 있는지(PreToolUse 포함), 팀원이 `CLAUDE.md`를 읽는지, TaskCompleted의 입력과 막기.
- 결과로 M9의 태스크 목록을 검토하고, 고쳐야 하면 고친 뒤 설계를 진행한다(사용자 결정).

### 진행 기록
- 2026-12-10: M9 목록 검토에서 확인과 설계를 나누고, 파일 범위·팀 설정 시점·켜고 끄는 경로·Codex와의 관계를 보강하는 안을 냈다. 사용자는 T1의 확인을 먼저 하고, 결과에 따라 M9 태스크를 고친 뒤 진행하기로 했다.

- 2026-12-10: 1차 확인(Claude Code 2.1.341, 팀원 같은 화면 방식, 팀원 둘). 모든 hook이 리드 프로세스 하나에서 실행됐다. 결과:
  - 팀원에게는 `Stop`과 `SessionStart`가 실행되지 않는다. 팀원의 턴 끝에는 `SubagentStop`과 `TeammateIdle`이 실행된다. 그래서 지금의 Stop 검사는 리드에게만 돈다. 팀원은 세션 시작 안내(참고 자료 목록)를 받지 못한다.
  - 팀원의 `PreToolUse`·`SubagentStart`·`SubagentStop` 입력에는 `agent_id`와 `agent_type`이 있고, `agent_type`은 역할 정의 이름(`prober-alpha`)이 아니라 팀원 이름(`alpha`)이다. 리드의 입력에는 두 필드가 없다. 그래서 hook에서 리드와 팀원, 팀원끼리를 구분할 수 있다.
  - 리드는 팀원을 띄운 직후 턴을 끝내 `Stop`이 실행됐다(팀원이 일하는 중). 리드의 Stop 검사가 팀원의 작업 중인 파일 때문에 실패해 리드를 막을 수 있다.
  - 리드가 공유 태스크 목록을 쓰지 않고 팀원 생성 프롬프트로 일을 맡겨, `TaskCreated`·`TaskCompleted`는 실행되지 않았다.
  - 두 팀원 모두 `CLAUDE.md`를 Read 도구로 읽고 확인 표식을 보고했다. 자동으로 맥락에 들어갔는지는 이 기록으로 구분할 수 없다.
- 2026-12-10: 2차 확인(tmux 분할)에서 리드가 공유 태스크 목록 도구(TaskCreate 등)가 세션에 없다고 사용자에게 물었다. 사용자가 에이전트 팀이 실험 기능이라 다음 버전에서 바뀌거나 없어질 수 있다는 점을 짚고, 정식 기능으로 구현하자고 했다.
- 2026-12-10: 공식 문서로 정식 기능을 확인했다(실험 표시 없음). 사용자 정의 서브에이전트(`.claude/agents/*.md`)는 백그라운드로 여럿을 함께 돌릴 수 있고, 끝난 서브에이전트에게 `SendMessage`로 이어서 지시할 수 있다. 서브에이전트는 `CLAUDE.md`를 읽지만 `AskUserQuestion`은 쓰지 못해 사용자와는 메인 세션만 대화한다. 서브에이전트 안의 도구 hook 입력에는 `agent_id`와 `agent_type`(에이전트 이름)이 있고, 역할 정의의 frontmatter `hooks`는 그 서브에이전트에만 걸린다. `SubagentStop`은 종료 코드 2로 막을 수 있다.
- 2026-12-10: 사용자가 리드·blackboard 구조를 제안했다. 리드는 blackboard를 쓰고 작업자 폴더를 읽으며 사용자와 대화한다. 작업자는 blackboard를 읽고 자기 범위의 문서와 코드를 쓴다. 쓰는 쪽이 리드 하나라 blackboard의 쓰기 순서는 리드가 관리한다.
- 2026-12-10: 사용자 결정: 작업자의 읽기도 blackboard와 자기 범위로 제한한다(Read·Grep·Glob은 hook으로 막고 Bash 읽기는 규칙으로). 다른 범위의 내용이 필요하면 리드가 blackboard에 요약하거나, 그 범위의 작업자에게 정리해 보고하게 한 뒤 blackboard에 쓴다. 로드맵·이슈·진행 중·완료는 `docs/`에 그대로 두고 리드만 쓴다. blackboard는 커밋한다.
- 2026-12-10: 3차 확인(서브에이전트, 에이전트 팀 끔, 리드·blackboard 구조). 결과:
  - 리드 쓰기 제한이 `alpha/lead.md` 쓰기를 막았다. 리드는 `board/001-assign.md`를 Bash로 만들었다. Bash 쓰기는 PreToolUse의 파일 경로 검사로 막히지 않는다.
  - 서브에이전트의 도구 hook 입력에서 `agent_type`은 역할 정의 이름(`worker-alpha`)이다. 리드의 입력에는 `agent_id`가 없다.
  - 리드는 작업자를 백그라운드로 띄운 직후 턴을 끝내 `Stop`이 실행됐다. 에이전트 팀과 같이, 작업자가 일하는 중에 리드의 Stop 검사가 돈다.
  - 끝난 작업자에게 `SendMessage`로 이어서 지시하자 같은 `agent_id`로 다시 시작했다.
  - 이름 없는 내부 서브에이전트의 `SubagentStop`(빈 `agent_type`)도 실행됐다. 팀 hook은 빈 `agent_type`을 무시해야 한다.
  - 두 작업자(haiku)가 프로젝트가 아닌 다른 저장소 경로를 작업 폴더로 여기고 읽으려다 범위 강제에 모두 막혀, 실제 작업은 하지 못했다. hook 입력의 `cwd`는 프로젝트 루트였다. 원인은 사용자 전역 설정의 자동 모드 환경 설명에 적힌 다른 저장소 경로로 보인다. 범위 강제는 이 잘못된 경로를 정확히 막았다. 역할 정의 본문에 프로젝트 루트를 적어 다시 확인한다.
  - 새 글 알림 hook은 두 작업자 모두에게 `001`, `002`를 넣었다고 기록했지만, 작업자가 그 내용을 받았는지는 보고가 없어 확인하지 못했다.
- 2026-12-10: 3차 재확인(역할 정의 본문에 프로젝트 루트를 적음). 두 작업자가 자기 폴더에 파일을 썼고, `SendMessage`로 이어서 지시한 덧붙이기도 반영됐다. 작업자 alpha의 범위 밖 읽기(`beta/hello.md`)와 `board/` 쓰기가 막혔고, 막힌 메시지가 작업자에게 그대로 전달됐다. 리드는 작업자를 띄운 뒤와 작업자 하나가 끝날 때마다 턴을 끝내 `Stop`이 네 번 실행됐다.
- 2026-12-10: 새 글 알림: PostToolUse hook이 넣은 `board/` 글이 두 작업자의 맥락에 들어갔다. alpha는 알리지 않은 공지(보고 끝에 `MANGO-7`)를 따랐고, beta는 hook이 넣은 글을 호출자의 지시가 아닌 데이터로 보고 따르지 않았다고 보고했다. blackboard가 리드의 공식 지시 통로라는 것을 역할 정의 본문에 적어야 한다.
- 2026-12-10: 확인을 마쳤다. 리드 쓰기 제한, 역할별 범위 강제(읽기·쓰기), 역할 구분(`agent_type`=역할 정의 이름), 이어서 지시, 새 글 알림이 정식 기능만으로 동작한다. 설계에서 풀 문제: 작업자가 일하는 중에 도는 리드의 Stop 검사, Bash 읽기·쓰기는 규칙으로만 지킴, 역할 정의에 프로젝트 루트와 blackboard의 지위를 적기, 빈 `agent_type` 무시.
- 2026-12-10: 확인 결과로 M9 태스크를 고쳤다. 아직 시작하지 않은 T2~T5의 설명을 리드·blackboard 구조에 맞게 고쳐 쓰고 T6, T7을 더했다. 마일스톤 이름을 `M9 리드·작업자 팀`으로 바꿨다.
- 2026-12-10: 사용자가 팀 기능으로 더 긴 작업을 맡게 될 것에 대비해 두 기능을 더하라고 했다. PR 단위를 태스크와 마일스톤 중에서 고르는 기능(I28)과, 긴 작업을 자율로 처리하며 사용자 검토가 필요한 사항을 남겨 두었다가 모아서 검토받는 방식(I29)이다. 둘을 이슈로 등록하고 로드맵에 M10 긴 자율 작업을 만들었다.
- 2026-12-10: 사용자가 PR 단위 설정과 함께 어느 작업까지 자율로 진행할지 정하는 기능을 더하라고 했다. I30으로 등록하고, 시작 전인 M10 태스크에 자율 진행 범위 태스크(M10-T4)를 넣어 고쳐 썼다.
- 2026-12-10: 사용자가 M10(긴 자율 작업)을 M9보다 먼저 하자는 제안을 받아들였다. M9-T1의 범위를 확인까지로 줄여 완료하고, 팀 운영 상세 설계는 M9-T8로 옮겼다. I27의 연결 작업을 M9-T8로 바꿨다.

### 결정 사항
- M9 태스크 목록은 확인 결과를 보고 고친다(사용자 결정).
- 팀 기능은 실험 기능인 에이전트 팀이 아니라 정식 기능인 서브에이전트로 만든다(사용자 결정). 에이전트 팀 확인 기록은 참고로만 남긴다.
- M10을 M9보다 먼저 하고, 팀 운영 상세 설계는 M9-T8에서 M10을 바탕으로 한다(사용자 결정).
- 리드·blackboard 구조로 간다. 리드의 쓰기 범위는 blackboard와 작업 관리 문서(로드맵·이슈·진행 중·완료), 작업자의 읽기·쓰기 범위는 blackboard 읽기와 자기 범위다. 작업 관리 문서를 리드 혼자 쓰므로 역할별로 나누지 않는다(앞선 역할별 진행 중·완료 안을 대신한다).

### 변경 파일
- `docs/Roadmap.md`, `docs/Issue.md`, `docs/Ongoing.md`, `docs/Done.md`

### 결과
- Claude Code 2.1.341에서 실험 기능인 에이전트 팀과 정식 기능인 서브에이전트의 hook 동작을 확인했다. 정식 기능만으로 리드 쓰기 제한, 역할별 읽기·쓰기 범위 강제, 역할 구분, 끝난 작업자에게 이어서 지시, blackboard 새 글 알림이 가능하다.
- 팀 기능을 서브에이전트와 리드·blackboard 구조로 만들기로 정했고, M9 태스크를 그에 맞게 고쳤다. 확인용 프로젝트와 hook 기록은 임시 폴더에만 있다.
- 작업 중에 사용자가 지시한 PR 단위(I28), 모아서 검토(I29), 자율 진행 범위(I30)를 등록하고 M10을 만들었다.

### 검증
- `uv run projinit check`: 모든 검사와 테스트 통과.
- 실제 확인 기록(`.probe/hooks.jsonl`)을 분석했다: 에이전트 팀 같은 화면 방식 1회, 서브에이전트 2회. 에이전트 팀 tmux 방식은 정식 기능으로 방향을 바꾸며 분석하지 않았다.

