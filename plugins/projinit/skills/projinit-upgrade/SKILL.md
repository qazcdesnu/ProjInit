---
name: projinit-upgrade
description: ProjInit으로 초기화한 프로젝트를 최신 ProjInit 버전으로 올린다. 바뀔 것을 먼저 보여 주고, 사용자 수정은 지키며, 남은 질문은 사용자에게 묻는다. 사용자가 "ProjInit 새 버전으로 올려 줘"처럼 말하거나 /projinit-upgrade(Codex는 $projinit-upgrade)로 부를 때 쓴다.
---

# ProjInit 갱신

1. `projinit.toml`이 있는지 본다. 없으면 `projinit-init`을 안내하고 끝낸다. 설정의 `projinit.version`이 지금 버전이다.
2. 최신 릴리스 태그를 찾는다.
   ```sh
   git ls-remote --tags --refs https://github.com/qazcdesnu/ProjInit 'v*' | sed 's|.*refs/tags/||' | sort -V | tail -1
   ```
   지금 버전과 같으면 이미 최신이라고 알리고 끝낸다.
3. 커밋하지 않은 변경이 있으면 먼저 커밋하거나 `git stash -u`로 치워 두자고 사용자에게 묻는다.
4. 미리 보기를 돌려 바뀔 것을 사용자에게 요약해 보인다.
   ```sh
   uvx --from git+https://github.com/qazcdesnu/ProjInit@<태그> projinit upgrade --dry-run
   ```
5. 사용자가 확인하면 `--dry-run` 없이 실행한다.
6. 그 다음은 프로젝트의 작업 관리 규칙 4.9절을 따른다: 갱신 이슈 등록, 바뀐 규칙 요약, `.projinit/questions.md`의 질문을 하나씩 사용자에게 묻고 답대로 정리, 검사 통과, 커밋.
