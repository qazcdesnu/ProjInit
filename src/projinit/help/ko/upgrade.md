# 갱신

ProjInit 새 버전이 나오면 프로젝트의 규칙과 검사 장치를 새 버전으로 올린다.

## 언제 쓰나

- ProjInit 새 버전이 나왔을 때 쓴다.
- 갱신은 설정의 버전을 바꾸고, 공통 파일(규칙 문서와 자동 검사 장치)을 새 버전으로 다시 만든다.
- 커밋하지 않은 변경이 있으면 거부한다. 먼저 커밋하거나 `git stash -u`로 치워 둔다.

## 기본값

- 갱신 PR이 켜져 있다. 새 버전이 나오면 CI(`.github/workflows/projinit-upgrade.yml`)가 갱신 PR을 연다.
- 갱신 명령은 커밋하지 않는다. 끝나면 에이전트에게 커밋을 맡긴다.

## 바꾸는 법

- 명령: `uvx --from git+https://github.com/qazcdesnu/ProjInit@v<새 버전> projinit upgrade`
- 명령: 바뀔 것만 보려면 끝에 `--dry-run`을 붙인다.
- 명령: 갱신 PR을 끄려면 `<projinit> workflow --upgrade-pr off`
- 말로: "ProjInit 새 버전으로 올려 줘"
- 말로: 갱신 PR이 열렸으면 그 브랜치에서 "이 갱신 PR을 정리해 줘"
- 말로: 직접 갱신했으면 "ProjInit 업데이트를 작업으로 등록해 커밋해 줘"

## 더 알기

### 사용자 수정 지키기

- 진입 문서, 규칙 문서, skill, PR 양식, `.claude/settings.json`은 프로젝트에 맞게 고쳐도 된다. 갱신이 그 수정을 새 버전 위에 다시 얹는다.
- git hook, CI(`verify.yml`), 팀 역할 정의는 검사를 강제하는 장치라 고치지 않는다.
- 갱신이 사용자 수정을 다시 고치거나 지워야 하면 그 파일은 그대로 두고 `.projinit/questions.md`에 질문을 남긴다. 질문이 남아 있으면 검사가 막는다. 에이전트에게 정리를 맡기면 질문마다 묻고 답대로 고친다.
- `.projinit/base/`는 갱신이 쓰는 기준본이다. 손으로 고치지 않고 함께 커밋한다.

### 갱신 PR

- 저장소 Settings → Actions → General에서 "Allow GitHub Actions to create and approve pull requests"를 켜야 PR이 열린다.
- 갱신 워크플로(`.github/workflows/projinit-upgrade.yml`)가 기본 브랜치에 있어야 돈다.
- 갱신 PR이 켜져 있으면 `<projinit> status`, `<projinit> upgrade`, `<projinit> workflow`가 이 둘을 `gh`로 GitHub에 물어, 빠진 것이 있으면 고치는 법을 알린다. 알리기만 하고 저장소 설정은 바꾸지 않는다. `gh`가 없거나 로그인되지 않았으면 건너뛴다.
- 갱신은 문서 인덱스(`knowledge/index.md`)를 고치지 않는다. 새 버전에 생긴 문서가 있으면 붙일 줄을 알려 준다.

### 1.x 안에서 지키는 것

- 1.0부터 1.x 안에서는 설정 키, 지식 저장소의 폴더와 공통 문서 경로, 기록 형식, 포인터 문법(`@doc:`, `@stub:`), 명령의 이름·옵션·종료 코드·`--json` 출력이 깨지지 않는다. 이름을 바꿔야 하면 새 이름을 더하고 옛 이름도 계속 받으며, 설정은 갱신이 새 이름으로 옮긴다.
- 팀의 역할 본문·평가 방식·보고 문구·내부 팀 hook·`TeamRule.md` 문장, Orca 결합, 사람이 읽는 메시지와 도움말 문장, 파이썬 함수, 규칙 문서의 문장은 이 약속에 들지 않는다.

규칙은 작업 관리 규칙(`knowledge/procedural/TaskRule.md`)의 4.9절에 있다.
