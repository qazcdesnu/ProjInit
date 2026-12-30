# blackboard

이 문서는 리드가 작업자에게 주는 지금의 작업 기억이다. 형식은 [팀 규칙](../procedural/TeamRule.md#3-blackboard)을 따르며 리드만 쓴다. 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.

## 맡긴 일

### M27-T1 → core

- 목표: 바뀐 것이 없으면 Stop hook이 통과한 프로젝트 명령을 다시 돌리지 않게 하고, 검사마다 걸린 시간을 출력한다(M27-T3도 함께 한다. 같은 파일을 고친다)
- 범위: 설계 `knowledge/semantic/design/Checkers.md` 9.1절과 9.2절 전부. 설정 키 `check.reuse_passed`(참·거짓, 기본 참)와 오류 메시지, 두 언어 메시지, 두 언어 도움말 `checks` 주제와 설정 표시, 두 언어 템플릿 `projinit.toml`. 규칙 문서(`knowledge/procedural/**`와 그 템플릿), README, `.projinit/**`은 리드가 한다. Checkers.md의 포인터 줄은 고쳐도 된다
- 완료 조건: (1) 같은 내용이면 Stop hook이 프로젝트 명령을 다시 부르지 않고 검사기 여덟은 새로 돌린다(명령이 불린 횟수를 세는 테스트, 세 에이전트). (2) 추적 파일 수정, 새 미추적 파일, 파일 삭제, 실행 권한 변경, 새 커밋, 명령 변경, ProjInit 버전 변경 각각에서 새로 돌린다(테스트). (3) 열쇠를 만들 수 없는 다섯 경우와, 도는 동안 파일이 바뀐 경우에 적지 않는다(테스트). (4) 직접 친 `check`와 `task done`은 늘 새로 돌리고, 직접 통과한 뒤의 Stop hook은 다시 쓴다. 실패하면 기록이 지워진다(테스트). (5) `reuse_passed = false`면 다시 쓰지도 적지도 않는다. 참·거짓이 아니면 설정 오류다(테스트). (6) 사용자의 인덱스와 `.git/objects`가 바뀌지 않는다(테스트). (7) `check`와 `check --staged`의 줄마다 시간이, 끝에 전체 시간이 나온다(테스트). (8) `uv run python -m tests.run`, `uv run python -m tests.compat`, `uv run projinit check` 통과. 새 설정 키는 1.x 공개 표면에 더한다(기존 항목은 그대로)
- 참고: Checkers.md 9절, Compatibility.md, E440. Windows에서도 돌아야 한다(실행 권한 테스트는 git의 `core.fileMode`를 본다). 새 의존성은 넣지 않는다(S5)

## 공유 요약

### 지금 상태
M24와 M22를 닫고 병합했다. v1.2.0(M25)을 릴리스했다. 이제 1.2.x에서 CI 시간과 사용성을 다루고, 안정된 뒤 M26(1.3.0)을 시작한다.

이전: M20(처음 쓰는 경험과 도움말)을 닫고 0.14.0을 준비했다. 도움말 원본(`src/projinit/help/ko/`), `projinit help`·`status`, `guide` skill, 첫 작업의 설정 안내, 웹 시작 문장이 들어갔다. 설계는 `knowledge/semantic/design/Guide.md`, 릴리스 절차는 `knowledge/semantic/design/Package.md` 11절이다.

### 작업 순서
- 설계 문서를 먼저 고치고, 공개 심볼의 목업(`@stub: <작업 ID>`)을 만든 뒤 구현하고 표시를 지운다. 공개 심볼마다 자기 설계 문서의 절을 가리키는 `@doc:`을 두고, 그 문서가 심볼을 링크한다. 한국어 문서, 영어 docstring을 쓴다. 새 의존성은 넣지 않는다(S5).
- 두 작업이 같은 작업 트리에서 함께 돈다. 상대가 고치는 중인 파일 때문에 전체 검사가 실패하면 자기 파일의 문제인지 먼저 가린다. 테스트는 모듈을 네다섯 묶음으로 나눠 한 번에 동시에 돌린다.
- git 쓰기는 리드만 한다. 임시 저장소를 만드는 코드는 그 폴더가 저장소의 루트인지 확인한 뒤에만 커밋한다.
