# 완료

이 문서는 끝난 작업의 상세 기록이다. 최신 기록이 맨 위에 온다. 기록 형식은 [작업 관리 규칙](../procedural/TaskRule.md#5-기록-형식)을 따르며, 할 일 목록은 [로드맵](../prospective/Roadmap.md)과 [이슈](../prospective/Issue.md)에 있다. 닫힌 마일스톤의 기록은 [작업 관리 규칙](../procedural/TaskRule.md#47-완료-기록-보관)에 따라 보관 문서로 옮긴다. 보관 문서: [M0 규칙 체계 정비](Done-M0.md), [M1 검사기 패키지](Done-M1.md), [M2 초기화](Done-M2.md), [M3 갱신](Done-M3.md), [M4 첫 적용](Done-M4.md), [M5 갱신](Done-M5.md), [M6 자료 폴더](Done-M6.md), [M7 테스트 체계](Done-M7.md), [M8 Codex 지원](Done-M8.md), [M9 리드·작업자 팀](Done-M9.md), [M10 긴 자율 작업](Done-M10.md), [M11 장기 메모리](Done-M11.md). 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.


## I43 팀 구성을 리드가 정하고 알리기

- 시작일: 2026-12-15
- 완료일: 2026-12-15
- 근거 문서: [팀 운영 설계](../semantic/design/Team.md#8-켜고-끄기와-명령)
- 참고 자료: 없음
- 관련 이슈: I43

### 계획
- 팀 규칙에 2.1 팀 구성 바꾸기를 더한다. 리드가 역할과 범위를 정해 바꾸고 알리며, 사용자가 지시하면 따른다.
- `team-setup`, `team-assign`, `events` skill과 작업 관리 규칙의 사건 종류에 `사용자에게 알림`을 더한다.
- 리드가 팀 스펙(`projinit.toml`의 `[team]`)을 직접 고칠 수 있게 리드 기본 범위에 넣고, 고치면 hook이 `.claude/`를 다시 만든다(E23).
- 역할마다 역할 정의를 만들지 않고 작업자 칸 `worker-1` ~ `worker-<slots>`를 만들어, 세션 중에도 역할을 칸에 배정해 곧바로 띄운다(E23). README의 팀 절을 사용자가 쓰는 흐름으로 고친다.

### 진행 기록
- 2026-12-15: 사용자가 팀 구성을 물어 가며 정하는 것이 불편하다며, 리드가 정하고 알리기만 하고 사용자가 지시하면 따르게 하라고 했다(E22).
- 2026-12-15: 세션 중에 새 역할을 띄울 수 있는지 헤드리스 세션으로 확인했다. 세션 중에 만든 역할 정의 파일은 Agent 도구가 모른다고 했다("Agent type 'probe-worker' not found"). Claude Code는 역할 정의를 세션 시작 때만 읽는다. 반면 범위는 hook이 부를 때마다 설정을 읽으므로 곧바로 바뀐다. 그래서 세션 중에는 기존 역할의 범위를 넓혀 맡기고, 새 역할은 다음 세션부터 쓰게 했다. 또 `.claude/` 아래는 Claude Code가 편집 도구의 쓰기를 따로 확인하므로, 역할 정의는 `projinit team` 명령으로만 바꾼다.
- 2026-12-15: 팀 규칙 2.1, `team-setup`, `team-assign`, `events` skill, 작업 관리 규칙(4.14, 4.16, 6.10), 팀 운영 설계 8절, README를 고쳤다.
- 2026-12-15: 사용자가 리드가 팀을 마음대로 다루지 못하면 의미가 없다며, `.claude/` 밖의 팀 스펙을 정본으로 하고 리드가 그 권한을 갖게 하라고 했다. 새 역할을 세션 중에 띄우는 방법으로 작업자 칸을 골랐다(E23). 팀 운영 설계 2·3·4·8·9절, 팀 규칙, 검증 도구 11·18절, skill, README, 검사기 설계 24절을 고치고 `slot_names`, `role_of`, `sync_team_spec`를 목업으로 두었다.
- 2026-12-15: 작업자 칸을 구현했다. 설정에 `slots`(기본 4)와 역할의 `slot`을 더하고, 칸 이름·범위·겹침·역할 수를 검사하며 칸을 비운 역할에 남은 칸을 준다(`slot_names`, `role_of`). 역할 정의는 평가자와 칸마다 만들고, 범위 강제·blackboard·보고 hook이 칸을 역할로 바꿔 매번 스펙을 읽는다. 칸이 시작하면 배정된 역할과 범위를 맥락에 넣는다. 리드 기본 범위에 `projinit.toml`을 넣고, 리드가 편집 도구로 고치면 `team-board` hook이 `.claude/`를 다시 만들며 칸 없는 역할의 칸을 스펙에 적어 고정한다(`sync_team_spec`). 스펙에 설정 오류가 있으면 리드에게 알리고 `.claude/`는 그대로 둔다. 사건 종류에 `사용자에게 알림`을 더했다.
- 2026-12-15: 헤드리스 Claude Code 세션에서 확인했다. 역할 없이 팀을 켠 프로젝트에서 리드가 편집 도구로 `projinit.toml`에 역할 `notes`를 더하자 `worker-1`에 배정되었고, 세션을 다시 열지 않고 `worker-1`을 띄웠다. 작업자의 `notes/a.md` 쓰기는 통과했고 `src/b.py` 쓰기는 `team-guard`가 "notes(worker-1)는 자기 범위(notes/**)만 쓴다"로 막았다.
- 2026-12-15: 버전을 `0.6.1`로 올리고 README의 설치 명령을 고쳤다.
- 2026-12-15: v0.6.0으로 팀(역할 `api`)을 켠 프로젝트를 이번 작업 트리로 `upgrade`해, `.claude/agents/api.md`가 지워지고 작업자 칸 넷이 생기며 `api`가 `worker-1`에 배정되고 템플릿 일치 검사가 통과함을 확인했다. README에 칸 수, 스펙을 직접 고치는 예, 이전 버전에서 올릴 때의 변화를 적었다.
- 2026-12-15: 완료 절차의 `facts` 절차: 사용자 선호(묻는 것을 줄이고 리드가 정해 알림)를 S6으로 올렸다.

### 결정 사항
- 팀 구성은 리드가 정하고 알린다. 알림은 새 사건 종류 `사용자에게 알림`으로 적는다. 답이 필요한 `사용자에게 올림`과 구분하기 위해서다(E22).
- 사용자 지시로 정한 구성과 어긋나게 바꿔야 하면 그때만 사용자에게 올린다(리드 판단).
- 작업자 칸은 기본 4칸이다. 칸 수를 늘리는 것만 다음 세션부터 적용되므로 넉넉히 두되, 칸마다 역할 정의 파일 하나라 부담이 적다(리드 판단).
- 역할의 모델은 칸의 역할 정의에 넣지 않고 리드가 띄울 때 넘긴다. 칸 하나가 여러 역할을 맡을 수 있기 때문이다(리드 판단).

### 변경 파일
- `src/projinit/config.py`, `src/projinit/team.py`, `src/projinit/template.py`, `src/projinit/guard.py`, `src/projinit/board.py`, `src/projinit/report.py`, `src/projinit/events.py`, `src/projinit/templates/team/worker.md`
- `src/projinit/templates/knowledge/procedural/TeamRule.md`, `src/projinit/templates/knowledge/procedural/VerificationTools.md`, `src/projinit/templates/knowledge/procedural/TaskRule.md`, `src/projinit/templates/.claude/skills/`(`team-setup`, `team-assign`, `events`), `src/projinit/templates/.agents/skills/events/SKILL.md`, 공통 파일(`init --refresh-common`)
- `tests/unit/test_team.py`, `tests/unit/test_guard.py`, `tests/unit/test_board.py`, `tests/unit/test_report.py`, `tests/unit/test_events.py`
- `knowledge/semantic/design/Team.md`, `knowledge/semantic/design/Checkers.md`(19~21, 24절), `knowledge/semantic/Facts.md`(S6), `README.md`, `pyproject.toml`, `uv.lock`
- `knowledge/prospective/Issue.md`, `knowledge/episodic/`(기록, 사건 기록)

### 결과
- 팀 구성은 리드가 정해 사용자에게 알리고, 사용자가 지시하면 따른다. 팀 스펙의 정본은 `projinit.toml`의 `[team]`이고 리드가 직접 고칠 수 있으며, `.claude/`는 스펙에 맞춰 자동으로 다시 만들어진다.
- 작업자 칸으로 세션 중에도 역할을 더하거나 바꿔 곧바로 띄운다. 버전 `0.6.1`.

### 검증
- `uv run projinit check`: 모든 검사와 테스트 통과.
- 헤드리스 Claude Code 세션으로 세션 중 역할 추가, 칸 띄우기, 범위 강제를 확인했다.

## I42 팀과 혼자 비교

- 시작일: 2026-12-15
- 완료일: 2026-12-15
- 근거 문서: [팀 운영 설계](../semantic/design/Team.md)
- 참고 자료: 없음
- 관련 이슈: I42

### 계획
- 확인용 계산기 프로젝트를 더 키워(계산 함수, 수식 해석기, 명령줄의 세 태스크) 같은 시작 커밋과 같은 프롬프트로 팀을 켠 조건과 끈 조건을 두 번씩 실행한다.
- 에이전트에게 보이지 않는 인수 테스트, `projinit check`, 걸린 시간, 비용, 턴 수, 커밋과 기록으로 비교하고 결과를 팀 운영 설계에 적는다.

### 진행 기록
- 2026-12-15: 사용자가 같은 과제로 팀과 혼자의 차이를 비교해야 한다고 해 시작했다(E20).
- 2026-12-15: 사건을 적다가 결함을 찾았다. `[~]` 태스크가 없을 때 진행 중인 마일스톤을 가장 최근에 시작한 태스크 하나로 정하는데, 같은 날 시작한 태스크가 여러 마일스톤에 있으면 먼저 읽은 것만 골라 M9 대신 M11을 요구했다. 같은 날이면 그 마일스톤 모두로 고치고 테스트와 작업 관리 규칙 4.14를 고쳤다.
- 2026-12-15: 실험 설계: 계산 함수(`core`), 수식 해석기(`parser`), 명령줄(`cli`)의 세 태스크로 키운 계산기를 시작 커밋 하나로 만들고, 팀을 켠 것과 끈 것만 다른 사본 넷(팀 둘, 혼자 둘)을 같은 프롬프트로 동시에 실행했다. 두 조건 모두 질문 시점 `batch`이고, 프롬프트는 묻지 말고 끝까지 하라고 한다. 결과는 에이전트가 보지 못하는 인수 테스트 35개(정상 23, 오류 12)로 잰다.
- 2026-12-15: 네 실행이 모두 M1을 끝냈다. 인수 테스트가 모두 35/35여서 차이가 드러나지 않아, 명세에는 있지만 예시로 적지 않은 경계 사례 18개를 실행 뒤에 더해 쟀는데 이것도 모두 통과했다. 팀은 시간 약 10.5분·비용 약 $4.5, 혼자는 약 3.8분·약 $1.7이었다. 팀은 테스트를 더 많이 썼고(30, 54개 대 25, 16개) 사건 기록이 모두 남았다. 태스크가 차례로 이어져 작업자를 동시에 띄우지 못했다. 결과와 해석을 팀 운영 설계 11절에 적었다.
- 2026-12-15: 사용자가 백엔드와 프론트엔드로 나뉜 웹사이트로 다시 해 보자고 했다(E21). 할 일 웹사이트를 두 태스크(백엔드, 프론트엔드)로 만들고 API 계약과 화면 요소를 제품 비전에 정했다. 숨긴 테스트(API 35개, 실제 Chrome으로 하는 화면 13개)는 따로 만든 기준 구현으로 먼저 확인했고, 그때 거르기 확인이 한 가지 숨김 방식만 알아보는 것을 찾아 보이는 항목만 세게 고쳤다. 팀과 혼자를 셋씩 동시에 실행했다.
- 2026-12-15: 여섯 실행 모두 숨긴 테스트를 전부 통과했다. 작업자를 함께 띄운 팀은 시간이 혼자와 비슷했고(6.6~7.2분 대 6.4~7.1분), 차례로 띄운 팀 하나는 10.2분이었다. 비용은 약 1.9배, 쓴 테스트는 약 1.6배였고, 팀 하나에서 평가자가 커밋 단위의 결함(백엔드만 담은 커밋에서 실패하는 테스트)을 잡아 반려했다. 결과와 해석을 팀 운영 설계 11절에 더했다.
- 2026-12-15: 완료 절차의 `facts` 절차: 결과는 팀 운영 설계에 있고, 다시 쓸 결정이나 선호는 생기지 않아 사실·결정 목록에 올릴 것이 없었다.

### 결정 사항
- 숨긴 테스트는 에이전트가 볼 수 없는 확인용 폴더에 두고, 저장소에 넣지 않는다. 결과만 설계 문서에 적는다(리드 판단).

### 변경 파일
- `knowledge/semantic/design/Team.md`(11절), `knowledge/index.md`
- `src/projinit/check_tasks.py`, `tests/unit/test_events.py`, `src/projinit/templates/knowledge/procedural/TaskRule.md`(4.14), 공통 파일
- `knowledge/prospective/Issue.md`, `knowledge/episodic/`(기록, 사건 기록)

### 결과
- 같은 과제를 팀과 혼자로 두 번 비교했다. 두 과제 모두 품질은 같았고, 팀은 비용이 약 2~2.6배, 테스트가 더 많고 과정이 기록에 남았다. 동시에 할 수 있는 과제에서 시간은 혼자와 비슷했다.
- 진행 중인 마일스톤을 고를 때 같은 날 시작한 태스크의 동률을 고쳤다.

### 검증
- 숨긴 테스트를 기준 구현으로 먼저 확인했다(API 35/35, 화면 13/13).
- `uv run projinit check`: 모든 검사와 테스트 통과.
