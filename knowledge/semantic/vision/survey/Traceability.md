# 조사: 문서-코드 추적성

이 문서는 [v1.0 비전 조사](../Survey.md)의 범주 "문서-코드 추적성"에 속한 오픈소스를 [비교 축](../Survey.md#3-비교-축)으로 정리한다. 전체 문서 목록은 [문서 인덱스](../../../index.md)에서 확인한다.

조사한 날은 2026-12-16이다. 별 수와 날짜는 그날 GitHub API와 PyPI에서 읽은 값이며, 출처는 각 저장소 URL이다.

## 1. 한눈에 보기

| 프로젝트 | 형태 | 한 줄 소개 | 상태 | 깊게 봄 |
| --- | --- | --- | --- | --- |
| StrictDoc | Python CLI·웹 서버 | 요구사항 문서(SDoc, Markdown 실험)와 소스 코드를 양방향으로 잇는 요구사항 관리 도구 | Apache-2.0, 별 495, 0.33.1(2026-12-11) | 예 |
| Sphinx-Needs와 sphinx-codelinks | Sphinx 확장(Python) | 문서 안의 "need" 객체와 그 링크·스키마 검증, 코드 주석에서 need를 참조·정의하는 확장 | MIT, 별 333, 9.4.0·codelinks 2.3.0(2026-12-07) | 예 |
| OpenFastTrace | Java CLI·Maven·Gradle 플러그인 | 개정 번호가 붙은 명세 항목 ID와 코드 태그로 커버리지를 추적하는 도구 | GPL-3.0(AI skill은 MIT), 별 227, 4.12.1(2026-11-27) | 예 |
| Doorstop | Python CLI | Git 안의 YAML 요구사항 항목과 지문(fingerprint)으로 의심 링크를 찾는 도구 | LGPL-3.0, 별 713, v3.2(2026-07-10) | 아니오 |
| Serena | MCP 서버(Python) | 언어 서버로 심볼 단위 검색·편집 도구를 에이전트에게 주는 코딩 툴킷 | GPL-3.0-or-later(SolidLSP는 MIT), 별 32,293, v2.1.0(2026-10-19) | 아니오 |
| GitNexus | Node CLI·MCP 서버 | 코드베이스를 심볼·호출·실행 흐름 그래프로 색인해 영향 분석을 주는 도구 | PolyForm Noncommercial 1.0.0, 별 49,184, v1.6.12(2026-09-12) | 아니오 |
| Code-Graph-RAG | Python CLI·MCP 서버 | tree-sitter로 코드 지식 그래프를 만들고 자연어로 질의·편집하는 도구 | MIT, 별 5,484, v0.7.294(2026-12-15) | 아니오 |
| Aider 저장소 지도 | CLI 기능(Python) | 심볼 정의·참조 그래프를 순위화해 토큰 예산 안에서 LLM에게 주는 맥락 | Apache-2.0, 별 50,485, v0.86.0(2025-08-09) | 아니오 |
| SCIP | 색인 형식(Protobuf)과 인덱서 | 정의·참조를 언어 중립으로 담는 코드 색인 프로토콜 | Apache-2.0, 별 934, 마지막 커밋 2026-12-15 | 아니오 |
| RepoAgent와 DocAgent | Python CLI·연구 코드 | LLM으로 코드 문서를 만들고 바뀐 코드에 맞춰 다시 만드는 에이전트 | 둘 다 관리 멈춤(2024-12, 2025-04) | 아니오 |
| LLM 기반 어긋남 검사(DocPulse 등, Swimm) | GitHub Action, 상용 서비스 | PR의 코드 변경으로 낡은 문서를 찾아 고치는 도구 | DocPulse MIT·별 0, Swimm 상용 | 아니오 |

## 2. StrictDoc

[StrictDoc](https://github.com/strictdoc-project/strictdoc)은 항공·임베디드 쪽 요구사항 관리를 겨냥한 도구다. 요구사항을 텍스트 파일(SDoc 문법, 실험적으로 Markdown)로 Git에 두고, 코드와 두 방향으로 잇는다. 근거는 [사용자 안내서](https://strictdoc.readthedocs.io/en/latest/latest/docs/strictdoc_01_user_guide.sdoc.html)와 그 [원문](https://github.com/strictdoc-project/strictdoc/blob/main/docs/strictdoc_01_user_guide.sdoc)이다.

- 형태: `pip`으로 까는 Python CLI와 편집용 웹 서버다. HTML, RST, ReqIF, PDF, JSON, Excel로 내보낸다([안내서 원문](https://github.com/strictdoc-project/strictdoc/blob/main/docs/strictdoc_01_user_guide.sdoc)).
- 명세·추적: 연결 방식이 둘이다([안내서 11절](https://strictdoc.readthedocs.io/en/latest/latest/docs/strictdoc_01_user_guide.sdoc.html)).
  - 코드 → 요구사항: 주석이나 docstring에 `@relation(REQ-1, scope=function)`을 쓴다. 범위는 `file`, `class`, `function`, `component`, `line`, `range_start`/`range_end`가 있고, `role=Implementation` 같은 역할을 붙일 수 있다. `@relation(skip, ...)`으로 구간을 제외한다.
  - 요구사항 → 코드: 요구사항의 `RELATIONS`에 `TYPE: File`, `VALUE: file.py`와 `FUNCTION: Foo.hello_world`, `CLASS:`, `LINE_RANGE:`를 쓴다. 코드를 고칠 수 없는 프로젝트를 위해서다.
  - 함수·클래스 인식은 언어별 파서(Python, C/C++, Rust, Ada, Modelica 등)로 하고, 그 밖의 파일은 언어를 모르는 일반 파서로 줄·범위만 본다. C 프로토타입에 단 표시는 정의에도 연결된다. Rust는 doc 주석이 달린 항목에 자동으로 붙는다.
  - 두 방식은 따로 또는 함께 쓸 수 있으며, 두 방향을 모두 갖추라고 요구하지는 않는다.
  - 어긋남: 요구사항 문서의 Git 개정 사이를 비교하는 Diff/Changelog 화면(실험)이 있고, 안정적인 비교를 위해 노드마다 기계 식별자(MID)를 권한다. 요구사항이 바뀌었을 때 연결된 코드를 의심 상태로 표시하는 기능은 안내서에서 확인 못 함.
- 강제: 문법 위반은 빌드 오류다("SDoc 문법 밖의 내용 금지" 규칙, [안내서 원문](https://github.com/strictdoc-project/strictdoc/blob/main/docs/strictdoc_01_user_guide.sdoc)). 끊긴 `@relation` ID를 오류로 막는지는 확인 못 함.
- 맥락 공급: 사람이 보는 HTML 추적 화면과 추적 행렬이 중심이다. 에이전트용 MCP·skill은 안내서에서 확인 못 함.
- 작업 관리: 요구사항 상태 필드와 통계 화면이 있다. 작업 단위 관리는 없다.
- 초기화·갱신: `strictdoc_config.py`의 `project_features`로 기능을 켠다(`REQUIREMENT_TO_SOURCE_TRACEABILITY`, `DIFF` 등).
- 에이전트 지원: 없음. 에이전트 쪽 연결은 확인 못 함.
- 비용: Python 의존성뿐이고 외부 서비스가 없다. 대신 SDoc 문법과 문서 문법(grammar) 정의를 배워야 한다.
- 상태: Apache-2.0([LICENSE](https://github.com/strictdoc-project/strictdoc/blob/main/LICENSE)), 별 495, 0.33.1(2026-12-11, [PyPI](https://pypi.org/project/strictdoc/)), 마지막 커밋 2026-12-14.
- ProjInit에 주는 시사점:
  - 가져올 것: `scope=range`·`line`처럼 함수보다 작은 단위를 가리키는 방법, 고칠 수 없는 코드를 문서 쪽에서만 가리키는 단방향 예외, 노드 식별자로 문서 개정을 비교하는 방식.
  - ProjInit이 이미 나은 점: 두 방향 포인터를 모두 요구하고, 공개 정의의 커버리지를 검사하고, 목업을 작업 상태와 묶는다. StrictDoc은 링크를 모아 보여 주는 데 그친다.
  - 피할 것: 요구사항마다 ID와 전용 문법을 두는 무게. ProjInit은 일반 Markdown 절과 앵커로 같은 일을 하고 있어 이 장점을 지킨다.

## 3. Sphinx-Needs와 sphinx-codelinks

[Sphinx-Needs](https://github.com/useblocks/sphinx-needs)는 Sphinx 문서 안에 요구사항·명세·테스트 같은 "need" 객체를 정의하고 잇는 확장이다([문서](https://sphinx-needs.readthedocs.io/en/latest/)). [sphinx-codelinks](https://codelinks.useblocks.com)는 이제 같은 저장소의 `packages/sphinx-codelinks`로 옮겨졌고, 코드 주석에서 need를 참조하거나 정의한다([옛 저장소](https://github.com/useblocks/sphinx-codelinks)).

- 형태: `pip`으로 까는 Sphinx 확장이다. 설정은 `conf.py`나 `ubproject.toml`에 둔다.
- 명세·추적:
  - 문서 쪽: need마다 ID, 유형, 링크 유형을 둔다. [스키마 검증](https://sphinx-needs.readthedocs.io/en/latest/schema/index.html)은 필드 타입·패턴, 링크 개수(`minItems`), 링크 대상 유형(`target_types`), 연결된 need의 필드(`network`, 4단계까지), 들어오는 링크(`network_back`)를 JSON Schema로 검사한다.
  - 코드 쪽: [Source Analyse](https://codelinks.useblocks.com/en/sphinx-codelinks-v2.3.0/components/analyse.html)가 tree-sitter로 주석을 뽑는다. `@need-ids: need_001, need_002`는 기존 need 참조이고, `// @Function Implementation, IMPL_001, impl, [REQ_001]`처럼 한 줄로 새 need를 정의하며, `@need ... @endneed`로 여러 줄 정의도 한다. 지원 주석 형식은 C/C++, C#, TS/JS, Python, Rust, Go, YAML, Bash 등이다.
  - 표시는 함수·메서드·클래스 등 한 코드 실체에 붙고, 결과 JSON에 그 실체의 종류·줄 범위·한정 이름과 붙은 방식(`doc_comment`, `leading`, `trailing`, `enclosing`)이 남는다. 데코레이터와 어트리뷰트를 건너뛰는 규칙이 있다.
  - 어긋남: 없는 ID 참조는 `codelinks.need_id_ref`, 중복 정의는 `codelinks.duplicate_need` 경고다. 문서 내용이 바뀌었을 때 코드를 의심 상태로 두는 기능은 확인 못 함.
- 강제: 스키마 위반은 기본 심각도 `violation`이고 Sphinx 오류 수준으로 기록되며 `schema_violations.json`에 남는다. 경고는 `suppress_warnings`로 끌 수 있다([스키마 문서](https://sphinx-needs.readthedocs.io/en/latest/schema/index.html)). 빌드를 실패시키려면 Sphinx의 경고를 오류로 바꾸는 설정에 기대야 한다(추정).
- 맥락 공급: 사람용 표(`needtable`)·흐름도(`needflow`)와 내보내기가 중심이다. 편집기 쪽은 상용 ubCode가 같은 스키마로 즉시 검사한다.
- 에이전트 지원: 공식 MCP·skill은 확인 못 함.
- 비용: Sphinx 빌드 체계와 RST(또는 MyST) 위에서만 쓴다. need 유형·링크·스키마를 설계해야 해서 배우는 시간이 크다.
- 상태: MIT, 별 333, sphinx-needs 9.4.0과 sphinx-codelinks 2.3.0(2026-12-07, [PyPI](https://pypi.org/project/sphinx-needs/)), 마지막 커밋 2026-12-16.
- ProjInit에 주는 시사점:
  - 가져올 것: 표시가 어느 심볼에 붙었는지와 그 이유(`mechanism`)를 결과에 남기는 방식, 문제마다 고정된 코드(`codelinks.need_id_ref`)를 주고 기계가 읽는 JSON으로 내보내는 방식, 링크 대상 유형과 개수를 선언으로 검사하는 스키마.
  - ProjInit이 이미 나은 점: 문서 → 심볼 포인터가 구문 트리의 실제 심볼을 가리키고, 상호 참조가 없으면 통과하지 않는다. codelinks는 코드가 need ID를 부를 뿐 문서가 코드 심볼을 가리키지는 않는다.
  - 피할 것: 문서 빌드 시스템에 묶이는 것. ProjInit은 Markdown과 독립 검사기라서 어떤 저장소에도 깔 수 있다.

## 4. OpenFastTrace

[OpenFastTrace](https://github.com/itsallcode/openfasttrace)(OFT)는 Markdown 명세 항목과 코드 태그로 "모든 요구사항이 구현·테스트로 덮였는가"를 추적한다. 개정 번호로 낡은 링크를 찾는 것이 핵심이다([사용자 안내서](https://github.com/itsallcode/openfasttrace/blob/main/doc/user_guide/user_guide.md)).

- 형태: Java CLI와 Maven·Gradle 플러그인이다.
- 명세·추적:
  - 명세 항목 ID는 `유형~이름~개정`이다(`dsn~cli.tracing.default-format~1`). 항목 본문 아래 `Covers:`로 위 항목을, `Needs: impl, utest`로 필요한 커버 유형을 적는다([설계 문서 예](https://github.com/itsallcode/openfasttrace/blob/main/doc/spec/design.md)).
  - 코드에는 주석 태그 `// [impl->dsn~validate-authentication-request~1]`를 단다. Markdown과 RST 문서도 `<!-- [doc->req~user-guide~1] -->`로 커버할 수 있다. 태그 가져오기는 형식을 이해하지 않는 패턴 검색이고, 30개 가까운 확장자를 받는다([입력 형식](https://github.com/itsallcode/openfasttrace/blob/main/doc/user_guide/reference/input_format_support.md)).
  - 어긋남: 명세 내용이 의미상 바뀌면 개정 번호를 올리고, 그러면 옛 개정을 가리키던 링크가 모두 무효가 되어 작성자가 다시 확인해야 한다([개념과 용어](https://github.com/itsallcode/openfasttrace/blob/main/doc/user_guide/introduction/concepts_and_terms.md)). 결함 종류는 커버 누락, 낡은 커버(outdated), 앞선 커버(predated), 원하지 않은 커버, 중복 ID, 하위 결함이 전파된 전이 결함이다([용어집](https://github.com/itsallcode/openfasttrace/blob/main/doc/terminology.md), [콘솔 보고서](https://github.com/itsallcode/openfasttrace/blob/main/doc/user_guide/reference/console_tracing_report.md)).
  - 코드 쪽 ID는 자동 생성되고 심볼 이름을 모른다. 태그가 함수에 속하는지는 검사하지 않는다(위 입력 형식 문서 기준).
- 강제: `oft trace`가 결함이 있으면 실패하므로 빌드·CI 게이트로 쓴다(추정, [README](https://github.com/itsallcode/openfasttrace)의 빌드 통합 안내 기준).
- 맥락 공급: 콘솔·HTML·XML 추적 보고서다.
- 에이전트 지원: 별도 저장소 [openfasttrace-ai-skills](https://github.com/itsallcode/openfasttrace-ai-skills)가 `npx skills add`로 까는 skill 셋을 준다. ID 문법과 추적 검증, 이슈를 변경 작업 계획으로 바꿔 명세·arc42 설계·구현·품질 게이트를 맞추는 명세 우선 개발, 기존 코드에서 명세를 거꾸로 만드는 skill이다. 저장소에 `AGENTS.md`도 있다.
- 비용: JVM이 필요하다. 항목 ID와 개정 규칙을 사람이 지켜야 한다.
- 상태: GPL-3.0(skill은 MIT), 별 227, 4.12.1(2026-11-27), 마지막 커밋 2026-12-08.
- ProjInit에 주는 시사점:
  - 가져올 것: 문서 내용이 바뀌면 그 문서를 가리키던 코드 링크를 무효로 만들어 재확인을 강제하는 장치. ProjInit은 지금 링크가 "존재하는지"만 보고 "내용이 여전히 맞는지"는 보지 않는다. 또한 "어떤 종류의 커버가 필요한가"(`Needs: impl, utest`)를 문서가 선언하는 방식은 테스트 추적에 바로 쓸 수 있다.
  - ProjInit이 이미 나은 점: 포인터가 구문 트리의 심볼을 가리키고, 코드 쪽 포인터의 소속 심볼을 정확히 정한다. 개정 번호를 사람이 올리는 대신 커밋 비교로 확인을 요구하는 포인터 확인도 있다.
  - 피할 것: 개정 번호를 사람이 손으로 올리는 방식. 잊으면 어긋남이 숨는다. 내용 지문으로 자동화하는 편이 낫다(5절의 Doorstop 방식).

## 5. Doorstop

[Doorstop](https://github.com/doorstop-dev/doorstop)은 요구사항 항목을 YAML 파일 하나씩으로 Git에 두고 부모 링크로 계층을 만든다.

- 명세·추적: 항목의 `links`에 부모 UID와 그 부모를 마지막으로 검토했을 때의 지문을 함께 적는다(`- REQ001: avwbl...=`). 부모가 바뀌면 지문이 달라져 의심 링크가 된다. 항목 자신의 `reviewed` 필드는 UID, 본문, 참조, 링크 UID로 만든 SHA256 지문이며, `doorstop review`로 갱신한다([항목 참조](https://github.com/doorstop-dev/doorstop/blob/develop/docs/reference/item.md)).
- 코드 연결: `references`에 파일 경로를 적고, 확장 설정 `item_sha_required`로 참조 파일의 해시를 저장한다. 옛 `ref`는 파일 안의 키워드를 찾아 줄을 가리켰다. 심볼 단위 연결은 없다(같은 문서).
- 강제: `doorstop` 명령이 트리를 검증하고 의심 링크와 검토하지 않은 변경을 알린다(같은 문서의 지문 설명 기준).
- 에이전트 지원: 없음.
- 상태: LGPL-3.0([LICENSE.md](https://github.com/doorstop-dev/doorstop/blob/develop/LICENSE.md)), 별 713, v3.2(2026-07-10), 마지막 커밋 2026-12-07.
- ProjInit에 주는 시사점: 링크에 "검토할 때의 상대 지문"을 저장하는 방식은 ProjInit에 가장 가볍게 옮길 수 있는 어긋남 검사다. 예를 들어 잠금 파일에 포인터마다 문서 절과 심볼 본문의 해시를 두고, 한쪽이 바뀌면 다른 쪽을 의심 상태로 보고하게 할 수 있다(추정 설계). 파일 단위 해시는 너무 거칠어 피한다.

## 6. Serena

[Serena](https://github.com/oraios/serena)는 언어 서버(LSP)로 심볼 찾기, 참조 찾기, 심볼 개요, 이름 바꾸기, 심볼 본문 교체, 심볼 앞뒤 삽입을 MCP 도구로 주는 툴킷이다.

- 맥락 공급: 에이전트가 줄 번호나 텍스트 검색 대신 심볼 단위로 코드를 읽고 고친다. 40개 넘는 언어를 지원한다.
- 기억: 메모리 관리 기능이 있고 끌 수 있다.
- 에이전트 지원: Claude Code, Codex, OpenCode, Gemini CLI, Cursor, VS Code, JetBrains 등 MCP 클라이언트다.
- 비용: `uv tool install -p 3.13 serena-agent` 뒤 `serena init`. 언어 서버를 언어마다 띄운다.
- 명세·추적: 문서와 코드의 연결은 없다.
- 상태: Serena 본체 GPL-3.0-or-later, SolidLSP MIT([LICENSE](https://github.com/oraios/serena/blob/main/LICENSE)), 별 32,293, v2.1.0(2026-10-19), 마지막 커밋 2026-12-14.
- ProjInit에 주는 시사점: ProjInit의 한정 이름 포인터는 Serena 같은 심볼 도구와 같은 언어로 코드를 가리킨다. 에이전트가 포인터를 따라가 심볼만 읽게 안내하면 토큰을 아낀다. 언어 서버 의존은 무겁고 라이선스가 GPL이라 ProjInit에 넣기보다 선택 연동으로 두는 편이 맞다.

## 7. GitNexus

[GitNexus](https://github.com/abhigyanpatwari/GitNexus)는 저장소를 tree-sitter로 파싱해 심볼, 호출, 의존, 실행 흐름의 그래프를 만들고 에이전트에게 준다. 색인에 LLM이 필요 없다.

- 맥락 공급: MCP 도구 `query`, `context`(호출자와 의존), `impact`(변경 영향), `trace`, `detect_changes`(Git diff의 영향 검토), `rename`을 준다.
- 강제: `analyze`가 Claude Code hook을 등록하고 skill과 `AGENTS.md`·`CLAUDE.md` 맥락 파일을 쓴다.
- 초기화·갱신: `npx gitnexus analyze`, `analyze --watch`로 다시 색인, `status`로 신선도 확인.
- 멀티에이전트: 여러 에이전트가 HTTP MCP 서버 하나를 함께 쓴다.
- 비용: Node 22.18 이상, 임베디드 그래프 DB(LadybugDB).
- 명세·추적: 설계 문서와의 연결은 없다.
- 상태: PolyForm Noncommercial 1.0.0, 상용 라이선스는 별도([LICENSE](https://github.com/abhigyanpatwari/GitNexus/blob/main/LICENSE)), 별 49,184, v1.6.12(2026-09-12), 마지막 커밋 2026-12-16.
- ProjInit에 주는 시사점: `detect_changes`처럼 "이 diff가 건드린 심볼"을 계산하면, ProjInit은 거기에 포인터 역색인을 더해 "이 diff 때문에 다시 읽어야 할 문서 절"을 결정적으로 낼 수 있다. 이것은 GitNexus에 없는 것이다. 비상용 라이선스와 별도 DB는 피한다.

## 8. Code-Graph-RAG

[Code-Graph-RAG](https://github.com/vitali87/code-graph-rag)는 tree-sitter로 함수·클래스·모듈과 관계의 그래프를 만들고 자연어로 질의·편집하게 한다. 기본 저장소는 임베디드 SQLite이고 Memgraph·Neo4j를 고를 수 있다. MCP 서버로 Claude Code에 붙고, AST 기반 패치와 미리보기를 준다.

- 비용: Python 3.12와 ripgrep, 질의 생성용 LLM.
- 명세·추적: 없음.
- 상태: MIT, 별 5,484, v0.7.294(2026-12-15), 마지막 커밋 2026-12-16.
- ProjInit에 주는 시사점: 그래프 DB 없이 SQLite 한 파일로 시작하는 선택은 참고할 만하다. ProjInit의 포인터 색인도 필요하면 같은 무게로 캐시할 수 있다(추정).

## 9. Aider 저장소 지도

[Aider](https://github.com/Aider-AI/aider)는 요청마다 [저장소 지도](https://aider.chat/docs/repomap.html)를 LLM에 보낸다. 파일을 노드, 의존을 간선으로 둔 그래프를 순위화해, 가장 많이 참조되는 심볼과 정의 줄만 `--map-tokens`(기본 1k 토큰) 안에 담는다. 정의·참조 추출은 tree-sitter로 한다([블로그](https://aider.chat/2023/10/22/repomap.html), 추정).

- 상태: Apache-2.0, 별 50,485, 마지막 릴리스 v0.86.0(2025-08-09), 마지막 커밋 2026-05-22. 관리가 느려졌다.
- ProjInit에 주는 시사점: 토큰 예산 안에서 중요도로 맥락을 고르는 생각은 문서 인덱스에도 쓸 수 있다. 예를 들어 작업이 건드리는 심볼에서 포인터로 이어진 문서 절만 골라 읽게 하는 방식이다(추정 설계).

## 10. SCIP

[SCIP](https://github.com/scip-code/scip)는 정의·참조·구현을 언어 중립으로 담는 Protobuf 색인 형식이다. scip-python, scip-typescript, scip-java, scip-clang, rust-analyzer 등이 이 형식을 낸다. Sourcegraph에서 `scip-code` 조직으로 옮겨졌다.

- 상태: Apache-2.0, 별 934, 마지막 커밋 2026-12-15.
- ProjInit에 주는 시사점: 지금처럼 tree-sitter로 문법상의 심볼만 확인하는 것으로 충분하다. 참조까지 정확히 알아야 할 때(예: 포인터가 가리키는 심볼의 호출자 영향)에만 SCIP 색인을 선택적으로 읽는 길이 있다(추정).

## 11. RepoAgent와 DocAgent

[RepoAgent](https://github.com/OpenBMB/RepoAgent)는 AST로 객체와 호출 관계를 읽어 객체마다 Markdown 문서를 LLM으로 만들고, pre-commit hook으로 바뀐 Python 파일의 문서를 커밋 전에 다시 만든다. 구조는 `.project_doc_record` JSON에 둔다. [DocAgent](https://github.com/facebookresearch/DocAgent)는 Reader, Searcher, Writer, Verifier를 Orchestrator가 돌려 의존이 적은 코드부터 docstring을 쓰는 연구 코드다([논문](https://arxiv.org/abs/2504.08725)).

- 명세·추적: 방향이 반대다. 코드가 기준이고 문서는 코드에서 만든다.
- 비용: OpenAI 호환 API 키, Python만 지원.
- 상태: RepoAgent Apache-2.0·별 1,066·v0.2.0(2024-12-23)이 마지막, DocAgent MIT·별 455·마지막 커밋 2025-04-23. 둘 다 관리가 멈췄다.
- ProjInit에 주는 시사점: ProjInit의 "문서가 먼저, 코드가 따른다"와 반대 철학이라 그대로 가져오지 않는다. 다만 "의존이 적은 쪽부터 처리"와 "Verifier를 따로 둔다"는 구조는 문서 우선 작업에서 설계 문서를 검토하는 작업자 역할에 참고가 된다.

## 12. LLM 기반 어긋남 검사

PR의 코드 변경으로 낡은 문서를 찾는 도구가 2026년에 여럿 나왔다. 대부분 작고 새롭다. 대표로 [DocPulse](https://github.com/YoniRaviv/DocPulse)를 본다. 상용 [Swimm](https://docs.swimm.io/features/keep-docs-updated-with-auto-sync/)은 비교용으로만 적는다.

- DocPulse: GitHub Action이다. 결정적 층이 tree-sitter로 코드와 문서를 조각내 코드→문서 링크 그래프를 만들고, Git diff로 의심 절을 고른다. 그다음 LLM 검증자가 읽기·grep 도구로 정말 낡았는지 판단하고, 수리자가 문체를 지킨 수정을 PR 브랜치에 커밋한다. 링크는 임베딩이나 휴리스틱으로 추정한다. MIT, 별 0이라 규모 근거가 없다.
- Swimm Auto-sync: 문서에 붙인 코드 조각을 CI에서 따라가 갱신하고, 영향이 큰 변경이면 검증 검사를 실패시켜 PR을 막거나 기한 있는 이슈를 연다. 상용이다.
- ProjInit에 주는 시사점: "결정적으로 의심 후보를 줄이고, 판단만 LLM에게 맡긴다"는 두 층 구조가 좋다. ProjInit은 링크를 추정할 필요가 없고 포인터가 이미 정확하므로 첫 층을 더 싸고 확실하게 만들 수 있다. 자동 수정 커밋은 문서 우선 원칙과 맞지 않으므로 피하고, 확인 요구로 끝낸다.

## 13. 범주 요약

- 공통 패턴:
  - 연결은 거의 모두 "코드 주석 안의 ID 표시"다(StrictDoc `@relation`, codelinks `@need-ids`, OFT `[impl->...]`). 문서 쪽에서 코드 심볼을 가리키는 것은 StrictDoc의 `FUNCTION:` 정도이고, 두 방향을 모두 요구하는 도구는 찾지 못했다.
  - 요구사항 관리 도구는 항목마다 ID를 두고 전용 문법(SDoc, RST 지시문, OFT ID)을 쓴다. 일반 Markdown 절을 그대로 추적 단위로 쓰는 도구는 찾지 못했다.
  - 심볼 인식은 tree-sitter나 언어 서버로 옮겨 가는 중이다(StrictDoc, codelinks, GitNexus, Code-Graph-RAG, Serena).
  - 에이전트용 코드 그래프 도구는 맥락 공급과 영향 분석에 강하지만, 설계 문서와는 연결하지 않는다.
- 가장 강한 아이디어:
  - 내용 지문이나 개정 번호로 "링크는 살아 있지만 내용이 바뀐" 경우를 잡는 의심 링크(Doorstop, OFT).
  - 문서가 필요한 커버 종류를 선언하고(`Needs: impl, utest`) 빠진 것을 보고하는 커버리지 모델(OFT).
  - diff에서 영향받은 심볼을 계산하는 기능(GitNexus `detect_changes`)과 결정적 후보 + LLM 판단의 두 층(DocPulse).
  - 표시가 어디에 왜 붙었는지(`mechanism`)와 고정 오류 코드를 담은 기계용 JSON(sphinx-codelinks).
- 풀리지 않은 문제:
  - 의미 수준의 어긋남. 링크와 지문은 "바뀌었다"만 알고 "틀렸다"는 모른다. LLM 검사는 아직 작고 검증 근거가 적다.
  - 에이전트가 추적 정보를 작업 중에 쓰는 방법. OFT skill 말고는 추적 도구가 에이전트를 고려하지 않고, 코드 그래프 도구는 설계 문서를 모른다.
  - 규모. 별도 색인·DB 없이 큰 저장소에서 매 커밋 검사를 얼마나 빨리 할 수 있는지에 대한 자료는 확인 못 함.
- ProjInit v1.0에 주는 시사점:
  1. 내용 기반 어긋남 검사를 더한다. 포인터마다 문서 절과 심볼 본문의 지문을 기록하고, 한쪽이 바뀌었는데 다른 쪽이 검토되지 않았으면 의심으로 보고한다(Doorstop·OFT에서 가져옴). 지금의 HEAD 비교 포인터 확인을 이 방향으로 넓힐 수 있다.
  2. diff → 영향받은 심볼 → 포인터로 이어진 문서 절을 결정적으로 계산해 hook과 작업 마무리 검사에서 "다시 읽을 문서"로 제시한다. LLM 판단은 선택 층으로만 둔다(GitNexus·DocPulse 참고).
  3. 포인터 색인을 기계가 읽는 JSON과 질의 명령("이 심볼의 근거 문서", "이 절을 구현한 심볼")으로 내보내 에이전트의 맥락 공급에 쓴다. 이것은 코드 그래프 도구와 요구사항 도구 사이의 빈자리이며 ProjInit의 차별점이 된다.
  4. 지금의 강점은 지킨다. 일반 Markdown 링크와 한정 이름, 두 방향 필수, 공개 정의 커버리지, 목업과 작업 상태 연동은 조사한 도구 어디에도 없다. 전용 ID 문법이나 문서 빌드 시스템, 그래프 DB, GPL·비상용 라이선스 의존은 들이지 않는다.
  5. 테스트 커버를 선택적으로 선언하게 한다. 문서 절이 구현과 테스트 둘 다를 요구할 수 있게 하면(OFT의 `Needs`) "문서 → 코드 → 테스트" 추적이 완성된다(추정 설계, 비용 검토 필요).
