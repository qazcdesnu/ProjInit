# 완료

이 문서는 끝난 작업의 상세 기록이다. 최신 기록이 맨 위에 온다. 기록 형식은 [작업 관리 규칙](../procedural/TaskRule.md#5-기록-형식)을 따르며, 할 일 목록은 [로드맵](../prospective/Roadmap.md)과 [이슈](../prospective/Issue.md)에 있다. 닫힌 마일스톤의 기록은 [작업 관리 규칙](../procedural/TaskRule.md#47-완료-기록-보관)에 따라 보관 문서로 옮긴다. 보관 문서: [M0 규칙 체계 정비](Done-M0.md), [M1 검사기 패키지](Done-M1.md), [M2 초기화](Done-M2.md), [M3 갱신](Done-M3.md), [M4 첫 적용](Done-M4.md), [M5 갱신](Done-M5.md), [M6 자료 폴더](Done-M6.md), [M7 테스트 체계](Done-M7.md), [M8 Codex 지원](Done-M8.md), [M10 긴 자율 작업](Done-M10.md). 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.

## M11-T6 검색 색인

- 시작일: 2026-12-15
- 완료일: 2026-12-15
- 근거 문서: [장기 메모리 설계](../semantic/design/Memory.md#5-검색-색인-m11-t6)
- 참고 자료: 없음
- 관련 이슈: I34, I38

### 계획
- 장기 메모리 설계 5절을 역색인 검색으로 고쳐 쓰고, 검사기 설계에 검색 모듈 절을 더한다.
- 검색 단위(사실 항목, 사건, 완료 기록의 절, 설계 문서의 절)를 뽑아 SQLite FTS5 메모리 색인에 넣고 BM25로 찾는 `memory search` 명령을 만든다. 종류 거르기와 대체된 사실 숨기기를 둔다.
- 작업 관리 규칙의 시작 절차와 절차 skill 표에 `recall` skill을 더하고 두 에이전트의 skill을 만든다. README에 사용법을 적는다.
- 테스트를 더한다.

### 진행 기록
- 2026-12-15: 작업 방식을 설명했다. 사용자가 임베딩 대신 역색인으로 하자고 하고 semantic memory가 꼭 필요한지 물었다(E8). `knowledge/`를 재 보니 35개 파일, 616KB, 절 165개였고, 표준 라이브러리 SQLite FTS5로 메모리에 색인을 만드는 데 18ms, 검색에 1ms 미만이 걸렸다. trigram 분할은 두 글자 한국어 단어를 찾지 못했고, 띄어쓰기 분할과 앞부분 일치는 조사가 붙은 말도 찾았다. 이 결과로 바꾼 계획을 사용자가 정했다(E9).
- 2026-12-15: 장기 메모리 설계 5절을 역색인 검색으로 고쳐 쓰고, 작업 관리 규칙(시작 절차, 절차 skill 표), 검증 도구 17절, 에이전트·검사기 설계, `recall` skill 템플릿을 쓴 뒤 `memory.py` 목업을 만들었다.
- 2026-12-15: `memory.py`를 구현하고 테스트를 더했다. 이 저장소에서 "mem0 색인", "유료 임베딩", "blackboard 작업자", "반려 기준", "docs_backup 삭제", "M11-T2"로 찾아 모두 맞는 항목이 상위 3개 안에 들었다. README에 사용법을 적었다.
- 2026-12-15: 완료 절차에 따라 `facts` 절차를 밟았다. 검색 구성 결정은 장기 메모리 설계 5.1절에 있어 올리지 않았고, 설계 문서에 없는 일반적인 선호(가벼운 방식을 먼저 고름)를 S5로 올렸다. S1은 그대로 유효하다.

### 결정 사항
- 검색은 임베딩 없이 SQLite FTS5 역색인(BM25, 앞부분 일치)으로 하고, 색인 파일을 저장하지 않고 검색할 때마다 메모리에 만든다. 선택 의존성과 모델 내려받기가 없다(사용자 결정, E9). I38의 임베딩 계획을 대신한다.
- 사실·결정 목록은 필요하다. 지금 유효한 결정을 답하는 곳이고 리드의 결정 충돌 판단 근거다. 항목이 적은 동안은 작업을 시작할 때 통째로 읽는다(사용자 결정, E9).
- 진행 중·완료 기록은 `###` 절마다 한 단위로 나누고, 기록 머리(시작일·근거 문서 등)도 한 단위로 둔다. 결과 하나가 너무 길지 않고, 결과의 ID에 절 이름이 붙어 무엇이 맞았는지 바로 보인다(리드 판단).
- 검색어는 낱말마다 앞부분 일치로 찾고 OR로 잇는다. AND로 하면 낱말 하나가 다른 꼴로 적힌 기록을 통째로 놓친다(리드 판단).

### 변경 파일
- `src/projinit/memory.py`(새로 만듦), `src/projinit/cli.py`, `tests/unit/test_memory.py`(새로 만듦)
- `src/projinit/templates/.claude/skills/recall/SKILL.md`, `src/projinit/templates/.agents/skills/recall/SKILL.md`(새로 만듦), `src/projinit/template.py`, `tests/unit/test_init.py`, `tests/unit/test_template.py`
- `src/projinit/templates/knowledge/procedural/TaskRule.md`(4.1, 4.16), `src/projinit/templates/knowledge/procedural/VerificationTools.md`(17절), 공통 파일(`init --refresh-common`, `.claude/skills/recall/` 포함)
- `knowledge/semantic/design/Memory.md`(1, 3, 5, 7절), `knowledge/semantic/design/Checkers.md`(18절), `knowledge/semantic/design/Agents.md`, `README.md`
- `knowledge/semantic/Facts.md`(S5), `knowledge/episodic/Events-M11.md`(E8, E9), `knowledge/prospective/Roadmap.md`, `knowledge/episodic/Ongoing.md`, `knowledge/episodic/Done.md`

### 결과
- `projinit memory search`가 semantic(사실 항목, 설계 문서의 절)과 episodic(사건, 작업 기록의 절)을 찾아 파일·줄·ID·날짜와 맞은 부분을 보여 준다. 표준 라이브러리 SQLite FTS5 역색인과 BM25 순위를 쓰고, 색인을 저장하지 않으며 모델과 추가 의존성이 없다. 대체된 사실은 `--all`일 때만 나온다.
- 작업 시작 절차(4.1)가 사실·결정 목록을 읽고 `recall` skill로 관련 결정과 사건을 찾게 했다. `recall`은 Claude Code(`/recall`)와 Codex(`$recall`)에 같은 본문으로 있다.
- 뜻이 같은 다른 말은 찾지 못한다. `recall` skill이 검색어를 바꿔 다시 찾게 한다.

### 검증
- `uv run projinit check`: 모든 검사와 테스트 통과.
- 이 저장소의 실제 기록에서 시험 검색 여섯 개가 모두 맞는 항목을 상위 3개 안에 올렸다.

## M11-T5 procedural memory

- 시작일: 2026-12-15
- 완료일: 2026-12-15
- 근거 문서: [장기 메모리 설계](../semantic/design/Memory.md#21-procedural)
- 참고 자료: 없음
- 관련 이슈: I34

### 계획
- 장기 메모리 설계 2.1절에 절차 skill의 형식(이름·설명, 본문은 단계와 따르는 규칙 절), 배치(Claude Code `.claude/skills/`, Codex `.agents/skills/`, 두 본문은 같음), 목록을 두는 곳, 검사를 정하고 검사기 설계에 skill 검사를 더한다.
- 첫 skill로 사실·결정 목록 정리(`facts`)와 사건 기록(`events`)을 템플릿에 만들고, 작업 관리 규칙의 완료 절차와 사건·사실 절에서 부르게 한다.
- skill 형식(이름이 폴더와 같음, 설명), 두 에이전트 skill의 짝과 본문 일치를 검사하고 테스트를 더한다.

### 진행 기록
- 2026-12-15: 사용자가 사실·결정 목록을 쓰는 과정을 정해 두고 필요할 때 Claude Code나 Codex에서 그대로 작업하게 하자고 했다(E6). 이것이 M11-T5의 skill이라고 설명했고, 사용자가 첫 대상을 리드가 정하라고 했다(E7).
- 2026-12-15: 작업 관리 규칙 4.16(절차 skill)과 완료 절차, 검증 도구, 장기 메모리 설계 2.1절, 에이전트·검사기 설계를 쓰고 `facts`·`events` skill 템플릿과 skill 검사 목업을 만들었다.
- 2026-12-15: skill 검사(`check_skills`)를 구현하고 테스트를 더했다. 완료 절차에 따라 `facts` 절차를 밟았는데, 이 작업의 결정은 모두 장기 메모리 설계 2.1절에 적혀 있어 사실·결정 목록에 올릴 것이 없었다.

### 결정 사항
- 첫 skill은 사실·결정 목록 정리(`facts`)와 사건 기록(`events`)이다. 작업자 보고와 리드 검토 절차(I35)는 보고 형식과 팀 구조가 M9-T8에서 정해진 뒤 M9에서 만든다(리드 판단, E7).
- 기존 `/start`·`/workflow`·`/review` 명령은 그대로 둔다. 새 절차는 에이전트가 스스로도 부를 수 있도록 Claude Code skill로 만든다(리드 판단, E7).
- skill 목록은 따로 인덱스 문서를 두지 않고 작업 관리 규칙 4.16의 표로 둔다. 공통 규칙 문서라 모든 프로젝트에서 같다(리드 판단).
- skill 형식과 두 에이전트의 짝은 공통 파일과 함께 템플릿 일치 검사기가 검사한다. 프로젝트 고유 skill도 같은 형식을 따른다(리드 판단).

### 변경 파일
- `src/projinit/templates/.claude/skills/{facts,events}/SKILL.md`, `src/projinit/templates/.agents/skills/{facts,events}/SKILL.md`(새로 만듦), `src/projinit/template.py`
- `src/projinit/templates/knowledge/procedural/TaskRule.md`(4.3, 4.14, 4.15, 4.16), `src/projinit/templates/knowledge/procedural/VerificationTools.md`(14절), 공통 파일(`init --refresh-common`, `.claude/skills/` 포함)
- `src/projinit/check_template.py`, `tests/unit/test_check_template.py`, `tests/unit/test_template.py`, `tests/unit/test_init.py`
- `knowledge/semantic/design/Memory.md`(2.1절), `knowledge/semantic/design/Agents.md`, `knowledge/semantic/design/Checkers.md`(14절)
- `knowledge/episodic/Events-M11.md`, `knowledge/prospective/Roadmap.md`, `knowledge/episodic/Ongoing.md`, `knowledge/episodic/Done.md`

### 결과
- 작업 절차를 skill로 두는 규칙(작업 관리 규칙 4.16)과 첫 skill 둘이 생겼다. `facts`는 사실·결정 목록에 항목을 올리거나 대체하고, `events`는 사건 기록에 사건을 적는다. Claude Code(`/facts`, `/events`)와 Codex(`$facts`, `$events`)에 같은 본문으로 있고, 에이전트가 완료할 때나 사건이 생겼을 때 스스로 부른다.
- 템플릿 일치 검사기가 skill의 `name`·`description`과, 두 에이전트를 켰을 때 짝과 본문 일치를 검사한다.
- 작업자 보고와 리드 검토 skill은 M9에서 만든다.

### 검증
- `uv run projinit check`: 모든 검사와 테스트 통과.
- 이 세션에서 refresh 직후 `facts`·`events` skill이 Claude Code에 skill로 잡히는 것을 확인했다.

## M11-T4 semantic memory

- 시작일: 2026-12-15
- 완료일: 2026-12-15
- 근거 문서: [장기 메모리 설계](../semantic/design/Memory.md#22-semantic)
- 참고 자료: 없음
- 관련 이슈: I34, I35

### 계획
- 장기 메모리 설계 2.2절에 사실·결정 목록(`knowledge/semantic/Facts.md`)의 항목 형식(ID `S<n>`, 종류, 내용, 등록일, 근거, 상태), 대체 방법, 언제 항목을 올리는지, 로드맵·이슈·진행 중·완료·사건 기록과의 관계, 기존 결정의 이전 기준을 정한다. 검사기 설계에 사실 검사를 더한다.
- 공통 규칙(작업 관리 규칙)에 사실·결정 목록 절을 더하고 공통 문서를 다시 쓴다.
- 작업 관리 검사기에 항목 형식, 번호, 근거 ID, 대체 관계, 마지막 커밋과의 비교(내용은 그대로, 상태는 유효에서 대체됨으로만)를 검사하게 하고 테스트를 더한다.
- 이 저장소의 기존 결정 가운데 기준에 맞는 것을 항목으로 옮긴다.

### 진행 기록
- 2026-12-15: 사용자에게 문서 이름과 기존 결정의 이전 기준을 물었다. 사용자가 둘 다 권장안을 골랐다(E4, E5).
- 2026-12-15: 작업 관리 규칙 4.15·6.11, 검증 도구, 인덱스, 장기 메모리 설계 2.2절, 검사기 설계 6.2절을 쓰고 `facts.py`의 목업을 만들었다.
- 2026-12-15: `facts.py`와 작업 관리 검사기의 사실·결정 목록 검사를 구현하고 단위·시나리오 테스트를 더했다. 기존 결정 가운데 기준에 맞는 네 가지(비용 원칙, 팀은 서브에이전트, 리드·blackboard 구조, M11 다음 M9)를 S1~S4로 옮겼다.

### 결정 사항
- 사실·결정 목록 문서 이름은 `Facts.md`다(사용자 결정, E4).
- 기존 결정은 아직 유효하고 그 작업 뒤에도 영향을 주며 규칙·설계 문서에 적혀 있지 않은 것만 항목으로 옮긴다. 문서에 적힌 것은 그 문서가 정본이라 중복하지 않는다(사용자 결정, E5).
- 옮긴 항목의 등록일은 옮긴 날이고, 근거는 그 결정을 내린 작업 ID다. 그때는 사건 기록이 없어 사건 ID가 없으므로 옮긴 항목은 모두 `결정`이다.
- 다른 기존 결정은 옮기지 않았다. 문서 이름·형식·작업 방식에 관한 결정은 규칙·설계 문서에 이미 있고, 마일스톤 순서(M10·M8-T3를 M9보다 먼저)는 이미 끝나 다른 작업에 영향이 없다. `docs_backup/` 삭제는 이슈 I40이 맡는다.

### 변경 파일
- `src/projinit/templates/knowledge/procedural/TaskRule.md`(1절 표, 4.15, 6.11), `src/projinit/templates/knowledge/procedural/VerificationTools.md`, `src/projinit/templates/knowledge/index.md`, 공통 문서(`init --refresh-common`)
- `knowledge/semantic/design/Memory.md`(2.2절), `knowledge/semantic/design/Checkers.md`(6.2절, 11절)
- `src/projinit/facts.py`(새로 만듦), `src/projinit/check_tasks.py`, `src/projinit/config.py`
- `tests/unit/test_facts.py`(새로 만듦), `tests/scenario/test_task_rules.py`
- `knowledge/semantic/Facts.md`(새로 만듦), `knowledge/index.md`, `knowledge/episodic/Events-M11.md`, `knowledge/prospective/Roadmap.md`, `knowledge/episodic/Ongoing.md`, `knowledge/episodic/Done.md`

### 결과
- 작업 뒤에도 다시 쓸 사실·결정·선호를 사실·결정 목록에 `S<n>` 항목으로 모으는 규칙과 검사가 생겼다. 항목은 근거(작업·사건·검토 항목 ID)를 가지며, 바뀌면 옛 항목의 상태만 `대체됨, S<m>`으로 바꾸고 새 항목을 더한다.
- 로드맵·이슈(할 일), 진행 중·완료(한 일과 그때의 결정), 사건 기록(누가 정했나), 사실·결정 목록(지금 참인 것)의 역할을 규칙에 적었다.
- 이 저장소의 사실·결정 목록에 기존 결정 네 가지를 옮겼다. M9-T8 설계와 리드의 "기존 결정과 충돌" 판단이 이 목록을 쓴다.

### 검증
- `uv run projinit check`: 모든 검사와 테스트 통과.
- 단위 테스트가 항목 해석, 형식·번호·근거·대체 관계, 마지막 커밋과의 비교(상태만 앞으로 바뀜, 링크 대상은 바뀌어도 됨)를 확인하고, 시나리오 테스트가 실제 프로젝트에서 같은 위반을 잡는지 확인한다.

## M11-T3 episodic memory

- 시작일: 2026-12-15
- 완료일: 2026-12-15
- 근거 문서: [장기 메모리 설계](../semantic/design/Memory.md#23-episodic)
- 참고 자료: 없음
- 관련 이슈: I34, I35

### 계획
- 장기 메모리 설계 2.3절에 상호작용 사건 기록의 형식(ID `E<n>`, 날짜, 관련 작업 ID, 누가 누구에게, 종류, 요약, 근거, 반려면 기준과 고칠 점), 파일 나누기, 기록 범위, 쓰는 사람을 정하고, 검사기 설계에 사건 검사를 더한다.
- 공통 규칙(작업 관리 규칙)에 사건 기록 절을 더하고 공통 문서를 다시 쓴다.
- 작업 관리 검사기에 사건 형식, 파일 위치, 덧붙이기만 했는지를 검사하게 하고 테스트를 더한다.
- 이 저장소에서 M11-T3의 사건부터 실제로 기록한다.

### 진행 기록
- 2026-12-15: 작업 방식을 설명했다. 사용자가 사건 파일을 월별이 아니라 마일스톤 단위로 나누자고 했고, 이어서 관련 마일스톤이 아니라 사건이 생긴 때 진행 중인 마일스톤을 기준으로 하라고 정했다.
- 2026-12-15: 사용자가 권장안(요약해 적기, 기록 범위, 진행 중 태스크가 없을 때의 마일스톤)을 그대로 쓰라고 했다. 작업 관리 규칙 4.14·6.10, 검증 도구, 장기 메모리 설계 2.3절, 검사기 설계 6.1절을 쓰고 사건 모듈 `events.py`와 검사 함수의 목업을 만들었다.
- 2026-12-15: 사건 모듈과 작업 관리 검사기의 사건 검사(형식, 번호, 위치, 덧붙이기만, 사용자 결정의 사건 ID)를 구현하고 단위·시나리오 테스트를 더했다. 이 저장소의 사건 기록 `Events-M11.md`를 만들어 이 작업의 사용자 결정(E1~E3)부터 적었다.

### 결정 사항
- 사건 기록 파일은 마일스톤마다 하나(`Events-M<n>.md`)이고, 사건은 그것이 생긴 때 진행 중인 마일스톤의 파일에 적는다. 이슈 사건과 다른 마일스톤에 관한 결정도 같다. 어느 마일스톤 진행 중에 일이 시작됐는지가 더 중요하기 때문이다(사용자 결정).
- 사건은 에이전트가 요약해 적고(사용자 입력 원문을 hook으로 남기지 않는다), 결정·방향을 바꾼 요청·맡김·보고·수락·반려만 적는다. 단순 승인은 적지 않는다(사용자 결정).
- 진행 중인 태스크(`[~]`)가 없을 때의 사건은 가장 최근에 시작한 태스크의 마일스톤에 적는다(사용자 결정).
- 위 세 결정의 사건은 E1, E2, E3이다(사용자 결정, E1, E2, E3).

### 변경 파일
- `src/projinit/templates/knowledge/procedural/TaskRule.md`(4.2, 4.14, 6.10, 1절 표), `src/projinit/templates/knowledge/procedural/VerificationTools.md`, 공통 문서(`init --refresh-common`)
- `knowledge/semantic/design/Memory.md`(2.3절), `knowledge/semantic/design/Checkers.md`(6절, 6.1절, 11절)
- `src/projinit/events.py`(새로 만듦), `src/projinit/check_tasks.py`, `src/projinit/config.py`
- `tests/unit/test_events.py`(새로 만듦), `tests/scenario/test_task_rules.py`
- `knowledge/episodic/Events-M11.md`(새로 만듦), `knowledge/index.md`, `knowledge/prospective/Roadmap.md`, `knowledge/episodic/Ongoing.md`, `knowledge/episodic/Done.md`

### 결과
- 사용자·에이전트 사이의 사건(요청, 결정, 맡김, 보고, 수락, 반려, 사용자에게 올림)을 마일스톤마다 하나인 사건 기록에 `E<n>`으로 남기는 규칙과 검사가 생겼다. 사건은 생긴 때 진행 중인 마일스톤의 문서에 적고 덧붙이기만 한다.
- 반려 사건은 I35의 반려 기준 다섯 가지 중 하나와 고칠 점을 가져야 한다. M9의 리드 검토가 이 형식을 쓴다.
- 결정 사항에 새로 적는 사용자 결정은 사건 ID를 함께 적어야 해서, 작업 기록에서 결정의 출처로 갈 수 있다.
- 이 저장소는 M11-T3의 사용자 결정부터 사건을 기록한다.

### 검증
- `uv run projinit check`: 모든 검사와 테스트 통과(테스트 352개).
- 단위 테스트가 사건 해석, 형식·번호·문서 이름, 위치, 덧붙이기만, 진행 중인 마일스톤 판단, 사용자 결정의 사건 ID를 확인하고, 시나리오 테스트가 실제 프로젝트에서 같은 위반을 잡는지 확인한다.

## M11-T2 메모리 계층과 파일 시스템 정비

- 시작일: 2026-12-15
- 완료일: 2026-12-15
- 근거 문서: [장기 메모리 설계](../semantic/design/Memory.md#4-옮기기-m11-t2)
- 참고 자료: 없음
- 관련 이슈: I34

### 계획
- 설계 문서에 이 저장소의 이관 방식(`docs/`를 백업으로 두고 복사)과 이관 모듈, 바뀌는 설정·경로 함수를 적는다.
- 설정 `paths.docs`를 `paths.knowledge`로 바꾸고, 문서 이름마다 메모리 종류 폴더를 정하는 경로 함수를 만든다. 검사기들이 그 함수로 문서를 찾게 한다.
- 링크와 `@doc:` 포인터를 새 위치로 다시 계산하는 이관 모듈을 만든다. 옮기는 커밋에서 기록 보존 검사가 옛 경로와 비교하게 한다.
- 템플릿을 `knowledge/<종류>/` 구조로 옮기고 공통 규칙 문서·진입 문서·hook·명령·PR 템플릿·README의 경로 문구를 고친다.
- 이 저장소의 `docs/`를 `knowledge/`로 복사해 이관하고 테스트를 새 구조로 고친다.
- `upgrade`가 이미 초기화한 프로젝트를 옮기게 한다.

### 진행 기록
- 2026-12-15: 사용자가 `docs/`는 백업으로 두고 내용을 복사해 `knowledge/`로 이관하라고 했다. `docs/`를 쓰는 코드(모듈 19개, 포인터 310개)와 테스트(약 400곳)를 조사했다.

- 2026-12-15: 설정 키를 `paths.knowledge`로 바꾸고 문서 이름마다 종류 폴더를 정하는 경로 함수(`doc_kind`, `Project.doc_path`)를 만들어 검사기가 모두 그것으로 문서를 찾게 했다. 기록 보존 검사는 `HEAD`에 새 경로가 없으면 옛 `docs/` 경로와 비교한다.
- 2026-12-15: 이관 모듈(링크·`@doc:` 포인터 다시 계산, 설정 키 바꾸기, 복사·이동)을 만들고 템플릿을 `knowledge/<종류>/`로 옮겼다. 선택 링크처럼 아직 없는 문서로 가는 링크도 옮기도록 대응 함수를 옛 폴더 아래 모든 경로로 넓혔다.
- 2026-12-15: 이 저장소를 복사 방식으로 이관하고 공통 문서를 다시 썼다. 테스트의 경로와 상대 링크를 새 구조에 맞게 고치고 이관 테스트를 더했다. `upgrade`가 옛 구조 프로젝트를 먼저 옮기게 했고, 사용자 지정 옛 폴더 이름(`paths.docs` 값)도 따르게 했다.
- 2026-12-15: 사용자가 정리해 준 에이전트 메모리 오픈소스 비교표를 조사했다. 검색 색인은 mem0 대신 얇은 자체 색인을 쓰기로 해 M11-T6에서 다룬다(별도 이슈로 기록).

### 결정 사항
- 이 저장소는 `docs/`를 옮기지 않고 복사해 이관한다. `docs/`는 이관 전 상태의 백업으로 커밋된 채 두고, 검사기는 보지 않으며 아무도 고치지 않는다. 지우는 일은 사용자가 정할 때 이슈로 한다(사용자 결정).

- 이관한 문서의 지금 위치는 종류 폴더 아래 같은 이름이고(`docs/TaskRule.md` → `knowledge/procedural/TaskRule.md`), 완료 기록 안의 옛 경로 문구는 그때의 사실이므로 고치지 않는다.
- `upgrade`는 실행 명령 설정과 커밋하지 않은 변경을 먼저 확인하고, 옛 구조면 이동 방식으로 이관한 뒤 버전을 올린다. 다른 프로젝트에는 백업을 남기지 않는다(git 이력이 백업이다).

### 변경 파일
- `docs/Ongoing.md`, `docs/Roadmap.md`, `docs/design/Memory.md`, `docs/design/Checkers.md`
- `src/projinit/config.py`, `src/projinit/migrate.py`
- `knowledge/` 전체(이 저장소의 `docs/`를 복사해 이관), `docs/` 백업(이관 시점 그대로)
- `knowledge/semantic/design/Memory.md`, `knowledge/semantic/design/Checkers.md`, `knowledge/semantic/design/{Templates,Package,LongRun,Materials}.md`, `knowledge/semantic/Architecture.md`, `knowledge/index.md`, `knowledge/prospective/Roadmap.md`, `knowledge/episodic/Ongoing.md`, `knowledge/episodic/Done.md`
- `src/projinit/config.py`, `src/projinit/migrate.py`, `src/projinit/upgrade.py`, `src/projinit/template.py`, 검사기와 `doclib.py`·`session_context.py`·`run_checks.py` 등 경로를 쓰는 모듈
- `src/projinit/templates/knowledge/`(옛 `templates/docs/`), 템플릿의 진입 문서·hook·명령·skill·PR 템플릿·CI·`projinit.toml`
- `CLAUDE.md`, `README.md`, `projinit.toml`, 공통 문서(`init --refresh-common`)
- `tests/`(경로와 링크), `tests/unit/test_migrate.py`(새로 만듦)

### 결과
- 문서가 지식 저장소 `knowledge/` 아래 procedural·semantic·episodic·prospective 폴더로 나뉘었다. 검사기, 템플릿, 새로 초기화하는 프로젝트, `upgrade`로 올리는 프로젝트 모두 새 구조를 쓴다.
- 이 저장소의 `docs/`는 이관 전 백업으로 남았고 검사기는 보지 않는다.

### 검증
- `uv run projinit check`: 모든 검사와 테스트 통과(테스트 336개).
- 이관 테스트가 경로 대응, 링크·포인터 고치기, 복사·이동, 사용자 지정 옛 폴더 이름, `upgrade`의 이관을 확인한다.

## M11-T1 장기 메모리 상세 설계

- 시작일: 2026-12-15
- 완료일: 2026-12-15
- 근거 문서: [제품 비전](../semantic/ProductVision.md#3-핵심-요구사항)
- 참고 자료: 없음
- 관련 이슈: I34, I35

### 계획
- 메모리 종류(procedural, semantic, episodic)의 경계와 바뀌는 방식, 지금 문서와의 관계를 정한다(I34).
- 메모리 계층 폴더 구조와 옮기는 방법(설정, 링크, 기록 보존 검사, upgrade)을 정한다.
- 문서가 정본이고 mem0는 검색 색인인 구성과 비용 없는 구성(LLM 없이 저장, 로컬 임베딩)을 정한다.
- 팀 검토(I35)의 반려 기준이 어떤 메모리를 쓰는지 정한다.
- 상세 설계 문서 `docs/design/Memory.md`를 쓰고 인덱스에 링크한다. 사용자와 쟁점을 정한 뒤 M11-T2 이후의 범위를 확정한다.

### 진행 기록
- 2026-12-15: 사용자가 메모리 구조를 정비한 뒤 에이전트 팀(M9)을 구현하기로 했다. 작업 관리 규칙, 기록 보존 검사, 설정 형식을 읽고 설계 초안을 썼다.
- 2026-12-15: 쟁점 셋을 물었다. 사용자는 `memory`라는 이름이 헷갈릴 수 있다며 다른 이름을 검토하라고 했고, 기록만이 아니라 모든 문서를 옮기며 `docs/`는 없어진다고 했다.
- 2026-12-15: 최상위 폴더 이름 후보(knowledge, engram, records, memory)와 계획 문서의 자리를 다시 물었다. `knowledge/`와 네 번째 종류 prospective가 정해졌다. 설계 문서를 이 결정대로 고쳐 쓰고 M11-T2 이후의 범위를 확정했다.

### 결정 사항
- 문서가 정본이고 mem0는 다시 만들 수 있는 검색 색인이다(사용자 결정).
- LLM과 임베딩에 돈을 쓰지 않는다(사용자 결정). 구독 토큰을 다른 도구에서 쓰는 것은 약관 위반이라, mem0에는 LLM 추출 없이(`infer=False`) 넣고 임베딩은 로컬 모델을 쓴다.
- I34의 연결 작업을 설계 태스크(M11-T1)에서 기능을 끝내는 태스크(M11-T7)로 옮긴다. M10과 같이, 설계만 끝났을 때 이슈가 완료로 보이지 않게 하기 위해서다.
- `docs/`의 모든 문서를 옮기고 `docs/`는 없앤다(사용자 결정).
- 최상위 폴더 이름은 `knowledge/`다(사용자 결정). `memory`는 Claude Code가 `CLAUDE.md`와 자동 메모리를 부르는 이름과 겹친다.
- 계획 문서(로드맵, 이슈, 검토 대기 목록)는 네 번째 종류 prospective로 `knowledge/prospective/`에 둔다(사용자 결정). 규칙 문서는 procedural, 명세 문서는 semantic, 작업 기록은 episodic 폴더로 간다([장기 메모리 설계](../semantic/design/Memory.md#3-폴더-구조)).

### 변경 파일
- `docs/design/Memory.md`, `docs/index.md`, `docs/Roadmap.md`, `docs/Ongoing.md`, `docs/Issue.md`

### 결과
- [장기 메모리 설계](../semantic/design/Memory.md)를 썼다. 모든 문서를 `knowledge/`의 procedural·semantic·episodic·prospective 폴더로 옮기는 구조와 방법, 문서 정본과 비용 없는 mem0 검색 색인, 팀 검토가 쓰는 메모리를 정했다.
- M11-T2~T7의 범위가 정해졌다. I34의 연결 작업을 M11-T7로 옮겼다.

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

