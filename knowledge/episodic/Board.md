# blackboard

이 문서는 리드가 작업자에게 주는 지금의 작업 기억이다. 형식은 [팀 규칙](../procedural/TeamRule.md#3-blackboard)을 따르며 리드만 쓴다. 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.

## 맡긴 일

### I75 → core

- 목표: 갱신 PR(`workflow.upgrade_pr`)이 켜져 있는데 실제로 돌 수 없으면 알린다(사용자 결정 E333).
- 범위: `gh`로 두 가지를 확인하는 함수를 만든다. (a) 기본 브랜치에 `.github/workflows/projinit-upgrade.yml`이 있는지(`gh api repos/{owner}/{repo}/contents/<경로>?ref=<기본 브랜치>`), (b) Actions가 PR을 만들 수 있는지(`gh api repos/{owner}/{repo}/actions/permissions/workflow`의 `can_approve_pull_request_reviews`). `upgrade_pr`이 켜져 있을 때 `status`, `upgrade`, `workflow`(값을 보거나 `--upgrade-pr on`으로 켤 때)가 이 확인을 하고, 문제가 있으면 무엇을 어떻게 고치는지 한 줄씩 알린다. 알리기만 하고 저장소 설정은 바꾸지 않으며 종료 코드도 바꾸지 않는다. `gh`가 없거나 로그인되지 않았거나 GitHub 원격이 없거나 네트워크가 안 되면 조용히 건너뛴다. 시간 제한을 짧게 둔다. `--json` 출력에는 새 키를 더하기만 한다(호환성 약속). 메시지는 한국어 원문과 `lang/en.py` 번역을 함께 둔다. 도움말(help ko/en의 workflow, upgrade)과 설계 문서를 맞춘다.
- 완료 조건: (1) 두 조건 각각의 실패와 성공, `gh`가 없을 때를 `gh` 호출을 바꿔 끼운 단위 테스트로 지킨다. (2) 세션 시작과 `check`는 네트워크를 쓰지 않는다. (3) `python -m tests.compat`이 사라진 항목 없이 통과한다(새 json 키는 `--add`로 더함). (4) 단위·시나리오 테스트 전체가 통과한다.
- 참고: 지금은 `init`이 `workflow.upgrade_pr_hint`로 권한 안내를 한 줄 출력할 뿐이다. 호환성 약속은 knowledge/semantic/design/Compatibility.md.

## 공유 요약

### 지금 상태
M21(한국어·영어)을 v0.15.0으로 냈고 M22(v1.0)를 시작했다. v1.0 완료 기준 점검 결과는 knowledge/semantic/vision/V1Readiness.md에 있다.

이전: M20(처음 쓰는 경험과 도움말)을 닫고 0.14.0을 준비했다. 도움말 원본(`src/projinit/help/ko/`), `projinit help`·`status`, `guide` skill, 첫 작업의 설정 안내, 웹 시작 문장이 들어갔다. 설계는 `knowledge/semantic/design/Guide.md`, 릴리스 절차는 `knowledge/semantic/design/Package.md` 11절이다.

### 작업 순서
- 설계 문서를 먼저 고치고, 공개 심볼의 목업(`@stub: <작업 ID>`)을 만든 뒤 구현하고 표시를 지운다. 공개 심볼마다 자기 설계 문서의 절을 가리키는 `@doc:`을 두고, 그 문서가 심볼을 링크한다. 한국어 문서, 영어 docstring을 쓴다. 새 의존성은 넣지 않는다(S5).
- 두 작업이 같은 작업 트리에서 함께 돈다. 상대가 고치는 중인 파일 때문에 전체 검사가 실패하면 자기 파일의 문제인지 먼저 가린다. 테스트는 모듈을 네다섯 묶음으로 나눠 한 번에 동시에 돌린다.
- git 쓰기는 리드만 한다. 임시 저장소를 만드는 코드는 그 폴더가 저장소의 루트인지 확인한 뒤에만 커밋한다.
