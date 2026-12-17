# 완료 보관 M14 안전한 갱신

이 문서는 닫힌 마일스톤 M14의 완료 기록을 보관한다. 기록 형식은 [작업 관리 규칙](../procedural/TaskRule.md#5-기록-형식)을 따르며, 아직 닫히지 않은 마일스톤의 기록은 [완료](Done.md)에 있다.


## M14-T7 여러 버전을 건너 올리는 시나리오 테스트와 실제 프로젝트 갱신, 릴리스

- 시작일: 2026-12-17
- 완료일: 2026-12-17
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-17: 작업을 시작했다.
- 2026-12-17: 여러 버전을 건너 올리는 시나리오 테스트(MultiVersionTest)를 더했다: 0.4.0 `docs/` 구조 → 이전과 기준본 → 사용자 규칙 추가 → 다음 버전의 깨끗한 병합 → 같은 줄을 바꾼 버전의 충돌 질문과 정리.
- 2026-12-17: 이 테스트가 결함을 찾았다: 같은 갱신에서 이전 항목이 옮긴 파일은 `HEAD`의 그 경로에 없어 출처를 확인하지 못하고 질문 8개를 남겼다. 이전이 옮긴 파일은 ProjInit이 쓴 것으로 보게 고쳤다.
- 2026-12-17: 실제 확인: v0.4.0과 v0.6.6으로 초기화한 프로젝트를 0.8.0으로 올렸다. 미리 보기와 실제 출력이 같고, 질문 없이 검사를 모두 통과했다. 검사를 건너뛰고 고친 파일이 있는 v0.6.6 프로젝트는 그 파일을 두고 질문을 남겼다. 사용자가 실제로 쓰는 다른 프로젝트는 이 세션의 범위가 아니라 올리지 않았다.
- 2026-12-17: 버전을 0.8.0으로 올리고 README에 `--dry-run`, 고칠 수 있는 파일과 기준본, 갱신 질문, 갱신 PR 워크플로를 적었다. 태그와 릴리스는 사용자 요청을 받아 만든다.
- 2026-12-17: 완료 절차의 `facts` 절차: 올리지 않음: 바뀐 동작은 안전한 갱신 설계와 README에 있다

### 결정 사항
- 없음

### 변경 파일
- `README.md`, `knowledge/semantic/design/Templates.md`, `knowledge/semantic/design/Upgrade.md`, `pyproject.toml`, `src/projinit/init.py`, `src/projinit/upgrade.py`, `tests/unit/test_upgrade.py`, `uv.lock`

### 결과
- 여러 버전을 건너 올리는 시나리오와 실제 프로젝트 갱신으로 안전한 갱신을 확인하고 0.8.0으로 올렸다. 태그와 릴리스는 사용자 요청 뒤에 만든다.

### 검증
- `projinit check` 통과.


## M14-T6 새 버전이 나오면 갱신 PR을 여는 GitHub Actions(선택)

- 시작일: 2026-12-17
- 완료일: 2026-12-17
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-17: 작업을 시작했다.
- 2026-12-17: 설계(안전한 갱신 설계 10절, 템플릿 구성 8절, 긴 자율 작업 설계 7.1절, 검사기 설계 11절)와 규칙 문서(검증 도구 11·12절, 작업 관리 규칙 4.9절)를 적고 목업을 만들었다.
- 2026-12-17: 구현했다: 설정 `workflow.upgrade_pr`(참·거짓, 기본 참), `UPGRADE_FILES`와 워크플로 템플릿, `verify.yml`의 `workflow_dispatch`, `workflow --upgrade-pr on|off`와 안내, 끌 때 파일 지우기. 이 저장소는 `upgrade_pr = false`다.
- 2026-12-17: 실제 확인: 워크플로의 셸 단계를 v0.6.6 프로젝트에서 `gh`와 원격을 흉내 내 돌렸다. 한글 바로 앞의 `$TAG`를 bash가 변수 이름으로 읽는 결함과, 아직 `[ ]`인 갱신 이슈로 커밋하면 커밋 시점 검사가 막는 것을 찾아 고쳤다. 고친 뒤 새 버전 찾기, 갱신, 이슈 I1, 브랜치 `i1-projinit-upgrade`, 커밋, push, PR, 검증 호출까지 돌았다. 실제 GitHub Actions에서는 아직 돌려 보지 않았다.
- 2026-12-17: 완료 절차의 `facts` 절차: 올리지 않음: 결정은 사건 기록(E45)과 안전한 갱신 설계 10절에 있다

### 결정 사항
- 봇 커밋은 갱신 이슈를 등록해 이슈 ID와 이슈 브랜치로 만든다. 커밋·브랜치·PR 검사에 예외를 두지 않기 위해서다(리드 판단).
- 규칙 문서 크기 예산을 154,919바이트로 올린다. 갱신 PR 워크플로는 새 기능이라 다른 규칙을 깎아 맞추지 않는다(리드 판단).
- 봇 커밋은 커밋 시점 hook을 건너뛴다. 갱신 이슈를 정리하는 일은 4.9절대로 사람(에이전트)의 커밋에서 하고, CI 이력 검사는 시작 여부를 보지 않기 때문이다(리드 판단).

### 변경 파일
- `.github/workflows/verify.yml`, `.projinit/base/.github/workflows/verify.yml`, `.projinit/base/knowledge/procedural/TaskRule.md`, `.projinit/base/knowledge/procedural/VerificationTools.md`, `knowledge/procedural/TaskRule.md`, `knowledge/procedural/VerificationTools.md`, `knowledge/semantic/design/Checkers.md`, `knowledge/semantic/design/LongRun.md`, `knowledge/semantic/design/Templates.md`, `knowledge/semantic/design/Upgrade.md`, `projinit.toml`, `src/projinit/config.py`, `src/projinit/init.py`, `src/projinit/managed.py`, `src/projinit/template.py`, `src/projinit/templates/.github/workflows/projinit-upgrade.yml`, `src/projinit/templates/.github/workflows/verify.yml`, `src/projinit/templates/knowledge/procedural/TaskRule.md`, `src/projinit/templates/knowledge/procedural/VerificationTools.md`, `src/projinit/templates/projinit.toml`, `src/projinit/workflow.py`, `tests/scenario/test_commit_rules.py`, `tests/unit/test_template.py`, `tests/unit/test_workflow.py`

### 결과
- 새 ProjInit 버전이 나오면 upgrade를 돌리고 갱신 이슈와 PR을 여는 GitHub Actions 워크플로를 기본으로 켜고, workflow --upgrade-pr로 켜고 끄게 했다.

### 검증
- `projinit check` 통과.


## M14-T4 공통 문서 3-way 병합과 충돌 표시

- 시작일: 2026-12-17
- 완료일: 2026-12-17
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-17: 작업을 시작했다.
- 2026-12-17: 설계(템플릿 구성 10.3절의 merge_texts, has_conflict_markers)를 적고 목업을 만들었다. 갱신 계획 코드를 T2와 함께 고치므로 함께 구현한다.
- 2026-12-17: 구현했다: `merge_texts`(git merge-file, JSON 확인), `has_conflict_markers`, 갱신 계획의 병합·충돌 질문. 깨끗한 병합, 충돌 표시와 질문, JSON이 깨지는 병합을 테스트했다.
- 2026-12-17: 완료 절차의 `facts` 절차: 올리지 않음: 바뀐 동작은 안전한 갱신 설계 7절과 템플릿 구성 10.3절에 있다

### 결정 사항
- 없음

### 변경 파일
- `.projinit/base/.claude/commands/review.md`, `.projinit/base/.claude/commands/start.md`, `.projinit/base/.claude/commands/workflow.md`, `.projinit/base/.claude/settings.json`, `.projinit/base/.claude/skills/events/SKILL.md`, `.projinit/base/.claude/skills/facts/SKILL.md`, `.projinit/base/.claude/skills/recall/SKILL.md`, `.projinit/base/.claude/skills/team-setup/SKILL.md`, `.projinit/base/.githooks/commit-msg`, `.projinit/base/.githooks/pre-commit`, `.projinit/base/.github/pull_request_template.md`, `.projinit/base/.github/workflows/verify.yml`, `.projinit/base/CLAUDE.md`, `.projinit/base/knowledge/procedural/CodeRule.md`, `.projinit/base/knowledge/procedural/CommitRule.md`, `.projinit/base/knowledge/procedural/DocumentationRule.md`, `.projinit/base/knowledge/procedural/MaterialRule.md`, `.projinit/base/knowledge/procedural/PullRequestRule.md`, `.projinit/base/knowledge/procedural/TaskRule.md`, `.projinit/base/knowledge/procedural/TeamRule.md`, `.projinit/base/knowledge/procedural/Traceability.md`, `.projinit/base/knowledge/procedural/VerificationTools.md`, `knowledge/procedural/TaskRule.md`, `knowledge/procedural/VerificationTools.md`, `knowledge/semantic/design/Checkers.md`, `knowledge/semantic/design/Templates.md`, `knowledge/semantic/design/Upgrade.md`, `knowledge/semantic/vision/VisionV1.md`, `src/projinit/check_template.py`, `src/projinit/init.py`, `src/projinit/managed.py`, `src/projinit/template.py`, `src/projinit/templates/knowledge/procedural/TaskRule.md`, `src/projinit/templates/knowledge/procedural/VerificationTools.md`, `src/projinit/upgrade.py`, `tests/scenario/test_agent_rules.py`, `tests/scenario/test_device_rules.py`, `tests/unit/test_check_template.py`, `tests/unit/test_init.py`, `tests/unit/test_managed.py`, `tests/unit/test_upgrade.py`

### 결과
- 사용자가 고친 공통 문서를 새 템플릿과 3-way 병합하고, 충돌이면 충돌 표시와 질문을 남긴다.

### 검증
- M14-T2 완료 때 돌린 uv run projinit check 통과(같은 작업 트리)


## M14-T2 해시 매니페스트와 사용자가 고친 관리 파일 구별

- 시작일: 2026-12-17
- 완료일: 2026-12-17
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-17: 작업을 시작했다.
- 2026-12-17: 설계(템플릿 구성 10.3절, 검사기 설계 14절, 안전한 갱신 설계 11절의 기준본 없을 때)와 규칙 문서(작업 관리 규칙 4.9절의 고정 파일과 갱신 질문, 검증 도구 14절)를 적고 목업을 만들었다.
- 2026-12-17: 구현했다: `managed.py`(기준본 사본, 고정 파일, 출처 확인, 질문 문서), `refresh_actions`의 파일별 동작 표, `check_template`의 사용자 수정·고정 파일·기준본·충돌 표시·질문 검사. 이 저장소에 `.projinit/base/`를 만들었다.
- 2026-12-17: 미리 보기 사본을 `HEAD` worktree로 바꿨다. 빈 git 저장소 사본에서는 출처 확인이 늘 실패해 미리 보기와 실제 갱신이 달랐다.
- 2026-12-17: 실제 확인: v0.6.6 프로젝트에서 검사를 건너뛰고 규칙 문서를 고쳐 커밋한 뒤 올리자, 그 파일은 그대로 두고 `출처 모름` 질문을 남겼고 검사가 막았다. 질문을 지우자(유지로 답함) 통과했다.
- 2026-12-17: 완료 절차의 `facts` 절차: 올리지 않음: 결정은 사건 기록(E43, E44)과 안전한 갱신 설계에 있다

### 결정 사항
- 규칙 문서 크기 예산을 153,113에서 153,922바이트로 올린다. 사용자 수정을 지키고 고치기 전에 묻는 절차(E41, E44)는 새 규칙이라 다른 규칙을 깎아 맞추지 않는다(리드 판단).
- 기준본 폴더를 만드는 이전 항목을 두지 않고, 기준본이 없는 파일은 ProjInit이 쓴 것으로 확인되면 기준본으로 삼는다. 갱신은 마지막으로 바꾼 커밋이 설정 파일도 바꿨는지까지 본다(리드 판단).
- 템플릿이 바뀌지 않았으면 사용자가 고친 파일은 병합 없이 그대로 둔다(리드 판단).

### 변경 파일
- `.projinit/base/.claude/commands/review.md`, `.projinit/base/.claude/commands/start.md`, `.projinit/base/.claude/commands/workflow.md`, `.projinit/base/.claude/settings.json`, `.projinit/base/.claude/skills/events/SKILL.md`, `.projinit/base/.claude/skills/facts/SKILL.md`, `.projinit/base/.claude/skills/recall/SKILL.md`, `.projinit/base/.claude/skills/team-setup/SKILL.md`, `.projinit/base/.githooks/commit-msg`, `.projinit/base/.githooks/pre-commit`, `.projinit/base/.github/pull_request_template.md`, `.projinit/base/.github/workflows/verify.yml`, `.projinit/base/CLAUDE.md`, `.projinit/base/knowledge/procedural/CodeRule.md`, `.projinit/base/knowledge/procedural/CommitRule.md`, `.projinit/base/knowledge/procedural/DocumentationRule.md`, `.projinit/base/knowledge/procedural/MaterialRule.md`, `.projinit/base/knowledge/procedural/PullRequestRule.md`, `.projinit/base/knowledge/procedural/TaskRule.md`, `.projinit/base/knowledge/procedural/TeamRule.md`, `.projinit/base/knowledge/procedural/Traceability.md`, `.projinit/base/knowledge/procedural/VerificationTools.md`, `knowledge/procedural/TaskRule.md`, `knowledge/procedural/VerificationTools.md`, `knowledge/semantic/design/Checkers.md`, `knowledge/semantic/design/Templates.md`, `knowledge/semantic/design/Upgrade.md`, `knowledge/semantic/vision/VisionV1.md`, `src/projinit/check_template.py`, `src/projinit/init.py`, `src/projinit/managed.py`, `src/projinit/template.py`, `src/projinit/templates/knowledge/procedural/TaskRule.md`, `src/projinit/templates/knowledge/procedural/VerificationTools.md`, `src/projinit/upgrade.py`, `tests/scenario/test_agent_rules.py`, `tests/scenario/test_device_rules.py`, `tests/unit/test_check_template.py`, `tests/unit/test_init.py`, `tests/unit/test_managed.py`, `tests/unit/test_upgrade.py`

### 결과
- 관리 파일의 기준본 사본을 두고, 고칠 수 있는 파일의 사용자 수정은 검사가 받아들이며, 갱신이 사용자 수정을 바꾸거나 지우기 전에는 질문을 남기게 했다.

### 검증
- `projinit check` 통과.


## M14-T5 새 검사를 그 뒤의 기록에만 적용하는 기록 형식 버전

- 시작일: 2026-12-17
- 완료일: 2026-12-17
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-17: 작업을 시작했다.
- 2026-12-17: 설계(작업 관리 규칙 6.4·6.5절의 고정된 기록, 검사기 설계 6·9절)와 CI 템플릿의 `--base`를 적고, 고정 기준 심볼의 목업을 만들었다. 규칙 문서 크기 예산에 맞추려고 6.10·6.11절 문구를 줄였다.
- 2026-12-17: 구현했다: `check_tasks`의 BASE_ENV, frozen_ref, frozen_lines와 완료·보관 기록 필드·절 검사, 사건 필드 검사, 검토 항목 참조에서 고정된 기록 빼기, `check --base`. 커밋된 옛 형식 기록은 통과하고 새 기록은 잡히며, 기준을 앞 커밋으로 주면 그 뒤 기록이 다시 검사되는 테스트를 더했다.
- 2026-12-17: 완료 절차의 `facts` 절차: 올리지 않음: R4가 아직 사용자 검토 전이다

### 결정 사항
- 읽기 형식 오류, 완료일 차례, 번호 중복·차례는 고정된 기록에서도 검사한다. 문서 전체의 사실이고, 줄로 거르면 새 기록이 일으킨 문제가 옛 줄에 보고될 때 놓치기 때문이다(리드 판단).
- 보존 검사와 사건 위치 검사는 계속 `HEAD`와 비교하고, CI의 merge base는 고정 판단에만 쓴다. PR 전체 범위로 넓히면 마일스톤이 바뀐 뒤의 사건 위치에서 오탐할 수 있기 때문이다(리드 판단).
- 기록 형식 버전 번호는 두지 않는다(R4 잠정 결정).

### 변경 파일
- `.github/workflows/verify.yml`, `knowledge/procedural/TaskRule.md`, `knowledge/semantic/design/Checkers.md`, `knowledge/semantic/design/Upgrade.md`, `src/projinit/check_tasks.py`, `src/projinit/events.py`, `src/projinit/run_checks.py`, `src/projinit/templates/.github/workflows/verify.yml`, `src/projinit/templates/knowledge/procedural/TaskRule.md`, `tests/unit/test_check_tasks.py`

### 결과
- 완료·보관·사건 기록에서 비교 기준에 이미 있던 기록은 형식 검사를 받지 않게 하고, CI의 PR은 check --base로 대상 브랜치와의 merge base를 기준으로 삼게 했다.

### 검증
- uv run projinit check --base origin/main 통과(테스트 포함)


## M14-T3 이전 목록으로 지금의 이관 코드 옮기기와 `upgrade --dry-run`

- 시작일: 2026-12-17
- 완료일: 2026-12-17
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-17: 작업을 시작했다.
- 2026-12-17: 설계(안전한 갱신 6절, 템플릿 구성 10.1·10.2절)와 작업 관리 규칙 4.9절의 `--dry-run`을 적고, 이전 목록·미리 보기 심볼의 목업을 만들었다.
- 2026-12-17: 구현했다: `migrations.py`(Migration, version_key, MIGRATIONS, pending_migrations), `init.py`(FileAction, refresh_actions, in_scratch_copy, `--refresh-common --dry-run`), `upgrade.py`(UpgradeReport, `--dry-run`). 미리 보기는 추적·무시하지 않는 파일만 임시 사본에 복사해 같은 코드로 돈다.
- 2026-12-17: 실제 확인: v0.4.0으로 초기화한 프로젝트를 `upgrade --dry-run` 뒤 `upgrade`로 올렸다. macOS 임시 폴더가 심볼릭 링크라 미리 보기가 실패하는 것을 찾아 고쳤고, 옛 경로 알림이 갱신이 곧 다시 쓰는 관리 파일까지 알리던 것과 차례가 사본마다 다른 것을 고쳤다. 고친 뒤 미리 보기와 실제 출력이 같고, 올린 프로젝트는 검사를 모두 통과했다.
- 2026-12-17: 완료 절차의 `facts` 절차: 올리지 않음: 바뀐 동작은 템플릿 구성 10절과 안전한 갱신 설계에 있다

### 결정 사항
- 미리 보기는 계획을 따로 계산하지 않고 임시 사본에서 실제 갱신을 돌린다. 이전이 구조를 바꾼 뒤의 공통 파일 동작까지 정확히 보이고, 미리 보기와 적용이 같은 코드라 어긋날 수 없기 때문이다(리드 판단).
- `.gitignore` 줄은 설정에서 정해지는 일이라 이전 항목이 아니라 매번 하는 다시 만들기에 둔다(리드 판단).

### 변경 파일
- `knowledge/procedural/TaskRule.md`, `knowledge/semantic/design/Checkers.md`, `knowledge/semantic/design/Templates.md`, `knowledge/semantic/design/Upgrade.md`, `src/projinit/init.py`, `src/projinit/migrate.py`, `src/projinit/migrations.py`, `src/projinit/team.py`, `src/projinit/templates/knowledge/procedural/TaskRule.md`, `src/projinit/upgrade.py`, `tests/unit/test_guard.py`, `tests/unit/test_init.py`, `tests/unit/test_migrate.py`, `tests/unit/test_migrations.py`, `tests/unit/test_upgrade.py`

### 결과
- 갱신의 구조 이전을 버전 조건이 붙은 이전 목록으로 옮기고, upgrade와 init --refresh-common에 같은 코드로 도는 --dry-run을 더했다.

### 검증
- `projinit check` 통과.


## M14-T1 갱신 설계: 관리 파일 해시 매니페스트, 버전 조건이 붙은 이전 목록, 공통 문서 3-way 병합, 기록 형식 버전

- 시작일: 2026-12-17
- 완료일: 2026-12-17
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-17: 작업을 시작했다.
- 2026-12-17: 갱신의 문제(손으로 못 고치는 공통 파일, 덮어쓰기, 흩어진 이관, 미리보기 없음, 옛 기록 오탐)를 정리하고 안전한 갱신 설계를 썼다.
- 2026-12-17: 기준본 저장 방식(R1), 고칠 수 있는 파일의 경계(R2), 갱신 PR 설정(R3)은 저장 구조·공개 인터페이스라 멈춤 항목으로, 기록 형식 방식(R4)은 잠정 결정으로 검토 대기 목록에 남겼다. R1~R3에 걸리지 않는 T3, T5를 먼저 한다.
- 2026-12-17: 사용자 요청으로 원칙 1을 바꿨다: 사용자 수정을 다시 고치거나 지우기 전에는 반드시 질문을 남기고(`.projinit/questions.md`), 에이전트는 사용자 답을 사건 기록에 적은 뒤에만 고친다. 고정 파일 덮어쓰기와 첫 갱신의 덮어쓰기도 질문으로 바꿨다.
- 2026-12-17: 완료 절차의 `facts` 절차: 올리지 않음: 핵심 결정(R1~R3)이 아직 사용자 검토 전이다

### 결정 사항
- 기준본은 (가) 사본 `.projinit/base/`을 권장안으로 두고, 정해질 때까지 T2를 멈춘다(R1, 멈춤).
- 기록 형식은 버전 번호 없이 비교 기준 시점에 있던 기록을 고정으로 보는 안으로 잠정 결정한다(R4).
- `upgrade`와 `init --refresh-common`은 같은 계획 함수를 쓰고, 이전 목록은 `since` 버전과 `needed` 판단을 함께 쓴다(리드 판단).

### 변경 파일
- `knowledge/index.md`, `knowledge/prospective/ReviewQueue.md`, `knowledge/semantic/design/Templates.md`, `knowledge/semantic/design/Upgrade.md`

### 결과
- 안전한 갱신 설계(기준본, 관리 파일 분류, 사용자 수정 앞의 질문, 이전 목록과 갱신 계획·--dry-run, 3-way 병합, 검사, 기록 형식, 갱신 PR)를 쓰고, 사용자가 정할 것을 검토 대기 R1~R4로 남겼다.

### 검증
- `projinit check` 통과.
