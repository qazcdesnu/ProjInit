# 로드맵

이 문서는 ProjInit의 할 일을 마일스톤(M)과 태스크(T)로 나눈 목록이다. 각 태스크는 한 줄로 무엇을 할지만 적는다. ID와 상태 표기, 작업 흐름은 [작업 관리 규칙](../procedural/TaskRule.md)을 따르고, 진행 중인 작업의 상세는 [진행 중](../episodic/Ongoing.md)에, 끝난 작업의 상세는 [완료](../episodic/Done.md)에 있다. 목표와 요구사항은 [제품 비전](../semantic/ProductVision.md)에 있다. 1.0 이후의 후보(속도 개선, Rust 모듈 교체 검토)는 [v1.0 비전 12절](../semantic/vision/VisionV1.md#12-10-이후에-할-일)에 있으며, 1.0 뒤 마일스톤을 계획할 때 넣는다. 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.

## M0 규칙 체계 정비

- [x] M0-T1 AgentVis의 공통 규칙 문서와 검사기를 출발점으로 복사
- [x] M0-T2 미결정 사항 결정 (대상 언어, 강제 방식, 배포 방식)
- [x] M0-T3 검사기 자동 실행 규칙 (Claude Code Stop hook, git pre-commit)
- [x] M0-T4 작은 작업을 위한 가벼운 작업 경로 규칙과 검사기 반영
- [x] M0-T5 완료 문서 보관(마일스톤 단위 분리) 규칙과 검사기 반영
- [x] M0-T6 커밋 메시지와 작업 ID 연결 규칙과 검사기
- [x] M0-T7 상호 참조 검사 강화 (모듈 docstring만으로 통과하는 문제)
- [x] M0-T8 개발 언어에 독립적인 포인터 규약과 검사기 (Python AST 의존 제거)

## M1 검사기 패키지

- [x] M1-T1 패키지 구성 상세 설계
- [x] M1-T2 검사기를 설치 가능한 패키지로 전환
- [x] M1-T3 hook이 부르는 `projinit` 실행 진입점 (`check`, `commit-msg`)
- [x] M1-T4 검증 도구 문서를 공통 문서와 검사기 설계 문서로 분리

## M2 초기화

- [x] M2-T1 템플릿 구성 상세 설계 (공통 규칙과 프로젝트 고유 문서의 경계)
- [x] M2-T2 `projinit init` 명령
- [x] M2-T3 초기화할 때 강제 장치 설치
- [x] M2-T4 첫 세션에서 만들 프로젝트를 묻고 제품 비전과 첫 로드맵을 채우는 시작 안내
- [x] M2-T5 템플릿 원본 만들기 (공통 문서 분리, 시스템 구조 문서, 템플릿 테스트)
- [x] M2-T6 템플릿 일치 검사와 버전 일치 검사
- [x] M2-T7 `v0.1.0` 릴리스와 빈 폴더에서 처음부터 끝까지 시험

## M3 갱신

- [x] M3-T1 템플릿·검사기 버전 관리 상세 설계 (취소)
- [x] M3-T2 `projinit upgrade` 명령 (취소)
- [x] M3-T3 ProjInit 저장소 자신을 `projinit check`·`upgrade` 대상으로 두고 공통 규칙 원본과의 일치를 검사 (취소)

## M4 첫 적용

- [x] M4-T1 AgentVis를 ProjInit으로 전환하고 문제점 반영 (취소)

## M5 갱신

- [x] M5-T1 `projinit upgrade` 명령 (버전 기록과 공통 파일 다시 만들기를 한 번에)

## M6 자료 폴더

- [x] M6-T1 참고 자료 폴더 `reference/`와 기존 프로젝트 폴더 `legacy/`의 규칙과 검사기

## M7 테스트 체계

- [x] M7-T1 테스트 종류와 배치의 공통 규칙, 이 저장소의 테스트를 종류별 폴더로 정리
- [x] M7-T2 대소문자만 다른 링크를 로컬에서도 잡는 검사
- [x] M7-T3 검사기를 일부러 깨뜨려 확인하는 시나리오 테스트를 영구 테스트로 두고 0.2.0 릴리스

## M8 Codex 지원

- [x] M8-T1 에이전트 설정, Codex 진입 문서 `AGENTS.md`와 시작 skill
- [x] M8-T2 Codex hook(Stop, SessionStart)과 강제 장치 검사
- [x] M8-T3 실제 Codex로 확인하고 0.3.0 릴리스

## M9 리드·작업자 팀

- [x] M9-T1 실제 에이전트 팀과 서브에이전트로 hook과 팀원 식별을 확인
- [x] M9-T2 팀 설정(`projinit.toml`의 역할과 범위)과 `projinit team` 명령, 팀 규칙 문서(리드·작업자 역할, 결정 통제, 보고 형식), 팀 설정 검사
- [x] M9-T3 blackboard(`knowledge/episodic/Board.md`, 고치고 지울 수 있는 팀 작업 기억) 형식과 검사, 바뀐 blackboard 알림 hook, `team-assign` skill
- [x] M9-T4 설정에서 만드는 역할 정의(작업자를 검토하는 평가자 포함)와 일치 검사, 리드·작업자 읽기·쓰기 범위 강제 hook
- [x] M9-T5 작업자 보고·평가 검사 hook, 평가자 검토 절차와 `team-review` skill(I35), 리드만 하는 커밋, 검사 시점(작업자가 일하는 중의 리드 Stop, 작업자 종료 검사)
- [x] M9-T6 `init --team`과 `team on/off`, refresh-common·upgrade, 역할과 범위를 정하는 대화(`team-setup` skill), Codex와의 관계
- [x] M9-T7 실제 리드·작업자 팀으로 처음부터 끝까지 확인하고 릴리스
- [x] M9-T8 팀 운영 상세 설계 (M9-T1 확인 결과, M10 긴 자율 작업, M11 장기 메모리를 바탕으로)

## M10 긴 자율 작업

- [x] M10-T1 긴 자율 작업 상세 설계 (PR 단위, 자율 진행 범위, 검토 대기 항목, 미룰 수 있는 결정의 기준, 모아서 검토하는 절차)
- [x] M10-T2 PR 단위 설정(태스크·마일스톤)과 브랜치·PR 제목·PR 순서 규칙, 검사기
- [x] M10-T3 검토 대기 문서와 미룬 결정의 기록 형식, 검사기
- [x] M10-T4 자율 진행 범위 설정(어느 작업까지 맡길지)과 멈추는 지점의 규칙, 검사기
- [x] M10-T5 모아서 검토하는 명령과 검토 결과를 반영하는 절차
- [x] M10-T6 실제로 긴 작업을 맡겨 확인하고 릴리스
- [x] M10-T7 작업 방식을 바꾸는 명령(`/workflow`, `$workflow`)과 설정 변경 CLI

## M11 장기 메모리

- [x] M11-T1 장기 메모리 상세 설계 (procedural·semantic·episodic의 구분과 물리적 저장 위치, 문서가 정본이고 mem0는 다시 만들 수 있는 검색 색인, 비용 없는 구성(LLM 추출 없이 저장, 로컬 임베딩 모델), 로컬 자료 제외, 나중에 mem0g 등으로 바꿀 수 있는 구조, 팀 검토와의 연결)
- [x] M11-T2 메모리 계층과 파일 시스템 정비: `docs/`의 모든 문서를 지식 저장소 `knowledge/` 아래 메모리 종류(procedural, semantic, episodic, prospective)별 폴더로 옮기는 구조, 문서 링크·기록 보존·검사기·템플릿·설정 경로의 이전, 이미 초기화한 프로젝트의 `upgrade` 이전
- [x] M11-T3 episodic memory: 사용자·에이전트 사이와 에이전트끼리의 상호작용, 작업 과정 이력(반려 기록 포함)을 영구 기록하는 형식과 보존 검사
- [x] M11-T4 semantic memory: 재사용할 사실과 선호의 기록 형식, 로드맵·이슈·진행 중·완료와의 관계
- [x] M11-T5 procedural memory: 작업 절차를 Claude Code skill로 정리하는 형식과 배치, 검사기 (Claude Code를 정본으로, Codex는 나중에 이를 참고)
- [x] M11-T6 검색 색인: 문서에서 semantic과 episodic을 나눈 역색인 검색(의존성 없는 SQLite 전문 검색, 임베딩 모델 없음), 검색 명령, 에이전트 연결
- [x] M11-T7 실제로 메모리를 쓰는 작업으로 확인하고 릴리스

## M12 v1.0 비전

- [x] M12-T1 조사 설계: 비교할 오픈소스의 범주와 선정 기준, 비교 축, 결과 문서 구조
- [x] M12-T2 유사 프로젝트 조사: 명세·방법론 프레임워크, 규칙 파일·초기화, 하네스·hook·skill, 자기개선 구조, 기억·LLM 위키, 멀티에이전트·작업 관리, 문서-코드 추적성의 오픈소스를 찾아 비교 축으로 정리
- [x] M12-T3 ProjInit 자기 진단: 지금 기능과 실제 사용 기록에서 드러난 강점과 약점을 같은 비교 축으로 정리
- [x] M12-T4 비교 분석: 가져올 것, ProjInit만의 차별점, 버리거나 줄일 것, 아직 아무도 풀지 못한 문제
- [x] M12-T5 v1.0 비전 초안: 목적, 대상 사용자, 원칙, 핵심 기능, 하지 않을 것, 1.0이 약속할 호환성과 완료 기준
- [x] M12-T6 사용자 검토로 v1.0 비전을 확정하고 제품 비전에 반영
- [x] M12-T7 v1.0까지의 로드맵(M13 이후 마일스톤)과 이미 초기화한 프로젝트에 주는 영향

## M13 기록 명령과 가벼운 규칙

- [x] M13-T1 기록 명령 설계: 작업 시작·완료, 사건, 사실, 이슈를 쓰는 명령과 `--json` 출력, 손 편집과 검사의 관계
- [x] M13-T2 작업 시작·완료 명령(진행 중 → 완료 이관, 로드맵·이슈 상태, 자리표시 줄 처리)
- [x] M13-T3 사건·사실·이슈 명령과 skill이 명령을 쓰게 바꾸기
- [x] M13-T4 작은 일의 짧은 길 넓히기와 공통 규칙 문서 줄이기, 크기 예산 검사
- [x] M13-T5 검사 실패 메시지에 고치는 법과 Claude에게 맡기는 말 넣기, 빠른 검사를 편집 직후로
- [x] M13-T6 실제 작업으로 확인하고 릴리스

## M14 안전한 갱신

- [x] M14-T1 갱신 설계: 관리 파일 해시 매니페스트, 버전 조건이 붙은 이전 목록, 공통 문서 3-way 병합, 기록 형식 버전
- [x] M14-T2 해시 매니페스트와 사용자가 고친 관리 파일 구별
- [x] M14-T3 이전 목록으로 지금의 이관 코드 옮기기와 `upgrade --dry-run`
- [x] M14-T4 공통 문서 3-way 병합과 충돌 표시
- [x] M14-T5 새 검사를 그 뒤의 기록에만 적용하는 기록 형식 버전
- [x] M14-T6 새 버전이 나오면 갱신 PR을 여는 GitHub Actions(선택)
- [x] M14-T7 여러 버전을 건너 올리는 시나리오 테스트와 실제 프로젝트 갱신, 릴리스

## M15 두 에이전트 같은 수준

- [x] M15-T1 설계: AGENTS.md 원본과 CLAUDE.md import, Agent Skills 한 벌, 정규 hook 이벤트와 에이전트별 어댑터, 플러그인 배포
- [x] M15-T2 진입 문서를 AGENTS.md 원본으로 바꾸고 이전 목록에 이관 넣기
- [x] M15-T3 skill을 Agent Skills 표준 한 벌로 두고 표준 검증기 검사
- [x] M15-T4 정규 hook 이벤트에서 Claude Code와 Codex hook 만들기, Codex에서 같은 검사가 막는지 확인
- [x] M15-T5 공통 hook·skill 플러그인으로 내기
- [x] M15-T6 같은 시나리오를 두 에이전트로 돌려 확인하고 릴리스

## M16 추적과 어긋남, 기억 점검

- [x] M16-T1 설계: 포인터 내용 지문과 의심 포인터, diff에서 문서 절 계산, 포인터 질의와 JSON, semantic lint, 정본 병합 단계
- [x] M16-T2 포인터 내용 지문과 의심 포인터 보고
- [x] M16-T3 바뀐 심볼에 이어진 문서 절을 작업 마무리에 제시
- [x] M16-T4 `projinit trace` 질의와 JSON 내보내기
- [x] M16-T5 semantic lint(대체된 결정 인용, 근거 문자열)와 완료 절차의 정본 병합 단계
- [x] M16-T6 `memory search` 회수율 평가와 `recall` skill 다듬기, 릴리스

## M17 긴 실행, 팀, Orca 결합

- [x] M17-T1 설계: 기계가 읽는 완료 조건, 반복 상한, 맥락 인계, 작업 의존성과 쓰기 범위 필드, 팀의 실험 표시와 worktree, Orca 최소 결합
- [x] M17-T2 작업의 완료 조건·의존성·쓰기 범위 필드와 `projinit tasks --ready --json`
- [x] M17-T3 Stop hook의 완료 판정, 반복 상한, 맥락 인계 절차
- [x] M17-T4 팀을 실험 기능으로 표시하고 worktree 격리 선택지와 검사 실패의 자동 반려
- [x] M17-T5 Orca 결합: `[integrations.orca]`로 `orca.yaml`·`.worktreeinclude` 만들기, worktree 점검, 작업별 기록 조각, 어댑터
- [x] M17-T6 Orca worktree 둘에서 Claude Code와 Codex로 확인하고 릴리스

## M18 측정

- [x] M18-T1 설계: 재생 시나리오 묶음의 형식, 비대화형 실행, 결정적 판정, 비용 지표
- [x] M18-T2 재생 시나리오 실행기와 첫 시나리오(지난 이슈에서 뽑기)
  - 의존: M18-T1
  - 쓰기 범위: `tests/replay/**`, `tests/unit/test_replay*.py`, `knowledge/semantic/design/Replay.md`
  - 완료 조건: `uv run python -m tests.replay verify`
- [x] M18-T3 릴리스마다 비용 지표(규칙 크기, 기록 줄 수, 검사 시간) 재기
  - 의존: M18-T1
  - 쓰기 범위: `tests/metrics/**`, `tests/unit/test_metrics.py`, `knowledge/semantic/design/Metrics.md`
  - 완료 조건: `uv run python -m tests.metrics --json`
- [x] M18-T4 팀과 혼자 비교를 시나리오 묶음으로 다시 돌리고 릴리스
  - 의존: M18-T2, M18-T3
- [x] M18-T5 팀과 혼자가 갈리는 조건 찾기: 평가자만 따로 시험하고, 혼자서 틀리는 과제를 고른다
  - 의존: M18-T4
- [x] M18-T6 팀 평가 고치기: 설계만 보고 먼저 짓는 반례, 어긴 규칙을 적는 반려, 다른 모델의 반례(`[team]` 설정). 고른 과제로 팀을 다시 재어 오답률을 혼자와 견준다
  - 의존: M18-T5

## M19 배우는 고리와 개선 보고

- [x] M19-T1 설계: 규칙 후보 모으기, 결정적 관문, 규칙 항목 ID와 쓰임 세기, 동의형 개선 보고의 설정·신호·거르기·보내기
- [x] M19-T2 사건 기록에서 규칙 후보 모으기와 검토 대기 목록 연결
  - 의존: M19-T1
  - 쓰기 범위: `src/projinit/**`, `tests/unit/**`, `knowledge/semantic/design/Learning.md`
  - 완료 조건: `uv run python -m unittest tests.unit.test_signals tests.unit.test_rules`
- [x] M19-T3 규칙 변경 관문(크기, 보존, 보호 줄, 규칙과 검사기 분리)과 규칙 항목 ID
  - 의존: M19-T2
  - 쓰기 범위: `src/projinit/**`, `tests/unit/**`, `knowledge/semantic/design/Learning.md`
  - 완료 조건: `uv run python -m unittest tests.unit.test_check_rules`
- [x] M19-T4 개선 보고: `[feedback]` 설정, 신호에서 초안, 거르기 검사, 승인 뒤 보내기
  - 의존: M19-T2
  - 쓰기 범위: `src/projinit/**`, `tests/unit/**`, `knowledge/semantic/design/Learning.md`
  - 완료 조건: `uv run python -m unittest tests.unit.test_feedback`
- [x] M19-T5 ProjInit 쪽 보고용 이슈 양식과 라벨, 받은 보고를 이슈로 분류하는 절차
  - 의존: M19-T1
  - 쓰기 범위: `.github/ISSUE_TEMPLATE/**`, `knowledge/semantic/design/Learning.md`
- [x] M19-T6 실제 프로젝트에서 두 고리를 한 번씩 끝까지 돌리고 릴리스
  - 의존: M19-T3, M19-T4, M19-T5

## M20 처음 쓰는 경험과 도움말

- [x] M20-T1 설계: 도움말 원본과 주제, 사람이 쓰는 명령과 hook용 명령 나누기, 상태 보기, 첫 마일스톤 전 설정 안내, 웹 시작
- [x] M20-T2 도움말 원본, `projinit help <주제>`, 도움말 skill, 빠진 도움말 검사
  - 의존: M20-T1
  - 쓰기 범위: `src/projinit/**`, `tests/unit/**`, `plugins/**`, `knowledge/semantic/design/Guide.md`
  - 완료 조건: `uv run python -m unittest tests.unit.test_help`
- [x] M20-T3 `projinit status`와 명령 목록 정리
  - 의존: M20-T2
  - 쓰기 범위: `src/projinit/**`, `tests/unit/**`, `knowledge/semantic/design/Guide.md`
  - 완료 조건: `uv run python -m unittest tests.unit.test_status tests.unit.test_help tests.unit.test_cli`
- [x] M20-T4 첫 마일스톤 전 설정 안내와 다시 보기
  - 의존: M20-T2
  - 쓰기 범위: `knowledge/procedural/**`, `src/projinit/**`, `tests/unit/**`, `knowledge/semantic/design/Guide.md`
- [x] M20-T5 Claude Code 웹 시작 문장, 템플릿 저장소, README 다시 쓰기
  - 의존: M20-T2, M20-T3, M20-T4
- [x] M20-T6 ProjInit을 모르는 사람의 첫 사용과 웹만 쓰는 사용으로 확인하고 릴리스
  - 의존: M20-T5

## M21 언어를 고르는 템플릿

- [x] M21-T1 설계: 템플릿과 도움말의 언어 선택, 검사기 메시지, 기록 형식의 키워드, 기존 한국어 프로젝트
- [x] M21-T2 언어 설정과 언어별 폴더: `language` 키, `init --language`, 한국어 템플릿 옮기기, `lang` 모듈의 뼈대
  - 의존: M21-T1
  - 쓰기 범위: `src/projinit/**`, `tests/**`, `knowledge/semantic/design/Language.md`
- [x] M21-T3 낱말 표: 검사기와 기록 명령이 기록 형식의 낱말을 표에서 읽고, 한국어와 영어 낱말을 채움
  - 의존: M21-T2
  - 쓰기 범위: `src/projinit/**`, `tests/**`, `knowledge/semantic/design/Language.md`
- [x] M21-T4 메시지 표: 메시지를 감싸고 영어 메시지를 채움
  - 의존: M21-T3
  - 쓰기 범위: `src/projinit/**`, `tests/**`, `knowledge/semantic/design/Language.md`
- [x] M21-T5 영어 규칙 문서, skill, 팀 파일, 처음 문서
  - 의존: M21-T3
  - 쓰기 범위: `src/projinit/templates/en/**`
- [x] M21-T6 영어 도움말, README를 영어와 한국어로 나누기, 플러그인 skill, 템플릿 저장소 도구
  - 의존: M21-T4, M21-T5
- [x] M21-T7 영어로 초기화한 프로젝트를 실제 에이전트로 확인하고 릴리스
  - 의존: M21-T6

## M22 v1.0

- [x] M22-T1 비전의 완료 기준을 하나씩 확인하고 모자란 것을 고치기
- [x] M22-T2 호환성 약속을 문서로 정하고 검사로 지키기
- [x] M22-T3 실제 프로젝트 셋 이상을 1.0으로 올리기
- [x] M22-T4 README를 영어판과 한국어판 두 가지로 새로 쓰기: 영어판은 번역이 아니라 읽는 사람과 써야 할 내용을 분석해 목차부터 새로 짜고, 한국어판도 1.0 기준으로 고친다
- [x] M22-T5 v1.0.0 릴리스

## M23 Antigravity 지원

- [x] M23-T1 Antigravity 앱에서 hook의 입력과 동작(도구 이름, 경로 필드, 끝내기 전 계속하기, 작업 폴더)을 실제로 확인하기
- [x] M23-T2 설정 `agents`에 `antigravity`를 더하고 hook 어댑터, 강제 장치 검사, 도움말, README를 맞추기
- [x] M23-T3 재생 시나리오를 Antigravity로 돌리기
- [x] M23-T4 v1.1.0 릴리스

## M24 검사·CI 속도와 구조 정비

- [x] M24-T1 검사기 엔진 핫스팟 최적화: `run_checks` 인프로세스 실행, `doclib`·`check_pointers` 중복 순회·캐시·인덱싱 개선
- [x] M24-T2 테스트 속도 개선과 `I60` 해결: 표준 라이브러리 병렬 테스트 러너, 시나리오 인프로세스 호출, 단위 테스트 기준본 재사용
- [x] M24-T3 CI 워크플로 최적화: `concurrency`, `setup-uv` 캐시, `os.yml` 경로 필터, Windows 샤드 균등화, 템플릿 `verify.yml` 반영
- [x] M24-T4 에이전트 어댑터 추상화: `claude`·`codex`·`antigravity`의 흩어진 분기를 `AgentAdapter` 레지스트리로 통합
- [x] M24-T5 거버넌스·보안·위생 보강: `check_rules` 승인 재사용 검토, `guard.py` 보강, `.DS_Store` 제거, 에이전트 중립 문구, `check_skills` 양방향 검사
- [x] M24-T6 팀 기능 정식 편입(v1.2.0): 실험 표시를 비용 안내로 바꾸고 `[team]` 설정·`team` 명령·`Board.md` 기본 형식을 1.x 호환성 약속과 공개 표면 목록에 편입
- [x] M24-T7 평가자 반려 기준 정비(v1.2.0): 반려 기준을 다섯(완료 조건 미달, 결함, 요청 밖, 결정 충돌, 근거 없음)으로 정리하고 근거 없는 결함 반려 금지·새 결정 시 맡김 기록·간단 평가 규칙 일치·옛 기준 이름 하위 호환을 반영

## M25 v1.2.0

- [x] M25-T1 v1.2.0 릴리스: M24의 변경과 `I71`을 담고, Antigravity CLI의 hook 확인 결과를 설계 문서에 적는다
- [x] M25-T2 Codex hook 재승인 줄이기: hook 명령이 버전을 설정에서 읽어, 버전을 올려도 `/hooks`에서 다시 승인하지 않게 한다

## M26 v1.3.0 자동 선택

1.2.x(M27~M29)를 마치고 [1.2.x 비전 7절](../semantic/vision/Vision12x.md#7-130으로-넘어갈-기준)의 기준을 채운 뒤에 시작한다. M26-T1과 M26-T2(Codex와 Antigravity의 팀)는 M28과 M29로 옮겼다(I80).

- [x] M26-T1 Codex와 Antigravity의 서브에이전트에서 hook이 도는지, 어느 작업자인지 알 수 있는지 시험하고, 작업자마다 고칠 수 있는 파일을 제한하는 방법을 정한다(안 되면 worktree 격리와 합치기 전 범위 검사) (취소)
- [x] M26-T2 팀 기능을 Codex와 Antigravity로 넓히기: 역할 정의, 맡기기와 되돌려 보내기, 범위 제한, 도움말 (취소)
- [ ] M26-T3 `auto` 모드 설계: 혼자, 혼자와 평가자, 팀 가운데 고르는 기준(난이도가 아니라 작업의 독립성, 크기, 되돌리기 어려움), 고른 이유 알림, 기존 `[team] enabled`와 PR 단위를 바꾸지 않는 새 설정. 기본은 지금처럼 끔
- [ ] M26-T4 `auto` 모드 구현: 팀을 켤 때 세션을 다시 열지 않아도 되게 하고, 혼자 일할 때는 범위 제한이 걸리지 않게 한다
- [ ] M26-T5 혼자, 팀, `auto`를 같은 과제로 견줘 품질, 시간, 비용을 재기. `auto`가 혼자보다 나은 점이 없으면 내지 않는다
- [ ] M26-T6 v1.3.0 릴리스

## M27 v1.2.1 검사와 CI 개선

근거와 목표는 [1.2.x 비전](../semantic/vision/Vision12x.md)에 있다. M26보다 먼저 한다.

- [x] M27-T1 전체 검사가 통과한 뒤 바뀐 것이 없으면 턴 끝에서 그 결과를 다시 쓰기: 같은 내용의 판정, 다시 쓰지 않을 경우, 끄는 방법과 기본값
- [x] M27-T2 `verify.yml`에서 PR 제목·브랜치·순서를 테스트보다 먼저 검사하고, 도중에 바뀐 대상 브랜치가 판정을 뒤집지 않게 하기(GitHub 이슈 #72)
- [x] M27-T3 검사와 프로젝트 명령마다 걸린 시간을 출력하기
- [x] M27-T4 이 저장소의 CI: Windows 묶음을 모듈별 시간으로 다시 나누고, macOS 설치 확인을 PR에서 main과 릴리스 전으로 옮기기
- [x] M27-T5 플러그인 `projinit-init` skill의 에이전트 선택지에 Antigravity를 넣고 v1.2.1 릴리스

## M28 v1.2.2 팀 안정화

M27 뒤에, M26보다 먼저 한다. M28-T1은 릴리스와 관계없이 먼저 해도 된다.

- [x] M28-T1 Codex와 Antigravity의 서브에이전트에서 hook이 도는지, 어느 작업자인지 알 수 있는지, 도구를 막을 수 있는지, 모델과 작업 공간을 고를 수 있는지 실제 세션에서 확인하기
- [x] M28-T2 팀 규칙, 역할 정의, 도움말을 세 에이전트의 실제 도구로 쓰고, 작업자가 일하는 중에 리드의 끝내기 검사가 막지 않게 하기
- [x] M28-T3 팀 가드의 빈 곳(`sh -c`, `git revert`)과 과한 막기(`git clean -n`)를 고치기
- [x] M28-T4 리드에게 전달되지 않은 보고와 평가를 리드가 다시 읽을 수 있게 하기
- [x] M28-T5 worktree 격리와, 멈춘 세션의 맡긴 일을 이어받는 절차를 실제 마일스톤에서 확인하고 고치기
- [ ] M28-T6 v1.2.2 릴리스
- [~] M28-T7 범위 제한과 보고 검사를 Codex와 Antigravity에 맞추기: 팀 hook의 입력과 응답을 에이전트 어댑터로 나누고, 셸로 쓴 파일은 작업자가 끝낼 때 검사한다(M29-T1에서 옮김). M28-T6보다 먼저 한다
- [~] M28-T8 `check.commands`의 명령마다 경로 조건을 적으면 턴 끝에서 그 경로가 바뀌었을 때만 돌리고, 전체 검사를 언제 돌리는지의 규칙 문구를 맞추기(I81). M28-T6보다 먼저 한다

## M29 v1.2.3 팀 효율화

M28 뒤에, M26보다 먼저 한다.

- [x] M29-T1 범위 제한과 보고 검사를 Codex와 Antigravity에 맞추기: hook으로 막을 수 없으면 worktree 격리와 합치기 전 범위 검사 (취소)
- [ ] M29-T2 작업마다 역할별 토큰과 리드가 손으로 되살린 일을 재어 측정 기록에 남기기
- [ ] M29-T3 새 작업은 새 작업자와 새 평가자로 시작하게 하고, 반려를 같은 작업자로 이을 때와 새 작업자로 시작할 때를 재어 기준을 정하고, 고치기 직전에 다시 읽기와 팀에 맡길 일의 기준을 규칙에 넣기
- [ ] M29-T4 역할의 모델을 등급(`inherit`, `fast`, `strong`)으로도 적게 하고, 작업자 `fast`의 품질과 비용을 재기
- [ ] M29-T5 팀과 혼자를 같은 과제로 다시 견주고 v1.2.3 릴리스
- [ ] M29-T6 직접 쓴 개선 보고 초안을 받고, 역할의 중복 경로를 경고하고, 목록에 없는 에이전트 안내의 반복을 줄이기(I82). M29-T5보다 먼저 한다
