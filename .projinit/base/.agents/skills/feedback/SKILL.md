---
name: feedback
description: ProjInit 자체의 문제를 가리키는 되풀이 신호를 개선 보고로 다듬어, 사용자가 글 전체를 보고 승인하면 ProjInit 저장소에 보낸다. hook이 개선 보고 초안을 알렸을 때, 개선 보고 모드가 batch이고 PR 단위가 끝났을 때, 사용자가 $feedback(Codex) 또는 /feedback(Antigravity)로 부를 때 쓴다.
---

개선 보고 초안을 다듬고 사용자의 승인을 받아 보낸다. 규칙은 knowledge/procedural/TaskRule.md의 "4.17 개선 보고"다.

1. `uv run projinit feedback list`로 초안과 초안 거리를 본다. 초안이 없는 거리는 `uv run projinit feedback draft --signal <열쇠>`로 만든다. 모드가 `off`면 아무것도 하지 않는다.
2. `uv run projinit feedback show F<n>`으로 보낼 글 전체를 읽는다.
3. `printf '%s' "<글>" | uv run projinit feedback edit F<n> --field <칸>`으로 `symptom`, `reproduce`, `expected`, `proposal`을 채운다(필요하면 `title`, `evidence`). 프로젝트 코드, `private/` 내용, 사람 이름과 이메일, 비밀값은 넣지 않고 도메인 정보는 일반화한다. git 폴더 안의 초안 파일을 직접 편집하지 않는다.
4. `uv run projinit feedback check F<n>`이 통과할 때까지 걸린 칸을 고친다. 이 검사는 이메일, 키 모양, 절대 경로, 프로젝트·저장소 이름만 본다. 뼈대의 `evidence`에 들어간 문제 문장과 사건 첫 줄의 프로젝트 고유 낱말(제품·고객·도메인 이름)은 잡지 못하니 직접 일반화한다.
5. `show`의 출력 전체를 사용자에게 그대로 보이고 보낼지 묻는다. 사용자는 고치거나, 빼거나, 보내지 않을 수 있다. 승인 없이 보내지 않는다.
6. 승인받으면 `uv run projinit feedback send F<n>`을 실행한다. 같은 문제로 보이는 이슈가 나오면 사용자에게 묻고 `--comment <번호>`나 `--new`로 다시 보낸다. `gh`가 없으면 출력된 링크를 사용자에게 주고 직접 제출하게 한다. 보내지 않기로 하면 `uv run projinit feedback discard F<n>`을 실행한다.
7. 보낸 것과 보내지 않은 것을 사건 기록에 `사용자 결정`으로 남긴다(`events` skill).
