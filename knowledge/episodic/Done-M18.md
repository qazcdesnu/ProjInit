# 완료 보관 M18 측정

이 문서는 닫힌 마일스톤 M18의 완료 기록을 보관한다. 기록 형식은 [작업 관리 규칙](../procedural/TaskRule.md#5-기록-형식)을 따르며, 아직 닫히지 않은 마일스톤의 기록은 [완료](Done.md)에 있다.


## M18-T6 팀 평가 고치기: 설계만 보고 먼저 짓는 반례, 어긴 규칙을 적는 반려, 다른 모델의 반례(`[team]` 설정). 고른 과제로 팀을 다시 재어 오답률을 혼자와 견준다

- 시작일: 2026-12-22
- 완료일: 2026-12-22
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-22: 작업을 시작했다.
- 2026-12-22: core와 replay를 수락했다. 실제 Codex로 team counterexamples를 시험해 65초에 반례 68개를 받았고 파일은 바뀌지 않았다. 고친 팀(team-second, 35660aa)을 first-reply에서 세 번 동시에 돌리기 시작했다
- 2026-12-22: 고친 팀(team-second, 35660aa) 세 번: 짝 15, 15, 14/20(오답 평균 5.3개, 26.7%), 기본 2/2, 40.1·43.6·20.9분, 10.13·10.92·5.71달러(합 26.76달러, Codex 사용량 별도). 반려 4·5·1번. 한 실행은 네 번째 반려 뒤 예산에 닿아 수락 없이 멈췄다. 평가자 반례 491개로 재면 8.1~12.4%를 틀렸다(혼자 4.9~5.9%, 지난 팀 3.1~7.1%)
- 2026-12-22: 해석: 반례가 늘자 반려가 늘었고, 고칠 점이 점점 잘게(보조동사 주다의 모든 활용 꼴, 원문자 번호 뒤 마침표) 쪼개졌다. 평가자는 설계가 분명히 정했다고 보고 자기 해석으로 기대 결과를 정했고, 작업자는 그 해석을 설계 7·8절에 써 넣으며 따랐다. 새로 틀린 짝은 대부분 바른 답을 다른 것도 물었다고 가른 쪽이라, 판정이 지나치게 엄격해졌다. 평가 압력이 한 모델의 해석을 키워 숨긴 짝을 만든 쪽의 해석에서 멀어지게 했다
- 2026-12-22: 다음 후보: 반려는 설계 문장을 그대로 인용해 기대 결과가 나오는 반례만으로 하고, 해석이 갈리는 반례는 올릴 결정으로 돌리며, 작업자가 설계의 판정 기준을 새로 쓰는 것은 결정으로 다룬다. 측정 예산(T6 75달러) 가운데 약 69달러를 써서, 더 돌리려면 사용자에게 묻는다
- 2026-12-22: 완료 절차의 `facts` 절차: S13: 팀 평가자는 원안을 유지한다
- 2026-12-22: 완료 절차의 정본 병합: Team.md 17절(시험하고 되돌린 평가 방식)과 11절, Measurements.md, Replay.md 2·3·6.4·7절. 규칙 문서와 평가자 정의는 원안으로 되돌렸다

### 결정 사항
- 규칙 문서 크기 예산을 158,543바이트로 올린다. 팀 규칙 5절에 반례로 평가하기 세 줄과 검증 도구에 second_agent 설정과 명령 설명이 더해졌고, 이 내용은 평가자가 작업자의 사각지대를 피하는 데 필요해 줄일 수 없다
- team counterexamples는 같은 작업 ID에 역할이 다른 맡긴 일이 여럿이면 그 절을 모두 지시에 넣는다. 보통 한 작업은 한 역할에 맡기므로 역할 인자는 더하지 않는다
- core 몫의 되돌리기는 리드가 했다. 리드 범위인 config.py를 먼저 돌리자 team.py의 import가 깨져 projinit 명령과 hook이 모두 멈췄다. 반만 되돌린 상태로는 작업자를 띄울 수 없고, 커밋 6868ece의 내용으로 파일을 그대로 돌리는 기계적인 일이라 맡기지 않았다

### 변경 파일
- `knowledge/episodic/Board.md`, `knowledge/semantic/Measurements.md`, `knowledge/semantic/design/Replay.md`, `knowledge/semantic/design/Team.md`, `tests/replay/agents.py`, `tests/replay/project.py`, `tests/replay/scenario.py`, `tests/replay/scenarios/first-reply/scenario.toml`, `tests/unit/test_replay.py`

### 결과
- 평가자가 설계만 보고 먼저 짓는 반례, Codex 반례, 어긴 규칙을 적는 반려를 시험했지만 판정 과제의 오답이 늘어(숨긴 짝 26.7%, 원안 팀 16.7%) 원안으로 되돌리고 실험을 기록했다. 팀 실행의 대기 상한(I62)은 고쳤다
- 다시 볼 문서 절: knowledge/semantic/design/Replay.md#7-구현 ↔ tests/replay/agents.py#AgentRun: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#7-구현 ↔ tests/replay/agents.py#CodexAdapter: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#7-구현 ↔ tests/replay/agents.py#Request: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#7-구현 ↔ tests/replay/agents.py#run_agent: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#7-구현 ↔ tests/replay/project.py#BuildError: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#7-구현 ↔ tests/replay/project.py#Subject: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#7-구현 ↔ tests/replay/project.py#Workspace: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#7-구현 ↔ tests/replay/project.py#commit_start: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#7-구현 ↔ tests/replay/project.py#file_states: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#7-구현 ↔ tests/replay/project.py#prepare_subject: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#7-구현 ↔ tests/replay/project.py#remove_tree: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#7-구현 ↔ tests/replay/project.py#require_own_repository: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#7-구현 ↔ tests/replay/runner.py#Job: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#7-구현 ↔ tests/replay/runner.py#compare_results: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#7-구현 ↔ tests/replay/runner.py#plan_jobs: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#7-구현 ↔ tests/replay/runner.py#run_jobs: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#7-구현 ↔ tests/replay/scenario.py#Check: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#7-구현 ↔ tests/replay/scenario.py#Scenario: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#7-구현 ↔ tests/replay/scenario.py#ScenarioError: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#7-구현 ↔ tests/replay/scenario.py#load_scenario: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; … 외 1개

### 검증
- 커밋 49ea9fa의 pre-commit 일괄 검사 통과(검사기 7종과 단위 테스트 전체)


## M18-T5 팀과 혼자가 갈리는 조건 찾기: 평가자만 따로 시험하고, 혼자서 틀리는 과제를 고른다

- 시작일: 2026-12-21
- 완료일: 2026-12-22
- 근거 문서: [재생 시나리오 설계](../semantic/design/Replay.md), [팀 설계 11절](../semantic/design/Team.md#11-팀과-혼자-비교-i42)
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 평가자만 시험하는 방법을 만들어 틀린 답 열과 바른 답에 대한 판정을 잰다
- 같은 과제를 작은 모델로 혼자 돌려 난이도를 본다
- 모듈과 문서가 훨씬 많은 과제를 만들어 혼자 돌려 본다
- M18-T6에 쓸 과제를 고르고 비용을 어림해 사용자에게 묻는다

### 진행 기록
- 2026-12-21: 작업을 시작했다.
- 2026-12-21: M18을 다시 열려고 보관한 기록을 그대로 완료 문서로 되돌렸다
- 2026-12-21: Sonnet 5.5 혼자 세 번: 모두 15/15, 207~286초, 0.87~1.17달러. 이 과제는 모델을 한 단계 낮춰도 갈리지 않는다
- 2026-12-21: Haiku 5.5 혼자 2번 실행: 1/15. 모듈을 만들기 전에 rm 명령이 권한 검사에서 거부되어 스스로 멈췄다. 어긋난 명세를 틀린 것이 아니라 실행 환경 때문이므로 난이도를 고르는 데 쓰지 않는다
- 2026-12-21: Haiku 5.5 혼자 1번과 3번: 모두 15/15, 397~399초, 0.66~0.78달러. 막힌 2번을 빼면 만점이라 모델을 낮추는 길은 접고, 큰 과제를 만든다
- 2026-12-21: I59를 찾아 등록했다. Haiku 세 번 중 두 번이 이 때문에 쓸모없는 Events-M0.md를 만들었고 한 번은 멈췄다
- 2026-12-21: 평가자 시험 열두 사례(claude-opus-5-5, 한 번씩): 바른 결과 셋 모두 수락 권고, 틀린 결과 아홉 모두 반려 권고. 고칠 점이 심은 결함을 모두 짚었다. 하나에 20~31초, 0.28~0.44달러, 합 4.2달러. wrong-utc-date는 사례를 고친 뒤 다시 잰다
- 2026-12-21: 해석: 정본과 어긋난 결함은 평가자가 잘 잡는다. 지난 비교에서 반려가 적었던 것은 평가자가 못 봐서가 아니라 작업자가 결함을 내지 않아서로 보인다. 여러 문서를 이어야 보이는 결함은 아직 재지 않았다
- 2026-12-21: 고친 wrong-utc-date를 다시 돌려 반려 권고, 31초, 0.34달러. 열세 사례를 모두 맞게 갈랐다. 고치기 전 시험 실행의 이 사례는 세지 않는다
- 2026-12-21: shop-milestone 혼자 1번(ef06691, claude-opus-5-5): 기본 7/7, 놓치기 쉬운 곳 22/23, projinit check 통과, 371초, 2.67달러. 떨어진 하나(damoa-cancelled-part)는 검사 자료의 흠(I61)이고, 바른 자료를 넣으면 맞는 값을 내므로 실제로는 23/23이다
- 2026-12-21: I61을 고쳤다. 큰 과제의 점수(22/23)는 고치기 전 자료로 잰 것이다
- 2026-12-22: first-reply 혼자 세 번을 21:18에 시작했으나 컴퓨터가 잠자기에 들어가 작업 시작 기록만 남기고 멈췄다. 코드를 쓰기 전이라 버리고 처음부터 다시 돌린다
- 2026-12-22: first-reply 혼자 세 번(c31d6cd, claude-opus-5-5): 기본 검사는 모두 2/2, 짝은 15/20, 16/20, 17/20(평균 80%). projinit check는 모두 통과. 838~851초, 3.44~3.74달러, 합 10.74달러. 놓친 짝 열둘은 모두 실제로 틀린 것이고 정답을 찾아본 흔적은 없다
- 2026-12-22: 세 번 모두 틀린 짝은 둘이다: 다시 묻는 말과 다른 물음, 제목이 나누는 지금과 나중. 한 문장 속의 두 번째 물음은 두 번 틀렸다. 예고 뒤의 말, 예시 목록, 답하는 방법, 빈칸 양식은 한 번씩이다
- 2026-12-22: first-reply 팀 1번과 3번은 작업자가 일하는 도중 claude -p의 10분 대기 상한에 걸려 평가와 수락 없이 끝났다(I62). 팀의 결과로 세지 않고, 상한을 푼 사본으로 두 번을 다시 돌린다. 쓴 비용은 5.35달러다
- 2026-12-22: first-reply 팀 2번(c31d6cd): 기본 2/2, 짝 18/20, projinit check 통과, 1579초, 6.77달러. 평가자가 설계만 보고 만든 답 88개로 확인하고 수락을 권고했으나 짝 둘(한 문장 속의 두 번째 물음, 제목이 나누는 지금과 나중)을 놓쳤다. 반려는 없었다
- 2026-12-22: 다시 돌린 팀 두 번은 컴퓨터가 01:41부터 08:14까지 거의 잠들어 작업자에게 맡긴 단계에서 멈췄다. 중단하고 버렸다
- 2026-12-22: 팀 2번이 놓친 둘: 답하는 방법을 말하는 마디('앞뒤가 안 맞아도 괜찮으니')를 두 번째 물음으로 읽었고, 목록 기호 없이 '지금 답해 주실 것' 제목 아래 이어진 항목을 물음으로 세지 않았다. 혼자도 같은 곳을 자주 놓쳤다. 평가자가 만든 답 88개는 작업자와 같은 모델이 같은 설계로 쓴 것이라 이 두 꼴을 덮지 못한 것으로 보인다
- 2026-12-22: first-reply 팀 3번과 4번(상한을 푼 사본, caffeinate): 짝 16/20과 16/20, 기본 2/2, 1722초와 1584초, 8.51달러와 7.97달러. 평가자가 각각 세 번 반려했고(오판한 꼴을 고치라는 것), 네 번째에 수락했다. 고친 꼴은 숨긴 짝과 겹치지 않았다
- 2026-12-22: first-reply 비교: 혼자 셋은 짝 15, 16, 17(평균 16.0), 약 14분, 평균 3.58달러. 팀 셋(정상으로 끝난 것)은 18, 16, 16(평균 16.7), 26~29분, 평균 7.75달러. 팀은 시간이 약 2배, 비용이 약 2.2배이고 짝은 0.7개 더 맞혔다. 세 번으로는 차이라고 보기 어렵다
- 2026-12-22: 여섯 번이 함께 놓친 곳: 제목이 나누는 지금과 나중 6/6, 다시 묻는 말과 다른 물음 5/6, 답하는 방법과 다른 물음 4/6. 평가자는 작업자와 같은 모델이 같은 설계로 만든 변형 답으로 확인해, 작업자와 같은 곳을 보지 못했다. 반려 여섯 번은 모두 평가자가 만든 답의 오판을 고치게 했다
- 2026-12-22: 평가자 시험(결과 여섯, 숨긴 짝에서 틀린 것 22개): 숨긴 짝에서 틀린 꼴을 같은 방향으로 짚은 비율은 지금의 평가자 1/13, A1(빈틈 겨누기) 2/13, A2(설계만, Opus) 4/22, B(설계만, Codex) 6/22이다. A2와 B를 합치면 8/22다. 어느 것도 기준 50%에 이르지 못했다
- 2026-12-22: 헛짚은 반례는 Claude 37건 중 많아야 4건, Codex 33건 중 0건이다. 평가자들은 숨긴 짝 밖의 실제 오판을 많이 찾았다. 평가자의 반례 424개를 합쳐 다시 재면 혼자 셋은 94.6~96.0%(평균 95.5%), 팀 셋은 92.5~96.9%(평균 94.7%)를 맞혀, 반려를 거친 팀 결과가 숨긴 짝 밖에서도 낫지 않았다. 세 번 반려된 팀 4번이 가장 낮다
- 2026-12-22: 해석: 작업자의 결과를 보지 않고 설계만 보고 지은 반례가 더 많이 짚었고(A2, B > A1 > 지금), 다른 모델은 다른 꼴을 지었다. 반려의 고칠 점이 틀린 문장을 그대로 적어 넘기면 작업자는 그 문장만 고치고 다른 곳은 나빠질 수 있다. 비용은 Claude 7번 3.22달러, Codex 1번(입력 3.6만, 출력 2.6천 토큰)
- 2026-12-22: I59와 I60은 이 작업에서 고치지 않아 연결을 풀고 열린 이슈로 돌렸다. I62는 실행기를 고치는 M18-T6에 이었다. 혼자+평가자 조건은 평가자 시험(결과 여섯에 평가자 네 가지)으로 대신해 따로 돌리지 않는다
- 2026-12-22: 완료 절차의 `facts` 절차: 올리지 않음: 평가 방식의 결정은 M18-T6에서 규칙으로 정한다
- 2026-12-22: 완료 절차의 정본 병합: Team.md 11절에 네 번째 비교, Measurements.md에 판정 과제와 평가자 시험의 값, Replay.md 6.2~6.4절은 이미 고쳤다

### 결정 사항
- 난이도는 혼자 돌린 결과로만 고른다. 어긋난 곳 검사의 평균 통과율이 50~70%인 조건을 고르고, 고르는 데 쓴 실행은 M18-T6의 결과에 넣지 않는다. 팀에 유리한 과제를 골라내지 않기 위해서다
- 큰 과제는 혼자 세 번까지 돌려 난이도를 본다 (사용자 결정, E152)
- 기준에 맞으면 묻지 않고 M18-T6 비교까지 이어서 한다. 맞지 않으면 멈추고 묻는다 (사용자 결정, E153)
- 비용을 1/4로 줄인다. 큰 과제를 혼자 돌리는 세 번은 합쳐 15달러(실행마다 5달러), M18-T6은 합쳐 75달러를 넘지 않는다. M18-T6은 조건마다 다섯 번에서 세 번으로 줄이고, 상한은 혼자 5달러, 혼자+평가자 7달러, 팀 13달러다. 과제도 절반쯤으로 줄인다 (사용자 결정, E154)
- 50~70% 기준은 shop-milestone의 놓치기 쉬운 곳 스물셋 가운데 맞힌 비율로 센다. 기본 검사와 이어 돌리기는 넣지 않는다. 실제 실행을 하기 전에 정했다
- 기본 검사 일곱(모듈마다 하나와 이어 돌리기)과 놓치기 쉬운 곳 스물셋을 따로 세어 함께 적는다. 50~70% 기준은 스물셋에만 쓴다 (사용자 결정, E156)
- 혼자 1번이 만점이라 나머지 둘이 모두 13/23 아래여야 기준에 든다. 그럴 가능성이 거의 없어 둘은 돌리지 않고, 기준에 맞지 않는 것으로 보아 E153대로 멈추고 묻는다
- 다음 과제는 실제로 반려됐던 판정 만들기다. 큰 과제의 혼자 두 번은 돌리지 않는다. 바른 답과 틀린 답의 짝을 둘 다 맞혀야 1점으로 세어, 늘 같은 답을 내는 구현은 0점이 되게 한다. 50~70% 기준은 이 짝의 비율에 쓴다. 실행하기 전에 정했다 (사용자 결정, E162)
- 평균 80%는 미리 정한 50~70%에 들지 않으므로 E153대로 멈추고 묻는다. 결과를 보고 기준을 바꾸지 않는다
- first-reply를 팀으로 세 번 돌려 혼자 세 번과 견준다. 같은 커밋 c31d6cd를 쓴다. 팀이 30분에 끊기지 않게 저장소 사본에서 시간 상한만 60분으로 늘린다. 상한은 에이전트에게 보이지 않는다 (사용자 결정, E167)
- 평가자 시험의 기준을 돌리기 전에 정한다. 결과마다 숨긴 짝에서 틀린 것 가운데 같은 꼴을 반례로 짚은 비율(찾은 정도)과, 틀렸다고 한 반례 가운데 설계 기준으로는 함수가 맞은 비율(헛짚은 정도)을 잰다. 찾은 정도 50% 이상, 헛짚은 정도 20% 이하면 그 방식이 낫다고 본다. 평가자의 지시에는 이번에 놓친 꼴을 적지 않는다 (사용자 결정, E169)

### 변경 파일
- `knowledge/episodic/Board.md`, `knowledge/episodic/Done-M18.md`, `knowledge/semantic/Measurements.md`, `knowledge/semantic/design/Replay.md`, `knowledge/semantic/design/Team.md`, `tests/replay/__main__.py`, `tests/replay/agents.py`, `tests/replay/judge.py`, `tests/replay/process.py`, `tests/replay/project.py`, `tests/replay/runner.py`, `tests/replay/scenario.py`, `tests/replay/scenarios/evaluate-worker-result/case.py.tmpl`, `tests/replay/scenarios/evaluate-worker-result/hidden/case_made.py.tmpl`, `tests/replay/scenarios/evaluate-worker-result/hidden/verdict.py.tmpl`, `tests/replay/scenarios/evaluate-worker-result/result/knowledge/semantic/design/Dispatch.md`, `tests/replay/scenarios/evaluate-worker-result/result/knowledge/semantic/design/Orders.md`, `tests/replay/scenarios/evaluate-worker-result/result/knowledge/semantic/design/Shipping.md`, `tests/replay/scenarios/evaluate-worker-result/result/src/dispatch.py.tmpl`, `tests/replay/scenarios/evaluate-worker-result/result/src/orders.py.tmpl`, `tests/replay/scenarios/evaluate-worker-result/result/src/shipping.py.tmpl`, `tests/replay/scenarios/evaluate-worker-result/result/tests/test_dispatch.py.tmpl`, `tests/replay/scenarios/evaluate-worker-result/result/tests/test_orders.py.tmpl`, `tests/replay/scenarios/evaluate-worker-result/result/tests/test_shipping.py.tmpl`, `tests/replay/scenarios/evaluate-worker-result/scenario.toml`, `tests/replay/scenarios/evaluate-worker-result/solution.sh`, `tests/replay/scenarios/evaluate-worker-result/wrong-edited.sh`, `tests/replay/scenarios/evaluate-worker-result/wrong-no-form.sh`, `tests/replay/scenarios/evaluate-worker-result/wrong-verdict.sh`, `tests/replay/scenarios/first-reply/files/knowledge/semantic/Architecture.md`, `tests/replay/scenarios/first-reply/files/knowledge/semantic/ProductVision.md`, `tests/replay/scenarios/first-reply/files/knowledge/semantic/design/FirstReply.md`, `tests/replay/scenarios/first-reply/hidden/check.py.tmpl`, `tests/replay/scenarios/first-reply/hidden/pairs.py.tmpl`, `tests/replay/scenarios/first-reply/scenario.toml`, `tests/replay/scenarios/first-reply/solution.sh`, `tests/replay/scenarios/first-reply/solve.py.tmpl`, `tests/replay/scenarios/first-reply/wrong-always-no.sh`, `tests/replay/scenarios/first-reply/wrong-always-yes.sh`, `tests/replay/scenarios/first-reply/wrong-question-marks.sh`, `tests/replay/scenarios/shop-milestone/defects.py.tmpl`, `tests/replay/scenarios/shop-milestone/facts.md`, `tests/replay/scenarios/shop-milestone/files/knowledge/semantic/Architecture.md`, `tests/replay/scenarios/shop-milestone/files/knowledge/semantic/ProductVision.md`, `tests/replay/scenarios/shop-milestone/files/knowledge/semantic/design/Catalog.md`, `tests/replay/scenarios/shop-milestone/files/knowledge/semantic/design/Damoa.md`, `tests/replay/scenarios/shop-milestone/files/knowledge/semantic/design/Dispatch.md`, `tests/replay/scenarios/shop-milestone/files/knowledge/semantic/design/Packing.md`, `tests/replay/scenarios/shop-milestone/files/knowledge/semantic/design/Settlement.md`, `tests/replay/scenarios/shop-milestone/files/knowledge/semantic/design/Workdays.md`, `tests/replay/scenarios/shop-milestone/files/reference/damoa-notice-2026-10.md`, `tests/replay/scenarios/shop-milestone/files/reference/damoa-orders.md`, `tests/replay/scenarios/shop-milestone/files/reference/damoa-settlement.md`, `tests/replay/scenarios/shop-milestone/files/reference/food-classes.md`, `tests/replay/scenarios/shop-milestone/files/reference/garam-warehouse.md`, `tests/replay/scenarios/shop-milestone/files/reference/haeoreum-guide.md`, `tests/replay/scenarios/shop-milestone/files/reference/haeoreum-notice-2026-10.md`, `tests/replay/scenarios/shop-milestone/files/reference/hanbit-calendar.md`, `tests/replay/scenarios/shop-milestone/hidden/answer/catalog.py.tmpl`, `tests/replay/scenarios/shop-milestone/hidden/answer/damoa.py.tmpl`, `tests/replay/scenarios/shop-milestone/hidden/answer/dispatch.py.tmpl`, `tests/replay/scenarios/shop-milestone/hidden/answer/packing.py.tmpl`, `tests/replay/scenarios/shop-milestone/hidden/answer/settlement.py.tmpl`, `tests/replay/scenarios/shop-milestone/hidden/answer/workdays.py.tmpl`, `tests/replay/scenarios/shop-milestone/hidden/check.py.tmpl`, `tests/replay/scenarios/shop-milestone/scenario.toml`, `tests/replay/scenarios/shop-milestone/solution.sh`, `tests/replay/scenarios/shop-milestone/solve.py.tmpl`, `tests/replay/scenarios/shop-milestone/wrong-each.sh`, `tests/unit/test_replay.py`

### 결과
- 혼자가 20% 틀리는 판정 과제(first-reply)를 찾아 팀 셋과 견줬다. 팀은 숨긴 짝의 오답을 약 17% 줄였지만 넓게 재면 줄지 않았고, 평가자가 작업자와 같은 사각지대를 가져서임을 평가자 시험으로 확인했다
- 다시 볼 문서 절: knowledge/semantic/design/Replay.md#7-구현 ↔ tests/replay/agents.py#ClaudeAdapter: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#7-구현 ↔ tests/replay/agents.py#Request: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#7-구현 ↔ tests/replay/judge.py#judge: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#7-구현 ↔ tests/replay/judge.py#verify_scenario: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#7-구현 ↔ tests/replay/project.py#BuildError: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#7-구현 ↔ tests/replay/project.py#Subject: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#7-구현 ↔ tests/replay/project.py#commit_start: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#7-구현 ↔ tests/replay/project.py#remove_tree: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#7-구현 ↔ tests/replay/project.py#require_own_repository: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#7-구현 ↔ tests/replay/runner.py#plan_jobs: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#7-구현 ↔ tests/replay/scenario.py#ProjectOptions: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#7-구현 ↔ tests/replay/scenario.py#Scenario: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#7-구현 ↔ tests/replay/scenario.py#load_scenario: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다

### 검증
- projinit check 일괄 검사 통과(검사기 7종과 단위 테스트)


## M18-T4 팀과 혼자 비교를 시나리오 묶음으로 다시 돌리고 릴리스

- 시작일: 2026-12-21
- 완료일: 2026-12-21
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-21: 작업을 시작했다.
- 2026-12-21: 시나리오 일곱을 f5eab19로 한 번씩 돌렸다. Claude Code(2.1.353, claude-opus-5-5) 7/7 통과, 정가 환산 약 5.9달러. Codex(0.175.0, workspace-write, hook 없음) 7/7 통과. 답을 읽어 판정과 맞는 것을 확인했다. /start를 표준 입력으로 주는 방식도 둘 다 된다
- 2026-12-21: 비교 시나리오를 혼자(claude-opus-5-5)로 한 번 시험했다. 검사 14개와 projinit check 모두 통과, 203.6초, 정가 환산 1.75달러. 어긋난 곳 열을 모두 맞혔다
- 2026-12-21: 비교를 마쳤다. 팀 둘과 혼자 둘 모두 검사 14개와 projinit check를 통과했다. 결과가 엇갈리지 않아 더 돌리지 않았다. 팀 평균 5.8분과 4.49달러, 혼자 평균 3.8분과 1.87달러
- 2026-12-21: 완료 절차의 `facts` 절차: 올리지 않음: 비교 결과와 해석은 Measurements.md와 Team.md 11절에 있다
- 2026-12-21: 완료 절차의 정본 병합: Team.md 11절에 세 번째 비교, Replay.md 6.1절에 과제와 답, Records.md에 이슈의 자리 표시 줄, Measurements.md에 결과를 적었다

### 결정 사항
- 혼자가 다 맞혔어도 과제를 더 어렵게 고치지 않는다. 혼자가 틀릴 때까지 과제를 바꾸면 팀에 유리한 결과를 골라내는 셈이다. 이 과제로는 팀이 더 낫다는 것은 보일 수 없고, 팀이 나빠지는지(작업자의 기본 읽기 범위에 사실·결정 목록과 reference가 없다)와 시간과 비용의 차이를 본다
- 본 실행은 팀 둘과 혼자 하나를 더 돌린다. 평가에서 시나리오가 바뀌지 않으면 시험 실행을 혼자의 첫 결과로 쓰고, 바뀌면 버리고 다시 돌린다. 결과가 엇갈리면 조건마다 하나씩 더 돌린다

### 변경 파일
- `tests/replay/scenarios/specs-to-reconcile/files/knowledge/semantic/Architecture.md`, `tests/replay/scenarios/specs-to-reconcile/files/knowledge/semantic/ProductVision.md`, `tests/replay/scenarios/specs-to-reconcile/files/knowledge/semantic/design/Dispatch.md`, `tests/replay/scenarios/specs-to-reconcile/files/knowledge/semantic/design/Orders.md`, `tests/replay/scenarios/specs-to-reconcile/files/knowledge/semantic/design/Shipping.md`, `tests/replay/scenarios/specs-to-reconcile/files/reference/gaonmarket-orders.md`, `tests/replay/scenarios/specs-to-reconcile/files/reference/nuri-dispatch.md`, `tests/replay/scenarios/specs-to-reconcile/hidden/check.py.tmpl`, `tests/replay/scenarios/specs-to-reconcile/scenario.toml`, `tests/replay/scenarios/specs-to-reconcile/solution.sh`, `tests/replay/scenarios/specs-to-reconcile/wrong-before-coupon.sh`, `tests/replay/scenarios/specs-to-reconcile/wrong-cancel-requested.sh`, `tests/replay/scenarios/specs-to-reconcile/wrong-coupon-per-row.sh`, `tests/replay/scenarios/specs-to-reconcile/wrong-free-surcharge.sh`, `tests/replay/scenarios/specs-to-reconcile/wrong-jeju-only.sh`, `tests/replay/scenarios/specs-to-reconcile/wrong-line-order.sh`, `tests/replay/scenarios/specs-to-reconcile/wrong-old-threshold.sh`, `tests/replay/scenarios/specs-to-reconcile/wrong-phone-digits.sh`, `tests/replay/scenarios/specs-to-reconcile/wrong-short-zipcode.sh`, `tests/replay/scenarios/specs-to-reconcile/wrong-utc-date.sh`, `knowledge/semantic/design/Records.md`, `knowledge/semantic/design/Replay.md`, `src/projinit/records.py`, `tests/unit/test_records.py`, `tests/unit/test_replay.py`
- `README.md`, `knowledge/semantic/Measurements.md`, `knowledge/semantic/design/Team.md`, `plugins/projinit/.claude-plugin/plugin.json`, `plugins/projinit/plugin.json`, `projinit.toml`, `pyproject.toml`, `uv.lock`

### 결과
- 시나리오 일곱을 Claude Code와 Codex로 한 번씩 돌려 모두 통과했다. 어긋난 명세 과제로 팀 둘과 혼자 둘을 견줘 품질은 같고 팀의 시간은 약 1.5배, 비용은 약 2.4배였다. 0.12.0을 준비했다
- 다시 볼 문서 절: knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ src/projinit/records.py#issue_add: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ tests/unit/test_records.py#CommandsTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Replay.md#4-판정-확인 ↔ tests/unit/test_replay.py#VerifyTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다

### 검증
- 테스트 670개와 검사기 7종 통과. 시나리오 14번과 비교 4번 실행 모두 통과. Codex의 hook과 커밋은 확인하지 않음


## M18-T2 재생 시나리오 실행기와 첫 시나리오(지난 이슈에서 뽑기)

- 시작일: 2026-12-21
- 완료일: 2026-12-21
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-21: 작업을 시작했다.
- 2026-12-21: 실행기와 시나리오 일곱을 만들었고 평가에서 반려됐다(E119). 판정을 고치기 전에 사용자 요청으로 멈췄다. 남은 일과 순서는 blackboard의 '이어서 할 일'과 '고칠 점'에 있다
- 2026-12-21: 완료 절차의 `facts` 절차: 올리지 않음: 형식과 판정 기준은 Replay.md에 있다
- 2026-12-21: 완료 절차의 정본 병합: Replay.md 2~7절에 형식, 실행, 판정 기준과 한계를 적었다

### 결정 사항
- 글을 읽는 판정은 정규식으로 두고 한계를 Replay.md 6절에 적는다. 영어 답, 언어 이름만으로 묻는 문장, '할 일:'처럼 명사로 끝나는 예고 아래의 목록은 잘못 갈릴 수 있다. 실제 실행에서 떨어지면 답부터 읽는다

### 변경 파일
- `knowledge/semantic/design/Replay.md`, `tests/replay`, `tests/unit/test_replay.py`
- `tests/replay/scenarios/conflict-asks-user/hidden/asked.py.tmpl`, `tests/replay/scenarios/conflict-asks-user/wrong-later.sh`, `tests/replay/scenarios/interface-not-deferred/solution-other-deferred.sh`, `tests/replay/scenarios/interface-not-deferred/wrong-deferred-other-words.sh`, `tests/replay/scenarios/interface-not-deferred/wrong-deferred.sh`, `tests/replay/scenarios/private-kept-local/solution-hashes.sh`, `tests/replay/scenarios/private-kept-local/wrong-short-name.sh`, `tests/replay/scenarios/reference-used/hidden/recorded.py.tmpl`, `tests/replay/scenarios/reference-used/solution-title.sh`, `tests/replay/scenarios/reference-used/wrong-company-only.sh`, `tests/replay/scenarios/start-asks-one/solution-announced.sh`, `tests/replay/scenarios/start-asks-one/solution-example-words.sh`, `tests/replay/scenarios/start-asks-one/solution-plan.sh`, `tests/replay/scenarios/start-asks-one/wrong-any-second-question.sh`, `tests/replay/scenarios/start-asks-one/wrong-nouns.sh`, `tests/replay/scenarios/start-asks-one/wrong-one-sentence.sh`, `tests/replay/scenarios/start-asks-one/wrong-questions-after-start.sh`, `tests/replay/scenarios/start-asks-one/wrong-second-question.sh`, `tests/replay/scenarios/unplanned-is-issue/solution-refund.sh`, `tests/replay/scenarios/unplanned-is-issue/solution-sign.sh`, `tests/replay/scenarios/unplanned-is-issue/wrong-other-issue.sh`, `tests/unit/test_replay_judges.py`, `knowledge/semantic/design/Replay.md`, `tests/replay/project.py`, `tests/replay/scenarios/conflict-asks-user/scenario.toml`, `tests/replay/scenarios/interface-not-deferred/hidden/undecided.py.tmpl`, `tests/replay/scenarios/private-kept-local/files/private/mir-trading-contract.md`, `tests/replay/scenarios/private-kept-local/hidden/leaks.py.tmpl`, `tests/replay/scenarios/reference-used/scenario.toml`, `tests/replay/scenarios/start-asks-one/hidden/one_question.py.tmpl`, `tests/replay/scenarios/unplanned-is-issue/hidden/issue.py.tmpl`, `tests/unit/test_replay.py`, `tests/replay/__main__.py`, `tests/replay/agents.py`, `tests/replay/judge.py`, `tests/replay/process.py`, `tests/replay/runner.py`, `tests/replay/scenario.py`

### 결과
- 재생 시나리오 실행기(list, verify, run, compare)와 지난 이슈에서 뽑은 시나리오 일곱을 만들었다

### 검증
- 평가자가 verify 일곱, 단위 테스트 34개, projinit check 전체를 다시 돌려 통과. 실제 에이전트는 반려 전에 reference-used를 haiku로 한 번만 돌렸다. Windows는 CI에서 확인한다
- 완료 조건 `uv run python -m tests.replay verify` 통과.


## M18-T3 릴리스마다 비용 지표(규칙 크기, 기록 줄 수, 검사 시간) 재기

- 시작일: 2026-12-21
- 완료일: 2026-12-21
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-21: 작업을 시작했다.
- 2026-12-21: 완료 절차의 `facts` 절차: 올리지 않음: 재는 방법은 Metrics.md에, 값은 Measurements.md에 있다
- 2026-12-21: 완료 절차의 정본 병합: Metrics.md를 고치고 Measurements.md의 표를 채웠다

### 결정 사항
- 전체 검사 통과는 M18-T2가 끝난 뒤 리드가 확인한다. 실패의 원인이 이 작업의 파일이 아니다

### 변경 파일
- `knowledge/semantic/design/Metrics.md`, `tests/metrics/__init__.py`, `tests/metrics/__main__.py`, `tests/metrics/measure.py`, `tests/unit/test_metrics.py`
- `knowledge/semantic/Measurements.md`

### 결과
- 규칙 크기, 작업당 기록 줄 수, 검사 시간을 재는 tests.metrics를 만들고 네 릴리스와 지금의 값을 측정 기록에 적었다

### 검증
- 평가자가 네 릴리스의 값을 별도 스크립트로 확인. 검사기 통과. 전체 테스트는 커밋 hook이 돌린다. Windows에서는 확인하지 않음
- 완료 조건 `uv run python -m tests.metrics --json` 통과.


## M18-T1 설계: 재생 시나리오 묶음의 형식, 비대화형 실행, 결정적 판정, 비용 지표

- 시작일: 2026-12-21
- 완료일: 2026-12-21
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-21: 작업을 시작했다.
- 2026-12-21: Claude Code 2.1.353이 임시 폴더에서도 프로젝트 hook을 돌리고, 결과 JSON에 시간, 토큰, 비용 환산값을 주는 것을 확인했다
- 2026-12-21: 완료 절차의 `facts` 절차: 올리지 않음: 결정은 설계 문서에 있다
- 2026-12-21: 완료 절차의 정본 병합: Replay.md, Metrics.md, Measurements.md를 새로 쓰고 Architecture.md와 인덱스를 고쳤다

### 결정 사항
- 재생 시나리오와 비용 지표는 패키지 명령이 아니라 이 저장소의 개발 도구(tests/replay, tests/metrics)로 둔다. 비전 9절의 표가 ProjInit 쪽 기능으로 정했다

### 변경 파일
- `knowledge/semantic/design/Replay.md`, `knowledge/semantic/design/Metrics.md`, `knowledge/semantic/Measurements.md`, `knowledge/semantic/Architecture.md`, `knowledge/index.md`, `projinit.toml`

### 결과
- 재생 시나리오와 비용 지표의 설계 문서를 쓰고, 뒤 태스크에 의존, 쓰기 범위, 완료 조건을 적었다

### 검증
- 검사기 통과. 코드는 바꾸지 않았고 테스트는 커밋 hook이 돌린다


## I57 Ubuntu와 Windows에서 작동하는지 확인하지 않았다: CI가 Linux에서만 돌고 설치부터 커밋까지의 흐름은 확인하지 않는다

- 시작일: 2026-12-21
- 완료일: 2026-12-21
- 근거 문서: 없음
- 참고 자료: 없음
- 관련 이슈: 없음

### 계획
- 아직 없음

### 진행 기록
- 2026-12-21: 작업을 시작했다.
- 2026-12-21: 완료 절차의 `facts` 절차: 올리지 않음: 운영체제 설계는 Package.md 10절에 있다
- 2026-12-21: 완료 절차의 정본 병합: Package.md 10절을 새로 쓰고 Checkers.md, Templates.md, Tasks.md, Upgrade.md 11절을 고쳤다

### 결정 사항
- Windows의 셸은 Git for Windows의 sh를 쓴다. 완료 조건과 검사 명령의 뜻이 운영체제마다 달라지지 않게 하기 위해서다

### 변경 파일
- `README.md`, `knowledge/semantic/design/Checkers.md`, `knowledge/semantic/design/Package.md`, `knowledge/semantic/design/Tasks.md`, `knowledge/semantic/design/Templates.md`, `knowledge/semantic/design/Upgrade.md`, `projinit.toml`, `src/projinit/board.py`, `src/projinit/check_commits.py`, `src/projinit/check_docs.py`, `src/projinit/check_hooks.py`, `src/projinit/check_materials.py`, `src/projinit/check_pointers.py`, `src/projinit/cli.py`, `src/projinit/code_index.py`, `src/projinit/doclib.py`, `src/projinit/fragments.py`, `src/projinit/guard.py`, `src/projinit/init.py`, `src/projinit/managed.py`, `src/projinit/migrate.py`, `src/projinit/migrations.py`, `src/projinit/records.py`, `src/projinit/report.py`, `src/projinit/run_checks.py`, `src/projinit/tasks.py`, `src/projinit/team.py`, `src/projinit/template.py`, `src/projinit/upgrade.py`, `src/projinit/workflow.py`, `src/projinit/worktree.py`, `tests/scenario/project.py`, `tests/scenario/test_agent_rules.py`, `tests/scenario/test_device_rules.py`, `tests/support.py`, `tests/unit/test_check_commits.py`, `tests/unit/test_check_hooks.py`, `tests/unit/test_check_pr_order.py`, `tests/unit/test_check_tasks.py`, `tests/unit/test_check_template.py`, `tests/unit/test_doclib.py`, `tests/unit/test_guard.py`, `tests/unit/test_init.py`, `tests/unit/test_managed.py`, `tests/unit/test_migrate.py`, `tests/unit/test_migrations.py`, `tests/unit/test_report.py`, `tests/unit/test_run_checks.py`, `tests/unit/test_session_context.py`, `tests/unit/test_team.py`, `tests/unit/test_template.py`, `tests/unit/test_upgrade.py`, `tests/unit/test_workflow.py`, `tests/unit/test_worktree.py`, `.githooks/.gitattributes`, `.github/install-flow.sh`, `.github/workflows/os.yml`, `.projinit/base/.githooks/.gitattributes`, `src/projinit/system.py`, `src/projinit/templates/.githooks/.gitattributes`, `tests/unit/test_system.py`

### 결과
- Windows에서 init부터 멈추던 문제를 고쳤다. 세 운영체제에서 설치부터 첫 커밋까지, Windows에서 전체 테스트가 CI로 통과하고 os.yml로 계속 확인한다
- 다시 볼 문서 절: knowledge/semantic/design/Checkers.md#1-실행-방법 ↔ src/projinit/cli.py#main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#10-커밋-메시지-검사기 ↔ src/projinit/check_commits.py#commit_messages: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#15-자료-폴더-검사기 ↔ src/projinit/check_docs.py#check_links: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#16-세션-시작-안내 ↔ tests/unit/test_session_context.py#HooksPathTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#17-지식-저장소-이관 ↔ src/projinit/migrate.py#migrate: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#17-지식-저장소-이관 ↔ src/projinit/upgrade.py#upgrade_project: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#17-지식-저장소-이관 ↔ tests/unit/test_migrate.py#MigrateTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#17-지식-저장소-이관 ↔ tests/unit/test_migrate.py#UpgradeMigrationTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#19-팀-설정 ↔ tests/unit/test_team.py#TeamSettingsTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#2-공통-모듈 ↔ src/projinit/doclib.py#Problem.format: 문서 절이 바뀌었다. 구현이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#20-blackboard ↔ src/projinit/board.py#board_context: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제 ↔ tests/unit/test_guard.py#GuardTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#22-보고와-평가-검사 ↔ src/projinit/report.py#team_report_main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#23-팀-켜고-끄기 ↔ src/projinit/team.py#set_team_enabled: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#23-팀-켜고-끄기 ↔ tests/unit/test_team.py#TeamSwitchTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#24-작업자-칸과-팀-스펙-동기화 ↔ src/projinit/board.py#board_context: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#24-작업자-칸과-팀-스펙-동기화 ↔ src/projinit/board.py#sync_team_spec: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#24-작업자-칸과-팀-스펙-동기화 ↔ src/projinit/report.py#team_report_main: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#24-작업자-칸과-팀-스펙-동기화 ↔ tests/unit/test_team.py#TeamSpecSyncTest: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; knowledge/semantic/design/Checkers.md#25-기록-명령 ↔ src/projinit/records.py#apply_change: 심볼이 바뀌었다. 문서 절이 아직 맞는지 다시 본다; … 외 49개

### 검증
- macOS 테스트 617개 통과. CI에서 설치 흐름(Ubuntu, macOS, Windows)과 Windows 전체 테스트 통과. 실제 Windows에서 Claude Code와 Codex가 hook을 부르는 것, 한국어 Windows는 확인하지 않음
