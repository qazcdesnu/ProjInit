# 완료 보관 M9 리드·작업자 팀

이 문서는 닫힌 마일스톤 M9의 완료 기록을 보관한다. 기록 형식은 [작업 관리 규칙](../procedural/TaskRule.md#5-기록-형식)을 따르며, 아직 닫히지 않은 마일스톤의 기록은 [완료](Done.md)에 있다.

## M9-T7 실제 리드·작업자 팀으로 확인하고 릴리스

- 시작일: 2026-12-15
- 완료일: 2026-12-15
- 근거 문서: [팀 운영 설계](../semantic/design/Team.md#10-작업-나누기)
- 참고 자료: 없음
- 관련 이슈: I27

### 계획
- 작업 트리의 ProjInit으로 확인용 프로젝트를 만들고 역할 둘로 팀을 켠다. 헤드리스 Claude Code 리드에게 태스크 둘을 맡겨, 맡김(blackboard), 작업자 범위 강제, 보고 검사, 평가자 평가, 수락·반려와 사건 기록, 리드만 하는 커밋을 본다.
- 찾은 문제를 고치고 README에 팀 사용법을 적은 뒤 `0.6.0`으로 올린다. M9가 닫히면 기록을 보관 문서로 옮긴다.

### 진행 기록
- 2026-12-15: M9-T6을 마치고 이어 시작했다.
- 2026-12-15: 작업 트리의 ProjInit으로 확인용 계산기 프로젝트를 만들고 `team role add`로 역할 `core`, `cli`를 적은 뒤 `team on`을 실행했다. 역할 정의 셋(`core`, `cli`, `evaluator`), 팀 hook, 팀 skill이 생겼다. 이때 `projinit team`이 어느 역할에도 속하지 않는 파일로 projinit이 관리하는 공통 파일과 설정까지 세어 31개로 보였으므로, 그런 파일을 빼게 고쳤다(3개로 줄었다).
- 2026-12-15: README에 팀으로 일하기 절과 `team` 명령을 적고 버전을 `0.6.0`으로 올렸다. 헤드리스 Claude Code 리드에게 `M1-T1`, `M1-T2`를 팀으로 맡겼다.
- 2026-12-15: 첫 실행(19턴, 약 55초). 리드가 `recall`과 `team-assign` skill을 부르고 규칙을 읽은 뒤, 아무것도 시작하지 않고 사용자에게 물었다. 코드의 근거가 될 설계 문서 위치(`knowledge/semantic/design/`)가 리드에게도 두 역할에게도 쓰기 범위가 아니었고, 리드 범위를 바꾸는 명령이 없어 설정 파일을 손으로 고쳐야 했기 때문이다. 범위를 임의로 넓히지 않고 역할마다 자기 설계 문서를 쓰게 하는 안을 권했다. 찾은 결함 둘을 고쳤다: 리드 쓰기 범위·공통 읽기·평가자 모델을 바꾸는 `team set` 명령을 더했고, 팀 규칙과 `team-setup` skill에 역할의 설계 문서를 그 역할의 범위에 넣으라고 적었다. 첫 Bash 호출에서 PreToolUse hook 하나가 "쓸 만한 답이 없음" 경고를 냈는데, 한 번뿐이었고 사용자 전역 hook(연결 거부)과 구분되지 않아 원인을 확정하지 못했다.
- 2026-12-15: 사용자가 `/workflow`로 질문 시점을 `batch`로 바꿨다(E19). PR 단위는 이미 `milestone`이다. 이제부터 미룰 수 있는 결정은 잠정 결정해 검토 대기 목록에 남기고 마일스톤 끝에 모아서 묻는다.
- 2026-12-15: 확인용 프로젝트의 공통 문서를 다시 만들고, 같은 리드 세션을 재개해 권한 안 A로 끝까지 진행하라고 했다.
- 2026-12-15: 재개한 리드 세션(약 5분)이 M1-T1, M1-T2를 끝까지 했다. 사건 기록에 사용자 요청·올림·결정(E1~E3), 맡김(E4, E8), 작업자 보고(E5, E9), 평가자 평가(E6, E10), 수락(E7, E11)이 차례로 남았고, 두 작업 모두 평가자의 수락 권고로 반려 없이 수락되었다. 커밋은 리드만 했고(`75a233c`, `20bb96c`), 확인용 프로젝트의 일괄 검사와 테스트 13개가 통과했다. 작업자는 범위 밖을 쓰려 하지 않아 `team-guard`가 막은 일은 없었다. 같은 프로젝트에서 hook 입력을 직접 넣어 `core`의 `cli` 파일 쓰기와 `git commit`은 막히고(종료 코드 2), 자기 범위 쓰기는 허용됨을 확인했다. `team-report`가 남긴 실행 중 표시는 작업자가 끝나면 지워졌고, 작업자가 엉뚱한 폴더에 쓰는 M9-T1의 문제는 다시 나오지 않았다.
- 2026-12-15: 확인 중 보인 hook 경고("쓸 만한 답이 없음", Stop hook 문제)는 사용자 전역 hook(로컬 서버 연결 거부)에서 나왔고 projinit의 hook은 오류를 내지 않았다.
- 2026-12-15: 질문 시점이 `batch`이지만 검토 대기 문서가 없어 마일스톤 끝에 모아 물을 결정이 없다.
- 2026-12-15: 완료 절차의 `facts` 절차: 결정은 모두 설계와 팀 규칙에 있어 사실·결정 목록에 올릴 것이 없었다.

### 결정 사항
- 리드 범위를 바꾸는 `team set` 명령을 더했다. 첫 실행에서 리드가 설정 파일을 손으로 고칠 수밖에 없어 멈췄기 때문이다(리드 판단).

### 변경 파일
- `src/projinit/team.py`(`team set`, 속하지 않는 파일에서 관리 파일 빼기), `tests/unit/test_team.py`
- `src/projinit/templates/knowledge/procedural/TeamRule.md`, `src/projinit/templates/knowledge/procedural/VerificationTools.md`, `src/projinit/templates/.claude/skills/team-setup/SKILL.md`, 공통 파일(`init --refresh-common`)
- `knowledge/semantic/design/Checkers.md`, `README.md`, `pyproject.toml`, `uv.lock`, `projinit.toml`(질문 시점, E19)
- `knowledge/prospective/Roadmap.md`, `knowledge/prospective/Issue.md`, `knowledge/episodic/`(완료 기록, 보관, 사건 기록, 자율 실행 기록)

### 결과
- 실제 헤드리스 Claude Code 리드가 역할 둘과 평가자로 작업 둘을 맡기고, 평가를 받아 수락하고 커밋했다. 첫 실행에서 찾은 결함(설계 문서의 담당, 리드 범위를 바꾸는 명령)을 고쳤다.
- README에 팀 사용법을 적고 `0.6.0`으로 올렸다. M9를 닫았다.

### 검증
- 확인용 프로젝트: 리드 세션 결과, 사건 기록, 커밋, `projinit check` 통과, `team-guard` 직접 입력 확인.
- `uv run projinit check`: 모든 검사와 테스트 통과.

## M9-T6 팀 켜고 끄기와 team-setup

- 시작일: 2026-12-15
- 완료일: 2026-12-15
- 근거 문서: [팀 운영 설계](../semantic/design/Team.md#8-켜고-끄기와-명령)
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- `team on`, `team off`, `init --team`으로 팀을 켜고 끄고, 켜면 `.claude/settings.json`에 팀 hook을 더한다. 끄면 팀 skill과 역할 정의를 지운다.
- 역할을 정하는 `team-setup` skill을 Claude Code 공통 파일로 더한다.
- 팀 규칙, 검증 도구, 작업 관리 규칙의 skill 표, 검사기 설계 23절에 적는다.

### 진행 기록
- 2026-12-15: M9-T5를 마치고 이어 시작했다. 규칙, 설계, skill을 썼다.
- 2026-12-15: `render_common`, `with_team_hooks`, `set_team_enabled`, `team on/off`, `init --team`을 구현했다. 목업 단계에서 `team-setup`이 Codex 짝 없음으로 잡혀, 짝을 보지 않는 skill을 `CLAUDE_ONLY_SKILLS`로 모았다. 팀을 껐다 켜면 설정 파일이 처음과 같아지고 팀 skill과 역할 정의가 사라지는 것을 테스트로 확인했다. `upgrade`는 공통 파일을 다시 쓰므로 팀 hook과 역할 정의도 함께 다시 만든다.
- 2026-12-15: Codex와의 관계: 팀을 켜도 Codex 파일은 바뀌지 않고, `agents`에 `claude`가 없으면 `team on`과 `init --team`이 설정 오류로 거부한다(E14).
- 2026-12-15: 완료 절차의 `facts` 절차: 결정은 모두 설계와 규칙에 있어 사실·결정 목록에 올릴 것이 없었다.

### 결정 사항
- `team-setup` skill은 팀을 켜기 전에 써야 하므로 팀 skill과 달리 Claude Code의 공통 파일로 늘 둔다(리드 판단).
- 팀 hook은 따로 검사하지 않고 템플릿 일치 검사에 맡긴다. 팀을 켜면 설정 파일이 팀 hook을 더한 결과와 같아야 하기 때문이다(리드 판단, 설계 9절의 강제 장치 검사를 대신한다).
- 팀 hook의 명령에 프로젝트 루트(`"$CLAUDE_PROJECT_DIR"`)를 인자로 넘긴다. hook 입력의 `cwd`가 하위 폴더일 수 있기 때문이다(리드 판단).

### 변경 파일
- `src/projinit/templates/.claude/skills/team-setup/SKILL.md`(새로 만듦), `src/projinit/templates/knowledge/procedural/TeamRule.md`(2절), `src/projinit/templates/knowledge/procedural/VerificationTools.md`(11, 18절), `src/projinit/templates/knowledge/procedural/TaskRule.md`(4.16), 공통 파일(`init --refresh-common`, `.claude/skills/team-setup/` 포함)
- `src/projinit/template.py`, `src/projinit/init.py`, `src/projinit/team.py`, `src/projinit/check_template.py`, `tests/unit/test_team.py`
- `knowledge/semantic/design/Checkers.md`(23절), `knowledge/semantic/design/Team.md`(8, 9절)
- `knowledge/prospective/Roadmap.md`, `knowledge/episodic/Ongoing.md`, `knowledge/episodic/Done.md`

### 결과
- `projinit team on/off`와 `init --team`으로 팀을 켜고 끈다. 켜면 `.claude/settings.json`에 팀 hook 넷, 리드의 팀 skill, 평가자와 역할의 역할 정의가 생기고, 끄면 사라진다.
- 역할을 정하는 `team-setup` skill이 Claude Code에 늘 있다.

### 검증
- `uv run projinit check`: 모든 검사와 테스트 통과.

## M9-T5 보고·평가 검사와 리드 검토

- 시작일: 2026-12-15
- 완료일: 2026-12-15
- 근거 문서: [팀 운영 설계](../semantic/design/Team.md#6-보고와-검토-i35)
- 참고 자료: 없음
- 관련 이슈: I35

### 계획
- `team-report` hook 명령(`report.py`)으로 작업자 보고와 평가자 평가를 검사하고, 일하는 에이전트를 적어 그동안 리드의 Stop 검사를 건너뛰게 한다.
- 리드의 `team-review` skill을 팀 공통 파일로 더한다.
- 검증 도구 18절과 검사기 설계 22절에 적는다.

### 진행 기록
- 2026-12-15: M9-T4를 마치고 이어 시작했다. 규칙, 설계, skill을 썼다.
- 2026-12-15: `report.py`를 구현하고 리드의 Claude Code Stop hook이 일하는 작업자나 평가자가 있으면 검사를 건너뛰게 했다. SubagentStop 입력에 마지막 응답 필드가 있는지는 확인하지 못해, 없으면 작업자 대화 기록의 마지막 assistant 글을 읽게 했다. 실제 입력은 M9-T7에서 확인한다.
- 2026-12-15: 완료 절차의 `facts` 절차: 결정은 모두 설계와 규칙에 있어 사실·결정 목록에 올릴 것이 없었다.

### 결정 사항
- 일하는 중 표시는 `team-report`가 SubagentStart에서 적고 SubagentStop에서 지운다. 시작과 끝을 같은 명령이 다뤄야 표시가 어긋나지 않는다(리드 판단).
- 바꾼 파일이 git에서 바뀌었는지는 추적하지 않는 파일까지 포함한 `git status`로 본다. 새로 만든 파일도 바꾼 파일이기 때문이다(리드 판단).
- 반려 권고의 반려 기준은 사건 기록의 반려 기준 다섯과 같은 말로 쓴다. 리드가 그대로 사건에 옮길 수 있다(리드 판단).

### 변경 파일
- `src/projinit/templates/.claude/skills/team-review/SKILL.md`(새로 만듦), `src/projinit/templates/knowledge/procedural/VerificationTools.md`(18절), `src/projinit/template.py`, 공통 파일(`init --refresh-common`)
- `src/projinit/report.py`(새로 만듦), `src/projinit/run_checks.py`, `src/projinit/cli.py`, `tests/unit/test_report.py`(새로 만듦)
- `knowledge/semantic/design/Checkers.md`(22절)
- `knowledge/prospective/Roadmap.md`, `knowledge/prospective/Issue.md`, `knowledge/episodic/Ongoing.md`, `knowledge/episodic/Done.md`

### 결과
- `projinit team-report`가 작업자와 평가자가 끝날 때 보고·평가 형식과 맡긴 일, 범위, 바꾼 파일을 검사해 틀리면 돌려보낸다(I35).
- 작업자나 평가자가 일하는 동안 리드의 Stop 검사를 건너뛴다.
- 팀을 켠 프로젝트에 리드가 평가를 받아 수락·반려하는 `team-review` skill이 들어간다.

### 검증
- `uv run projinit check`: 모든 검사와 테스트 통과.

## M9-T4 역할 정의와 범위 강제

- 시작일: 2026-12-15
- 완료일: 2026-12-15
- 근거 문서: [팀 운영 설계](../semantic/design/Team.md#4-범위-강제)
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 작업자·평가자 역할 정의 템플릿을 쓰고, 설정에서 `.claude/agents/<이름>.md`를 만들고 검사하게 한다.
- `team-guard` hook 명령(`guard.py`)으로 리드·작업자·평가자의 읽기·쓰기·git 쓰기를 강제한다.
- 검증 도구와 검사기 설계(21절)에 적는다.

### 진행 기록
- 2026-12-15: M9-T3을 마치고 이어 시작했다. 역할 정의 템플릿과 규칙, 설계를 썼다.
- 2026-12-15: 역할 정의 생성(`team_agent_files`, `write_team_agents`)과 검사(`check_team_agents`), `team-guard`(`guard.py`)를 구현했다. 역할을 바꾸는 `team` 명령이 처음에 공통 파일 전체를 다시 쓰려 해 초기화하지 않은 폴더에서 실패했으므로, 역할 정의만 쓰는 `write_team_agents`로 나눴다. 작업자의 Grep·Glob이 자기 범위를 품은 상위 폴더(`src`)를 찾는 것은 다른 역할의 파일을 읽게 되므로 막고, 자기 범위 안의 폴더만 허용했다.
- 2026-12-15: 완료 절차의 `facts` 절차: 결정은 모두 설계와 규칙에 있어 사실·결정 목록에 올릴 것이 없었다.

### 결정 사항
- 역할 정의 본문에는 절대 경로 대신 "세션의 작업 폴더(`projinit.toml`이 있는 폴더)"를 프로젝트 루트로 적는다. 생성 결과가 컴퓨터마다 같아야 템플릿 일치 검사가 CI에서도 통과한다. M9-T1에서 절대 경로로 고친 문제가 이 문구로도 막히는지는 M9-T7에서 확인한다(리드 판단).
- projinit이 만든 역할 정의는 본문 첫 줄의 표시로 가린다. 표시가 없는 서브에이전트는 사용자 것이라 건드리지 않는다(리드 판단).
- 리드의 Bash와 읽기는 막지 않는다. 리드는 커밋과 검사를 하고 모든 범위를 읽어야 한다(리드 판단).

### 변경 파일
- `src/projinit/templates/team/worker.md`, `src/projinit/templates/team/evaluator.md`(새로 만듦), `src/projinit/templates/knowledge/procedural/VerificationTools.md`(14, 18절), 공통 파일(`init --refresh-common`)
- `src/projinit/template.py`, `src/projinit/init.py`, `src/projinit/team.py`, `src/projinit/check_template.py`, `src/projinit/guard.py`(새로 만듦), `src/projinit/cli.py`, `tests/unit/test_guard.py`(새로 만듦)
- `knowledge/semantic/design/Checkers.md`(21절)
- `knowledge/prospective/Roadmap.md`, `knowledge/episodic/Ongoing.md`, `knowledge/episodic/Done.md`

### 결과
- 팀을 켜면 평가자와 역할마다 `.claude/agents/<이름>.md`가 설정에서 만들어지고, 템플릿 일치 검사기가 설정과 같은지 본다. 설정에서 빠진 역할의 역할 정의는 다시 만들 때 지워진다.
- `projinit team-guard`가 리드의 쓰기, 작업자의 읽기·쓰기, 평가자의 쓰기, 작업자·평가자의 git 쓰기 명령을 범위대로 막는다.

### 검증
- `uv run projinit check`: 모든 검사와 테스트 통과.

## M9-T3 blackboard

- 시작일: 2026-12-15
- 완료일: 2026-12-15
- 근거 문서: [팀 운영 설계](../semantic/design/Team.md#5-blackboard)
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 팀 규칙에 blackboard 절을, 검증 도구에 blackboard 검사와 팀 hook 절을 쓰고, 검사기 설계에 20절을 더한다.
- `board.py`(형식 검사, `team-board` hook)를 만들고 작업 관리 검사기에 잇는다.
- 리드의 `team-assign` skill을 팀을 켠 프로젝트의 공통 파일로 더한다.

### 진행 기록
- 2026-12-15: M9-T2를 마치고 이어 시작했다. 규칙과 설계, skill을 썼다.
- 2026-12-15: `board.py`를 구현하고 작업 관리 검사기에 이었다. 맡긴 일 안의 코드 블록 줄을 제목으로 읽는 것을 테스트가 잡아 고쳤다. 팀을 켜고 Codex도 쓰는 프로젝트에서 Claude Code에만 있는 `team-assign`이 Codex 짝 없음으로 잡히므로, skill 짝 검사에서 팀 skill을 뺐다.
- 2026-12-15: hook 연결(`.claude/settings.json`의 팀 hook)은 팀을 켜고 끄는 생성기와 함께 M9-T6에서 한다. 이 작업은 hook이 부르는 명령까지다.
- 2026-12-15: 완료 절차의 `facts` 절차: 결정은 모두 팀 규칙과 설계에 있어 사실·결정 목록에 올릴 것이 없었다.

### 결정 사항
- hook이 기억하는 상태(본 해시, 일하는 작업자)는 `.projinit/`가 아니라 git 폴더 안(`.git/projinit/team/`)에 둔다. `.gitignore` 없이도 커밋되지 않는다(리드 판단).
- 팀 skill은 팀을 켠 프로젝트에만 공통 파일로 만든다. 팀 규칙 문서와 달리 꺼진 프로젝트에는 쓸모가 없다(리드 판단).
- blackboard 형식 검사는 작업 관리 검사기에서 한다. 맡긴 일의 작업 ID가 로드맵·이슈의 ID여야 하기 때문이다(리드 판단).
- hook 명령은 어떤 오류에도 종료 코드 0으로 끝난다. 알림이 실패해 작업자가 멈추는 것보다 알림이 빠지는 것이 낫다(리드 판단).

### 변경 파일
- `src/projinit/templates/knowledge/procedural/TeamRule.md`(3절), `src/projinit/templates/knowledge/procedural/VerificationTools.md`(6, 18절), `src/projinit/templates/knowledge/index.md`, `src/projinit/templates/.claude/skills/team-assign/SKILL.md`(새로 만듦), `src/projinit/template.py`, 공통 파일(`init --refresh-common`)
- `src/projinit/board.py`(새로 만듦), `src/projinit/check_tasks.py`, `src/projinit/check_template.py`, `src/projinit/config.py`, `src/projinit/cli.py`, `tests/unit/test_board.py`(새로 만듦), `tests/unit/test_check_template.py`
- `knowledge/semantic/design/Checkers.md`(14, 20절), `knowledge/semantic/design/Team.md`(5, 7절), `knowledge/semantic/design/Templates.md`, `knowledge/index.md`
- `knowledge/prospective/Roadmap.md`, `knowledge/episodic/Ongoing.md`, `knowledge/episodic/Done.md`

### 결과
- blackboard(`knowledge/episodic/Board.md`)의 형식과 맡긴 일의 작업 ID·역할을 작업 관리 검사기가 검사한다.
- `projinit team-board`가 hook 입력을 받아 일하는 작업자와 평가자에게 시작할 때와 바뀔 때 blackboard 전문을 넣는다.
- 팀을 켠 프로젝트에 리드의 `team-assign` skill이 들어간다.

### 검증
- `uv run projinit check`: 모든 검사와 테스트 통과.

## M9-T2 팀 설정과 팀 규칙

- 시작일: 2026-12-15
- 완료일: 2026-12-15
- 근거 문서: [팀 운영 설계](../semantic/design/Team.md#3-팀-설정)
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 팀 규칙 문서(`TeamRule.md`)를 공통 규칙 문서로 쓰고 진입 문서와 인덱스에 잇는다.
- 검증 도구 11절에 `[team]` 설정과 `team` 명령, 팀 설정 오류를 적고, 검사기 설계에 19절을 더한다.
- `config.py`가 `[team]`을 읽고 검사하게 하고, `team.py`(범위 glob, 속하지 않는 파일, 설정 다시 쓰기, `team` 명령)를 만든다.

### 진행 기록
- 2026-12-15: M9-T8을 마치고 자율 실행 범위 안에서 이어 시작했다. 팀 규칙 문서와 설정 문서, 설계를 썼다.
- 2026-12-15: `config.py`가 `[team]`을 읽고 설정 오류를 내게 하고, `team.py`와 `projinit team` 명령을 구현했다. 진입 문서 줄이 하나 늘어 진입 문서 줄 번호를 기대하던 시나리오 테스트를 고쳤다. 이 저장소에서 `projinit team`을 실행하니 팀이 꺼져 있고 어느 역할에도 속하지 않는 추적 파일이 139개로 나왔다.
- 2026-12-15: 완료 절차의 `facts` 절차: 결정은 모두 팀 운영 설계와 팀 규칙에 있어 사실·결정 목록에 올릴 것이 없었다.

### 결정 사항
- 팀 규칙 문서는 팀을 켜지 않아도 공통 규칙 문서로 늘 만든다. 진입 문서와 인덱스의 링크가 설정에 따라 바뀌지 않게 하기 위해서다(리드 판단).
- 팀 설정 검사는 설정을 읽을 때의 설정 오류로 한다. 따로 검사기를 두지 않는다(리드 판단).
- `team role add`는 이미 있는 역할이면 준 값만 바꾼다. 새 역할은 `--paths`가 있어야 한다(리드 판단).
- 설정을 다시 쓸 때 `[team]`과 역할 표를 통째로 다시 만들고 `[template]` 앞에 둔다. 그 표 안의 주석은 남지 않는다(리드 판단). `[workflow]`처럼 줄 하나만 바꾸기에는 역할 표가 늘고 줄기 때문이다.

### 변경 파일
- `src/projinit/templates/knowledge/procedural/TeamRule.md`(새로 만듦), `src/projinit/templates/CLAUDE.md`, `src/projinit/templates/AGENTS.md`, `src/projinit/templates/knowledge/index.md`, `src/projinit/templates/knowledge/procedural/VerificationTools.md`(11절), `src/projinit/template.py`, 공통 파일(`init --refresh-common`)
- `src/projinit/config.py`, `src/projinit/team.py`(새로 만듦), `src/projinit/cli.py`, `tests/unit/test_team.py`(새로 만듦), `tests/scenario/test_agent_rules.py`
- `knowledge/semantic/design/Checkers.md`(19절), `knowledge/semantic/design/Team.md`(8절), `knowledge/semantic/design/Templates.md`, `knowledge/index.md`
- `knowledge/prospective/Roadmap.md`, `knowledge/episodic/Ongoing.md`, `knowledge/episodic/Done.md`

### 결과
- `projinit.toml`의 `[team]`에 팀 켜짐, 리드 쓰기 범위, 공통 읽기, 평가자 모델, 작업자 역할(쓰는 곳, 더 읽는 곳, 모델)을 적을 수 있고, 틀리면 설정 오류가 난다.
- `projinit team`이 설정과 역할, 어느 역할에도 속하지 않는 파일 수를 보여 주고, `team role add/remove`로 역할을 바꾼다.
- 팀 규칙 문서가 공통 규칙 문서로 모든 프로젝트에 들어간다.

### 검증
- `uv run projinit check`: 모든 검사와 테스트 통과.

## M9-T8 팀 운영 상세 설계

- 시작일: 2026-12-15
- 완료일: 2026-12-15
- 근거 문서: [제품 비전](../semantic/ProductVision.md#3-핵심-요구사항)
- 참고 자료: 없음
- 관련 이슈: I27, I35

### 계획
- 팀 운영 상세 설계 문서(`knowledge/semantic/design/Team.md`)를 쓴다. M9-T1 확인 결과, M10 긴 자율 작업, M11 장기 메모리를 바탕으로 한다.
  - 역할(리드는 메인 세션, 작업자는 서브에이전트 역할 정의)과 팀 설정
  - blackboard의 위치·형식과 새 글 알림
  - 읽기·쓰기 범위 강제 hook과 규칙으로만 지키는 범위
  - 작업자 보고 형식과 검사 hook, 리드 검토 절차와 반려 기준, 사건 기록(I35)
  - 작업자가 일하는 중의 리드 Stop 검사, 커밋·브랜치, 자율 실행과의 관계
  - `init --team`, Codex와의 관계
- 사용자가 정할 것을 모아 묻고, 정해진 대로 M9-T2~T7의 범위를 고친다.

### 진행 기록
- 2026-12-15: 사용자가 PR 단위를 `milestone`으로 바꾸고 M9를 통째로 진행하기로 했다(E11). 마일스톤 브랜치 `m9-team`에서 설정을 바꿨다. 자율 실행 범위를 남은 태스크 전체(`M9-T2 ~ M9`)로 적고, 사실·결정 목록 S4대로 그 안에서 설계 태스크 M9-T8을 먼저 한다. 로드맵 줄을 앞으로 옮기면 태스크 번호 차례 검사에 걸리므로 순서는 그대로 둔다.
- 2026-12-15: 사용자에게 설계 결정 넷을 물었다. 역할 정의(E12), 동시 실행(E13), Codex(E14)는 권장안으로 정했고, blackboard 위치는 권장 이유를 물었다(E15).
- 2026-12-15: 사용자가 blackboard 게시물을 지우지 않는다는 전제를 다시 보자고 했다(E16). blackboard를 고치고 지울 수 있는 팀 작업 기억으로 보고 하나만 두기로 했다(E17). 위치는 진행 중 문서와 같은 성격이라 `knowledge/episodic/Board.md`로 정했다.
- 2026-12-15: 팀 운영 설계(`Team.md`)를 쓰고, 설계에 맞게 M9-T2~T6의 설명을 고쳤다. 로드맵 담당 표시는 blackboard의 맡긴 일과 사건 기록이 대신하므로 뺐다. 문서 인덱스의 상세 설계 위치가 아직 `docs/design/`이어서 고쳤다.
- 2026-12-15: 리드가 정한 것을 사용자에게 확인받았다. 사용자가 작업자의 일을 검토하는 평가 서브에이전트를 반드시 하나 두라고 하고, 나머지는 그대로 구현을 시작하기로 했다(E18). 평가자(`evaluator`)를 고정 역할로 설계에 더했다. 평가자가 반려 기준으로 검토해 권고하고, 리드는 판정의 근거만 확인해 수락·반려를 정한다. 장기 메모리 설계 6절도 평가자 기준으로 고쳤다.
- 2026-12-15: I27과 I35는 이 설계를 구현하는 태스크에서 끝나므로 연결 작업을 각각 M9-T7, M9-T5로 바꿨다.
- 2026-12-15: 완료 절차의 `facts` 절차: 이 작업의 결정은 모두 팀 운영 설계에 적혀 있어 사실·결정 목록에 올릴 것이 없었다.

### 결정 사항
- 작업자 역할과 범위는 `projinit.toml`이 정본이다(사용자 결정, E12).
- 쓰기 범위가 겹치지 않는 작업자는 동시에 띄운다(사용자 결정, E13).
- 팀은 Claude Code만 지원한다(사용자 결정, E14).
- blackboard는 고치고 지울 수 있는 팀 작업 기억이고 하나만 둔다(사용자 결정, E17). 위치는 `knowledge/episodic/Board.md`다(리드 판단).
- 리드 쓰기 기본 범위는 작업 관리 문서·기록·사실 목록·인덱스이고, 코드와 설계는 역할에 맡긴다. 프로젝트마다 `lead_paths`로 넓힌다(리드 판단, M9-T1 결정의 구체화).
- 작업자의 git 쓰기 명령은 hook으로 막고, 커밋은 리드가 수락한 보고의 파일만 스테이징해 한다(리드 판단).
- 작업자가 일하는 중에는 리드의 Stop 검사를 건너뛴다. 작업자 종료에서는 보고 검사만 한다(리드 판단).
- 로드맵 담당 표시는 하지 않는다. 누가 맡았는지는 blackboard와 사건 기록에 있다(리드 판단).
- 팀에는 작업자의 일을 검토하는 평가자가 늘 하나 있다. 평가자는 고정 역할 `evaluator`이고 아무것도 쓰지 않으며, 리드는 평가의 근거만 확인한다(사용자 결정, E18).

### 변경 파일
- `knowledge/semantic/design/Team.md`(새로 만듦), `knowledge/semantic/design/Memory.md`(6절), `knowledge/index.md`
- `projinit.toml`(`workflow.pr_unit`)
- `knowledge/prospective/Roadmap.md`, `knowledge/prospective/Issue.md`, `knowledge/episodic/Events-M9.md`(새로 만듦), `knowledge/episodic/AutonomousRunLog.md`, `knowledge/episodic/Ongoing.md`, `knowledge/episodic/Done.md`

### 결과
- 리드·작업자·평가자 팀의 운영 방법이 정해졌다: `projinit.toml`이 정본인 역할과 범위, hook의 읽기·쓰기·git 강제, 고치고 지울 수 있는 blackboard 하나, 작업자 보고와 평가자 검토, 리드의 수락·반려와 사건 기록, 작업자가 일하는 중의 검사와 리드만 하는 커밋, `projinit team` 명령과 skill.
- M9-T2~T7의 범위를 설계에 맞게 고쳤다.

### 검증
- `uv run projinit check`: 모든 검사와 테스트 통과.

## M9-T1 실제 에이전트 팀으로 hook과 팀원 식별을 확인하고 팀 운영 상세 설계

- 시작일: 2026-12-10
- 완료일: 2026-12-10
- 근거 문서: [제품 비전](../semantic/ProductVision.md#3-핵심-요구사항)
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
