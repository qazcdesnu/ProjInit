# blackboard

이 문서는 리드가 작업자에게 주는 지금의 작업 기억이다. 형식은 [팀 규칙](../procedural/TeamRule.md#3-blackboard)을 따르며 리드만 쓴다. 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.

## 맡긴 일

### M24-T2 → core
- 목표: 전체 테스트 실행 시간(현재 ~150초, I60)을 30초대 이하로 단축한다.
- 범위: `tests/run.py` 신설(표준 라이브러리 병렬 모듈 러너), `tests/scenario/project.py`의 `assert_caught` 단일 검사기 실행과 인프로세스 CLI 도우미, `tests/scenario/test_commit_rules.py` 인프로세스 전환, `tests/unit/test_upgrade.py`·`tests/unit/test_managed.py` 기준본 재사용, `tests/unit/test_replay.py`의 `VerifyTest` 시나리오 병렬화, `knowledge/semantic/design/Checkers.md#5-테스트`·`#51-시나리오-테스트` 업데이트. (`projinit.toml`과 `Architecture.md`는 리드가 갱신)
- 완료 조건: `uv run --offline python -m tests.run` 전체 통과 및 실행 시간 실측, `check_pointers`/`check_docs`/`test_system`(`PortableSourceTest`) 통과
- 참고: `knowledge/semantic/design/Checkers.md#5-테스트`, `knowledge/semantic/Architecture.md#3-테스트`, S5(새 의존성 금지), 모든 `read_text`/`write_text`에 `encoding="utf-8"` 필수
- 고칠 점: (1) `VerifyTest.test_every_scenario_can_tell_answers_apart`의 `"start"` 검사를 별도 복사본에서 실행해 `start.root` 병렬 `copytree` 경합 제거, (2) `FirstRunTest.failed`에서 `_play`가 `BuildError`를 내도 `start.folder / script.stem`을 `remove_tree`로 정리, (3) `tests/run.py`에서 무거운 모듈(`test_replay`, `test_records`, `test_task_rules`, `test_words`, `test_check_rules`)을 `TestCase` 클래스 단위로 펼쳐 30~45초대 목표 달성

### M24-T4 → metrics
- 목표: 8개 모듈에 흩어진 `claude`·`codex`·`antigravity` 에이전트별 분기를 단일 `AgentAdapter` 레지스트리(`src/projinit/agents.py`)로 통합한다.
- 범위: `src/projinit/agents.py`(신설), `src/projinit/check_hooks.py`, `src/projinit/template.py`, `src/projinit/run_checks.py`, `src/projinit/init.py`, `src/projinit/check_template.py`, `src/projinit/check_rules.py`, `src/projinit/session_context.py`, `tests/unit/test_agents.py`(신설), `knowledge/semantic/design/Agents.md`.
- 완료 조건: 기존 공개 심볼·호환성 표면(`tests.compat`) 유지, `test_agents`·`test_antigravity`·`test_check_hooks`·`test_template`·`test_check_template`·`test_init`·`test_run_checks`·`test_check_rules`·`test_system` 및 `check_docs`·`check_pointers` 통과
- 참고: `knowledge/semantic/design/Agents.md`, `tests/unit/surface-1.0.json`, `Checkers.md`는 M24-T2가 사용 중이므로 건드리지 말 것

## 공유 요약

### 지금 상태
M24(검사·CI 속도와 구조 정비)를 `m24-speed-and-polish` 브랜치에서 진행 중. M24-T1(검사기 8종 1.48초 단축)과 I79(`projinit.agents`에 `antigravity` 추가)는 커밋 완료. M24-T2(테스트 속도/I60)와 M24-T3(CI 워크플로)를 병렬 진행 중.

이전: M20(처음 쓰는 경험과 도움말)을 닫고 0.14.0을 준비했다. 도움말 원본(`src/projinit/help/ko/`), `projinit help`·`status`, `guide` skill, 첫 작업의 설정 안내, 웹 시작 문장이 들어갔다. 설계는 `knowledge/semantic/design/Guide.md`, 릴리스 절차는 `knowledge/semantic/design/Package.md` 11절이다.

### 작업 순서
- 설계 문서를 먼저 고치고, 공개 심볼의 목업(`@stub: <작업 ID>`)을 만든 뒤 구현하고 표시를 지운다. 공개 심볼마다 자기 설계 문서의 절을 가리키는 `@doc:`을 두고, 그 문서가 심볼을 링크한다. 한국어 문서, 영어 docstring을 쓴다. 새 의존성은 넣지 않는다(S5).
- 두 작업이 같은 작업 트리에서 함께 돈다. 상대가 고치는 중인 파일 때문에 전체 검사가 실패하면 자기 파일의 문제인지 먼저 가린다. 테스트는 모듈을 네다섯 묶음으로 나눠 한 번에 동시에 돌린다.
- git 쓰기는 리드만 한다. 임시 저장소를 만드는 코드는 그 폴더가 저장소의 루트인지 확인한 뒤에만 커밋한다.
