"""Tests for the work list, scope overlap and done criteria (tasks.py).

@doc: knowledge/semantic/design/Tasks.md#6-테스트
"""

import io
import itertools
import json
import shlex
import sys
import time
import unittest
from contextlib import redirect_stdout

from projinit.config import load_project
from projinit.tasks import TaskDocsError, load_tasks, main, ready_tasks, run_criteria, scopes_overlap, work_criteria
from projinit.team import matches
from tests.support import RepoTestCase

_ROADMAP = """# 로드맵

## M0 기반

- [x] M0-T1 첫 작업
- [~] M0-T2 둘째 작업
  - 쓰기 범위: `src/api/**`
- [ ] M0-T3 셋째 작업
  - 의존: M0-T1, I1
  - 쓰기 범위: `src/web/**`, `tests/web/**`
  - 완료 조건: `true`, `echo a, b`
  - 완료 조건: `echo c`
- [ ] M0-T4 의존이 남은 작업
  - 의존: M0-T2
- [ ] M0-T5 멈춘 작업
- [ ] M0-T6 겹치는 작업
  - 쓰기 범위: `src/**/a.py`
- [ ] M0-T7 범위 없는 작업
"""
_ISSUE = """# 이슈

- [x] I1 끝난 이슈
- [ ] I2 경량 이슈
  - 경량: 고쳤다
- [ ] I3 연결 이슈
  - 연결 작업: M0-T3
  - 완료 조건: `echo linked`, `true`
- [ ] I4 이슈 하나
"""
_REVIEW = """# 검토 대기

- [ ] R1 정할 것
  - 작업: M0-T5
  - 등록일: 2026-11-01
  - 멈춤: 정해야 한다
- [x] R2 정한 것
  - 작업: M0-T7
  - 등록일: 2026-11-01
  - 멈춤: 정해야 했다
  - 결정: 이렇게
  - 검토: 2026-11-01 결정
"""


class _TasksBase(RepoTestCase):
    def setUp(self) -> None:
        super().setUp()
        self.write("knowledge/prospective/Roadmap.md", _ROADMAP)
        self.write("knowledge/prospective/Issue.md", _ISSUE)
        self.write("knowledge/prospective/ReviewQueue.md", _REVIEW)

    def run_main(self, *args: str) -> tuple[int, str]:
        output = io.StringIO()
        with redirect_stdout(output):
            code = main([*args, "--root", str(self.root)])
        return code, output.getvalue()


class TaskListTest(_TasksBase):
    """@doc: knowledge/semantic/design/Tasks.md#6-테스트"""

    def test_ready_needs_all_four_conditions(self) -> None:
        self.assertEqual([view.item.id for view in ready_tasks(load_project(self.root))], ["M0-T3", "M0-T7", "I4"])

    def test_json_item_has_the_designed_fields(self) -> None:
        code, output = self.run_main("--ready", "--json")
        self.assertEqual(code, 0)
        shown = json.loads(output)
        self.assertEqual((shown["ok"], shown["unknown_scopes"]), (True, []))
        self.assertEqual(
            shown["result"][0],
            {
                "id": "M0-T3", "title": "셋째 작업", "status": " ", "milestone": "M0", "depends_on": ["M0-T1", "I1"],
                "write_scope": ["src/web/**", "tests/web/**"], "scope_known": True,
                "done_criteria": ["true", "echo a, b", "echo c"], "branch": "m0-t3-work", "conflicts_with": [],
            },
        )
        self.assertFalse(shown["result"][1]["scope_known"])
        self.assertIsNone(shown["result"][2]["milestone"])

    def test_lists_every_task_and_why_it_waits(self) -> None:
        code, output = self.run_main()
        self.assertEqual(code, 0)
        self.assertIn("- [x] M0-T1 첫 작업\n", output)
        self.assertIn("M0-T4 의존이 남은 작업 (기다리는 의존 M0-T2; 쓰기 범위 모름)", output)
        self.assertIn("M0-T5 멈춘 작업 (멈춤 R1; 쓰기 범위 모름)", output)
        self.assertIn("M0-T6 겹치는 작업 (쓰기 범위 겹침 M0-T2)", output)
        by_id = {view.item.id: view for view in load_tasks(load_project(self.root))}
        self.assertEqual(by_id["M0-T6"].as_json()["conflicts_with"], ["M0-T2"])

    def test_tells_running_work_without_a_scope(self) -> None:
        self.write("knowledge/prospective/Roadmap.md", _ROADMAP.replace("  - 쓰기 범위: `src/api/**`\n", ""))
        self.assertEqual(json.loads(self.run_main("--ready", "--json")[1])["unknown_scopes"], ["M0-T2"])
        self.assertIn("쓰기 범위를 모르는 진행 중 작업: M0-T2", self.run_main("--ready")[1])

    def test_refuses_to_answer_from_broken_documents(self) -> None:
        self.write("knowledge/prospective/Roadmap.md", _ROADMAP.replace("의존: M0-T2", "의존: 둘째 작업"))
        with self.assertRaises(TaskDocsError):
            ready_tasks(load_project(self.root))
        code, output = self.run_main("--ready", "--json")
        self.assertEqual(code, 1)
        shown = json.loads(output)
        self.assertFalse(shown["ok"])
        self.assertIn("M0-T4: 의존은", shown["problems"][0]["message"])


class ScopeOverlapTest(unittest.TestCase):
    """@doc: knowledge/semantic/design/Tasks.md#6-테스트"""

    def test_overlapping_scopes(self) -> None:
        for first, second in (
            ("src/**", "src/api/a.py"),
            ("src/*/a.py", "src/api/*.py"),
            ("**/a.py", "a.py"),
            ("**/test_*.py", "tests/**"),
            ("src/a?.py", "src/*b.py"),
            ("src/api", "src/api/a.py"),
            ("src/api/", "src/api/**"),
            (".github", ".github/workflows/ci.yml"),
            ("SRC/a.py", "src/A.py"),
            ("./src/a.py", "src/a.py"),
            ("src/../docs/a.md", "lib/**"),
            ("/", "lib/**"),
        ):
            with self.subTest(first=first, second=second):
                self.assertTrue(scopes_overlap((first,), (second,)))
                self.assertTrue(scopes_overlap((second,), ("other", first)))

    def test_separate_scopes(self) -> None:
        for first, second in (
            ("src/api/**", "src/web/**"),
            ("src/*", "src/api/a.py"),
            ("src/*.py", "src/*.ts"),
            ("src/api", "src/api2/a.py"),
            ("**/a.py", "src/ba.py"),
            ("src/?.py", "src/ab.py"),
        ):
            with self.subTest(first=first, second=second):
                self.assertFalse(scopes_overlap((first,), (second,)))
                self.assertFalse(scopes_overlap((second,), (first,)))
        self.assertFalse(scopes_overlap((), ("src/**",)))

    def test_never_denies_a_path_the_team_globs_share(self) -> None:
        globs = ["".join(parts) for size in (1, 2, 3) for parts in itertools.product(("a", "/", "*", "?", "**", "**/"), repeat=size)]
        globs = [glob for glob in globs if glob.strip("/")]
        paths = ["".join(parts) for size in (1, 2, 3, 4) for parts in itertools.product("ab/", repeat=size)]
        paths = [path for path in paths if not path.startswith("/") and not path.endswith("/") and "//" not in path]
        accepted = {glob: {path for path in paths if matches(path, (glob,))} for glob in globs}
        for first, second in itertools.combinations(globs, 2):
            if accepted[first] & accepted[second]:
                self.assertTrue(scopes_overlap((first,), (second,)), (first, second))


class CriteriaTest(_TasksBase):
    """@doc: knowledge/semantic/design/Tasks.md#6-테스트"""

    def set_criteria(self, *commands: str) -> None:
        shown = "".join(f"  - 완료 조건: `{command}`\n" for command in commands)
        self.write("knowledge/prospective/Roadmap.md", f"# 로드맵\n\n## M0 기반\n\n- [~] M0-T1 작업\n{shown}")
        self.write("knowledge/prospective/Issue.md", "# 이슈\n")

    def test_collects_criteria_of_linked_open_issues_once(self) -> None:
        self.assertEqual(work_criteria(load_project(self.root), "M0-T3"), ["true", "echo a, b", "echo c", "echo linked"])
        self.assertEqual(run_criteria(load_project(self.root), "M0-T1"), [])
        with self.assertRaises(ValueError):
            run_criteria(load_project(self.root), "M9-T9")

    def test_runs_all_at_the_root_and_reports_failures(self) -> None:
        self.set_criteria("echo bad; exit 3", "cat projinit-mark", "cat")
        self.write("projinit-mark", "here\n")
        failed, passed, silent = run_criteria(load_project(self.root), "M0-T1")
        self.assertEqual((failed.passed, failed.returncode), (False, 3))
        self.assertEqual(failed.describe(), "완료 조건 실패(종료 코드 3): echo bad; exit 3\nbad")
        self.assertEqual((passed.passed, passed.output), (True, "here\n"))
        self.assertTrue(silent.passed)

    def test_time_limit_ends_the_whole_process_group(self) -> None:
        child = f"{shlex.quote(sys.executable)} -c 'import time; time.sleep(2); open(\"late\", \"w\")'"
        self.set_criteria(f"{child} & wait")
        started = time.monotonic()
        (result,) = run_criteria(load_project(self.root), "M0-T1", timeout=0.5)
        self.assertLess(time.monotonic() - started, 1.9)
        self.assertTrue(result.timed_out)
        self.assertFalse(result.passed)
        self.assertIn("시간 초과", result.describe())
        time.sleep(2)
        self.assertFalse((self.root / "late").exists())


if __name__ == "__main__":
    unittest.main()
