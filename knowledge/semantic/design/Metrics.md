# 비용 지표 상세 설계

이 문서는 규칙 체계가 얼마나 무거운지 릴리스마다 재는 방법을 설계한다(M18, [비전 5.8절](../vision/VisionV1.md)). 전체 문서 목록은 [문서 인덱스](../../index.md)에서 확인한다.

## 1. 지표

| 지표 | 재는 법 | 까닭 |
| --- | --- | --- |
| 규칙 크기 | 새 프로젝트에 들어가는 공통 규칙 문서와 진입 문서의 바이트 합. 문서마다의 크기도 적는다 | 에이전트가 읽는 양이 토큰 비용이 된다 |
| 작업당 기록 줄 수 | 마일스톤 보관 문서에서 작업 하나의 완료 기록이 차지하는 빈 줄 아닌 줄 수의 중앙값과 최댓값 | 기록이 작업보다 무거워지는지 본다 |
| 검사 시간 | 새 프로젝트와 이 저장소에서 검사기를 모두 돌린 시간. 세 번의 중앙값. 프로젝트의 테스트 시간은 뺀다 | 커밋과 턴 끝마다 드는 시간이다 |

- 검사 시간은 컴퓨터마다 다르다. 잰 환경(운영체제, 프로세서, Python 버전)을 함께 적고 같은 환경끼리만 견준다.
- **규칙 크기**: 템플릿 원문을 UTF-8 바이트로 센다. 빈 자리를 채우기 전의 글이다. 공통 규칙 문서(`knowledge/procedural/` 바로 아래의 `*.md`)는 예산 테스트(`tests/unit/test_template.py`의 `RuleBudgetTest`)와 같은 파일을 같은 방법으로 센다. 진입 문서(`AGENTS.md`, `CLAUDE.md`)는 예산에 들지 않지만 세션마다 읽히므로 더한다. 예산과 견줄 수 있게 두 합을 따로도 적는다.
- **작업당 기록 줄 수**: 그 시점의 보관 문서(`Done-M<n>.md`) 전부의 기록을 완료 기록 파서(`src/projinit/check_tasks.py`의 `parse_records`)로 읽는다. 태스크와 이슈를 모두 세고 제목 줄을 포함한다. 파서가 건너뛰는 코드 블록 안의 줄은 세지 않는다. 전체의 중앙값은 기록이 쌓일수록 둔해지므로, 번호가 가장 큰 마일스톤만의 값도 적는다.
- **검사 시간**: 일괄 실행(`src/projinit/run_checks.py`의 `run_all`)을 프로젝트 명령 없이 돌린 시간이다. 새 프로젝트는 시나리오 테스트의 기준 프로젝트(`tests/scenario/project.py`의 `baseline`)로, 초기화하고 첫 작업을 커밋한 작은 프로젝트다. 실패한 검사기가 있으면 시간을 믿기 어려우므로 이름을 함께 적는다. git hook 안처럼 git 환경 변수(`GIT_DIR` 등)가 있으면 새 프로젝트의 커밋이 다른 저장소로 갈 수 있으므로 재지 않고 멈춘다.
- 지표는 판정하지 않는다. 막는 것은 규칙 크기 예산([템플릿 설계 11절](Templates.md))뿐이다.

## 2. 명령

`uv run python -m tests.metrics`다. 이 저장소의 개발 도구이고 패키지에 넣지 않는다.

- 기본은 작업 트리를 재고 표의 한 줄(마크다운)과 자세한 값을 출력한다. `--json`이면 기계가 읽는 형식이다.
- `--ref <git ref>`: 그 커밋의 규칙 크기와 기록 줄 수를 git에서 읽어 낸다. 검사 시간은 재지 않고 `-`로 둔다. 지난 릴리스의 줄을 채우는 데 쓴다.
- 표의 열은 버전, 규칙 크기, 기록 줄 수, 검사 시간, 환경이다. 작업 트리의 버전 칸은 `작업 트리 (<pyproject의 버전>)`이고, 릴리스하는 사람이 버전으로 바꾼다.
- 자세한 값은 문서마다의 크기, 가장 큰 기록, 검사 시간 세 번의 값이다.
- ref를 읽을 수 없거나 그 커밋에 규칙 문서나 진입 문서가 없으면(지식 저장소 구조 전인 v0.4.0까지) 이유를 표준 오류에 적고 종료 코드 1을 돌려준다.
- 저장소에는 파일을 쓰지 않는다. 새 프로젝트는 시스템의 임시 폴더에 만들고 끝나면 지운다. 결과를 표에 옮기는 것은 릴리스하는 사람의 일이다.

### 2.1 구현

[measure.py](../../../tests/metrics/measure.py)에 있고, [`__main__.py`](../../../tests/metrics/__main__.py)는 그 `main`을 부르기만 한다.

- [RuleSize](../../../tests/metrics/measure.py#RuleSize), [RecordLines](../../../tests/metrics/measure.py#RecordLines), [CheckTime](../../../tests/metrics/measure.py#CheckTime): 지표 하나씩의 값. [Metrics](../../../tests/metrics/measure.py#Metrics)가 이를 버전, 환경과 함께 묶는다.
- [MetricsError](../../../tests/metrics/measure.py#MetricsError): 잴 수 없는 이유.
- [read_documents](../../../tests/metrics/measure.py#read_documents): 폴더 바로 아래에서 이름 형식이 맞는 파일의 글을 작업 트리나 ref의 git 객체에서 읽는다. 체크아웃하지 않는다.
- [rule_size](../../../tests/metrics/measure.py#rule_size), [record_lines](../../../tests/metrics/measure.py#record_lines), [check_time](../../../tests/metrics/measure.py#check_time): 지표를 잰다. `rule_size`는 한국어 템플릿(`src/projinit/templates/ko/`)을 잰다. 그 폴더에 규칙 문서가 없으면 언어 폴더로 나누기 전의 자리(`src/projinit/templates/`)를 재므로, 옛 커밋과도 견줄 수 있다([언어 선택 설계](Language.md#3-폴더-구조)).
- [environment](../../../tests/metrics/measure.py#environment): 운영체제, 프로세서 이름, Python 버전을 한 줄로 돌려준다.
- [measure](../../../tests/metrics/measure.py#measure): 세 지표를 모은다. ref를 받으면 검사 시간과 환경을 비운다.
- [table_row](../../../tests/metrics/measure.py#table_row), [details](../../../tests/metrics/measure.py#details): 표의 한 줄과 자세한 값을 만든다.
- [main](../../../tests/metrics/measure.py#main): 인자를 읽고 출력한다.

테스트는 [test_metrics.py](../../../tests/unit/test_metrics.py)에 있다. 작은 임시 저장소에서 세 지표([RuleSizeTest](../../../tests/unit/test_metrics.py#RuleSizeTest), [RecordLinesTest](../../../tests/unit/test_metrics.py#RecordLinesTest), [CheckTimeTest](../../../tests/unit/test_metrics.py#CheckTimeTest))와 출력([OutputTest](../../../tests/unit/test_metrics.py#OutputTest))을 본다.

## 3. 기록하는 곳

릴리스마다 [측정 기록](../Measurements.md)의 표에 한 줄을 더한다. 버전을 올리는 작업의 완료 조건에 넣는다. 재생 시나리오를 돌렸으면 그 요약도 같은 문서에 적는다.
