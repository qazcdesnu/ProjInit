# 템플릿 구성 상세 설계

이 문서는 `projinit init`이 새 프로젝트에 무엇을 만드는지, 그 원본(템플릿)을 어디에 어떻게 두는지, 공통 규칙과 프로젝트 고유 문서의 경계, 문서와 검사기 버전을 어떻게 묶는지(I10) 정한다. 근거는 [제품 비전](../ProductVision.md#3-핵심-요구사항)의 초기화·분리·자기 적용 요구사항과 [구성 초안](../ProductVision.md#4-구성-초안)이다. 구현은 [로드맵](../../prospective/Roadmap.md)의 M2 태스크가 맡는다. 전체 문서 목록은 [문서 인덱스](../../index.md)에서 확인한다.

## 1. 초기화가 만드는 것

빈 폴더(또는 아래 파일이 하나도 없는 기존 폴더)에서 `projinit init`을 실행하면 다음을 만든다.

| 구분 | 파일 | 내용 |
| --- | --- | --- |
| 진입 문서 | `AGENTS.md`, `CLAUDE.md`(Claude를 켰을 때) | 공통. `AGENTS.md`가 문서를 읽는 순서를 정하고, `CLAUDE.md`는 `@AGENTS.md`로 가져온다([에이전트 지원 설계 8.1절](Agents.md#81-진입-문서-agentsmd가-원본)). |
| 공통 규칙 문서 | `knowledge/procedural/DocumentationRule.md`, `knowledge/procedural/CodeRule.md`, `knowledge/procedural/Traceability.md`, `knowledge/procedural/TaskRule.md`, `knowledge/procedural/CommitRule.md`, `knowledge/procedural/PullRequestRule.md`, `knowledge/procedural/VerificationTools.md`, `knowledge/procedural/MaterialRule.md`, `knowledge/procedural/TeamRule.md` | 공통. 템플릿 그대로(빈 자리만 채움). |
| 인덱스 | `knowledge/index.md` | 공통 문서 목록과, 프로젝트 고유 문서가 들어갈 자리 |
| 작업 관리 문서 | `knowledge/prospective/Roadmap.md`, `knowledge/episodic/Ongoing.md`, `knowledge/episodic/Done.md`, `knowledge/prospective/Issue.md` | 처음에만 만든다. 로드맵에는 첫 세션이 할 태스크 하나(`M0-T1 제품 비전과 첫 로드맵 작성`)만 있다. |
| 설정 | `projinit.toml` | ProjInit 버전과 출처, 쓸 에이전트, 빈 프로젝트 명령, 템플릿 값 |
| 강제 장치 | `.claude/settings.json`(Claude를 켰을 때), `.codex/hooks.json`(Codex를 켰을 때), `.agents/hooks.json`(Antigravity를 켰을 때), `.githooks/.gitattributes`, `.githooks/pre-commit`, `.githooks/commit-msg`, `.github/workflows/verify.yml`, `.github/pull_request_template.md` | 공통. 설정에서 만든 명령을 빈 자리에 넣는다. 버전이 바뀌면 명령도 바뀌므로 공통 문서와 함께 다시 만든다. |
| 첫 세션 안내 | `.claude/skills/start/SKILL.md`(Claude, M15-T3 전에는 `.claude/commands/start.md`), `.agents/skills/start/SKILL.md`와 `.agents/skills/start/agents/openai.yaml`(Codex) | 공통. Claude의 `/start` 명령, Codex의 `$start` skill로, 작업 관리 규칙의 [첫 작업](../../procedural/TaskRule.md#48-첫-작업) 절차를 따르라고만 적는다. 절차 자체는 규칙 문서에 둔다. |

- 프로젝트 고유 문서(제품 비전, 시스템 구조, 상세 설계)는 만들지 않는다. 인덱스에 자리만 두고, 첫 세션이 사용자와 대화해 만든다(M2-T4).
- 폴더가 git 저장소가 아니면 `git init`을 하고, `core.hooksPath`를 `.githooks`로 설정하고, `ensure_ignored`를 부른다. 돌려주는 목록에는 `.gitignore`를 고쳤으면 그것도 넣는다. 커밋은 하지 않는다. 첫 커밋은 첫 세션이 커밋 규칙대로 한다.
- 만들 파일이 하나라도 이미 있으면 아무것도 쓰지 않고 그 파일 목록을 알려 주며 실패한다. 기존 파일을 덮어쓰지 않기 위해서다.
- 커밋 이력의 기준 커밋(`check.commit_baseline`)은 비워 둔다. 초기화한 저장소의 커밋은 처음부터 커밋 규칙을 따르기 때문이다. 기존 이력이 있는 저장소라면 사용자가 기준 커밋을 정해 적는다.

## 2. 공통과 고유의 경계

공통 규칙 문서에는 어느 프로젝트에서나 같은 내용만 둔다. 지금 이 저장소의 공통 문서에는 ProjInit에만 맞는 내용이 섞여 있어 템플릿으로 옮길 때 나눈다.

| 문서 | 섞여 있는 고유 내용 | 처리 |
| --- | --- | --- |
| 코드 작업 규칙 | 디렉터리 표(`src/projinit/`, `projinit.toml` 등), 언어와 스타일(Python, uv, PEP 8, 의존성 제한) | 공통 부분(문서 우선 절차, 추적성, 테스트·검증·변경 원칙)만 남긴다. 디렉터리 구조와 언어·스타일은 프로젝트 고유 문서 **시스템 구조**(`knowledge/semantic/Architecture.md`)로 옮긴다. |
| 포인터 규약 | 제품 비전으로 가는 링크 | 링크를 지우고 문장만 남긴다. |
| PR 규칙 | 원격 저장소 주소 | 템플릿 빈 자리 `{{repository}}`로 바꾼다. |
| 문서 작업 규칙, 작업 관리 규칙 | `uv run python -m projinit.check_*` 명령 | 검증 도구의 `<projinit> check`를 가리키는 문장으로 바꾼다. |
| 작업 관리 규칙 | 기록 예시의 경로(`design/Templates.md`, `src/projinit/init.py`) | 코드 블록 안의 예시라 검사에는 걸리지 않지만, 어느 프로젝트에도 맞는 일반적인 예로 바꾼다. |

규칙: **공통 문서는 공통 문서와 인덱스로만 링크한다.** 제품 비전, 시스템 구조, 상세 설계, 코드로 가는 링크는 공통 문서에 두지 않는다. 그런 링크가 있으면 다른 프로젝트에서 대상이 없어 깨진다. 이 규칙은 템플릿 테스트(아래 4절)가 검사한다.

ProjInit 자신도 같은 경계를 따른다. 이 저장소의 `knowledge/semantic/Architecture.md`에 `src/projinit/` 구조와 Python·uv 규칙을 둔다.

## 3. 템플릿 원본

[자기 적용 원칙](../ProductVision.md#3-핵심-요구사항)대로 원본은 하나다.

- 원본은 패키지 안의 `src/projinit/templates/<언어>/`다. 언어마다 폴더 하나이고 지금은 `ko`가 있다([언어 선택 설계 3절](Language.md#3-폴더-구조)). 패키지와 함께 배포되므로 `uvx`로 받은 어느 버전에서든 그 버전의 템플릿을 쓴다.
- 이 저장소의 공통 문서(`AGENTS.md`, `CLAUDE.md`, 위 1절의 공통 규칙 문서)는 템플릿을 이 저장소의 값으로 채운 결과와 **같아야 한다**. 다르면 검사기가 잡는다(5절). 그래서 공통 규칙을 고칠 때는 템플릿을 고치고 다시 만든다.
- 다시 만드는 명령은 `projinit init --refresh-common`이다. 공통 문서만 템플릿에서 다시 쓰고 다른 파일은 건드리지 않는다. 이전에 미룬 갱신 기능(`upgrade`) 전체가 아니라, 공통 문서를 다시 쓰는 일만 한다.
- 생성하는 GitHub 워크플로(`.github/workflows/verify.yml`, `projinit-upgrade.yml`)는 GitHub가 지원하는 Node 런타임에서 도는 액션 판을 쓴다. 지금은 `actions/checkout@v5`, `astral-sh/setup-uv@v7`이다(둘 다 `node24`, I77, E337). 판을 올리면 `upgrade`가 기존 프로젝트에 전한다. 고정 파일인 `verify.yml`은 다시 쓰고 사용자가 고쳤으면 질문을 남기며, 고칠 수 있는 `projinit-upgrade.yml`은 사용자 수정 위에 병합한다(10.3절).

**빈 자리**: 템플릿 안의 `{{이름}}`을 `projinit.toml`의 `[template]` 표의 값으로 바꾼다. 이름은 영문 소문자·숫자·`_`만 쓴다. 그래서 문서에서 빈 자리를 설명할 때 `{{이름}}`처럼 한글로 쓰면 빈 자리로 보지 않는다. 지금 필요한 것은 `repository`(원격 저장소 주소) 하나다. 값이 없는 빈 자리가 남으면 초기화가 실패한다.

## 4. 템플릿 테스트

템플릿 자체를 테스트로 검사한다.

- 템플릿을 임시 폴더에 초기화한 결과가 검증 전체(`projinit check`)를 통과한다. 즉 빈 프로젝트가 처음부터 규칙을 지키는 상태다.
- 공통 문서의 링크가 공통 문서와 인덱스로만 간다. [선택 링크](../../procedural/DocumentationRule.md#3-링크-규칙)는 대상이 없어도 되므로 제외한다.
- 모든 빈 자리가 채워진다.

## 5. 버전 묶기 (I10)

문서와 검사기는 한 쌍이므로 `projinit.toml`의 `version` 하나로 묶는다.

- 초기화는 실행 중인 ProjInit의 버전을 `version`에 적고, 그 버전의 템플릿으로 공통 문서를 만들며, 그 버전의 검사기를 부르는 hook 명령을 건다.
- 새 검사 **템플릿 일치 검사**: 공통 문서가 실행 중인 검사기의 템플릿을 설정의 값으로 채운 결과와 같은지 본다. 다르면 문서마다 문제를 보고한다. 누가 공통 문서를 손으로 고쳤거나, 설정의 버전만 올린 경우에 걸린다.
- 새 검사 **버전 일치 검사**: 실행 중인 검사기의 버전이 설정의 `version`과 같은지 본다. `projinit.command`가 지정된 저장소(ProjInit 자신처럼 작업 트리의 검사기를 쓰는 곳)는 버전을 고정하지 않으므로 건너뛴다.
- 두 검사는 `projinit check`에 들어간다. 구현은 [검사기 설계의 템플릿 일치 검사기](Checkers.md#14-템플릿-일치-검사기)에 있다.

**릴리스**: ProjInit의 버전은 `pyproject.toml`의 `version`이다. 릴리스는 `main`에 병합된 뒤 그 커밋에 `v<버전>` 태그를 붙여 원격에 올린다. 다른 프로젝트는 그 태그로 설치한다(`uvx --from <source>@v<버전> projinit`). 첫 릴리스는 `v0.1.0`이다.

버전을 올리는 작업에서는 [README](../../../README.md)의 상태 줄과 설치 예시의 버전도 새 버전으로 고친다. README에 적힌 `v<버전>`이 모두 `pyproject.toml`의 버전과 같은지 [tests/unit/test_release.py](../../../tests/unit/test_release.py)가 확인하므로, 빠뜨리면 검증에서 걸린다.

## 6. 작업 나누기

| 순서 | 태스크 | 범위 |
| --- | --- | --- |
| 1 | M2-T5 | 템플릿 원본 만들기. 공통 문서를 2절대로 나눠 `src/projinit/templates/`로 옮기고, 이 저장소에 시스템 구조 문서를 만든다. 템플릿 테스트(4절). |
| 2 | M2-T2 | `projinit init`과 `--refresh-common`. 이 저장소의 공통 문서를 템플릿에서 다시 만든다. |
| 3 | M2-T3 | 초기화할 때 강제 장치(hook, CI, PR 템플릿)와 `core.hooksPath` 설치. |
| 4 | M2-T6 | 템플릿 일치 검사와 버전 일치 검사(5절, I10). |
| 5 | M2-T4 | 첫 세션 안내. |
| 6 | M2-T7 | `v0.1.0` 릴리스와, 빈 폴더에서 초기화부터 첫 세션까지 처음부터 끝까지 시험. |

## 7. 미결정 사항

- **원격 저장소 공개 여부**: `source = "git+https://github.com/qazcdesnu/ProjInit"`로 설치하려면 저장소가 공개여야 한다. 비공개로 두면 다른 컴퓨터에서는 그 컴퓨터의 GitHub 인증(SSH 키 등)이 있어야 설치된다. M2-T7 전에 정한다.

## 8. 구현

[src/projinit/template.py](../../../src/projinit/template.py)가 템플릿을 읽고 빈 자리를 채운다. 템플릿 파일은 `src/projinit/templates/<언어>/` 아래에 초기화한 프로젝트와 같은 상대 경로로 둔다.

- [template_dir](../../../src/projinit/template.py#template_dir): 지금 언어의 템플릿 디렉터리([언어 선택 설계](Language.md#93-언어별-템플릿-폴더)).
- [COMMON_FILES](../../../src/projinit/template.py#COMMON_FILES): 에이전트와 무관한 공통 파일의 상대 경로. `AGENTS.md`, 1절의 공통 규칙 문서 아홉 개, git hook 두 개, CI와 PR 템플릿이다.
- [AGENT_FILES](../../../src/projinit/template.py#AGENT_FILES): 에이전트 이름 → 그 에이전트를 켰을 때만 만드는 공통 파일([에이전트 지원 설계](Agents.md#4-에이전트별-공통-파일)). `claude`는 `.claude/settings.json`, `.claude/commands/start.md`, `.claude/commands/workflow.md`, `.claude/commands/review.md`, `codex`는 `AGENTS.md`, `.codex/hooks.json`, `.agents/skills/start/SKILL.md`, `.agents/skills/start/agents/openai.yaml`, `.agents/skills/workflow/SKILL.md`, `.agents/skills/review/SKILL.md`이다. `antigravity`는 `.agents/hooks.json`과 Codex의 `.agents/skills/` 파일이다. 둘을 함께 켜면 [common_files](../../../src/projinit/template.py#common_files)가 겹치는 파일을 한 번만 넣는다([에이전트 지원 설계 8.6절](Agents.md#86-antigravity-m23)).
- [TEAM_FILES](../../../src/projinit/template.py#TEAM_FILES): 팀을 켠 프로젝트에만 있는 공통 파일. 리드의 팀 skill이고, 켠 에이전트의 skill 폴더 것만 만든다([팀 운영 설계 8절](Team.md#8-켜고-끄기와-명령)).
- [HOOK_FILES](../../../src/projinit/template.py#HOOK_FILES): 템플릿 대신 [agent_hooks](../../../src/projinit/check_hooks.py#agent_hooks)로 만드는 hook 설정 파일. `.claude/settings.json`(Claude)과 `.codex/hooks.json`(Codex)이다(M15-T4). 팀을 켜면 에이전트마다 팀 hook을 더한다(M28-T7). `.agents/hooks.json`(Antigravity)은 이름 붙인 항목 `projinit` 아래에 hook 표를 둔다(M23-T2).
- [RETIRED_FILES](../../../src/projinit/template.py#RETIRED_FILES): 예전 버전의 관리 파일이었지만 지금은 아닌 파일. Claude Code 사용자 명령 `.claude/commands/start.md`, `workflow.md`, `review.md`이며 skill로 옮겼다(M15-T3). 다시 만들 때 지운다(고쳤거나 출처를 모르면 질문). 지워서 빈 폴더가 되면 그 폴더도 지운다.
- [SKILL_DIRS](../../../src/projinit/template.py#SKILL_DIRS), [skill_source](../../../src/projinit/template.py#skill_source), [CLAUDE_SKILL_FIELDS](../../../src/projinit/template.py#CLAUDE_SKILL_FIELDS): skill은 템플릿 `skills/<이름>/SKILL.md` 한 벌이다. `.claude/skills/<이름>/SKILL.md`와 `.agents/skills/<이름>/SKILL.md`는 그 원본을 부르는 방법(`{{call}}`, Claude는 `/`, `.agents/skills/`는 Codex `$`와 Antigravity `/`를 함께 적는 [shared_call](../../../src/projinit/template.py#shared_call))만 채워 만들고, Claude 위치에는 `CLAUDE_SKILL_FIELDS`의 frontmatter 줄(`start`의 `disable-model-invocation: true`, `workflow`의 `argument-hint`)을 더한다([에이전트 지원 설계 8.2절](Agents.md#82-skill-원본-한-벌-위치-둘)).
- [ORCA_FILES](../../../src/projinit/template.py#ORCA_FILES): 설정의 `integrations.orca.enabled`가 참이면 있는 공통 파일 `orca.yaml`, `.worktreeinclude`. 내용은 템플릿이 아니라 `orca.orca_yaml`(실행 명령을 넣는다)과 `orca.worktree_include`([Orca 결합 설계 2절](Orca.md))가 만든다. 고칠 수 있는 파일이라 사용자가 고치면 갱신이 병합한다. 끄면 다시 만들 때 지운다(M17-T6, [긴 실행과 병렬 작업 설계 6절](Parallel.md#6-orca-최소-결합-m17-t5)).
- [UPGRADE_FILES](../../../src/projinit/template.py#UPGRADE_FILES): 설정의 `workflow.upgrade_pr`이 참이면 있는 공통 파일. 갱신 PR 워크플로 `.github/workflows/projinit-upgrade.yml`이다([안전한 갱신 설계 10절](Upgrade.md#10-갱신-pr-워크플로)). 고정 파일이다.
- [common_files](../../../src/projinit/template.py#common_files): `Config`를 받아 그 프로젝트의 공통 파일 목록을 돌려준다. `COMMON_FILES` 뒤에, 설정의 `AGENTS`([검사기 설계의 설정](Checkers.md#11-설정)) 순서로 설정의 `agents`에 있는 에이전트의 파일을 붙이고, `workflow.upgrade_pr`이 참이면 `UPGRADE_FILES`를, Orca 결합을 켰으면 `ORCA_FILES`를, 팀이 켜져 있으면 `TEAM_FILES`를 붙인다. 설정에서 빠진 `TEAM_FILES`와 `UPGRADE_FILES`는 다시 만들 때 지운다(고친 파일이면 질문). 이 저장소의 같은 파일은 템플릿을 채운 결과와 같아야 한다.
- [INITIAL_FILES](../../../src/projinit/template.py#INITIAL_FILES): 처음에만 만드는 파일의 상대 경로. 인덱스, 작업 관리 문서 네 개, 설정 파일이다.
- [TemplateError](../../../src/projinit/template.py#TemplateError): 값이 없는 빈 자리가 있을 때의 오류.
- [EXECUTABLE_FILES](../../../src/projinit/template.py#EXECUTABLE_FILES): 실행 권한을 줄 파일. `.githooks/pre-commit`, `.githooks/commit-msg`.
- [render_values](../../../src/projinit/template.py#render_values): `Config`를 받아 빈 자리 값 사전을 만든다. 설정의 `[template]` 값에, 설정에서 만든 실행 명령 `projinit`([강제 장치 검사기의 `projinit_command`](Checkers.md#8-강제-장치-검사기))을 더한다. 실행 명령을 만들 수 없으면 넣지 않는다. 강제 장치 템플릿은 이 실행 명령 하나만 빈 자리로 두고 나머지 명령 부분(`check --hook stop` 등)은 직접 적는다. hook 명령 전체를 빈 자리로 두면 그 안의 큰따옴표가 JSON 설정 파일을 깨기 때문이다. 채운 결과가 강제 장치 검사기가 기대하는 명령과 같은지는 테스트가 확인한다.
- [render](../../../src/projinit/template.py#render): 템플릿 파일 하나의 상대 경로와 값 사전을 받아, 모든 `{{이름}}`을 값으로 바꾼 내용을 돌려준다. 값이 없는 빈 자리가 있으면 그 이름들을 담아 `TemplateError`를 낸다.

테스트는 [tests/unit/test_template.py](../../../tests/unit/test_template.py)다.

- 모든 템플릿 파일이 값과 함께 채워지고, 값이 빠지면 오류가 난다.
- 채운 공통 문서의 링크가 공통 파일과 처음 만드는 파일로만 간다(2절).
- `CLAUDE.md` 템플릿은 `@AGENTS.md` 줄로 진입 문서를 가져오고 규칙을 두지 않는다(M15-T2). 시작 skill 본문은 진입 문서 이름만 빼고 `/start` 명령 본문과 같다(M8-T1).
- 공통 파일과 처음 만드는 파일을 임시 폴더에 채워 쓰면 문서 링크 검사와 작업 관리 검사를 통과한다. 강제 장치까지 포함한 검증 전체 통과는 [초기화 명령](#9-초기화-명령)의 테스트가 시험한다.

## 9. 초기화 명령

[src/projinit/init.py](../../../src/projinit/init.py)가 `projinit init`을 구현한다.

```sh
projinit init [--root <폴더>] [--repository <원격 저장소 주소>] [--agent <claude|codex|antigravity>]… [--language ko|en]
projinit init --refresh-common [--root <폴더>] [--dry-run] [--agent claude|codex|antigravity]…
```

- 설정 파일도 템플릿(`src/projinit/templates/<언어>/projinit.toml`)이며 처음 만드는 파일에 들어간다. 빈 자리는 `version`(실행 중인 ProjInit 버전), `source`(설치 출처), `agents`(쓸 에이전트의 TOML 목록), `language`(프로젝트의 언어), `repository`(원격 저장소 주소)다. 설정 파일을 먼저 채운 뒤, 그 설정으로 `render_values`를 만들어 나머지 파일을 채운다.
- [DEFAULT_SOURCE](../../../src/projinit/init.py#DEFAULT_SOURCE): 설치 출처의 기본값 `git+https://github.com/qazcdesnu/ProjInit`.
- [낱말 표](Language.md#97-낱말-표)의 `not_yet`: 원격 저장소가 아직 없을 때 쓰는 값. 한국어로 `아직 없음`이다. 원격 저장소를 만들면 설정의 `template.repository`를 고치고 `--refresh-common`으로 공통 문서를 다시 만든다.
- [package_version](../../../src/projinit/init.py#package_version): 실행 중인 `projinit` 패키지의 버전.
- [repository_url](../../../src/projinit/init.py#repository_url): 원격 저장소 주소를 정한다. 인자로 받은 값, git `origin` 주소, 낱말 표의 `not_yet` 순서다.
- [init_project](../../../src/projinit/init.py#init_project): 폴더, 원격 주소, 쓸 에이전트(기본 `("claude",)`)를 받아 `common_files`의 공통 파일과 처음 만드는 파일(설정 파일 포함)을 채워 쓰고, 만든 파일의 상대 경로 목록을 돌려준다. 하나라도 이미 있으면 아무것도 쓰지 않고 그 목록을 담아 `InitError`를 낸다. 폴더가 git 저장소가 아니면 `git init`을 하고, `core.hooksPath`를 `.githooks`로 설정한다. `EXECUTABLE_FILES`에는 실행 권한을 준다. 폴더가 없으면 만든다.
- [refresh_common](../../../src/projinit/init.py#refresh_common): [refresh_actions](../../../src/projinit/init.py#refresh_actions)를 부르고 경로만 돌려준다. 하는 일은 다음과 같다. `Project`를 받아 `common_files`의 공통 파일을 `render_values`의 값으로 다시 채워 쓰고(실행 권한 포함), `ensure_ignored`를 부른 뒤, 내용이 바뀐 파일의 상대 경로 목록을 돌려준다(`.gitignore`를 고쳤으면 포함). 다른 파일은 건드리지 않는다.
- [GITIGNORE](../../../src/projinit/init.py#GITIGNORE): `.gitignore`.
- [ensure_ignored](../../../src/projinit/init.py#ensure_ignored): `Project`를 받아 루트의 `GITIGNORE`에 로컬 자료 폴더를 빼는 줄 `/<private>/`와 데이터 폴더를 빼는 줄 `/<data>/`가 있게 하고, 고쳤으면 참을 돌려준다(I26, I72). 데이터 폴더가 꺼져 있거나([tracked_data](../../../src/projinit/init.py#tracked_data)가 git이 그 폴더에서 추적하는 파일을 돌려주면) 데이터 폴더 줄은 넣지 않는다. 추적되는 파일이 조용히 git에서 빠지지 않게 하기 위해서다. 팀을 켜고 `isolation`이 `worktree`이며 `claude`를 쓰면, Claude Code가 작업자의 worktree를 만드는 [CLAUDE_WORKTREES](../../../src/projinit/init.py#CLAUDE_WORKTREES)도 뺀다. `git add -A`가 worktree를 커밋에 넣지 않게 하기 위해서다. 폴더마다, 앞뒤 공백을 지운 줄 중 `/<이름>/`, `<이름>/`, `/<이름>`, `<이름>`이 있으면 이미 있는 것으로 본다. 없으면 파일 끝에 그 줄을 더하고(파일이 줄바꿈으로 끝나지 않으면 줄바꿈을 먼저 넣는다), 파일이 없으면 그 한 줄로 만든다. 다른 줄은 그대로 둔다. `.gitignore`는 공통 파일이 아니다. 파일 전체가 아니라 이 줄 하나만 보장하므로, 이미 있는 저장소에서도 초기화를 막지 않는다.
- [settle_data_folder](../../../src/projinit/init.py#settle_data_folder): 설정 파일의 `[paths]`에 `data`가 없고(기본값을 쓰고) `tracked_data`가 비지 않으면 `[paths]`에 `data = ""`를 적어 데이터 폴더를 끄고 참을 돌려준다(I72, E302). 사용자가 `data`를 적어 두었으면 그 값을 그대로 둔다. [refresh_actions](../../../src/projinit/init.py#refresh_actions)가 `ensure_ignored` 앞에서 부르고, 껐으면 설정 파일에 [DATA_OFF](../../../src/projinit/init.py#DATA_OFF) 동작(`데이터 폴더 끔`)을 남긴다. [data_off_notes](../../../src/projinit/init.py#data_off_notes)는 그 동작이 있으면 `데이터 폴더(<기본값>/)에 이미 커밋된 파일이 있어 데이터 폴더를 껐다(projinit.toml의 [paths] data = ""). 쓰려면 paths.data에 다른 이름을 적는다.`를 돌려주고, `init --refresh-common`과 `upgrade`가 출력한다. 새 초기화는 설정을 바꾸지 않고 `ensure_ignored`만 따른다.
- [InitError](../../../src/projinit/init.py#InitError): 초기화할 수 없을 때의 오류.
- [start_hint](../../../src/projinit/init.py#start_hint): 초기화를 마친 뒤 출력하는 사용법. Claude Code를 열고 `/start`를 입력하라는 안내다.
- [codex_start_hint](../../../src/projinit/init.py#codex_start_hint): Codex를 켰을 때의 사용법. 프로젝트와 `/hooks`의 hook을 신뢰한 뒤 Codex에서 `$start`를 입력하라는 안내다. 초기화는 켠 에이전트마다 시작 안내를 마지막에 출력한다: Claude는 `start_hint`, Codex는 이 안내, Antigravity는 [antigravity_start_hint](../../../src/projinit/init.py#antigravity_start_hint)다.
- [main](../../../src/projinit/init.py#main): 위 두 동작을 실행한다. 초기화는 `--agent <이름>`을 여러 번 받는다(`claude`, `codex`, `antigravity`, 없으면 `claude`). `--language`로 프로젝트의 언어를 받고 없으면 컴퓨터의 언어를 따른다([언어 선택 설계 2.2절](Language.md#22-초기화할-때-고르기)). 그리고 만들거나 바꾼 파일을 한 줄씩 출력한다. 초기화한 경우 마지막에 `start_hint`의 글을 출력한다. 오류는 `init: <메시지>`로 출력하고 종료 코드 1로 끝난다.
- `projinit` 명령의 하위 명령 `init`이 이 `main`을 부른다.

테스트는 [tests/unit/test_init.py](../../../tests/unit/test_init.py)다. 빈 폴더 초기화 결과의 파일 목록과 검증 전체(`check`의 모든 검사기) 통과, hook 실행 권한과 `core.hooksPath`, git 저장소 생성, 원격 주소 결정 순서, 이미 있는 파일 때문에 실패하면 아무것도 쓰지 않음, `--refresh-common`이 고친 공통 문서를 되돌리고 다른 파일은 그대로 둠, `.gitignore`가 없을 때·다른 줄만 있을 때·이미 줄이 있을 때·폴더 위치를 바꿨을 때를 검사한다.

## 10. 갱신 명령

[src/projinit/upgrade.py](../../../src/projinit/upgrade.py)가 `projinit upgrade`를 구현한다. 이미 초기화한 프로젝트를 실행 중인 ProjInit 버전으로 옮긴다. 새 버전의 패키지로 실행하므로(`uvx --from <source>@v<새 버전> projinit upgrade`), 이 명령이 들어간 버전부터 그 이전 버전으로 초기화한 모든 프로젝트를 올릴 수 있다.

```sh
projinit upgrade [--root <폴더>] [--dry-run]
```

사용자 수정을 지키는 갱신(기준본, 3-way 병합, 질문)은 [안전한 갱신 설계](Upgrade.md)가 정하며, M14에서 이 절을 그 설계대로 바꾼다. 지금은 이전 목록과 미리 보기(M14-T3)까지다.

- [UpgradeError](../../../src/projinit/upgrade.py#UpgradeError): 갱신할 수 없을 때의 오류.
- [set_version](../../../src/projinit/upgrade.py#set_version): 설정 파일 내용과 버전을 받아 `[projinit]` 표의 `version` 값을 바꾼 내용을 돌려준다. 다른 줄과 주석은 그대로 둔다. `version` 줄이 없으면 `[projinit]` 제목 바로 아래에 넣는다.
- [UpgradeReport](../../../src/projinit/upgrade.py#UpgradeReport): 갱신 결과. 이전 버전, 새 버전, 돈 이전 항목(id와 설명 줄), 파일마다의 동작(`FileAction`), 알릴 것 목록이다.
- [upgrade_project](../../../src/projinit/upgrade.py#upgrade_project): 폴더와 `dry_run`을 받아 `UpgradeReport`를 돌려준다.
  1. 설정에 실행 명령(`projinit.command`)이 있으면 `UpgradeError`다. 그런 프로젝트는 버전을 고정하지 않으므로 `init --refresh-common`을 쓴다.
  2. `dry_run`이면 [in_scratch_copy](../../../src/projinit/init.py#in_scratch_copy)로 만든 임시 사본에서 아래 3~5를 그대로 하고 결과만 돌려준다. 프로젝트는 건드리지 않으며, 커밋하지 않은 변경이 있어도 된다. 그래서 미리 보기와 실제 갱신은 같은 코드가 만든 같은 결과다.
  3. 아니면 git 작업 트리에 커밋하지 않은 변경이 있을 때 `UpgradeError`다. 갱신이 진행 중인 작업과 섞이지 않게 하기 위해서다. 메시지에 `git stash -u`로 치워 두고 갱신한 뒤 `git stash pop`으로 되돌리는 방법도 적는다(I23).
  4. 설정의 옛 버전으로 [pending_migrations](../../../src/projinit/migrations.py#pending_migrations)가 고른 이전 항목을 차례로 적용한다. 이전이 바꾼 파일의 동작은 `이전`이다.
  5. 설정의 `version`을 실행 중인 버전으로 바꾸고, [refresh_actions](../../../src/projinit/init.py#refresh_actions)로 관리 파일을 다시 만든다. 그리고 알릴 것으로 `missing_index_lines`의 줄을 더한다(I50). 사용자 문서는 고치지 않는다.
- [missing_index_lines](../../../src/projinit/upgrade.py#missing_index_lines): `Project`를 받아, 템플릿 인덱스(`knowledge/index.md`)의 표 줄 가운데 링크한 문서를 프로젝트 인덱스가 링크하지 않는 줄을 돌려준다. 링크 대상은 지식 저장소 기준 경로로 비교한다. 프로젝트 인덱스는 처음 만든 뒤 프로젝트 파일이라 갱신이 고치지 않으므로, 새 버전에 생긴 문서를 붙일 수 있게 줄을 그대로 알려 준다.
- [next_step](../../../src/projinit/upgrade.py#next_step): 갱신을 마친 뒤 출력하는 다음 할 일. 바뀐 파일을 코딩 에이전트에서 작업으로 등록해 커밋하게 하라는 안내다.
- [dry_run_note](../../../src/projinit/upgrade.py#dry_run_note): 미리 보기 뒤에 출력하는 안내. 아무것도 바꾸지 않았고, `--dry-run` 없이 실행하면 위대로 바뀐다는 것이다.
- [main](../../../src/projinit/upgrade.py#main): 갱신하고 `upgrade: <옛 버전> → <새 버전>`(미리 보기면 끝에 `(미리 보기)`), 이전 항목(`이전: <id>`와 설명 줄), 파일마다 `<동작>: <경로>`, 알릴 것, 그리고 `next_step`이나 `dry_run_note`의 글을 출력한다. 오류는 `upgrade: <메시지>`로 출력하고 종료 코드 1로 끝난다. `projinit` 명령의 하위 명령 `upgrade`가 이 `main`을 부른다. 미리 보기가 아니면 쓰거나 병합한 파일을 적어 두어, 다음 커밋의 pre-commit이 그 파일을 다시 고쳤을 때 `upgrade-fix` 신호를 적게 한다([배우는 고리 설계 10.2절](Learning.md#102-신호를-적는-곳)).

### 10.1 이전 목록

[src/projinit/migrations.py](../../../src/projinit/migrations.py)는 구조를 바꾸는 이전을 버전 조건과 함께 둔다([안전한 갱신 설계 6절](Upgrade.md#6-이전-목록)).

- [Migration](../../../src/projinit/migrations.py#Migration): 이전 항목. `id`, 생긴 버전 `since`, 이 프로젝트에 필요한지 보는 `needed(root)`, 할 일을 사람이 읽는 줄로 돌려주는 `describe(root)`, 적용하고 (바뀐 파일, 알릴 것)을 돌려주는 `apply(root)`를 가진다.
- [version_key](../../../src/projinit/migrations.py#version_key): `0.5.0` 같은 버전 문자열을 비교할 수 있는 정수 튜플로 바꾼다. 읽을 수 없으면 빈 튜플이라 어느 버전보다도 오래된 것으로 본다.
- [MIGRATIONS](../../../src/projinit/migrations.py#MIGRATIONS): 이전 항목 목록. 생긴 버전 차례다. `agents-entry`(0.9.0, 설정의 `paths.entry = "CLAUDE.md"`를 `"AGENTS.md"`로 바꾼다)와 `knowledge-layout`(0.5.0, `docs/` 구조를 [migrate](../../../src/projinit/migrate.py#migrate)로 옮기고 옛 경로가 남은 곳을 [find_old_paths](../../../src/projinit/migrate.py#find_old_paths)로 찾아 경로 차례로 알린다. 갱신이 곧 다시 쓰는 관리 파일의 옛 경로는 알리지 않는다) 하나다.
- [pending_migrations](../../../src/projinit/migrations.py#pending_migrations): 루트와 설정의 옛 버전을 받아, `since`가 옛 버전보다 크고(옛 버전이 없으면 모두) `needed`가 참인 항목을 차례로 돌려준다.

### 10.2 미리 보기

- [FileAction](../../../src/projinit/init.py#FileAction): 파일 하나의 동작. 경로와 동작(`write`, `merge`, `question`, `delete`, `migrate`)이다. 미리 보기에 보일 때는 `label`이 지금 언어의 동작 이름(한국어 `쓰기`, `병합`, `질문`, `지움`, `이전`)을 돌려준다.
- [refresh_actions](../../../src/projinit/init.py#refresh_actions): `refresh_common`과 같은 일을 하고 파일마다의 동작을 돌려준다. `refresh_common`은 이것의 경로만 돌려준다.
- [in_scratch_copy](../../../src/projinit/init.py#in_scratch_copy): 루트와 함수를 받아, 임시 폴더에 `HEAD`의 git worktree를 만들고 git이 추적하거나 무시하지 않는 작업 파일을 그 위에 덮어쓴 뒤(작업 트리에서 지운 추적 파일은 지운다), 사본 경로로 함수를 불러 결과를 돌려준다. worktree라 이력이 있어 [written_by_projinit](../../../src/projinit/managed.py#written_by_projinit)이 실제 갱신과 같게 판단한다. 커밋이 없는 저장소면 빈 git 저장소에 복사한다. 끝나면 worktree를 지운다. 미리 보기가 실제 갱신과 같은 코드를 쓰게 한다.
- `init --refresh-common --dry-run`도 같은 방법으로 사본에서 `refresh_actions`를 돌려 동작만 출력한다.

### 10.3 관리 파일과 기준본

[src/projinit/managed.py](../../../src/projinit/managed.py)는 관리 파일의 기준본, 사용자 수정, 갱신 질문을 다룬다([안전한 갱신 설계 3·4·5·7절](Upgrade.md#3-관리-파일과-사용자-수정), M14-T2·T4).

- [BASE_DIR](../../../src/projinit/managed.py#BASE_DIR): 기준본 폴더 `.projinit/base`. 관리 파일과 같은 경로 구조로 ProjInit이 마지막으로 쓴 판을 담는다.
- [QUESTIONS_DOC](../../../src/projinit/managed.py#QUESTIONS_DOC): 갱신 질문 문서 `.projinit/questions.md`.
- [FIXED_FILES](../../../src/projinit/managed.py#FIXED_FILES): 고정 파일 `.githooks/.gitattributes`, `.githooks/pre-commit`, `.githooks/commit-msg`, `.github/workflows/verify.yml`. [is_fixed](../../../src/projinit/managed.py#is_fixed)는 이것과 팀 역할 정의([is_team_agent](../../../src/projinit/template.py#is_team_agent)가 참인 파일)에 참이다. 나머지 관리 파일은 고칠 수 있는 파일이다.
- [managed_texts](../../../src/projinit/managed.py#managed_texts): `Project`를 받아 관리 파일마다 새 판(설정으로 채운 템플릿과 팀 역할 정의)을 돌려준다.
- [read_base](../../../src/projinit/managed.py#read_base), [write_base](../../../src/projinit/managed.py#write_base), [remove_base](../../../src/projinit/managed.py#remove_base): 관리 파일 하나의 기준본을 읽고(없으면 None), 쓰고, 지운다.
- [written_by_projinit](../../../src/projinit/managed.py#written_by_projinit): 기준본이 없을 때 지금 파일을 ProjInit이 쓴 것으로 볼지 정한다([안전한 갱신 설계 11절](Upgrade.md#11-기준본이-없을-때)). 파일이 줄바꿈 차이(CRLF와 LF)를 빼고 `HEAD`와 같아야 하고, `strict`(갱신)면 그 파일을 마지막으로 바꾼 커밋이 설정 파일도 바꿨어야 한다.
- [git_env](../../../src/projinit/managed.py#git_env): git hook이 자기 저장소를 위해 넣는 환경 변수(`GIT_INDEX_FILE`, `GIT_DIR`, `GIT_WORK_TREE`)를 뺀 환경. 관리 파일과 미리 보기 사본이 부르는 git은 이 환경으로 돈다. hook 안에서 돌 때(테스트를 포함한 검사) 바깥 저장소의 인덱스를 쓰지 않게 한다.
- [has_conflict_markers](../../../src/projinit/managed.py#has_conflict_markers): 글에 git 충돌 표시 줄(`<<<<<<< `, `=======`, `>>>>>>> `로 시작하는 줄)이 있는지.
- [merge_texts](../../../src/projinit/managed.py#merge_texts): 사용자 판, 기준본, 새 판, 경로를 받아 `git merge-file -p`로 3-way 병합하고 (결과, 충돌 여부)를 돌려준다. 충돌이면 결과에 충돌 표시가 있다. `.json` 파일은 결과를 JSON으로 읽을 수 없으면 충돌로 본다.
- [Question](../../../src/projinit/managed.py#Question): 갱신 질문 하나. 경로, 종류(`충돌`, `고친 고정 파일`, `고친 채 빠진 파일`, `출처 모름`), 고를 것이다.
- [read_questions](../../../src/projinit/managed.py#read_questions): 질문 문서에서 (줄, 질문) 목록을 읽는다. 질문 줄은 ``- `<경로>`: <종류>. <고를 것>``이다.
- [add_questions](../../../src/projinit/managed.py#add_questions): 질문을 질문 문서에 더한다. 같은 경로의 질문이 이미 있으면 새 것으로 바꾼다. 문서가 없으면 안내 문단과 함께 만든다.

테스트는 [tests/unit/test_managed.py](../../../tests/unit/test_managed.py)다.

[refresh_actions](../../../src/projinit/init.py#refresh_actions)는 관리 파일마다 사용자 판(P), 기준본(B), 새 판(N)으로 [안전한 갱신 설계 5절](Upgrade.md#5-갱신-계획)의 표대로 동작하고, 모든 관리 파일의 기준본을 N으로 쓴다. 동작은 `write`, `merge`, `question`, `delete`, `migrate`이고 출력에는 그 이름(`쓰기`, `병합`, `질문`, `지움`, `이전`)으로 보인다. 질문이 생기면 `add_questions`로 적는다. `upgrade`는 `strict_origin`을 참으로, 이전 항목이 옮긴 파일을 `trusted`로 넘긴다(기준본이 없어도 ProjInit이 쓴 것으로 본다).

테스트는 [tests/unit/test_upgrade.py](../../../tests/unit/test_upgrade.py)와 [tests/unit/test_migrations.py](../../../tests/unit/test_migrations.py)다. 이전 버전 프로젝트의 갱신(버전, 공통 파일, 설정의 다른 줄 유지), 커밋하지 않은 변경이 있을 때와 실행 명령이 있을 때의 거부, `version` 줄이 없는 설정, 미리 보기가 아무것도 바꾸지 않고 실제 갱신과 같은 동작을 보고함, 커밋하지 않은 변경이 있어도 미리 보기는 됨, 버전 비교와 이전 항목 고르기를 검사한다.


## 11. 규칙 문서 크기 예산

공통 규칙 문서(`knowledge/procedural/`의 템플릿)는 고칠 때마다 늘기만 했다([자기 진단 3.1](../vision/SelfAssessment.md#31-무게)). 에이전트가 읽는 양을 줄이려고 크기에 예산을 둔다(M13-T4, [v1.0 비전 5.1절](../vision/VisionV1.md#51-강제되는-일하는-방식)).

- [RULE_DOCS_BUDGET](../../../src/projinit/template.py#RULE_DOCS_BUDGET)는 공통 규칙 문서 템플릿을 합친 바이트 수의 상한이다. 첫 값은 v0.6.6의 합계(153,113바이트)다.
- 단위 테스트가 템플릿 합계가 예산 이하인지 검사한다. 규칙을 더하면 같은 만큼 다른 곳을 줄이거나, 줄일 수 없으면 예산을 올리는 이유를 그 작업 기록의 결정 사항에 적고 예산을 고친다.
- M14에서 154,919바이트로 올렸다. 사용자 수정을 지키고 고치기 전에 묻는 절차와 갱신 PR 워크플로가 새 규칙이라 다른 규칙을 깎아 맞추지 않았다(M14-T2, M14-T6의 결정 사항).
- M15-T3에서 진입 문서와 디렉터리 표를 줄여 154,832바이트로 내렸다.
- M16-T5에서 완료 절차의 정본 병합 단계와 대체된 결정 인용 규칙을 더해 155,203바이트로 올렸다.
- M17-T3에서 자율 실행의 반복 상한을, M17-T2에서 작업 필드와 `tasks`·`handoff` 명령을 더해 155,932바이트로 올렸다.
- M17-T4·T5에서 팀의 실험 표시·격리·자동 반려와 기록 조각을 더해 156,856바이트로 올렸다.
- M19-T2에서 사건의 `규칙` 필드와 검토 대기 목록의 `근거` 필드(배우는 고리의 규칙 후보)를 더해 157,440바이트로 올렸다.
- M19-T3에서 검증 도구 문서에 규칙 변경 관문(`check_rules`)과 `[rules]` 설정을 더해 159,226바이트로 올렸다.
- M19-T4에서 개선 보고 절차(작업 관리 규칙 4.17, `feedback` skill)와 규칙 후보를 모으는 때를 더해 160,519바이트로 올렸다.
- I64에서 같은 반려 기준이 되풀이될 때 완료 조건을 다시 보는 팀 규칙(규칙 후보 R13)을 더해 160,857바이트로 올렸다.
- M20-T2에서 절차 skill 표에 `guide`를 더해 161,133바이트로 올렸다.
- I68에서 조사한 결과를 시키지 않아도 조사 메모로 저장하는 자료 폴더 규칙을 더해 161,914바이트로 올렸다.
- M20-T4에서 첫 작업에 설정 안내 단계를 더해 162,455바이트로 올렸다.
- M21-T5부터 예산은 언어마다 따로 둔다([언어 선택 설계 5.3절](Language.md#53-영어-규칙-문서를-쓰는-기준)). 한국어는 문서와 기록을 프로젝트의 언어로 쓰는 문장을 더해 162,584바이트로 올렸다. 영어의 첫 값은 영어 템플릿을 다 쓴 합계(154,793바이트)에 같은 문장을 고칠 여지를 둔 155,000바이트다.
- M21-T6에서 검증 도구의 설정 예에 `language` 키를 더해 한국어를 162,705바이트로 올렸다. 영어는 154,903바이트로 예산 안이다.
- I72에서 자료 폴더 규칙 5절에 자료의 성질마다 자리(`private/`, 데이터 폴더 `localdata/`, 저장소 밖)를 적고 같은 절의 문장을 줄여, 예산을 올리지 않고 한국어 162,704바이트, 영어 154,907바이트로 맞췄다.
- I76(e71d0e6)에서 pre-commit이 언제나 스테이징한 내용을 검사한다고 검증 도구 9절과 팀 규칙 7절을 고쳐, 예산을 올리지 않고 한국어 162,660바이트, 영어 154,921바이트로 맞췄다.
- 예산은 내릴 수만 있게 쓰는 것이 목표다. 규칙 문서를 줄인 작업은 예산도 그만큼 내린다.
