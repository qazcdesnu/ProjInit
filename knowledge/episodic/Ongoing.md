# 진행 중

이 문서는 지금 진행 중인 작업의 상세 내역을 적는다. 작업을 시작하면 항목을 추가하고, 끝나면 항목을 [완료](Done.md)로 옮기고 이 문서에서 지운다. 기록 형식과 흐름은 [작업 관리 규칙](../procedural/TaskRule.md#4-작업-흐름)을 따르며, 할 일 목록은 [로드맵](../prospective/Roadmap.md)과 [이슈](../prospective/Issue.md)에 있다. 전체 문서 목록은 [문서 인덱스](../index.md)에서 확인한다.


## M22-T1 비전의 완료 기준을 하나씩 확인하고 모자란 것을 고치기

- 시작일: 2026-12-27
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-27: 작업을 시작했다.
- 2026-12-27: 완료 기준 열둘을 대어 보고 V1Readiness.md에 결과와 채울 계획을 적었다. 무게 기준을 사용자 결정(E280)대로 고쳤다
- 2026-12-27: GitHub #71을 점검해 지적이 모두 맞음을 확인하고(guard.py 평가자 예외, Bash는 git 쓰기만 막음, 비밀값과 데이터의 자리 없음) I72로 등록했다. 사용자 결정 E288대로 M22에서 고친다
- 2026-12-27: 결정: 평가자가 올린 것은 리드가 정했다. config.settings_keys는 테스트가 쓰는 내부 함수라 그대로 둔다. 실제 갱신 확인의 마지막 단계는 다음 버전을 올린 뒤에야 변화를 본다. Checkers.md와 Guide.md의 고침은 리드가 읽고 맞다고 보았다. replay 보고에는 실행 명령과 예상 비용(1~2달러)이 있었다. team-review skill에 R13·R14 규칙 한 줄을 리드가 더한다. tests.metrics --json의 record_errors는 측정 도구의 출력이라 호환성 약속 밖이다
- 2026-12-27: Orca 1.4.323을 깔아 worktree 둘에서 Claude Code와 Codex로 확인했다(V1Readiness.md 2.11절). 같은 검사가 막았고 기록은 충돌 없이 합쳐졌다. 찾은 결함을 I73, I74로 등록했다. Orca가 사용자 설정에 쓴 hook은 지우고 되돌렸다
- 2026-12-27: 사용자 요청(Orca 앱은 남겨 둠)대로 README 두 판의 Orca 절을 실제 확인한 순서대로 다시 썼다: 설치와 끌 것, 결합 켜기, 작업마다 worktree, 에이전트 맡기기, 병합과 task fold, worktree 지우기
- 2026-12-27: Orca hook을 켜고 Orca가 직접 띄운 Claude Code로 다시 확인했다. Orca의 에이전트 권한 기본값이 Bypass Permissions라 own으로 바꿨고, ProjInit hook과 Orca hook이 함께 돌며 부딪치지 않았다. README의 Orca 표에 권한 기본값과 hook 설명을 더했다
- 2026-12-27: team-review skill(두 언어)에 같은 기준의 두 번째 반려면 완료 조건부터 다시 보라는 줄을 더했다(규칙 후보 R13의 팀 규칙을 skill에도 반영)
- 2026-12-28: 1.0 후보로 버전을 0.16.0으로 올렸다(E324)
- 2026-12-28: v0.16.0(1.0 후보)을 릴리스했다. uvx로 영어 초기화와 검사 통과를 확인했고, 두 템플릿 저장소를 0.16.0으로 올렸다. CI의 macOS 작업은 러너를 받지 못해 로컬 install-flow(smoke: ok)로 대신했다
- 2026-12-28: repeated-rejection 재생을 v0.16.0에서 실제 Claude Code로 돌려 통과했다(48초, 약 $0.52). 기준 7을 충족으로 올렸다


## M23-T3 재생 시나리오를 Antigravity로 돌리기

- 시작일: 2026-12-30
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-30: 작업을 시작했다.
- 2026-12-30: agy 1.6.5(로그인됨)로 확인: agy -p는 폴더 신뢰를 묻지 않고 프로젝트의 .agents/hooks.json을 돌린다(SessionStart, PostToolUse, Stop). Stop의 continue도 먹힌다. --output-format json은 conversation_id, status(SUCCESS 등), response, duration_seconds, num_turns, usage(input_tokens, output_tokens, thinking_tokens, cache_read_tokens, total_tokens)를 내고 비용은 없다. 종료 코드 0
- 2026-12-30: 리드 결정: 어댑터가 출력 형식을 json 대신 stream-json으로 한 것을 받아들인다. json 결과는 거부된 명령을 알려 주지 않아 실패 원인을 가릴 수 없기 때문이다. 실제 실행을 1회가 아니라 3회 한 것도 앞의 두 번이 어댑터 허용 목록 문제였으므로 받아들인다
