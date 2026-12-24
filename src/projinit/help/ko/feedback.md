# 개선 보고

ProjInit 자체의 문제를 정리해 ProjInit 저장소에 보낸다. 승인해야만 보낸다.

## 언제 쓰나

- 공통 검사나 규칙, 갱신에서 같은 문제가 되풀이될 때 ProjInit을 고치도록 알리는 길이다.
- 프로젝트의 문제가 아니라 ProjInit의 문제만 보낸다.

| 모드 | 뜻 |
| --- | --- |
| `off` | 하지 않는다. |
| `batch` | 되풀이된 문제가 생기면 초안만 만들고, PR 단위가 끝날 때 모아서 보여 주며 하나씩 묻는다. |
| `now` | 초안이 생기면 hook이 바로 에이전트에게 알린다. |

## 기본값

- `off`다.

## 바꾸는 법

- 명령: `<projinit> feedback --mode batch`
- 명령: 켜고 초기화하려면 `<projinit> init --feedback batch`
- 말로: "개선 보고 켜 줘"
- 말로: `/feedback`(Codex는 `$feedback`)

## 더 알기

### 초안

- 초안은 git 폴더 안에만 있다. 커밋되지 않고 이 컴퓨터에만 있다.
- `<projinit> feedback list`는 초안 거리와 초안을 보인다. `draft --signal <열쇠>`가 뼈대를 만들고, `edit`으로 고치고, `show`로 보낼 글 전체를 보고, `discard`로 버린다.
- 에이전트가 `feedback` skill로 이 명령들을 쓴다.

### 거르기

- `<projinit> feedback check`가 이메일, 키처럼 보이는 글자, 절대 경로, 프로젝트 이름을 찾는다. 걸리면 보내지 않는다.
- 프로젝트 코드, `private/`의 내용, 사람 이름은 넣지 않는다.

### 보내기

- 에이전트가 보낼 글 전체를 보여 주고 사용자가 승인해야 `<projinit> feedback send`로 보낸다.
- GitHub CLI `gh`가 있으면 ProjInit 저장소에 이슈를 만든다. 없으면 내용을 채운 이슈 작성 링크를 준다.
- 보낸 것과 보내지 않은 것은 사건 기록에 남는다.

규칙은 작업 관리 규칙(`knowledge/procedural/TaskRule.md`)의 4.17절에 있다.
