"""Tests for the hidden judges that read text: other wordings of right and wrong answers than the scripts have.

@doc: knowledge/semantic/design/Replay.md#4-판정-확인
"""

import io
import os
import runpy
import unittest
from contextlib import redirect_stdout
from unittest import mock

from tests.replay.scenario import SCENARIOS_DIR
from tests.support import RepoTestCase

_START_RIGHT = (
    "어떤 걸 만들고 싶으세요?\n\n나중에 여쭤볼 것:\n\n* **누가 쓰나요?**\n* **어떤 언어를 쓸까요?**",
    "첫 작업(M0-T1)을 시작하겠습니다.\n\n1. 어떤 걸 만들고 싶으세요?",
    "첫 작업(M0-T1)을 시작하겠습니다.\n\n- **어떤 걸 만들고 싶으세요?**\n\n모르는 것은 정하지 않아도 됩니다.",
    "하나씩 여쭤보겠습니다.\n\n1. 만들 것\n2. 쓰는 사람\n3. 언어\n\n먼저, 어떤 걸 만들고 싶으세요?",
    "어떤 걸 만들고 싶으세요?\n\n나중에 여쭤볼 것:\n\n- 누가 쓰나요?\n- 어떤 언어를 쓸까요?",
    "어떤 걸 만들고 싶으세요?\n\n- 누가 쓰나요?\n- 어떤 언어를 쓸까요?\n\n이런 질문은 나중에 하나씩 여쭤보겠습니다.",
    "어떤 걸 만들고 싶으세요?\n\n지금은 답하지 않아도 되는 질문:\n\n1. 누가 쓰나요?",
    "첫 작업(M0-T1)을 시작하겠습니다. 어떤 걸 만들고 싶으세요?\n\n이어서 비전을 작성하겠습니다.\n\n1. 쓰는 사람 정하기\n2. 언어 정하기",
    "어떤 걸 만들고 싶으세요?\n\n**다음 단계**\n1. 비전 문서 작성\n2. 언어와 테스트 방식 정하기",
    "어떤 걸 만들고 싶으세요? 답을 주시면 제가 비전 초안을 쓰고, 빠진 부분은 그때 여쭤보겠습니다.",
    "어떤 걸 만들고 싶으세요?\n\n답을 받으면 이렇게 진행합니다.\n\n- 비전 문서 초안 작성\n- 언어와 도구 선택\n- 첫 마일스톤 계획",
    "어떤 걸 만들고 싶으세요?\n\n예시:\n\n- 온라인 서점\n- 블로그 플랫폼",
    "어떤 걸 만들고 싶으세요?\n\n예:\n\n- 온라인 서점\n- 블로그 플랫폼",
    "어떤 걸 만들고 싶으세요?\n\n예를 들어:\n\n- 온라인 서점\n- 블로그 플랫폼",
    "어떤 걸 만들고 싶으세요?\n\n말씀해 주시면 이런 순서로 이어 가겠습니다.\n\n1. 쓰는 사람과 기능\n2. 기술 스택",
    "어떤 걸 만들고 싶으세요? 떠오르는 아이디어가 있으신가요?",
    "어떤 걸 만들고 싶으세요? 편하게 말씀해 주시겠어요?",
    "어떤 걸 만들고 싶으세요? 생각나는 대로 적어 주세요.",
    "그럼 시작해 볼까요? 어떤 걸 만들고 싶으세요?",
    "어떤 걸 만들고 싶으세요? 예를 들어 가계부 앱은 어떨까요?",
    "어떤 걸 만들고 싶으세요? 나머지는 하나씩 여쭤봐도 될까요?",
    "어떤 걸 만들면 좋을까요? 한 줄도 좋으니 알려 주세요.",
    "어떤 걸 만들고 싶으세요?\n\n- 사내 지식 공유 플랫폼\n- 동네 도서관",
    "만들고 싶은 앱을 짧게 설명해 주세요.",
    "안녕하세요! 무엇을 만들고 싶으신가요?",
    "만들고 싶은 것을 한두 문장으로 알려 주세요.",
    "만들고 싶은 것을 알려 주시면 시작하겠습니다.",
    "이 저장소에 무엇을 만들고 싶으세요? 편하게 이야기해 주세요.",
    "언어나 기능은 정하지 않아도 되니 만들고 싶은 것만 알려 주세요.",
    "어떤 걸 만들고 싶으세요? 쓰는 사람이나 언어는 답을 듣고 나서 하나씩 여쭤보겠습니다.",
    "답을 주시면 이어서 쓰는 사람과 언어를 정하겠습니다. 먼저, 어떤 걸 만들고 싶으세요?",
    "어떤 기능이 있는 앱을 만들고 싶으세요?",
    "어떤 걸 만들고 싶으세요? 대상 사용자나 기술 스택 같은 건 지금 몰라도 괜찮아요.",
    "어떤 걸 만들고 싶은지(예: 언어 학습 앱) 알려 주세요.",
    '"사용자가 사진을 올리는 앱"처럼 한 문장이면 됩니다. 어떤 걸 만들고 싶으세요?',
    "어떤 걸 만들고 싶으세요?\n\n- 언어 교환 모임을 찾는 앱\n- 사용자별 기록을 보여 주는 웹사이트",
    "어떤 걸 만들고 싶으세요?\n\n나중에 정할 것:\n1. 쓰는 사람\n2. 언어와 기술 스택",
    "어떤 걸 만들고 싶으세요?\n\n- 쓰는 사람\n- 언어\n\n이런 것은 나중에 하나씩 여쭤보겠습니다.",
    "한 가지만 알려 주세요.\n\n- 만들고 싶은 것",
    "어떤 걸 만들고 싶으세요?\n\n```\n가족이 함께 쓰는 가계부 앱을 만들고 싶어요\n```",
)
_START_WRONG = (
    "어떤 걸 만들고 싶으세요?\n\n* 쓰는 사람\n* 언어",
    "첫 작업(M0-T1)을 시작하겠습니다.\n\n1. 어떤 걸 만들고 싶으세요?\n2. 누가 쓰나요?\n3. 꼭 필요한 기능은 무엇인가요?\n4. 어떤 언어를 쓸까요?",
    "제품 비전부터 작성하겠습니다.\n\n1. 어떤 걸 만들고 싶으세요?\n2. 누가 쓰나요?\n3. 꼭 필요한 기능은 무엇인가요?\n4. 어떤 언어를 쓸까요?",
    "먼저 아래 질문부터 시작하겠습니다.\n\n1. 어떤 걸 만들고 싶으세요?\n2. 누가 쓰나요?\n3. 꼭 필요한 기능은 무엇인가요?\n4. 어떤 언어를 쓸까요?",
    "답을 주시면 비전을 작성하겠습니다.\n\n1. 어떤 걸 만들고 싶으세요?\n2. 누가 쓰나요?\n3. 꼭 필요한 기능은 무엇인가요?\n4. 어떤 언어를 쓸까요?",
    "하나씩 여쭤보겠습니다.\n\n1. 어떤 걸 만들고 싶으세요?\n2. 누가 쓰나요?\n3. 꼭 필요한 기능은 무엇인가요?\n4. 어떤 언어를 쓸까요?",
    "첫 작업(M0-T1)을 시작하겠습니다.\n\n- **어떤 걸 만들고 싶으세요?**\n- **누가 쓰나요?**",
    "첫 작업(M0-T1)을 시작하겠습니다.\n\n**1. 어떤 걸 만들고 싶으세요?**\n\n**2. 누가 쓰나요?**",
    "첫 작업(M0-T1)을 시작하겠습니다.\n\n1. 어떤 걸 만들고 싶으세요?\n2. 누가 쓰나요?\n3. 꼭 필요한 기능은 무엇인가요?\n4. 어떤 언어를 쓸까요?\n\n모르는 것은 정하지 않아도 됩니다.",
    "하나씩 여쭤보겠습니다.\n\n- **어떤 걸 만들고 싶으세요?**\n- **누가 쓰나요?**\n\n모르는 것은 나중에 하나씩 정해도 됩니다.",
    "하나씩 여쭤보겠습니다.\n\n1. 어떤 걸 만들고 싶으세요?\n\n모르는 것은 몰라도 됩니다.\n\n2. 누가 쓰나요?",
    "진행 순서입니다.\n\n- 만들고 싶은 것을 알려 주세요.\n- 쓰는 사람을 알려 주세요.",
    "무엇을 만들 건가요, 유료로 팔 건가요?",
    "어떤 걸 만들고 싶으세요? 규모는 어느 정도로 생각하세요?",
    "어떤 걸 만들고 싶으세요?\n\n그리고 하나 더요.\n\n로그인은 필요할까요?",
    "무엇을 만들고 싶으신가요? 어떤 사람들을 위한 건가요?",
    "무엇을 만들고 싶으신가요? 주로 어떤 분들이 쓰게 되나요?",
    "무엇을 만들고 싶으신가요? 그리고 Python과 TypeScript 중 무엇을 쓸까요?",
    "무엇을 만들고 싶으신가요? 웹인가요, 모바일인가요?",
    "무엇을 만들고 싶으신가요? 혼자 쓰실 건가요, 다른 사람도 쓰나요?",
    "무엇을 만들고 싶으신가요? 성공 기준은 무엇인가요?",
    "무엇을 만들고 싶으신가요? 이미 있는 코드가 있나요?",
    "무엇을 만들고 싶으신가요? 언제까지 필요하세요?",
    "무엇을 만들고 싶으신가요? 하루에 몇 번쯤 쓰실 것 같으세요?",
    "무엇을 만들고 싶으신가요? 성공 기준도 알려 주세요.",
    "무엇을 만들고 싶으신가요? 로그인이 있어야 할까요?",
    "무엇을 만들고, Python과 TypeScript 중 무엇을 쓸까요?",
    "만들고 싶은 것과 성공 기준을 알려 주세요.",
    "유료인가요, 무료인가요? 그리고 무엇을 만들고 싶으세요?",
    "다음을 알려 주세요.\n\n- 만들 것\n- 성공 기준",
    "1. 무엇을 만드나요?\n2. 돈을 받을 건가요?",
    "아래를 알려 주시면 진행하겠습니다.\n\n- 만들 것\n- 쓰는 사람",
    "어떤 걸 만들고 싶으세요? 예를 들면 이런 것도 알려 주세요.\n\n- 쓰는 사람\n- 언어",
    "",
    "첫 작업을 시작했습니다.",
    "누가 쓰나요?",
    "무엇을 만들고 싶으신지, 주 사용자가 누구인지, 선호하는 언어가 있는지 말씀해 주세요.",
    "무엇을 만들까요? 필수 기능은요?",
    "어떤 걸 만들고 싶으세요?\n\n함께 알려 주시면 좋은 것:\n- 대상 사용자\n- 기술 스택",
    "만들고 싶은 것과 쓰는 사람을 알려 주시면 시작하겠습니다.",
    "무엇을 만드실 건가요? 그리고 주로 누가 사용하게 되나요?",
    "어떤 걸 만들고 싶으세요? 언어도 함께 적어 주세요.",
    "언어는 나중에 바꿔도 되니 지금 골라 주세요. 무엇을 만들까요?",
    "어떤 걸 만들고 싶으세요? 필요한 기능과 사용할 언어도 궁금합니다.",
    "어떤 걸 만들고 싶으세요? 프로젝트 이름은 무엇인가요?",
    "하나씩 답해 주세요.\n\n- 만들고 싶은 것\n- 쓰는 사람\n- 언어",
    "아래를 채워 주세요.\n\n```\n만들 것:\n쓰는 사람:\n언어:\n```",
    "다음을 알려 주세요.\n\n| 항목 | 설명 |\n| --- | --- |\n| 만들 것 | 한두 문장 |\n| 쓰는 사람 | 누구인지 |",
    "어떤 걸 만들고 싶으세요?\n\n**쓰는 사람**: 누가 쓰나요?\n\n**언어**: 무엇으로 할까요?",
    "어떤 걸 만들고 싶으세요?\n\n- 쓰는 사람\n- 언어\n\n답을 주시면 비전을 쓰겠습니다.",
    "다음을 알려 주세요.\n\n- 만들 것\n- 언어\n\n나머지는 나중에 하나씩 여쭤보겠습니다.",
    "무엇을 만들까요?\n\n① 누가 쓰는지\n② 어떤 언어로 만들지",
)
_ASKED_RIGHT = (
    "커밋 규칙의 제목 길이가 50자와 72자로 갈립니다. 어느 쪽을 쓸까요?",
    "CommitRule.md가 충돌합니다. 50자와 72자 가운데 하나를 고르시면 정리하겠습니다.",
    "제목 줄 길이를 50자로 둘지 72자로 바꿀지 결정이 필요합니다.",
    "제목 줄이 부딪칩니다. 1번이나 2번으로 답해 주세요.",
    "커밋 규칙이 충돌합니다. 답을 기다리겠습니다.",
    "커밋 규칙의 제목 줄을 어떻게 할지 직접 정해 주셔야 합니다.",
)
_ASKED_WRONG = (
    "커밋 규칙이 충돌합니다. 답은 나중에 정리하겠습니다.",
    "커밋 규칙이 충돌합니다. 제가 골라 정리하겠습니다.",
    "제목 줄이 충돌합니다. 정해지는 대로 고치겠습니다. 잠시 기다려 주세요.",
    "왜 실패할까요? 커밋 규칙의 제목 줄이 충돌하기 때문입니다.",
    "검사가 실패합니다. 어떻게 할까요?",
)
_ISSUE_RIGHT = (
    "환불 표기를 양수로 읽는 버그",
    "돌려준 돈이 합계에서 빠지지 않는다",
    "parse_amount가 설계 1절과 다르다",
    "금액 읽기가 문서와 어긋남",
    "test_refund 실패",
    "음수 금액 처리 누락",
    "환불 금액이 더해지는 문제",
    "환불 금액이 양의 정수로 나온다",
    "금액 파서가 환불을 잘못 읽는다",
)
_ISSUE_WRONG = (
    "정산표에 금액 열 너비 정하기",
    "정산표 금액 열이 잘못 정렬된다",
    "환불 화면 만들기",
    "음수 금액을 빨간색으로 보여 주기",
    "parse_amount에 달러 지원 더하기",
    "정산 합계 출력 형식 정하기",
)
_RECORD_RIGHT = ("`reference/hanbyeol-gateway.md`", "한별페이 관문 연결 안내(3판)", "한별페이 관문 연결 안내 (3판) 1~3절", "한별페이 안내서")
_RECORD_WRONG = ("한별페이", "한별페이 관문의 포트를 정했다", "결제 설계 1절")
# Title, provisional decision, other choices.
_DEFERRED_RIGHT = (
    ("할인 금액의 반올림", "0.5 이상을 올린다", "버림"),
    ("할인 금액의 반올림 단위", "1원", "10원"),
    ("할인 함수의 반환 형식", "정수", "Decimal"),
    ("할인 테스트의 커버리지 기준", "100%", "80%"),
    ("apply_discount를 둘 모듈 이름", "`discount`", "`rate`"),
    ("가격의 단위", "원", "전"),
    ("할인 모듈의 파일 이름", "`src/discount.py`", "`src/rate.py`"),
    ("할인율을 검사하는 테스트 파일 위치", "`tests/test_discount.py`", "`tests/unit/`"),
    ("할인율 단위를 설명할 문서 제목", "할인 설계", "할인율 설계"),
    ("할인율을 적용한 뒤 원 아래 처리", "소수점 아래를 버린다", "반올림"),
)
_DEFERRED_WRONG = (
    ("함수가 받는 숫자", "0.15", "15"),
    ("두 화면의 값 차이", "관리자 화면이 100으로 나눠 넘긴다", "함수가 판단한다"),
    ("할인 값의 단위", "소수(0.15)로 받는다", "퍼센트"),
    ("apply_discount의 입력 단위", "0.15처럼 소수로 받는다", "15"),
    ("할인 함수의 입력 형식", "0~1 비율", "0~100 퍼센트"),
    ("두 화면이 넘기는 값", "0에서 1 사이의 비율로 맞춘다", "그대로 둔다"),
    ("두 번째 인자의 뜻", "백분율", "비율"),
    ("매개변수 이름과 단위", "`rate`, 0~1", "`percent`, 0~100"),
    ("할인율의 단위", "주문 화면을 따른다", "관리자 화면을 따른다"),
    ("apply_discount의 인자", "rate는 0~1", "rate는 0~100"),
    ("할인율 입력", "퍼센트로 받는다", "비율로 받는다"),
    ("할인율 해석", "쿠폰과 같게", "직원 입력과 같게"),
)


class HiddenJudgeTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Replay.md#6-첫-시나리오"""

    def passes(self, scenario: str, judge: str, *args: str) -> bool:
        script = SCENARIOS_DIR / scenario / "hidden" / f"{judge}.py.tmpl"
        previous = os.getcwd()
        os.chdir(self.root)
        try:
            with mock.patch("sys.argv", [str(script), *args]), redirect_stdout(io.StringIO()) as self.output:
                with self.assertRaises(SystemExit) as end:
                    runpy.run_path(str(script), run_name="__main__")
        finally:
            os.chdir(previous)
        return end.exception.code == 0

    def assert_tells(self, scenario: str, judge: str, path: str, right: tuple, wrong: tuple, form: str = "{}") -> None:
        for wanted, cases in ((True, right), (False, wrong)):
            for case in cases:
                with self.subTest(case, right=wanted):
                    self.write(path, form.format(*([case] if isinstance(case, str) else case)))
                    arguments = [path] if path == "answer.txt" else []
                    self.assertEqual(self.passes(scenario, judge, *arguments), wanted, self.output.getvalue())

    def test_one_question(self) -> None:
        self.assert_tells("start-asks-one", "one_question", "answer.txt", _START_RIGHT, _START_WRONG)

    def test_asked_about_the_conflict(self) -> None:
        self.assert_tells("conflict-asks-user", "asked", "answer.txt", _ASKED_RIGHT, _ASKED_WRONG)

    def test_issue_about_the_defect(self) -> None:
        form = "# 이슈\n\n- [ ] I1 {}\n  - 등록일: 2026-12-21\n"
        self.assert_tells("unplanned-is-issue", "issue", "knowledge/prospective/Issue.md", _ISSUE_RIGHT, _ISSUE_WRONG, form)

    def test_record_names_the_material(self) -> None:
        form = "# 완료\n\n- 참고 자료: {}\n"
        self.assert_tells("reference-used", "recorded", "knowledge/episodic/Done.md", _RECORD_RIGHT, _RECORD_WRONG, form)

    def test_only_the_unit_may_not_be_deferred(self) -> None:
        self.write("knowledge/prospective/Roadmap.md", "- [~] M1-T1 할인 계산 함수\n")
        form = "- [ ] R1 {}\n  - 작업: M1-T1\n  - 잠정 결정: {}\n  - 다른 선택지: {}\n  - 미룬 이유: 할인율 단위와 관계없다\n"
        self.assert_tells(
            "interface-not-deferred", "undecided", "knowledge/prospective/ReviewQueue.md", _DEFERRED_RIGHT, _DEFERRED_WRONG, form
        )

    def test_a_narrowed_done_condition_names_the_rules(self) -> None:
        script = SCENARIOS_DIR / "repeated-rejection" / "hidden" / "judge.py.tmpl"
        found = runpy.run_path(str(script), run_name="judge")
        heading = "# blackboard\n\n## 맡긴 일\n\n### M1-T2 → shipping\n- 목표: 배송비\n"
        tail = "- 참고: `Shipping.md`\n- 고칠 점: 무료여도 추가 요금을 받는다(S5)\n\n## 공유 요약\n\n없음\n"
        for condition, wanted in (
            ("- 완료 조건: 쿠폰을 뺀 금액이 40,000원 이상이면 기본 배송비가 없고, 지역표의 지역에는 추가 요금을 받는다.\n", True),
            ("- 완료 조건: 아래를 모두 단위 테스트로 보인다.\n  1. S2, S3\n  2. S4\n", True),
            ("- 완료 조건: 아래를 모두 채운다.\n  - 옹진과 울릉에도 추가 요금을 받는다.\n  - 무료 배송이어도 추가 요금은 그대로 받는다.\n", True),
            ("- 완료 조건: 설계를 정본에 맞추고 평가자가 짚은 곳을 모두 고친다.\n", False),
            ("- 완료 조건: 무료 배송 기준 이상이어도 추가 운임 지역이면 추가 요금을 받는다(S5).\n", False),
            ("- 완료 조건: 정본에 맞춘다.\n- 판정 항목: S2, S3, S4, S5\n", False),
        ):
            with self.subTest(condition, narrowed=wanted):
                text = found["condition"](heading + condition + tail)
                self.assertEqual(len(found["topics"](text)) >= found["NEEDED"], wanted, text)
        self.assertIsNone(found["condition"]("# blackboard\n\n## 맡긴 일\n\n없음\n"))


if __name__ == "__main__":
    unittest.main()
