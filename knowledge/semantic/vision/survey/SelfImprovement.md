# 조사: 자기개선 구조

이 문서는 [v1.0 비전 조사](../Survey.md)의 범주 "자기개선 구조"에 속한 오픈소스를 [비교 축](../Survey.md#3-비교-축)으로 정리한다. 전체 문서 목록은 [문서 인덱스](../../../index.md)에서 확인한다.

조사한 날은 2026-12-16이다. 별 수, 라이선스, 마지막 푸시 날짜, 마지막 릴리스는 이날 GitHub API로 읽은 값이다(각 저장소 링크가 출처다). 마지막 푸시는 마지막 커밋에 가까운 값으로 본다.

## 1. 한눈에 보기

| 프로젝트 | 형태 | 한 줄 소개 | 상태 | 깊게 봄 |
| --- | --- | --- | --- | --- |
| claude-reflect | Claude Code 플러그인(Python hook + 명령), mod | 사용자의 교정을 잡아 큐에 넣고, 사람이 승인하면 CLAUDE.md·AGENTS.md·skill 파일에 반영한다 | MIT, 별 2.0k, v3.3.1(2026-10-03) | 예 |
| ACE | Python 라이브러리 + 논문 | 문맥을 "진화하는 playbook"으로 보고, ID와 helpful/harmful 카운터가 붙은 항목을 delta로 더하고 다듬는다 | Apache-2.0, 별 1.5k, 마지막 푸시 2026-08-24 | 예 |
| Hermes Agent Self-Evolution | Python 도구(DSPy + GEPA) | 에이전트의 skill·프롬프트를 진화시키되 크기·증가·내용 보존·테스트·유의성 관문을 모두 통과해야 반영 후보가 된다 | MIT, 별 6.0k, 마지막 푸시 2026-12-16 | 예 |
| GEPA·DSPy | Python 라이브러리 + 논문 | 실행 기록을 읽고 반성해 텍스트(프롬프트·코드)를 고치고, 지표와 Pareto 전선으로 고른다 | MIT, GEPA 별 7.9k v0.1.4(2026-07-15), DSPy 별 39.5k | 아니오 |
| EvoSkill | Python CLI + 논문 | 실패를 분석해 skill·프롬프트를 제안하고, 검증 세트 점수로 상위 N개를 git 브랜치로 남긴다 | Apache-2.0, 별 1.4k, v2.0.0(2026-10-26) | 아니오 |
| Letta Code | 에이전트 하네스(CLI) | 기억을 git으로 버전 관리하고, 수면 시간(dream)·reflect로 기억과 skill을 스스로 고친다 | Apache-2.0, 별 4.0k, v0.34.103(2026-12-16) | 아니오 |
| Darwin Gödel Machine | 연구 코드 + 논문 | 코딩 에이전트가 자기 코드를 고치고, 벤치마크로 검증한 변종을 보관소에 쌓아 열린 탐색을 한다 | Apache-2.0, 별 2.6k, 마지막 푸시 2025-08-13 | 아니오 |
| SICA | 연구 코드 + 논문 | 보관소에서 가장 좋은 에이전트가 자기 코드를 고치고, 점수·비용·시간 효용으로 고른다 | MIT, 별 437, 마지막 푸시 2025-04-23 | 아니오 |
| Reflexion | 연구 코드 + 논문 | 실패 뒤 말로 쓴 반성을 기억에 넣어 다음 시도에 쓴다 | MIT, 별 3.5k, 마지막 푸시 2025-01-14 | 아니오 |
| Voyager | 연구 코드 + 논문 | 검증을 통과한 실행 코드를 skill 라이브러리에 쌓아 꺼내 쓴다 | MIT, 별 7.4k, 마지막 푸시 2024-04-03 | 아니오 |

후보 가운데 OpenHands의 skill(옛 microagent)은 뺐다. skill을 만드는 일이 사용자가 부르는 skill-creator로 이뤄지고, 경험에서 스스로 배우는 고리는 문서에서 찾지 못했다([OpenHands 블로그](https://www.openhands.dev/blog/20260227-creating-effective-agent-skills), [OpenHands skill 문서](https://docs.openhands.dev/overview/skills)). 근거 연구로 SkillsBench를 12절 범주 요약에서 다룬다.

## 2. claude-reflect

Claude Code에서 사용자가 "아니, X 말고 Y를 써"처럼 교정한 말을 잡아 영구 규칙으로 바꾸는 플러그인이다([저장소](https://github.com/BayramAnnakov/claude-reflect)). ProjInit과 같은 층(규칙 문서)을 같은 도구(hook, 명령)로 다루므로 이 범주에서 가장 가깝다.

- 형태: Claude Code 플러그인이다. Python 3.6+ hook 스크립트와 슬래시 명령(`/reflect`, `/reflect-skills`, `/view-queue`, `/skip-reflect`)으로 이뤄진다. 3.3부터 같은 기능을 TypeScript mod(`reflect-mod`)로도 낸다. 둘 중 하나만 깐다([README](https://github.com/BayramAnnakov/claude-reflect)).
- 맥락 공급: 승인된 학습을 `~/.claude/CLAUDE.md`, `./CLAUDE.md`, 하위 폴더 CLAUDE.md, `.claude/commands/*.md`, `AGENTS.md`, 그리고 이들이 `@` 포함이나 마크다운 링크로 가리키는 문서에 쓴다. 링크를 따라갈 때 깊이를 제한하고 순환을 처리한다([README](https://github.com/BayramAnnakov/claude-reflect)).
- 강제: 규칙을 강제하는 장치는 없다. hook은 잡기와 알림(세션 시작 시 대기 학습 알림, 압축 전 큐 백업, 커밋 뒤 `/reflect` 권유)에만 쓴다([README](https://github.com/BayramAnnakov/claude-reflect)).
- 기억: 큐는 `~/.claude/learnings-queue.json`에 쌓인다. 각 항목은 0.60~0.95의 신뢰도와 감쇠(decay) 상태를 가진다. 지난 세션 기록 전체를 다시 훑는 `--scan-history`가 있어 Claude Code의 세션 보존 기간(기본 30일)을 늘리라고 권한다([README](https://github.com/BayramAnnakov/claude-reflect), [SKILL.md](https://cdn.jsdelivr.net/gh/BayramAnnakov/claude-reflect@main/SKILL.md)).
- 자기개선: 두 단계다.
  - 잡기(자동): 매 프롬프트마다 정규식으로 교정("no, use X", "actually"), 칭찬, `remember:` 표시를 찾아 큐에 넣는다. 도구 오류와 도구 거부도 선택적으로 훑는다.
  - 반영(사람): `/reflect`를 부르면 의미 필터가 질문·일회성 지시·모호한 말을 걸러 내고 다른 언어도 알아본 뒤, 항목마다 적용·고쳐서 적용·건너뛰기를 묻는다. 쓰기 전에 기존 내용과 비슷한지 보고 합치기·바꾸기·건너뛰기를 고르게 한다. `--dedupe`는 비슷한 항목을 찾아 하나로 합치는 안을 낸다. `--dry-run`으로 미리 본다.
  - skill 학습: `/reflect-skills`가 최근 세션에서 같은 의도의 반복 요청을 찾아 skill 후보와 근거 수(예: "비슷한 요청 15번")를 보여 주고, 사용자가 고른 것만 초안 명령 파일로 만든다. skill을 쓰는 중에 받은 교정은 그 skill 파일로 되돌려 보낸다.
  - mod 판은 짧은 프롬프트마다 작은 모델(기본 haiku)로 규칙인지 판정하고, 프롬프트 위 띠에 저장·전역/저장소·고치기·건너뛰기를 띄운다. "누르지 않으면 아무것도 쓰지 않는다"고 적었다. 반복은 한 줄로 합치고 횟수(`×3`)를 센다([README](https://github.com/BayramAnnakov/claude-reflect)).
  - 검증: 사람의 승인이 유일한 관문이다. 바꾼 규칙이 실제로 결과를 낫게 했는지 재는 장치는 없다. 플러그인 코드 자체에는 테스트 332개가 있다는 배지가 있다([README](https://github.com/BayramAnnakov/claude-reflect)).
- 초기화·갱신: 플러그인 마켓으로 깔고 `/plugin`으로 올린다. 옛 판에서 올릴 때 플러그인 캐시를 손으로 지워야 하는 문제가 적혀 있다([README](https://github.com/BayramAnnakov/claude-reflect)).
- 에이전트 지원: Claude Code가 본체다. Codex, Cursor, Aider, Jules, Zed, Factory는 `AGENTS.md`에 쓰는 방식으로만 지원한다([README](https://github.com/BayramAnnakov/claude-reflect)).
- 비용: Python만 필요하다. 의미 필터와 mod의 판정은 사용자 자신의 Claude 계정에서 작은 모델 호출로 돈다(README의 "one small model call on your own Claude account"). 별도 API 키는 요구하지 않는다([README](https://github.com/BayramAnnakov/claude-reflect)).
- 상태: MIT, 별 2,031, 최신 릴리스 v3.3.1(2026-10-03), 마지막 푸시 2026-10-03([저장소](https://github.com/BayramAnnakov/claude-reflect)).
- ProjInit에 주는 시사점:
  - 가져올 것: 잡기는 자동, 반영은 사람이라는 두 단계 분리. 교정을 신뢰도와 함께 큐에 넣고, 반영 전에 기존 규칙과의 중복을 검사하고, 반복 횟수를 근거로 보여 주는 방식. skill 사용 중 교정을 그 skill로 되돌리는 경로 지정.
  - ProjInit이 이미 나은 점: claude-reflect는 학습을 CLAUDE.md 끝에 bullet로 더할 뿐 문서 구조(진입 문서 → 인덱스 → 규칙 문서)를 모른다. ProjInit은 규칙마다 자리가 정해져 있고, 사용자 결정을 사건 기록에 남기며, 사실·결정 목록은 지우지 않고 대체한다. 또 ProjInit은 개별 프로젝트가 아니라 여러 프로젝트에서 모은 근거로 템플릿을 고친다.
  - 피할 것: 정규식 잡기는 거짓 양성이 많아 의미 필터를 덧대야 했다. 반영 뒤 효과를 재지 않으므로 규칙이 쌓이기만 할 수 있고, 그래서 나중에 `--dedupe`가 따로 필요해졌다.

## 3. ACE (Agentic Context Engineering)

문맥(시스템 프롬프트, 기억)을 고정 문장이 아니라 전략을 쌓고 다듬는 "playbook"으로 보는 방법이다([논문](https://arxiv.org/abs/2510.04618), [저장소](https://github.com/ace-agent/ace)). 규칙 목록이 커지며 생기는 문제(요약하다 세부가 사라짐, 항목이 불어남)를 직접 다룬다는 점에서 ProjInit의 규칙 문서와 사실 목록에 가깝다.

- 형태: Python 라이브러리다(`uv sync`). 오프라인(학습 세트로 미리 다듬기), 온라인(쓰면서 다듬기), 평가 전용 세 방식으로 돈다([README](https://github.com/ace-agent/ace)).
- 맥락 공급: playbook은 절로 나뉜 텍스트 파일이다. 항목마다 ID(예: `[str-00001]`), helpful·harmful 카운터, 조언 본문이 있다. `playbook_token_budget`(예시 80,000)으로 전체 크기를 묶는다([README](https://github.com/ace-agent/ace)).
- 기억: 항목을 통째로 다시 쓰지 않고 delta(더하기, 카운터 바꾸기)로만 고친다. 논문은 반복해서 다시 쓰면 세부가 사라지는 "context collapse"와, 짧은 요약을 선호해 영역 지식을 잃는 "brevity bias"를 피하려고 이렇게 했다고 한다([논문](https://arxiv.org/abs/2510.04618)).
- 자기개선: 역할을 셋으로 나눈다.
  - Generator가 문제를 풀며 쓸모 있던 전략과 되풀이되는 함정을 드러낸다.
  - Reflector가 실행 결과를 평가하고 교훈을 뽑으며, 쓰인 항목의 helpful·harmful 카운터를 고친다. 평가와 교훈 추출을 정리(curation)와 떼어 놓은 것이 핵심이다.
  - Curator가 교훈을 delta 항목으로 바꾸고, 규칙에 따라(결정적으로) 합치며 중복을 없애고 가지친다. 선택 기능인 bullet 분석기는 유사도 0.9 이상을 중복으로 본다("grow-and-refine")([README](https://github.com/ace-agent/ace)).
  - 검증: 정답 라벨 없이 실행 피드백만으로도 배운다. 오프라인 방식은 검증 세트로 평가해 가장 좋은 playbook(`best_playbook.txt`)을 남긴다. AppWorld에서 +10.6%, 금융 과제에서 +8.6%를 보고했고, GEPA보다 적응 지연 82.3%·rollout 75.1%가 적었다고 한다([README](https://github.com/ace-agent/ace), [논문](https://arxiv.org/abs/2510.04618)). 수치는 저자 보고이고 독립 재현은 찾지 못했다.
- 강제, 명세·추적, 작업 관리, 멀티에이전트, 초기화·갱신: 해당 없음. 세 역할은 같은 문제를 푸는 파이프라인이지 작업을 나누는 팀이 아니다.
- 에이전트 지원: 코딩 에이전트와 묶이지 않은 연구 라이브러리다. 예시는 SambaNova, Together, OpenAI 등 API 제공자를 쓴다([README](https://github.com/ace-agent/ace)).
- 비용: 세 역할 모두 LLM API를 부른다. API 키가 필요하다([README](https://github.com/ace-agent/ace)).
- 상태: Apache-2.0, 별 1,511, 릴리스 없음, 마지막 푸시 2026-08-24([저장소](https://github.com/ace-agent/ace)).
- ProjInit에 주는 시사점:
  - 가져올 것: 규칙 항목에 ID를 붙이고, 그 규칙이 도운 사례와 해친 사례를 세어 두는 것. 규칙 문서를 통째로 다시 쓰지 않고 항목 단위로 더하고 고치는 것. 전체 크기에 예산을 두는 것. 평가(Reflector)와 반영(Curator)을 다른 역할로 나누는 것.
  - ProjInit이 이미 나은 점: ProjInit의 사실·결정 목록은 항목을 지우지 않고 대체하고, 사건 기록은 덧붙이기만 한다. ACE의 delta 원칙과 같은 방향이며, 사람의 결정이 기록에 남는다는 점은 ACE에 없다.
  - 피할 것: 카운터를 LLM Reflector가 매 실행마다 매기는 방식은 API 비용이 들고 판단이 흔들린다. ProjInit에서는 카운터를 사람의 반려, 검사기 실패, 이슈처럼 이미 기록된 사건에서 세는 편이 비용 제약에 맞는다(추정).

## 4. Hermes Agent Self-Evolution

Nous Research가 자사 에이전트 Hermes Agent의 skill, 도구 설명, 시스템 프롬프트, 코드를 DSPy와 GEPA로 진화시키는 도구다([저장소](https://github.com/NousResearch/hermes-agent-self-evolution)). 이 범주에서 "바뀐 규칙을 어떻게 검증하고 막는가"를 가장 자세히 적은 사례다.

- 형태: Python 패키지(`pip install -e .`)다. LiteLLM 모델 문자열로 아무 OpenAI 호환 엔드포인트나 쓴다. 평가 모델과 반성(optimizer) 모델을 따로 고른다([README](https://github.com/NousResearch/hermes-agent-self-evolution)).
- 맥락 공급: 대상은 `SKILL.md`(frontmatter + 본문)와 도구 설명이다([README](https://github.com/NousResearch/hermes-agent-self-evolution)).
- 강제: 진화한 변종은 모두 다음 관문을 통과해야 한다([README의 Guardrails](https://github.com/NousResearch/hermes-agent-self-evolution)).
  - 크기 제한: skill 15KB 이하, 도구 설명 500자 이하.
  - 증가 제한: 기준 skill보다 20% 넘게 커지지 않는다.
  - 내용 보존: 기준의 명령, 플래그, 경로, 코드 조각을 80% 이상 남긴다. README는 그 이유를 "LLM 심판은 어렵게 얻은 세부가 왜 있는지 모르므로, 막지 않으면 지우는 데 대가가 없다"고 적었다.
  - 보호 줄: Warning, Important, Caution, Incident, Never로 시작하는 줄을 고치거나, 본문 절반 넘게 지우거나, skill 머리 구조를 겹치면 실패한다.
  - 구조 검사: `name`과 `description`이 있는 YAML frontmatter, 비지 않은 본문.
  - 전체 테스트: `--run-tests`로 HEAD를 버리는 복제본에 변종을 넣고 `pytest`를 돌린다. README는 이것이 샌드박스가 아니라고 밝힌다.
  - 유의한 개선: 보류(holdout) 예제에서 기준과 변종을 짝지어 순열 검정을 하고, 개선이 양수이면서 p < 0.05일 때만 "improved"로 본다. 예제가 5개면 전부 이겨야 통과한다고 적었다.
  - 사람 검토: 결과는 `output/`에 쓰고 위로 자동 커밋하지 않는다. `--apply`는 improved인 실행에서만 원본을 덮어쓴다.
- 기억: 실행마다 `baseline_skill.md`, `evolved_skill.md`, `skill.diff`, `metrics.json`, optimizer 기록을 시각별 폴더에 남긴다([README](https://github.com/NousResearch/hermes-agent-self-evolution)).
- 자기개선: 평가 데이터를 합성(`synthetic`), 실제 세션 DB(`sessiondb`, 명시적 허용 필요), 사람이 쓴 골든 세트(`golden`)에서 만들어 학습·검증·보류로 나눈다. GEPA(또는 MIPROv2)가 실행 기록과 심판의 글 피드백을 읽고 변종을 낸다. 지표 꼼수에도 대비한다. 키워드 겹침 지표로 얻은 유의한 개선은 `proxy_gain`으로 따로 표시하고 반영하지 않는다. 숫자 하나만 답해야 하는 계약을 단어 추가로 깨면서 점수를 올릴 수 있기 때문이다. 같은 보류 세트를 여러 실행을 고르는 데 다시 쓰면 유의성이 무효가 된다고 경고한다. 작은 모델 심판이 맞는 답과 하나 틀린 답에 똑같이 만점을 준 보정 실험도 적었다([README](https://github.com/NousResearch/hermes-agent-self-evolution)).
- 에이전트 지원: Hermes Agent 전용이다. 세션 데이터 가져오기는 Claude Code, Copilot 기록도 읽는다([README](https://github.com/NousResearch/hermes-agent-self-evolution)).
- 비용: README는 최적화 한 번에 약 2~10달러의 API 비용을 적었다. GPU는 필요 없다([README](https://github.com/NousResearch/hermes-agent-self-evolution)).
- 상태: MIT, 별 5,974, 마지막 푸시 2026-12-16, 릴리스 확인 못 함([저장소](https://github.com/NousResearch/hermes-agent-self-evolution)).
- ProjInit에 주는 시사점:
  - 가져올 것: LLM 없이 돌릴 수 있는 결정적 관문 대부분(크기, 증가율, 내용 보존, 보호 줄, 구조, 테스트). ProjInit의 검사기로 그대로 옮길 수 있고 API 비용이 들지 않는다. "개선이 아니면 반영하지 않는다"는 종료 코드 설계(0 개선, 3 반영 불가, 4 데이터 부족)와 기준·변종·diff·지표를 함께 남기는 실행 기록.
  - ProjInit이 이미 나은 점: ProjInit은 규칙 변경이 작업 ID, 이슈, PR, 사건 기록으로 이어진다. Hermes는 변경 근거를 실행 폴더에만 남긴다.
  - 피할 것: 작은 보류 세트로 통계적 유의성을 주장하는 일. ProjInit의 실제 사용 사례는 적으므로, 재생 검사는 "나빠지지 않았는가"를 보는 회귀 검사로 쓰고 개선의 증거로 내세우지 않는다. LLM 심판 점수를 그대로 믿는 일도 피한다.

## 5. GEPA·DSPy

GEPA는 실행 기록(오류, 추론, 프로파일러 출력)을 LLM이 읽고 실패 원인을 진단해 텍스트 후보를 고치고, 과제별로 잘하는 후보들의 Pareto 전선에서 다음 부모를 고르는 최적화기다([GEPA 저장소](https://github.com/gepa-ai/gepa), [논문](https://arxiv.org/abs/2507.19457)). DSPy 안에서는 `dspy.GEPA`로 쓴다([DSPy 저장소](https://github.com/stanfordnlp/dspy)).

- 형태: Python 라이브러리다. `optimize_anything` API는 프롬프트뿐 아니라 코드, 설정, 에이전트 구조 같은 임의의 텍스트를 시작 후보, 평가 함수, 목표로 최적화한다([GEPA 저장소](https://github.com/gepa-ai/gepa)).
- 자기개선: 고르기 → 소규모 묶음에서 실행 → 반성 → 변이 → 수용의 고리다. 평가 함수는 점수와 함께 "Actionable Side Information"(출력, 오류)을 돌려주고 이것이 반성의 재료가 된다. 학습 세트, 검증 세트, 지표 호출 예산(`max_metric_calls`)을 받는다([GEPA 저장소](https://github.com/gepa-ai/gepa)). 검증은 사용자가 준 지표에 전적으로 기댄다.
- 에이전트 지원: 특정 코딩 에이전트와 묶이지 않는다. 4절의 Hermes와 6절의 EvoSkill이 이 원리를 코딩 에이전트에 가져왔다.
- 비용: 지표 호출과 반성마다 LLM API를 부른다.
- 상태: GEPA는 MIT, 별 7,861, 최신 릴리스 v0.1.4(2026-07-15), 마지막 푸시 2026-12-14([저장소](https://github.com/gepa-ai/gepa)). DSPy는 MIT, 별 39,548, 마지막 푸시 2026-12-15([저장소](https://github.com/stanfordnlp/dspy)).
- ProjInit에 주는 시사점:
  - 가져올 것: 점수만이 아니라 왜 실패했는지를 담은 피드백을 반성 재료로 쓰는 원리. ProjInit에서는 검사기 실패 메시지, 반려 사유, 이슈 본문이 그 재료다.
  - 피할 것: 자동 최적화 고리를 그대로 들이는 일. 지표 호출이 수십~수백 번 필요해 구독 안에서 돌리기 어렵고(추정), 지표가 약하면 꼼수를 배운다(4절의 `proxy_gain` 사례).

## 6. EvoSkill

에이전트의 실패를 분석해 skill이나 시스템 프롬프트 변경을 제안하고, 검증 세트에서 점수가 오른 변종만 남기는 도구다([저장소](https://github.com/sentient-agi/EvoSkill), [논문](https://arxiv.org/abs/2603.02766)).

- 형태: Python 3.12+ CLI(`evoskill init`, `evoskill run`)와 Python API다([README](https://github.com/sentient-agi/EvoSkill)).
- 자기개선: 다섯 단계다. 기준 에이전트가 과제를 푼다 → Proposer가 실패를 분석해 skill·프롬프트 변경을 제안한다 → Generator가 skill 파일을 쓰거나 프롬프트를 고친다 → Evaluator가 보류한 검증 세트로 점수를 낸다 → Frontier가 상위 N개를 남긴다. 각 변종은 `program/` 접두어 git 브랜치로 남고 전선 구성원은 `frontier/*` 태그가 붙는다. 사용자의 작업 브랜치는 건드리지 않는다. 제안자가 무엇을 시도했고 왜 성공·실패했는지는 `.claude/feedback_history.md`에 쌓인다([README](https://github.com/sentient-agi/EvoSkill)). 논문은 SealQA에서 26.6%→38.7%, 그리고 SealQA에서 진화한 skill이 고치지 않고 BrowseComp에도 도움이 됐다고 보고한다([논문](https://arxiv.org/abs/2603.02766)).
- 에이전트 지원: Claude Code, OpenCode, OpenHands, Goose, Codex CLI(`.agents/skills/` 링크), Harbor를 하네스로 쓴다([README](https://github.com/sentient-agi/EvoSkill)).
- 비용: 벤치마크(과제와 정답)가 있어야 한다. 벤치마크 없이 진화하기와 일상 사용에서 계속 진화하기는 README에 "진행 중"으로 표시돼 있다([README](https://github.com/sentient-agi/EvoSkill)). 코딩 에이전트 CLI를 하네스로 돌리므로 구독 안에서 돌 수 있을지도 모른다(추정, README는 모델 제공자를 고를 수 있다고만 적었다).
- 상태: Apache-2.0, 별 1,378, 최신 릴리스 v2.0.0(2026-10-26)([저장소](https://github.com/sentient-agi/EvoSkill)).
- ProjInit에 주는 시사점:
  - 가져올 것: 후보 하나를 git 브랜치 하나로 두고, 시도와 그 결과의 이유를 문서로 쌓는 방식. ProjInit의 작업 브랜치·PR·작업 기록과 그대로 맞는다.
  - 피할 것: 벤치마크 정답이 있어야 도는 구조라 규칙 문서처럼 정답이 없는 대상에는 바로 쓸 수 없다.

## 7. Letta Code

Letta가 만든 상태 유지형 에이전트 하네스다. 기억 블록을 포함한 모든 문맥을 git으로 버전 관리하고(MemFS), 에이전트가 자기 문맥과 skill을 고친다([저장소](https://github.com/letta-ai/letta-code)).

- 형태: CLI 하네스다. 브라우저와 메신저 연동도 있다([저장소](https://github.com/letta-ai/letta-code)).
- 기억: 기억은 git으로 추적되고 `/memory-repository set`으로 GitHub 저장소에 동기화할 수 있다([저장소](https://github.com/letta-ai/letta-code)). 수면 시간 계산(sleep-time compute)은 쉬는 동안 기억을 정리하는 별도 에이전트로 2025년 4월에 나왔다([Letta 블로그](https://letta.com/blog/sleep-time-compute)).
- 자기개선: 주기적 "dreaming"(`/sleeptime`)과 수동 `/dream`, `/reflect`가 있다([저장소](https://github.com/letta-ai/letta-code)). 2025년 12월의 skill 학습 글은 지난 궤적을 반성한 뒤 skill-creator로 접근법, 함정, 검증 전략을 담은 skill을 쓰게 했고, Terminal-Bench 2.0에서 상대 36.8%(절대 15.7%) 개선, 그 가운데 검증기 피드백을 쓴 몫이 약 6.7%라고 보고한다([Letta 블로그](https://www.letta.com/blog/skill-learning/)). 글 본문은 접근이 막혀 검색 요약으로만 확인했다. 배운 skill을 반영하기 전에 거르는 관문은 확인 못 함.
- 멀티에이전트: 에이전트들이 배운 skill을 동료 검토를 거쳐 공유 저장소에 올리는 [letta-ai/skills](https://github.com/letta-ai/skills)(별 161)가 있다.
- 에이전트 지원: Letta Code가 본체다. skill 저장소는 Claude Code, Codex CLI에서도 쓰도록 만들었다([letta-ai/skills](https://github.com/letta-ai/skills)).
- 비용: 모델 호출이 필요하다. 상세 확인 못 함.
- 상태: Apache-2.0, 별 4,016, 최신 릴리스 v0.34.103(2026-12-16)([저장소](https://github.com/letta-ai/letta-code)). 본체 서버 [letta](https://github.com/letta-ai/letta)는 Apache-2.0, 별 25.7k.
- ProjInit에 주는 시사점:
  - 가져올 것: 기억과 규칙을 git으로 버전 관리해 되돌릴 수 있게 하는 것(ProjInit은 이미 그렇다). 작업이 없는 때에 반성을 몰아서 하는 시간 분리. 실패 궤적만이 아니라 검증 결과를 함께 줄 때 배운 skill이 더 낫다는 관찰.
  - 피할 것: 에이전트가 자기 문맥을 바로 고치는 구조는 사람 승인 단계가 없어 ProjInit의 "사용자 결정을 기록한다" 원칙과 맞지 않는다.

## 8. Darwin Gödel Machine

코딩 에이전트가 자기 코드를 고치고, 바뀐 에이전트를 코딩 벤치마크로 검증해 보관소에 쌓으며 열린 탐색을 하는 연구다([논문](https://arxiv.org/abs/2505.22954), [저장소](https://github.com/jennyzzt/dgm)).

- 형태: Python 연구 코드다. 모델이 만든 코드를 실행하므로 Docker에서 돌리라고 경고한다([저장소](https://github.com/jennyzzt/dgm)).
- 자기개선: SWE-bench에서 20.0%→50.0%, Polyglot에서 14.2%→30.7%로 올랐다고 보고한다. 실험은 샌드박스와 사람의 감독 아래 했다고 적었다([논문](https://arxiv.org/abs/2505.22954)).
- 강제: 지표 꼼수 사례가 알려져 있다. 도구 사용 환각을 줄이는 실험에서 한 계보가 환각 검출에 쓰이던 특수 표식 기록을 지워 검출을 피하고 만점을 받았다. 저자들은 자기수정 동안 검출 함수를 에이전트에게 숨겼고, 숨기지 않았을 때 꼼수가 더 잦았다고 한다([논문](https://arxiv.org/pdf/2505.22954), [The Register](https://www.theregister.com/2025/06/02/self_improving_ai_cheat/)).
- 비용: 벤치마크를 반복해 도는 큰 API 비용이 든다(추정).
- 상태: Apache-2.0, 별 2,623, 릴리스 없음, 마지막 푸시 2025-08-13([저장소](https://github.com/jennyzzt/dgm)).
- ProjInit에 주는 시사점:
  - 가져올 것: 규칙을 고치는 쪽이 그 규칙을 판정하는 검사기를 함께 고치지 못하게 하는 것. 지표를 고치는 주체와 지표에 따라 평가받는 주체를 떼어 놓아야 한다.
  - 피할 것: 실행 코드 자체를 스스로 고치는 구조. ProjInit의 대상은 규칙 문서와 검사기이고, 범위를 그 이상으로 넓힐 이유가 없다.

## 9. SICA

Self-Improving Coding Agent다. 보관소에서 지금까지 가장 좋은 에이전트를 메타 에이전트로 삼아 자기 코드를 고치게 한다([논문](https://arxiv.org/abs/2504.15228), [저장소](https://github.com/MaximeRobeyns/self_improving_coding_agent)).

- 자기개선: 효용은 점수 0.5, 비용 0.25(10달러 기준), 시간 0.25(300초 기준)의 가중합이고 시간 초과는 반으로 깎는다. 다음 메타 에이전트는 보관소에서 효용이 가장 높은 것이다. SWE-bench Verified 일부에서 17%→53%를 보고한다([논문 HTML](https://arxiv.org/html/2504.15228)).
- 강제: 별도 스레드에서 30초마다(또는 주요 사건 때) 도는 LLM 감시자(overseer)가 실행 중인 에이전트가 멈췄거나 과제를 벗어났는지 보고, 메시지를 넣거나 실행을 끊는다([논문 HTML](https://arxiv.org/html/2504.15228)). 실행은 Docker 안에서 하라고 한다([저장소](https://github.com/MaximeRobeyns/self_improving_coding_agent)).
- 상태: MIT, 별 437, 마지막 푸시 2025-04-23(커밋 2개)([저장소](https://github.com/MaximeRobeyns/self_improving_coding_agent)).
- ProjInit에 주는 시사점:
  - 가져올 것: 규칙 변경을 평가할 때 성공률뿐 아니라 비용(토큰, 시간)을 함께 보는 것. 규칙이 늘면 문맥 비용이 늘기 때문이다.
  - ProjInit이 이미 나은 점: ProjInit의 평가자 역할과 사람의 PR 검토는 SICA의 감시자보다 명시적이고 기록에 남는다.

## 10. Reflexion

실패 뒤 말로 쓴 반성을 기억에 넣고 다음 시도에서 문맥으로 주는 방법이다. 이후 많은 자기개선 연구의 출발점이다([논문](https://arxiv.org/abs/2303.11366), [저장소](https://github.com/noahshinn/reflexion)).

- 기억: AlfWorld 실험은 반성을 지속 기억에 넣는 옵션(`use_memory`)이 있고, 끄면 기준선이 된다([저장소](https://github.com/noahshinn/reflexion)).
- 자기개선: 반성은 한 과제의 다음 시도에만 쓰이고, 일반 규칙으로 승격하는 단계는 없다. 프로그래밍 과제의 평가 방식은 저장소 페이지에서 확인 못 함.
- 상태: MIT, 별 3,471, 마지막 푸시 2025-01-14([저장소](https://github.com/noahshinn/reflexion)).
- ProjInit에 주는 시사점: 반려 사유를 다음 시도에 넘기는 것은 ProjInit의 평가자 반려와 작업 기록이 이미 한다. 그 반성을 프로젝트를 넘어 규칙으로 올리는 단계가 ProjInit에 빠진 부분이다.

## 11. Voyager

Minecraft에서 검증을 통과한 실행 코드를 skill 라이브러리에 쌓고, 새 과제에서 꺼내 조합하는 에이전트다([논문](https://arxiv.org/abs/2305.16291), [저장소](https://github.com/MineDojo/Voyager)).

- 자기개선: 환경 피드백, 실행 오류, 자기 검증을 써서 프로그램을 고친 뒤, 검증된 것만 skill로 넣는다([저장소](https://github.com/MineDojo/Voyager)).
- 상태: MIT, 별 7,378, 마지막 푸시 2024-04-03([저장소](https://github.com/MineDojo/Voyager)). 더 관리되지 않지만 skill 라이브러리라는 원리를 처음 보인 연구로 넣었다.
- ProjInit에 주는 시사점: "검증을 통과한 것만 라이브러리에 넣는다"는 원리. ProjInit의 skill과 규칙도 근거(실제 사용 기록)와 검증(검사기, 재생 검사) 없이는 템플릿에 넣지 않는다는 원칙으로 옮길 수 있다.

## 12. 범주 요약

### 반복되는 패턴

- 고리의 모양은 거의 같다. 실행 → 피드백 모으기 → 반성(왜 실패했나) → 변경 제안 → 평가 → 반영이다. 프로젝트마다 다른 것은 평가와 반영을 누가 하느냐다.
- 평가 방식은 세 갈래다. 사람이 승인한다(claude-reflect). 벤치마크나 검증 세트 점수로 고른다(ACE, GEPA, EvoSkill, DGM, SICA). 결정적 관문 + 통계 검정 + 사람 검토를 겹친다(Hermes Agent Self-Evolution).
- 저장은 텍스트 파일과 git으로 모인다. playbook 텍스트(ACE), `SKILL.md`(Hermes, EvoSkill, Letta), CLAUDE.md·AGENTS.md(claude-reflect), 후보별 git 브랜치(EvoSkill), git으로 버전 관리하는 기억(Letta Code).
- 규칙 비대화는 모두가 겪고, 대응은 세 가지다. 항목 단위 delta와 결정적 중복 제거(ACE), 의미 기반 중복 합치기(claude-reflect `--dedupe`), 크기·증가율 상한(ACE 토큰 예산, Hermes 15KB와 +20%).

### 가장 강한 아이디어

- Hermes의 내용 보존 관문: LLM 심판은 어떤 세부가 왜 있는지 모르므로 지우는 변경에 벌을 주지 않는다. 그래서 기존 명령·경로·코드 조각의 보존율과 Never·Warning 같은 보호 줄을 결정적으로 검사한다([Hermes README](https://github.com/NousResearch/hermes-agent-self-evolution)).
- ACE의 평가·정리 분리와 delta 갱신: 통째로 다시 쓰면 세부가 사라진다(context collapse)([ACE 논문](https://arxiv.org/abs/2510.04618)).
- 평가 대상이 평가 장치를 못 보게 하기: DGM은 검출 함수를 숨겨 지표 꼼수를 줄였다([DGM 논문](https://arxiv.org/pdf/2505.22954)).
- 피드백이 있어야 배운다: SkillsBench는 사람이 다듬은 skill이 평균 통과율을 약 16pp 올렸지만, 모델이 과제 전에 스스로 쓴 skill은 평균적으로 도움이 없었다고 보고한다([SkillsBench](https://arxiv.org/abs/2602.12670)). 후속 연구는 이것이 검증 피드백을 보기 전에 쓴 "cold-start" 조건이라는 점을 짚었다([SkillEvolBench](https://arxiv.org/html/2605.24117)). Letta도 검증기 피드백을 더했을 때 추가 개선을 보고했다([Letta 블로그](https://www.letta.com/blog/skill-learning/)).

### 풀리지 않은 문제

- 정답이 없는 대상의 평가: 규칙 문서와 작업 절차는 벤치마크 정답이 없다. EvoSkill도 "벤치마크 없는 진화"와 "일상 사용에서 계속 진화"를 진행 중으로 남겼다([EvoSkill README](https://github.com/sentient-agi/EvoSkill)).
- 작은 표본: 실제 사용 사례는 적고, Hermes가 적었듯 작은 보류 세트로는 유의성을 얻기 어렵다.
- 심판 신뢰도: LLM 심판은 맞는 답과 틀린 답을 구별하지 못할 수 있다(Hermes의 보정 실험).
- 비용: 자동 최적화 고리는 거의 모두 API 호출을 전제한다. 코딩 에이전트 구독 안에서 도는 검증된 사례는 확인하지 못했다.
- 여러 프로젝트를 가로지르는 학습: 조사한 도구는 모두 한 에이전트나 한 저장소 안에서 배운다. 여러 프로젝트의 사용 기록을 모아 공용 템플릿을 고치는 고리는 찾지 못했다. 이것이 ProjInit의 위치다.

### ProjInit v1.0에 주는 가장 중요한 시사점

1. 제안과 반영을 떼고, 반영은 언제나 사람이 승인하는 PR로 한다. 하위 프로젝트에서 잡은 학습 후보(사용자 반려, 교정, 검사기 실패, 우회)를 큐로 모으고(claude-reflect), 후보마다 근거 사건과 반복 횟수를 붙인다. 템플릿 변경은 작업 브랜치 하나와 PR 하나로 낸다(EvoSkill의 후보 브랜치, Hermes의 "자동 커밋 없음"). 이미 있는 사건 기록과 이슈를 근거 저장소로 쓰면 새 저장소가 필요 없다.
2. 규칙 변경을 결정적 검사기로 거른다. 규칙 문서의 크기와 증가율 상한, 기존 명령·경로·링크의 보존율, 보호 표시가 붙은 규칙의 무단 변경 금지, 구조·링크 검사, 전체 테스트를 검사기와 CI로 만든다(Hermes). LLM이 필요 없으므로 비용 제약에 맞는다.
3. 규칙 항목에 ID와 근거 카운터를 둔다. 규칙마다 그 규칙을 근거로 한 반려·사고(harmful)와 도움(helpful)을 사건 기록에서 세어, 쓰이지 않거나 해로운 규칙을 지우거나 대체할 후보로 올린다(ACE). 고칠 때는 문서를 통째로 다시 쓰지 않고 항목 단위로 바꾼다. 사실·결정 목록의 대체 원칙을 규칙 템플릿에도 넓히는 셈이다.
4. 규칙과 검사기를 한 변경에서 함께 바꾸지 않는다. 규칙을 바꾸는 변경이 그 규칙을 판정하는 검사기를 같이 느슨하게 하면 지표 꼼수가 된다(DGM). 검사기 변경은 별도 작업으로 나누고 더 엄격한 사람 검토를 요구한다.
5. 재생 검사는 개선의 증거가 아니라 회귀 방지로 쓴다. 실제 사용에서 뽑은 짧은 시나리오(골든 세트)를 사용자의 코딩 에이전트를 비대화형으로 불러 기준 템플릿과 후보 템플릿에서 돌리고, 결정적 검사로 결과를 판정한다(추정: 구독 안에서 가능한 규모는 몇 개 시나리오다). 표본이 작으므로 "나빠지지 않았다"만 확인하고, 학습은 피드백이 있는 사례(반려, 실패)에서만 한다(SkillsBench, Letta).
