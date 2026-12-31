# 1.0 호환성 약속 설계

이 문서는 1.0부터 1.x 안에서 깨지지 않게 지킬 공개 표면이 무엇인지, 무엇을 깨는 변경으로 보는지, 바꿔야 할 때 옛 이름을 어떻게 받는지, 그리고 그것을 지키는 검사를 정한다(M22-T2). 약속의 대상과 빼는 것, 바꾸는 방법은 [1.0 비전 8절](../vision/VisionV1.md#8-10이-약속할-호환성)과 사용자 결정 E316, 그리고 v1.2.0에서 팀 기능의 공개 설정·명령·blackboard 형식을 편입한 사용자 결정 E380을 따른다. 전체 문서 목록은 [문서 인덱스](../../index.md)에서 확인한다.

## 1. 원칙

- 1.0의 공개 표면은 목록 파일로 남긴다. 목록에 있던 것이 지금 코드에서 사라지면 검사가 실패한다(4절).
- 약속한 것을 바꿔야 하면 새 이름을 더하고 옛 이름은 1.x 내내 그대로 받는다. 지우는 것은 2.0에서만 한다(5절).
- 새 것을 더하는 것은 깨는 변경이 아니다. 다만 목록에 더해 다음 버전부터 약속에 들게 한다.
- 새 검사는 그 검사가 생긴 뒤의 기록에만 적용한다. 고칠 수 없는 완료 기록과 사건 기록을 새 검사가 막지 않는다([안전한 갱신 설계 1절](Upgrade.md#1-지금의-문제)의 I47).

## 2. 약속하는 것

| 대상 | 공개 표면 | 깨는 변경 |
| --- | --- | --- |
| 설정 파일 `projinit.toml` | `config.settings_keys`의 키(`[feedback]`, `[team]` 포함)와 그 뜻, 값의 형(문자열, 문자열 목록, 참·거짓, 1 이상의 정수), 정해진 값(`workflow.pr_unit`의 `task`·`milestone`, `team.isolation`의 `none`·`worktree` 등) | 키를 지우거나 이름을 바꾸기, 같은 값의 뜻을 바꾸기, 받던 값을 거부하기, 기본값을 사용자가 눈치채게 바꾸기 |
| 지식 저장소 | 네 폴더(`procedural`, `semantic`, `episodic`, `prospective`)와 공통 규칙이 이름을 정한 문서의 경로(`config.DOC_KINDS`, [검사기 설계 11절](Checkers.md#11-설정), `Board.md` 포함), 공통 문서의 경로(`TeamRule.md` 제외), `Events-M<n>.md`와 `Done-M<n>.md`의 이름, 작업 기록 조각의 경로 `episodic/tasks/<ID>.md` | 폴더나 문서를 옮기거나 이름을 바꾸기 |
| 기록 형식 | 작업 ID(`M<n>-T<k>`, 이슈 `I<n>`·`H<n>`), 진행 중·완료 기록의 절과 필드, 사건 줄(`- E<n> <종류>: …`)과 그 필드, 사실·결정 줄(`- S<n> <종류>: …`)과 그 필드, 작업 기록 조각의 형식(제목 줄, 첫 필드 `상태: 진행`·`완료`, 그 아래의 진행 중·완료 기록)과 그것을 합치는 `task fold`([기록 설계 9절](Records.md#9-기록-조각-m17-t5)), blackboard(`Board.md`)의 기본 절(`맡긴 일`, `공유 요약`)과 맡긴 일 기본 필드(`목표`, `범위`, `완료 조건`, `참고`). 이 낱말은 언어마다 [낱말 표](Language.md#97-낱말-표)에 있다. 규칙 문서의 경로와 절 번호(규칙 ID `TaskRule#4.14`가 가리키는 것, `TeamRule.md` 제외) | 낱말이나 줄 모양을 바꾸어 이미 쓴 기록이 읽히지 않거나 검사에 막히게 하기, 규칙 문서의 절 번호를 다른 뜻으로 다시 쓰기 |
| 포인터 문법 | 문서→심볼 링크(`<파일>#<심볼>`, `<파일>#<클래스>.<메서드>`)와 코드의 `@doc:`, `@stub:`([추적 설계](Trace.md)) | 표시 이름이나 링크 모양을 바꾸기 |
| 명령 | 사람이 쓰는 명령(`team`, `init --team` 포함)과 hook·기록 명령의 이름, 하위 명령, 옵션, 옵션의 정해진 값, 위치 인자의 수, 종료 코드(6절), `--json` 출력의 키와 값의 형(`status --json`의 `team` 포함) | 명령·옵션·값을 지우거나 이름을 바꾸기, 종료 코드의 뜻을 바꾸기, `--json`의 키를 지우거나 형을 바꾸기 |
| 갱신 | 사용자 문서를 고치지 않음, 사용자가 고친 관리 파일을 잃지 않음([안전한 갱신 설계 2절](Upgrade.md#2-원칙)) | 사용자 수정을 묻지 않고 덮어쓰기 |
| 개선 보고 | 기본은 `off`, 자동 전송 없음, 보내기 전 전체 글을 보여 줌([배우는 고리 설계 14절](Learning.md#141-설정과-명령)) | 기본을 켜기, 묻지 않고 보내기 |

기록 명령(`task`, `issue`, `event`, `fact`, `run`)과 hook 명령(`check`, `commits`, `commit-msg`, `pr-order`, `context`)도 명령 표면에 넣는다. 비전은 사람이 쓰는 명령만 적었지만 사용자가 둘을 넣기로 정했다(E320). 에이전트가 규칙대로 기록 명령을 부르고, 갱신하지 않은 프로젝트의 hook 설정이 옛 이름으로 부르기 때문이다. 명령의 종류(사람, 기록, hook)는 [도움말 설계의 명령 표](Guide.md#32-projinit---help와-명령의-종류)를 따른다.

## 3. 약속에서 빼는 것

E316과 E380(v1.2.0 팀 기능 정식 편입)에서 정한 제외 범위다.

- **팀 내부 구현과 Orca 결합.** v1.2.0에서 `[team]` 설정, `team` 명령과 옵션, `init --team`, `status --json`의 `team`, `Board.md` 경로와 맡긴 일 기본 형식(`맡긴 일`, `공유 요약`, `목표`, `범위`, `완료 조건`, `참고`)을 1.x 약속에 넣었다(E380). 반면 팀의 역할 본문(`.claude/agents/*.md`, `.codex/agents/*.toml`, `.agents/agents/*.md`), 평가 방식, 보고·평가 문구(`section_report`, `field_result`, `field_changed`, `field_checks`, `field_blockers`, `field_worker`, `field_verdict`, `field_checked`, `field_raise`, `field_auto_reject`), 내부 팀 hook 명령(`team-board`, `team-guard`, `team-report`), 팀 규칙 문서(`TeamRule.md`) 문장·구조는 계속 약속 밖에 두어 1.x 안에서 바뀔 수 있게 한다. Orca 결합(`[integrations.orca]`, `orca.yaml`, `worktree` 명령)도 다른 도구에 기대어 그 도구가 바뀌면 따라 바뀌므로 약속에서 뺀다. 작업 기록 조각은 Orca 결합을 켠 worktree에서 쓰지만, 병합되어 저장소에 남고 `task fold`로 공유 기록에 합쳐지는 기록 형식이라 사용자가 약속에 넣었다(E320, 2절).
- **사람이 읽는 메시지와 도움말의 문장.** 기계가 읽을 것은 `--json` 출력이 약속한다. 메시지는 더 알아듣기 쉽게 고칠 수 있다.
- **파이썬 함수와 모듈.** projinit을 라이브러리로 부르는 것은 약속하지 않는다. 명령과 파일 형식만 약속한다.
- **규칙 문서의 내용.** 경로와 절 구조(번호)만 약속하고, 문장은 갱신으로 고쳐질 수 있다.

## 4. 공개 표면 목록과 검사

공개 표면은 코드에서 뽑는다. 손으로 적지 않으므로 코드가 바뀌면 목록과의 차이가 바로 드러난다. 뽑는 코드는 패키지가 아니라 테스트 쪽 [tests/compat.py](../../../tests/compat.py)에 둔다. 약속에서 뺀 파이썬 모듈의 내부(`cli._SUBCOMMANDS`, argparse의 파서)를 읽기 때문이다.

- [SURFACE_FILE](../../../tests/compat.py#SURFACE_FILE): 목록 파일 `tests/unit/surface-1.0.json`. 종류마다 정렬한 문자열 목록이다.
- [settings_surface](../../../tests/compat.py#settings_surface): `settings_keys`에서 `integrations.`으로 시작하는 키를 뺀 것(`[team]` 키는 포함).
- [folder_surface](../../../tests/compat.py#folder_surface): 네 폴더, `DOC_KINDS`의 문서 경로(`Board.md` 포함), 공통 파일 가운데 `knowledge/` 아래의 경로, `Events-M<n>.md`, `Done-M<n>.md`, 작업 기록 조각 `episodic/tasks/<ID>.md`. `TeamRule.md`는 뺀다.
- [record_surface](../../../tests/compat.py#record_surface): 언어마다 낱말 표의 기록 낱말(이름이 `section_`, `field_`, `kind_`, `actor_`, `reject_`로 시작하는 것과 상태·표시 낱말, 작업 기록 조각의 제목·상태 낱말, blackboard의 맡긴 일·공유 요약 낱말을 넣고 팀 보고·평가 문구 낱말은 뺌)을 `<언어> <이름>: <값>`으로, 템플릿 규칙 문서(`TeamRule.md` 제외)의 번호 붙은 절을 `<언어> <문서>#<번호>`로 적는다. 두 언어의 낱말이 다르므로 둘 다 넣는다.
- [pointer_surface](../../../tests/compat.py#pointer_surface): 코드 표시(`@doc:`, `@stub:`, 코드 분석 모듈의 정규식에서 뽑음)와 링크 모양.
- [command_surface](../../../tests/compat.py#command_surface): `projinit`의 하위 명령마다 `<명령> [<종류>]`, 그리고 argparse 파서를 붙잡아(`parse_args`를 막아 파서만 얻는다) 하위 명령, 옵션, 옵션의 정해진 값(`<옵션>=<값>`), 위치 인자(`<1>`, `<2>`)를 적는다. `team` 명령과 `init --team`은 넣고, 내부 팀 hook 명령(`team-board`, `team-guard`, `team-report`)과 Orca 명령(`worktree`)은 뺀다.
- [json_surface](../../../tests/compat.py#json_surface): 임시 폴더에 한국어 프로젝트를 새로 초기화하고 `--json`을 받는 명령을 차례로 돌려(`status --offline`, `tasks`, `trace --all`, `rules usage`, `rules candidates`, `task show`, `task start`와 실패하는 `task start`, `issue add`, `event add`, `fact add`) 출력의 키 경로와 값의 형을 세 단계까지 적는다(`status.team` 포함). 목록이면 첫 항목의 키를 `[]`로 적고, 값이 `null`이면 키만 적는다. 약 1초 걸려 단위 테스트에 둔다.
- [current_surface](../../../tests/compat.py#current_surface): 위 여섯을 종류별로 모은다. [load_surface](../../../tests/compat.py#load_surface)는 목록 파일을 읽는다.
- [compare](../../../tests/compat.py#compare): 목록에 있는데 지금 없는 것마다 `<종류>: gone: <항목>. It cannot be removed within 1.x: add the new name and keep accepting the old one (Compatibility.md).`를, 지금 있는데 목록에 없는 것마다 `<종류>: new: <항목>. Add it to the surface list: uv run python -m tests.compat --add`([ADD_COMMAND](../../../tests/compat.py#ADD_COMMAND))를 돌려준다. 메시지는 개발자용이라 영어로만 쓴다.
- [add_new](../../../tests/compat.py#add_new)와 [main](../../../tests/compat.py#main): `python -m tests.compat`은 견주어 차이를 출력하고, `--add`는 새 항목을 목록에 더한다. 더하기만 하고 지우지 않는다. 사라진 항목이 있으면 목록에 남긴 채 알리고 종료 코드 1이다.

검사는 단위 테스트 [SurfaceTest](../../../tests/unit/test_compat.py#SurfaceTest)다. 지금 코드와 목록이 같은지, 약속에 들어온 팀 표면(`[team]` 설정, `team` 명령, `init --team`, `Board.md`, `status.team`)이 목록에 있고 Orca·내부 팀 hook·보고 문구·`TeamRule.md`는 목록에 없는지, 설정 키·명령 옵션·`--json` 키 하나를 지운 가짜 표면이 실패하는지, 새 키를 더하면 더하라고 알리는지, `--add`가 지우지 않는지를 본다.

새 명령, 옵션, 설정 키, 기록 낱말, 규칙 절을 더하면 이 테스트가 실패하고 `--add`를 하라고 알린다. 목록 파일의 바뀐 줄이 리뷰에서 "1.x에서 지울 수 없는 것이 늘었다"를 보이게 하기 위해서다. 1.0을 내기 전까지는 목록에서 줄을 지워도 되며, 1.0을 낸 뒤에는 2.0에서만 지운다.

## 5. 바꾸는 방법

약속한 것을 바꿔야 하면 새 이름을 더하고 옛 이름도 1.x 내내 받는다(E316).

- **설정 키와 값:** 구조 이전으로 `upgrade`가 옛 이름을 새 이름으로 옮긴다. 이전은 `migrations.py`의 `MIGRATIONS`에 버전 조건과 함께 더한다([안전한 갱신 설계 6절](Upgrade.md#6-이전-목록)). 갱신하지 않은 프로젝트도 돌아야 하므로 설정을 읽는 코드(`config.load_config`)는 옛 이름도 받는다. 옛 키 `paths.docs`처럼 읽을 수 없는 경우만 `upgrade`를 하라는 설정 오류로 알린다.
- **폴더와 문서 경로:** 이전이 옮긴다(`docs/` → `knowledge/`의 v0.5.0 이전과 같다). 검사기는 옛 경로를 이전 대상으로 알린다.
- **명령과 옵션:** argparse에 옛 이름을 별칭으로 남기고, 옛 이름을 쓰면 새 이름을 알린다. 목록에는 두 이름이 모두 남는다.
- **`--json`:** 키를 더하는 것은 된다. 키의 이름이나 형을 바꿔야 하면 새 키를 더하고 옛 키도 같은 값으로 1.x 내내 낸다.
- **기록 형식:** 읽는 쪽이 옛 모양도 받는다. 새 모양을 강제하는 검사는 그 검사가 생긴 뒤의 기록에만 적용한다.
- **지우기:** 2.0에서만 한다. 그때 목록 파일을 새로 뽑는다.

새 장치는 만들지 않았다. 위 방법은 이미 있는 이전 목록과 argparse로 충분하다.

## 6. 종료 코드

| 코드 | 뜻 |
| --- | --- |
| 0 | 성공. 검사기는 문제가 없음. 알림(비밀값처럼 보이는 이름 등)만 있어도 0 |
| 1 | 검사가 문제를 찾음, 명령이 거부함(설정 오류 포함) |
| 2 | 인자 오류(argparse), hook이 도구 호출을 막음(`team-guard`, 팀 내부 hook이라 약속 밖), `trace`의 대상 지정 오류 |

종료 코드는 명령마다 테스트가 본다(예: `tests/unit/test_cli.py`). 목록 파일에는 넣지 않는다. 코드에서 뽑을 수 없기 때문이다.

## 7. 다른 약속을 지키는 테스트

- 갱신: `tests/unit/test_upgrade.py`의 `MultiVersionTest`가 사용자가 고친 규칙이 여러 버전을 건너도 남고 충돌은 묻는지 본다.
- 개선 보고: `tests/unit/test_feedback.py`의 `ModeTest`가 기본 `off`를, `SendTest`가 묻지 않고 보내지 않는 것을 본다.
