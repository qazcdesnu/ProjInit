---
name: projinit-help
description: ProjInit의 명령과 설정(PR 단위, 질문 시점, 갱신 PR, 팀, 자료 폴더, 에이전트)을 무엇인지, 언제 쓰는지, 어떻게 바꾸는지(명령이나 말로) 안내한다. 사용자가 ProjInit 사용법이나 설정을 묻거나 /projinit-help(Codex는 $projinit-help)로 부를 때 쓴다.
---

# ProjInit 안내

사용자가 묻는 것에 맞는 항목만 짧게 답한다. 프로젝트에 `projinit.toml`이 있으면 지금 값을 읽어 함께 보인다. 명령의 `<projinit>`은 프로젝트의 `VerificationTools.md` 11절에 적힌 실행 명령이다.

| 주제 | 무엇 | 바꾸는 법 |
| --- | --- | --- |
| 초기화 | 규칙 문서, 작업 기록, 검사 hook, 절차 skill을 만든다 | `projinit-init` skill |
| 갱신 | 새 버전으로 올린다. 사용자 수정은 지키고 질문을 남긴다 | `projinit-upgrade` skill, `<projinit> upgrade --dry-run` |
| PR 단위 | 작업마다(`task`) 또는 마일스톤마다(`milestone`) PR | `<projinit> workflow --pr-unit task\|milestone`, 또는 "PR을 마일스톤 단위로 바꿔 줘" |
| 질문 시점 | 바로 묻기(`now`) 또는 모아서 묻기(`batch`) | `<projinit> workflow --questions now\|batch` |
| 갱신 PR | 새 버전이 나오면 GitHub Actions가 갱신 PR을 연다 | `<projinit> workflow --upgrade-pr on\|off` |
| 팀 | 리드·작업자·평가자로 나눠 일한다(Claude Code만, 실험 기능) | `<projinit> team on\|off`, `/team-setup` |
| 자료 폴더 | `reference/`(참고 자료), `legacy/`(기존 프로젝트), `private/`(커밋하지 않는 자료) | 폴더에 넣기만 하면 된다 |
| 에이전트 | Claude Code, Codex | `projinit.toml`의 `projinit.agents`를 고치고 `<projinit> init --refresh-common` |

더 자세한 것은 ProjInit README(https://github.com/qazcdesnu/ProjInit)에 있다.
