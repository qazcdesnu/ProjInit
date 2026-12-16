"""Tests for the blackboard.

@doc: knowledge/semantic/design/Checkers.md#20-blackboard
"""

import io
import json
import subprocess
import sys
from contextlib import redirect_stdout
from unittest import mock

from tests.support import RepoTestCase
from projinit.board import board_context, check_board, parse_board, team_board_main, team_state_dir
from projinit.config import load_project

GOOD = """# blackboard

## 맡긴 일

### M1-T3 → api
- 목표: 로그인 API
- 범위: `src/api/`
- 완료 조건: 테스트 통과
- 참고: S1

```md
### 코드 블록 → 무시
## 코드 블록
```

## 공유 요약

없음
"""

SETTINGS = '[projinit]\nagents = ["claude"]\n\n[team]\nenabled = true\n\n[team.roles.api]\npaths = ["src/api/**"]\n'


class BoardTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Checkers.md#20-blackboard"""

    def board(self, text: str):
        return parse_board(self.write("knowledge/episodic/Board.md", text))

    def messages(self, problems) -> list[tuple[int, str]]:
        return [(problem.line, problem.message) for problem in problems]

    def test_parses_assignments(self) -> None:
        assignments, problems = self.board(GOOD)
        self.assertEqual(problems, [])
        self.assertEqual([(item.id, item.role, item.line) for item in assignments], [("M1-T3", "api", 5)])
        self.assertEqual(assignments[0].fields["참고"], "S1")

    def test_reports_format_problems(self) -> None:
        text = "# 보드\n\n## 맡긴 일\n\n### M1-T3 api\n### M1-T4 → api\n- 목표: 하나\n\n## 공유 요약\n"
        _, problems = self.board(text)
        self.assertEqual(
            self.messages(problems),
            [
                (1, "blackboard는 '# blackboard' 줄로 시작해야 함"),
                (5, "맡긴 일 제목은 '### <작업 ID> → <역할>'이어야 함"),
                (6, "맡긴 일 M1-T4 → api에 필드 없음: 범위, 완료 조건, 참고"),
                (9, "빈 절은 본문에 '없음' 한 줄을 둔다: 공유 요약"),
            ],
        )
        _, problems = self.board("# blackboard\n\n## 공유 요약\n\n없음\n")
        self.assertEqual(self.messages(problems), [(3, "blackboard의 절은 차례로 맡긴 일, 공유 요약여야 함 (지금: 공유 요약)")])

    def test_review_field_is_optional_and_only_light(self) -> None:
        light = GOOD.replace("- 참고: S1\n", "- 참고: S1\n- 평가: 간단\n")
        assignments, problems = self.board(light)
        self.assertEqual((problems, assignments[0].fields["평가"]), ([], "간단"))
        _, problems = self.board(GOOD.replace("- 참고: S1\n", "- 참고: S1\n- 평가: 꼼꼼\n"))
        self.assertEqual(self.messages(problems), [(5, "맡긴 일 M1-T3 → api의 평가는 '간단'이어야 함: 꼼꼼")])

    def test_checks_ids_and_roles(self) -> None:
        assignments, _ = self.board(GOOD + "\n")
        path = self.root / "knowledge/episodic/Board.md"
        self.assertEqual(check_board(path, assignments, {"M1-T3"}, {"api"}), [])
        self.assertEqual(
            self.messages(check_board(path, assignments + assignments, {"M1-T9"}, {"web"})),
            [
                (5, "로드맵·이슈에 없는 작업 ID: M1-T3"),
                (5, "설정에 없는 역할: api"),
                (5, "로드맵·이슈에 없는 작업 ID: M1-T3"),
                (5, "설정에 없는 역할: api"),
                (5, "맡긴 일이 두 번 나옴: M1-T3 → api"),
            ],
        )

    def test_hook_hands_changed_board_to_team_agents(self) -> None:
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        self.write("projinit.toml", SETTINGS)
        self.write("knowledge/episodic/Board.md", GOOD)
        project = load_project(self.root)
        start = {"hook_event_name": "SubagentStart", "agent_id": "a1", "agent_type": "worker-1"}
        used = {"hook_event_name": "PostToolUse", "agent_id": "a1", "agent_type": "worker-1"}
        context = board_context(project, start)
        self.assertIn("### M1-T3 → api", context)
        self.assertTrue(context.startswith("이 작업자 칸(worker-1)의 역할은 api다."))
        self.assertIn("- 쓰는 곳: src/api/**", context)
        self.assertIn("배정된 역할이 없다", board_context(project, {**start, "agent_type": "worker-2", "agent_id": "a9"}))
        self.assertIsNone(board_context(project, used))
        self.assertIsNotNone(board_context(project, start))
        self.write("knowledge/episodic/Board.md", GOOD.replace("로그인", "로그아웃"))
        self.assertIn("바뀌었다", board_context(project, used))
        self.assertTrue((team_state_dir(project) / "seen" / "a1").is_file())
        self.assertTrue(str(team_state_dir(project)).startswith(str(self.root / ".git")))
        evaluator = {**start, "agent_type": "evaluator", "agent_id": "e1"}
        self.assertIsNotNone(board_context(project, evaluator))
        for event in ({**start, "agent_type": ""}, {**start, "agent_type": "Explore"}, {**start, "agent_type": "api"}, {**start, "agent_id": ""}):
            self.assertIsNone(board_context(project, event))
        self.write("projinit.toml", SETTINGS.replace("enabled = true", "enabled = false"))
        self.assertIsNone(board_context(load_project(self.root), start))

    def test_hook_command_prints_context_and_never_fails(self) -> None:
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        self.write("projinit.toml", SETTINGS)
        self.write("knowledge/episodic/Board.md", GOOD)
        event = {"hook_event_name": "SubagentStart", "agent_id": "a2", "agent_type": "worker-1", "cwd": str(self.root)}
        output = io.StringIO()
        with mock.patch.object(sys, "stdin", io.StringIO(json.dumps(event))), redirect_stdout(output):
            self.assertEqual(team_board_main([]), 0)
        printed = json.loads(output.getvalue())
        self.assertEqual(printed["hookSpecificOutput"]["hookEventName"], "SubagentStart")
        self.assertIn("M1-T3", printed["hookSpecificOutput"]["additionalContext"])
        output = io.StringIO()
        with mock.patch.object(sys, "stdin", io.StringIO("not json")), redirect_stdout(output):
            self.assertEqual(team_board_main([]), 0)
        self.assertEqual(output.getvalue(), "")
