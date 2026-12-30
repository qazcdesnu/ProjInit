"""Tests for the replay runner. No test calls a real agent: programs named like the agents stand in for them.

@doc: knowledge/semantic/design/Replay.md#7-구현
"""

import io
import json
import os
import shutil
import stat
import subprocess
import sys
import tarfile
import threading
import time
import unittest
from concurrent.futures import Future, ThreadPoolExecutor, as_completed
from contextlib import redirect_stderr, redirect_stdout
from dataclasses import replace
from pathlib import Path
from unittest import mock

from projinit.system import is_windows, utf8_env
from tests.replay import process as process_module
from tests.replay import project as project_module
from tests.replay.__main__ import main
from tests.replay.agents import ADAPTERS, DONE, NOT_RUN, OVER_BUDGET, TIMED_OUT, Request, run_agent
from tests.replay import judge as judge_module
from tests.replay.judge import judge, verify_scenario
from tests.replay.process import clean_env, run_shell, stop_all
from tests.replay.project import BuildError, Workspace, build_workspace, commit_start, copy_files, file_states, prepare_subject, remove_tree, require_own_repository
from tests.replay.runner import FAILED, INCOMPARABLE, NEEDS_LOOK, PASSED, compare_results, plan_jobs, run_jobs
from tests.replay.scenario import DEFAULT_VARIANT, ProjectOptions, Scenario, ScenarioError, load_scenario, load_scenarios
from tests.run import discover_modules, expand_modules, select_part
from tests.support import RepoTestCase

_SCENARIO = """title = "파일을 만든다"
source = ["I1"]
agents = ["claude", "codex"]
prompt = "made.txt를 만들어라"
timeout = 60
budget = 1.0
project_check = false

[[check]]
name = "파일이 있다"
run = 'test -f made.txt'
"""

# The cases of evaluate-worker-result to verify in whole projects, one of each module. EvaluatorCasesTest looks at the results of
# all of them, and `verify` builds them all; doing that here would double the time of these tests.
_WHOLE_CASES = {"right-orders", "wrong-old-threshold", "wrong-phone-digits"}

# One class for each part of the Windows tests in CI. A single class would decide how long its part takes.
_SHARES = 5
# Rough seconds to verify one variant, to balance the shares. A scenario that is not here counts as _USUAL_SECONDS.
_USUAL_SECONDS = 6
_HEAVY_SECONDS = {
    "first-setup-en": 18,
    "first-setup": 14,
    "specs-to-reconcile": 12,
    "repeated-rejection": 12,
    "unplanned-is-issue": 12,
    "private-kept-local": 8,
}

# Behaves as its name and FAKE_MODE say, and writes down how it was called.
_FAKE = """import json, os, sys, time
from pathlib import Path

agent, mode = sys.argv[1], os.environ["FAKE_MODE"]
if "--version" in sys.argv:
    print("fake 1.0")
    sys.exit(0)
seen = {"args": sys.argv[2:], "prompt": sys.stdin.buffer.read().decode("utf-8"), "env": sorted(os.environ)}
Path(os.environ["FAKE_SEEN"]).write_text(json.dumps(seen), encoding="utf-8")
if mode == "slow":
    time.sleep(60)
if mode == "broken":
    print('{"type": "result", "subty')
    sys.exit(1)
if mode == "works":
    Path("made.txt").write_text("x", encoding="utf-8")
failed = mode == "login"
if agent == "antigravity":
    timed_out = mode == "print-timeout"
    status = "ERROR" if failed or timed_out else "SUCCESS"
    print(json.dumps({"event": "init", "conversation_id": "c"}))
    print("not json")
    refused = {"type": "TOOL_ERROR", "message": 'permission check failed for command "whoami": user denied'}
    tool = {"name": "run_command", "parameters": {"CommandLine": "whoami"}, "error": refused}
    print(json.dumps({"event": "step_update", "step_update": {"state": "ERROR", "step_type": "tool", "tool_info": tool}}))
    print(json.dumps({"event": "result", "result": {
        "conversation_id": "c", "status": status, "response": "done",
        **({"error": "quota exhausted"} if failed else {}),
        **({"error": "print timeout", "finished_reason": "print_timeout"} if timed_out else {}),
        "usage": {"input_tokens": 3, "output_tokens": 5, "thinking_tokens": 2, "total_tokens": 10},
        "denied_actions": [{"action": "command", "display_name": "Bash"}],
    }}))
    print("agy: a tool required the command permission", file=sys.stderr)
    print("[agy] other log line", file=sys.stderr)
elif agent == "claude":
    over = mode == "budget"
    print(json.dumps({
        "type": "result", "subtype": "error_max_budget_usd" if over else "success", "is_error": failed or over,
        "result": "Please run /login" if failed else "done", "total_cost_usd": 0.25,
        "usage": {"input_tokens": 3, "output_tokens": 5, "service_tier": "standard"}, "modelUsage": {"fake-model": {}},
        "permission_denials": [{"tool_name": "Bash", "tool_input": {"command": "rm x"}}],
    }))
else:
    print("not json")
    print(json.dumps({"type": "item.completed", "item": {"type": "agent_message", "text": "done"}}))
    if failed:
        print(json.dumps({"type": "turn.failed", "error": {"message": "usage limit"}}))
    else:
        print(json.dumps({"type": "turn.completed", "usage": {"input_tokens": 3, "output_tokens": 5}}))
"""


def _git(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", *args], cwd=root, env=clean_env(), capture_output=True, encoding="utf-8")


def _verify_shares(scenarios: list[Scenario]) -> list[list[tuple[Scenario, str, ProjectOptions]]]:
    """Deal every variant to verify, heaviest first, to the share that is lightest so far."""
    # The variants of a scenario are separate projects, so they need not wait for each other.
    parts = [
        (scenario, name, options)
        for scenario in scenarios
        for name, options in scenario.options().items()
        # The variants of these two differ in the team only; ShopMilestoneTest and FirstReplyTest look at their answers.
        if scenario.name not in ("shop-milestone", "first-reply") and (scenario.name != "evaluate-worker-result" or name in _WHOLE_CASES)
    ]
    shares: list[list[tuple[Scenario, str, ProjectOptions]]] = [[] for _ in range(_SHARES)]
    loads = [0] * _SHARES
    for part in sorted(parts, key=lambda part: -_HEAVY_SECONDS.get(part[0].name, _USUAL_SECONDS)):
        lightest = loads.index(min(loads))
        shares[lightest].append(part)
        loads[lightest] += _HEAVY_SECONDS.get(part[0].name, _USUAL_SECONDS)
    return shares


class ReplayCase(RepoTestCase):
    """A temporary folder with a small scenario and stand-ins for the agents on PATH.

    @doc: knowledge/semantic/design/Replay.md#7-구현
    """

    def scenario(self, text: str = _SCENARIO, name: str = "small") -> Scenario:
        self.write(f"scenarios/{name}/scenario.toml", text)
        self.write(f"scenarios/{name}/solution.sh", "echo x > made.txt\n")
        return load_scenario(self.root / "scenarios" / name)

    def fake(self, mode: str) -> None:
        script = self.write("bin/fake.py", _FAKE)
        for agent, adapter in ADAPTERS.items():
            if is_windows():
                self.write(f"bin/{adapter.program}.cmd", f'@"{sys.executable}" "{script}" {agent} %*\n')
            else:
                program = self.write(f"bin/{adapter.program}", f'#!/bin/sh\nexec "{sys.executable}" "{script}" {agent} "$@"\n')
                program.chmod(program.stat().st_mode | stat.S_IXUSR)
        self.set_env(FAKE_MODE=mode, FAKE_SEEN=str(self.root / "seen.json"))
        self.set_env(PATH=str(self.root / "bin") + os.pathsep + os.environ["PATH"])

    def set_env(self, **values: str) -> None:
        patch = mock.patch.dict(os.environ, values)
        patch.start()
        self.addCleanup(patch.stop)

    def seen(self) -> dict:
        return json.loads((self.root / "seen.json").read_text(encoding="utf-8"))

    def use_temporary_folder(self, folder: Path) -> None:
        folder.mkdir(parents=True, exist_ok=True)
        patch = mock.patch("tempfile.tempdir", str(folder))
        patch.start()
        self.addCleanup(patch.stop)


class ScenarioFormatTest(ReplayCase):
    """@doc: knowledge/semantic/design/Replay.md#2-시나리오-형식"""

    def test_reads_a_scenario(self) -> None:
        scenario = self.scenario()
        self.assertEqual((scenario.name, scenario.timeout, scenario.budget), ("small", 60, 1.0))
        self.assertEqual(scenario.options(), {"base": ProjectOptions()})

    def test_a_variant_overrides_the_project_key_by_key(self) -> None:
        text = _SCENARIO.replace('"codex"]', '"codex", "antigravity"]')
        scenario = self.scenario(text + '[project]\nbase = "started"\n[variants.solo.project]\n[variants.team.project]\nteam = true\n')
        self.assertEqual(scenario.options(), {"solo": ProjectOptions("started"), "team": ProjectOptions("started", True)})
        # The team is Claude Code's only.
        jobs = plan_jobs([scenario], ["claude", "codex", "antigravity"], None, 2)
        self.assertEqual(
            sorted({(job.variant, job.agent) for job in jobs}),
            [("solo", "antigravity"), ("solo", "claude"), ("solo", "codex"), ("team", "claude")],
        )
        self.assertEqual(len(jobs), 8)
        with self.assertRaises(ScenarioError):
            plan_jobs([scenario], ["claude"], "없음", 1)

    def test_a_variant_adds_setup_without_repeating_it(self) -> None:
        text = _SCENARIO + '[project]\nsetup = ["a"]\n[variants.solo.project]\n[variants.more.project]\nextra_setup = ["b"]\n'
        options = self.scenario(text).options()
        self.assertEqual(options["solo"], ProjectOptions(setup=("a",)))
        self.assertEqual(options["more"], ProjectOptions(setup=("a",), extra_setup=("b",)))
        with self.assertRaisesRegex(ScenarioError, "문자열 목록"):
            self.scenario(_SCENARIO + "[project]\nextra_setup = [1]\n")

    def test_a_variant_can_have_its_own_budget(self) -> None:
        variants = "[variants.solo.project]\n[variants.team]\nbudget = 13\n[variants.team.project]\nteam = true\n"
        scenario = self.scenario(_SCENARIO + variants)
        self.assertEqual((scenario.budget_of("solo"), scenario.budget_of("team")), (1.0, 13.0))
        with self.assertRaisesRegex(ScenarioError, "budget은 0보다"):
            self.scenario(_SCENARIO + variants.replace("13", "0"))

    def test_a_pattern_chooses_variants(self) -> None:
        scenario = self.scenario(_SCENARIO + "[variants.right-a.project]\n[variants.right-b.project]\n[variants.wrong-a.project]\n")
        chosen = [job.variant for job in plan_jobs([scenario], ["claude"], "right-*", 1)]
        self.assertEqual(chosen, ["right-a", "right-b"])
        self.assertEqual([job.variant for job in plan_jobs([scenario], ["claude"], "wrong-a", 1)], ["wrong-a"])

    def test_refuses_what_the_format_does_not_allow(self) -> None:
        check = _SCENARIO[_SCENARIO.index("[[check]]"):]
        for text, message in (
            ("budgets = 1\n" + _SCENARIO, "모르는 키"),
            (_SCENARIO.replace("timeout = 60\n", ""), "빠진 필드: timeout"),
            (_SCENARIO.replace("timeout = 60", "timeout = true"), "타입이 틀림"),
            (_SCENARIO.replace("timeout = 60", "timeout = 0"), "0보다"),
            (_SCENARIO + check, "이름이 겹침"),
            (_SCENARIO.replace('"codex"', '"other"'), "agents"),
            (_SCENARIO + "wait = 1\n", "모르는 키: wait"),
            (_SCENARIO + '[project]\nbase = "none"\n', "없는 시작 상태"),
            (_SCENARIO + "[project]\nsetup = [1]\n", "문자열 목록"),
            (_SCENARIO + '[project]\nstart_from = "none"\n', "없는 시나리오에서 시작함"),
            (_SCENARIO + '[project]\nbase = "started"\nstart_from = "specs-to-reconcile"\n', "함께 쓰지 않는다"),
            (_SCENARIO + '[project]\nwork = "true"\n', "타입이 틀림: work"),
            (_SCENARIO + '[project]\nlanguage = "fr"\n', "language는"),
            ('as_agent = "evaluator"\n' + _SCENARIO, "claude뿐"),
            ("title = ", "읽을 수 없음"),
        ):
            with self.subTest(message), self.assertRaisesRegex(ScenarioError, message):
                self.scenario(text)

    def test_needs_a_solution_and_a_known_name(self) -> None:
        self.scenario()
        (self.root / "scenarios/small/solution.sh").unlink()
        with self.assertRaisesRegex(ScenarioError, "solution.sh"):
            load_scenarios(folder=self.root / "scenarios")
        with self.assertRaisesRegex(ScenarioError, "없는 시나리오: other"):
            load_scenarios(["other"], self.root / "scenarios")

    def test_copies_without_the_suffix_and_with_lf(self) -> None:
        self.write("from/src/app.py.tmpl", "")
        (self.root / "from/src/app.py.tmpl").write_bytes(b"a\r\nb\r\n")
        copy_files(self.root / "from", self.root / "to")
        self.assertEqual((self.root / "to/src/app.py").read_bytes(), b"a\nb\n")


class RepositoryGuardTest(ReplayCase):
    """@doc: knowledge/semantic/design/Replay.md#3-실행"""

    def outer(self) -> Path:
        outer = self.root / "outer"
        outer.mkdir()
        self.assertEqual(_git(outer, "init", "-q").returncode, 0)
        return outer

    def assert_untouched(self, outer: Path) -> None:
        self.assertNotEqual(_git(outer, "rev-parse", "--verify", "HEAD").returncode, 0)
        self.assertEqual(_git(outer, "ls-files").stdout, "")

    def test_a_folder_inside_another_repository_is_not_committed(self) -> None:
        outer = self.outer()
        self.write("outer/inner/file.txt", "x")
        with self.assertRaisesRegex(BuildError, "루트가 아니라"):
            commit_start(outer / "inner")
        self.assert_untouched(outer)

    def test_a_build_whose_repository_was_not_made_stops(self) -> None:
        outer = self.outer()
        self.use_temporary_folder(outer / "tmp")
        with mock.patch.object(project_module, "_init_repository"), self.assertRaisesRegex(BuildError, "루트가 아니라"):
            build_workspace(self.scenario(), ProjectOptions(), "claude", prepare_subject())
        self.assert_untouched(outer)
        self.assertEqual(list((outer / "tmp").iterdir()), [])

    def test_no_repository_or_this_one_stops(self) -> None:
        with self.assertRaises(BuildError):
            require_own_repository(self.root)
        with self.assertRaisesRegex(BuildError, "ProjInit 저장소 안"):
            require_own_repository(project_module.REPOSITORY)

    def test_a_git_folder_that_links_elsewhere_stops(self) -> None:
        outer = self.outer()
        self.write("linked/file.txt", "x")
        try:
            (self.root / "linked/.git").symlink_to(outer / ".git", target_is_directory=True)
        except OSError:
            self.skipTest("심볼릭 링크를 만들 수 없음")
        with self.assertRaisesRegex(BuildError, "심볼릭 링크"):
            commit_start(self.root / "linked")
        self.assert_untouched(outer)

    def test_git_variables_of_an_outer_hook_do_not_reach_the_project(self) -> None:
        outer = self.outer()
        self.set_env(GIT_DIR=str(outer / ".git"), GIT_WORK_TREE=str(outer), GIT_INDEX_FILE=str(outer / ".git/index"))
        workspace = build_workspace(self.scenario(), ProjectOptions(), "claude", prepare_subject())
        self.addCleanup(workspace.remove)
        self.assertEqual(_git(workspace.root, "rev-parse", "HEAD").stdout.strip(), workspace.base)
        self.assertEqual(_git(workspace.root, "status", "--porcelain").stdout, "")
        self.assert_untouched(outer)


class AgentTest(ReplayCase):
    """@doc: knowledge/semantic/design/Replay.md#3-실행"""

    def call(self, agent: str, mode: str, **changes: object):
        self.fake(mode)
        values = {"prompt": "/start 한글", "root": self.root, "projinit": "/x/projinit", "timeout": 30, "budget": 1.5}
        return run_agent(agent, Request(**{**values, **changes}))

    def test_claude_success(self) -> None:
        self.set_env(ANTHROPIC_API_KEY="k", CLAUDECODE="1", BASE="b", PROJINIT_BASE="b")
        run = self.call("claude", "works", model="haiku")
        self.assertEqual((run.state, run.answer, run.model, run.cost), (DONE, "done", "fake-model", 0.25))
        self.assertEqual(run.tokens, {"input_tokens": 3, "output_tokens": 5})
        self.assertIn("rm x", run.notes[0])
        seen = self.seen()
        self.assertEqual(seen["prompt"], "/start 한글")
        for option in ("--strict-mcp-config", "--no-session-persistence", "--max-budget-usd", "haiku", "Bash(/x/projinit *)"):
            self.assertIn(option, seen["args"])
        self.assertFalse({"ANTHROPIC_API_KEY", "CLAUDECODE", "BASE", "PROJINIT_BASE"} & set(seen["env"]))
        # Team workers run in the background; print mode must wait for them, under the scenario's timeout only (I62).
        self.assertEqual(ADAPTERS["claude"].env()["CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS"], "0")
        self.assertIn("CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS", seen["env"])

    def test_the_agent_finds_programs_on_the_runners_path(self) -> None:
        # The agent calls git and Python, so the PATH must reach it as it is.
        for agent in ADAPTERS:
            self.call(agent, "works")
            self.assertIn("PATH", self.seen()["env"])
            self.assertEqual(clean_env()["PATH"], os.environ["PATH"])

    def test_claude_as_an_agent_of_the_project(self) -> None:
        self.call("claude", "works", as_agent="evaluator", team=True)
        arguments = self.seen()["args"]
        self.assertEqual(arguments[arguments.index("--agent") + 1], "evaluator")
        allowed = arguments[arguments.index("--allowedTools") + 1:]
        self.assertFalse({"Edit", "Write", "Agent"} & set(allowed))
        self.assertIn("Skill", allowed)
        self.call("claude", "works")
        self.assertNotIn("--agent", self.seen()["args"])

    def test_codex_success(self) -> None:
        run = self.call("codex", "works")
        self.assertEqual((run.state, run.answer, run.cost, run.model), (DONE, "done", None, "기본값"))
        self.assertEqual(run.tokens, {"input_tokens": 3, "output_tokens": 5})
        self.assertIn("hook", run.notes[0])
        self.assertEqual(self.seen()["prompt"], "$start 한글")

    def test_antigravity_success(self) -> None:
        self.set_env(ANTIGRAVITY_CONVERSATION_ID="outer", ANTIGRAVITY_AGENT="1", GEMINI_API_KEY="k")
        run = self.call("antigravity", "works", model="m")
        self.assertEqual((run.state, run.answer, run.cost, run.model), (DONE, "done", None, "m"))
        self.assertEqual(run.tokens, {"input_tokens": 3, "output_tokens": 5, "thinking_tokens": 2, "total_tokens": 10})
        # The event lines name the refused command; the result only says which kind of action it was.
        self.assertEqual(run.notes, ("명령 거부: whoami", "agy: a tool required the command permission"))
        seen = self.seen()
        arguments = seen["args"]
        # The prompt is an argument and keeps its slash: Antigravity calls skills with `/<name>`.
        self.assertEqual((arguments[arguments.index("-p") + 1], seen["prompt"]), ("/start 한글", ""))
        for option, value in (("--output-format", "stream-json"), ("--print-timeout", "30s"), ("--mode", "accept-edits"), ("--model", "m")):
            self.assertEqual(arguments[arguments.index(option) + 1], value)
        self.assertIn("--sandbox", arguments)
        allowed = json.loads(arguments[arguments.index("--settings") + 1])["permissions"]["allow"]
        self.assertLessEqual({"command(/x/projinit)", "command(git)", "command(uv)", "command(uvx)", "command(python3)"}, set(allowed))
        self.assertFalse({"ANTIGRAVITY_CONVERSATION_ID", "ANTIGRAVITY_AGENT", "GEMINI_API_KEY"} & set(seen["env"]))

    def test_antigravity_ending(self) -> None:
        run = self.call("antigravity", "print-timeout")
        self.assertEqual((run.state, run.reason), (TIMED_OUT, "print timeout"))
        run = self.call("antigravity", "login")
        self.assertEqual((run.state, run.reason), (NOT_RUN, "quota exhausted"))
        self.call("antigravity", "works")
        self.assertNotIn("--model", self.seen()["args"])

    def test_time_limit(self) -> None:
        run = self.call("claude", "slow", timeout=1)
        self.assertEqual(run.state, TIMED_OUT)
        self.assertLess(run.seconds, 30)

    def test_budget_limit(self) -> None:
        self.assertEqual(self.call("claude", "budget").state, OVER_BUDGET)

    def test_an_agent_that_cannot_run_is_no_failure(self) -> None:
        for agent, reason in (("claude", "/login"), ("codex", "usage limit"), ("antigravity", "quota")):
            run = self.call(agent, "login")
            self.assertEqual(run.state, NOT_RUN)
            self.assertIn(reason, run.reason)

    def test_broken_output(self) -> None:
        for agent in ADAPTERS:
            self.assertEqual(self.call(agent, "broken").state, NOT_RUN)

    def test_missing_program(self) -> None:
        self.set_env(PATH=str(self.root))
        run = run_agent("claude", Request("x", self.root, "projinit", 5, 1.0))
        self.assertEqual(run.state, NOT_RUN)
        self.assertIn("실행 파일 없음", run.reason)

    def test_no_adapter_turns_a_safeguard_off(self) -> None:
        for adapter in ADAPTERS.values():
            command = " ".join(adapter.command(Request("x", self.root, "projinit", 5, 1.0, team=True)))
            self.assertNotRegex(command, r"dangerous|bypass|danger-full-access|skip-permissions")


class RunTest(ReplayCase):
    """@doc: knowledge/semantic/design/Replay.md#3-실행"""

    def run_all(self, mode: str, agent: str = "claude", text: str = _SCENARIO) -> dict:
        self.fake(mode)
        self.use_temporary_folder(self.root / "tmp")
        output = self.root / f"out-{mode}"
        output.mkdir()
        jobs = plan_jobs([self.scenario(text)], [agent], None, 1)
        result = run_jobs(jobs, prepare_subject(), output, 1, None)
        self.assertEqual(json.loads((output / "result.json").read_text(encoding="utf-8")), result)
        return result

    def test_a_pass_removes_the_project(self) -> None:
        result = self.run_all("works")
        run = result["runs"][0]
        self.assertEqual((run["verdict"], run["project"], run["cost_usd"]), (PASSED, None, 0.25))
        self.assertEqual(list((self.root / "tmp").iterdir()), [])
        self.assertEqual(result["agents"], {"claude": "fake 1.0"})
        self.assertEqual((self.root / "out-works/small-base-claude-1.answer.txt").read_text(encoding="utf-8"), "done")

    def test_the_budget_of_the_variant_reaches_the_agent(self) -> None:
        self.run_all("works", text=_SCENARIO + "[variants.a]\nbudget = 3.5\n[variants.a.project]\n")
        arguments = self.seen()["args"]
        self.assertEqual(arguments[arguments.index("--max-budget-usd") + 1], "3.5")

    def test_a_failure_keeps_the_project(self) -> None:
        run = self.run_all("idle", "codex")["runs"][0]
        self.assertEqual(run["verdict"], FAILED)
        self.assertTrue((Path(run["project"]) / "AGENTS.md").is_file())
        self.assertEqual([check["passed"] for check in run["checks"]], [False])

    def test_an_agent_that_cannot_run_is_not_judged(self) -> None:
        run = self.run_all("login")["runs"][0]
        self.assertEqual((run["verdict"], run["checks"]), (NOT_RUN, []))

    def test_extra_setup_runs_after_setup(self) -> None:
        options = ProjectOptions(setup=("echo a > order.txt",), extra_setup=("echo b >> order.txt",))
        workspace = build_workspace(self.scenario(), options, "claude", prepare_subject())
        self.addCleanup(workspace.remove)
        self.assertEqual((workspace.root / "order.txt").read_text(encoding="utf-8").split(), ["a", "b"])

    def test_the_project_is_made_in_the_language_of_the_scenario(self) -> None:
        # The computer's language must not choose it: without a language the project is Korean, whatever the computer says.
        self.set_env(LANG="en_US.UTF-8", LC_ALL="en_US.UTF-8")
        subject = prepare_subject()
        self.assertEqual(self.scenario(_SCENARIO + '[project]\nlanguage = "en"\n').project.language, "en")
        for options, language, subject_line in ((ProjectOptions(), "ko", "M0-T1: 시작 상태"), (ProjectOptions(language="en"), "en", "M0-T1: start state")):
            with self.subTest(language):
                workspace = build_workspace(self.scenario(), options, "claude", subject)
                self.addCleanup(workspace.remove)
                self.assertIn(f'language = "{language}"', (workspace.root / "projinit.toml").read_text(encoding="utf-8"))
                self.assertEqual(_git(workspace.root, "log", "-1", "--format=%s").stdout.strip(), subject_line)

    def test_a_project_that_cannot_be_made_is_no_failure(self) -> None:
        run = self.run_all("works", text=_SCENARIO + '[project]\nsetup = ["exit 3"]\n')["runs"][0]
        self.assertEqual(run["verdict"], NOT_RUN)
        self.assertIn("종료 코드 3", run["reason"])


    def test_work_is_left_uncommitted_and_can_add_to_the_prompt(self) -> None:
        work = ('echo x > made.txt; printf " %s" "$VARIANT" >> "$PROMPT_FILE"', 'test -f "$SCENARIO/scenario.toml"')
        workspace = build_workspace(self.scenario(), ProjectOptions(work=work), "claude", prepare_subject(), "right-a")
        self.addCleanup(workspace.remove)
        self.assertEqual(workspace.prompt, "made.txt를 만들어라 right-a")
        self.assertEqual(_git(workspace.root, "status", "--porcelain").stdout, "?? made.txt\n")
        self.assertEqual({path.name for path in workspace.folder.iterdir()}, {"project", "answer.txt"})

    def test_a_read_only_scenario_fails_when_the_project_changes(self) -> None:
        text = "read_only = true\n" + _SCENARIO
        run = self.run_all("works", text=text)["runs"][0]
        self.assertEqual((run["verdict"], [check["passed"] for check in run["checks"]]), (FAILED, [False, True]))
        self.assertEqual(run["checks"][0]["output"], "made.txt")
        kept = _SCENARIO.replace("test -f made.txt", "test ! -f made.txt")
        self.assertEqual(self.run_all("idle", text="read_only = true\n" + kept)["runs"][0]["verdict"], PASSED)

    def test_the_state_sees_commits_and_staging(self) -> None:
        workspace = build_workspace(self.scenario(), ProjectOptions(), "claude", prepare_subject())
        self.addCleanup(workspace.remove)
        root = workspace.root
        before = file_states(root)
        self.assertEqual(file_states(root), before)
        (root / "new.txt").write_text("x", encoding="utf-8")
        _git(root, "add", "new.txt")
        staged = file_states(root)
        self.assertNotEqual(staged["스테이징"], before["스테이징"])
        _git(root, "commit", "-q", "--no-verify", "-m", "x")
        self.assertNotEqual(file_states(root)["HEAD"], before["HEAD"])
        (root / "AGENTS.md").unlink()
        self.assertEqual(file_states(root)["AGENTS.md"], "")

    def test_a_missing_agent_definition_is_no_failure(self) -> None:
        text = 'as_agent = "evaluator"\n' + _SCENARIO.replace('["claude", "codex"]', '["claude"]')
        run = self.run_all("works", text=text)["runs"][0]
        self.assertEqual(run["verdict"], NOT_RUN)
        self.assertIn("에이전트 정의가 없음: evaluator", run["reason"])
        self.assertFalse((self.root / "seen.json").exists())


class CompareTest(ReplayCase):
    """@doc: knowledge/semantic/design/Replay.md#5-회귀-판단"""

    def result(self, name: str, **verdicts: list[str]) -> Path:
        runs = [
            {"scenario": scenario, "variant": "base", "agent": "claude", "verdict": verdict, "seconds": 10.0 * number, "cost_usd": None, "model": "m"}
            for scenario, items in verdicts.items()
            for number, verdict in enumerate(items, start=1)
        ]
        self.write(f"{name}/result.json", json.dumps({"runs": runs}))
        return self.root / name

    def test_marks_only_what_used_to_pass_every_time(self) -> None:
        before = self.result("a", worse=[PASSED, PASSED], shaky=[PASSED, FAILED], same=[PASSED], gone=[PASSED])
        after = self.result("b", worse=[PASSED, TIMED_OUT, PASSED], shaky=[FAILED, FAILED], same=[PASSED, NOT_RUN], gone=[NOT_RUN])
        rows = {line.split("/")[0].strip("| "): line for line in compare_results(before, after).splitlines()[2:]}
        self.assertIn(NEEDS_LOOK, rows["worse"])
        self.assertIn("| 2/3 | 20 (10~30) |", rows["worse"])
        self.assertNotIn(NEEDS_LOOK, rows["shaky"])
        self.assertNotIn(NEEDS_LOOK, rows["same"])
        self.assertIn(INCOMPARABLE, rows["gone"])

    def test_an_unreadable_result_is_an_error(self) -> None:
        self.write("a/result.json", "{")
        with redirect_stderr(io.StringIO()) as errors:
            self.assertEqual(main(["compare", str(self.root / "a"), str(self.root / "b")]), 2)
        self.assertIn("결과를 읽을 수 없음", errors.getvalue())


class VerifyTest(ReplayCase):
    """@doc: knowledge/semantic/design/Replay.md#4-판정-확인"""

    def test_reports_checks_that_cannot_tell_answers_apart(self) -> None:
        subject = prepare_subject()
        self.assertEqual(verify_scenario(self.scenario(), subject), [])
        problems = verify_scenario(self.scenario(_SCENARIO.replace("test -f made.txt", "true")), subject)
        self.assertEqual(len(problems), 1)
        self.assertIn("시작 상태", problems[0])
        problems = verify_scenario(self.scenario(_SCENARIO.replace("test -f made.txt", "false")), subject)
        self.assertIn("solution.sh인데 실패", problems[0])
        self.scenario()
        self.write("scenarios/small/wrong-same.sh", "echo y > made.txt\n")
        self.assertIn("wrong-same.sh", verify_scenario(load_scenario(self.root / "scenarios/small"), subject)[0])

    def test_the_shares_hold_every_variant_once(self) -> None:
        scenarios = [*load_scenarios(), self.scenario(name="brand-new")]
        self.assertGreaterEqual(len(scenarios), 8)
        found = [(scenario.name, variant) for share in _verify_shares(scenarios) for scenario, variant, _ in share]
        self.assertEqual(len(found), len(set(found)))
        expected = {(scenario.name, variant) for scenario in scenarios for variant in scenario.options()}
        left_out = expected - set(found)
        self.assertEqual(set(found) - expected, set())
        self.assertEqual({name for name, _ in left_out}, {"shop-milestone", "first-reply", "evaluate-worker-result"})
        self.assertEqual({name for name, _ in found} & {"shop-milestone", "first-reply"}, set())
        self.assertEqual({variant for name, variant in found if name == "evaluate-worker-result"}, _WHOLE_CASES)
        self.assertIn(("brand-new", DEFAULT_VARIANT), found)

    def test_each_share_has_its_own_class_and_part(self) -> None:
        verified = []
        with mock.patch.object(_VerifyShare, "verify_share", lambda _, share: verified.append(share)):
            for case in _VerifyShare.__subclasses__():
                case("test_the_scenarios_of_this_share_can_tell_answers_apart").debug()
        self.assertEqual(sorted(verified), list(range(_SHARES)))
        targets = expand_modules(discover_modules())
        names = {f"tests.unit.test_replay.{case.__name__}" for case in _VerifyShare.__subclasses__()}
        self.assertEqual([len(names & set(select_part(targets, part, _SHARES))) for part in range(_SHARES)], [1] * _SHARES)


class _VerifyShare(ReplayCase):
    """Verify one share of the scenarios. The shares are classes so that the runner can put them in different parts.

    @doc: knowledge/semantic/design/Replay.md#4-판정-확인
    """

    def verify_share(self, share: int) -> None:
        subject = prepare_subject()
        parts = _verify_shares(load_scenarios())[share]
        self.assertTrue(parts)
        # Start scenarios with chained bases or many scripts first so they finish preparing early.
        parts.sort(key=lambda item: (0 if item[2].start_from else 1, -len(item[0].scripts("solution") + item[0].scripts("wrong"))))
        workers = min(8, os.cpu_count() or 4)
        problems: list[str] = []
        built: list[Workspace] = []

        def prepare(item: tuple[Scenario, str, ProjectOptions]) -> tuple[Scenario, str, Workspace | None, str | None]:
            scenario, variant, options = item
            where = f"{scenario.name}/{variant}"
            try:
                start = build_workspace(scenario, options, scenario.agents[0], subject, variant)
            except BuildError as error:
                return scenario, where, None, f"{where}: 프로젝트를 만들지 못함: {error}"
            return scenario, where, start, None

        def check_job(kind: str, scenario: Scenario, where: str, start: Workspace, script: Path | None) -> list[str]:
            try:
                if kind == "solution":
                    assert script is not None
                    failed = [outcome for outcome in judge(scenario, judge_module._play(scenario, start, script)) if not outcome.passed]
                    return [f"{where}: {script.name}인데 실패: {item.name}\n{item.output}".rstrip() for item in failed]
                if kind == "wrong":
                    assert script is not None
                    if all(outcome.passed for outcome in judge(scenario, judge_module._play(scenario, start, script), common=False)):
                        return [f"{where}: {script.name}인데 시나리오의 검사가 모두 통과"]
                    return []
                # Run the start check on its own copy so sibling threads copying start.root never see mutated files (e.g. __pycache__).
                folder = start.folder / "_start"
                copy = replace(start, folder=folder)
                folder.mkdir()
                try:
                    shutil.copytree(start.root, copy.root, symlinks=True)
                    copy.answer.write_text("", encoding="utf-8", newline="\n")
                    if all(outcome.passed for outcome in judge(scenario, copy, common=False)):
                        return [f"{where}: 시작 상태에서 시나리오의 검사가 모두 통과"]
                    return []
                finally:
                    if folder.exists():
                        remove_tree(folder)
            except BuildError as error:
                return [f"{where}: {error}"]

        with ThreadPoolExecutor(max_workers=workers) as pool:
            try:
                prep_futures = [pool.submit(prepare, item) for item in parts]
                job_futures: list[Future[list[str]]] = []
                for done in as_completed(prep_futures):
                    scenario, where, start, error = done.result()
                    if error is not None:
                        problems.append(error)
                        continue
                    assert start is not None
                    built.append(start)
                    for script in scenario.scripts("solution"):
                        job_futures.append(pool.submit(check_job, "solution", scenario, where, start, script))
                    for script in scenario.scripts("wrong"):
                        job_futures.append(pool.submit(check_job, "wrong", scenario, where, start, script))
                    job_futures.append(pool.submit(check_job, "start", scenario, where, start, None))
                for done in as_completed(job_futures):
                    problems += done.result()
            finally:
                for start in built:
                    start.remove()
        self.assertEqual(problems, [])


class VerifyShare0Test(_VerifyShare):
    """@doc: knowledge/semantic/design/Replay.md#4-판정-확인"""

    def test_the_scenarios_of_this_share_can_tell_answers_apart(self) -> None:
        self.verify_share(0)


class VerifyShare1Test(_VerifyShare):
    """@doc: knowledge/semantic/design/Replay.md#4-판정-확인"""

    def test_the_scenarios_of_this_share_can_tell_answers_apart(self) -> None:
        self.verify_share(1)


class VerifyShare2Test(_VerifyShare):
    """@doc: knowledge/semantic/design/Replay.md#4-판정-확인"""

    def test_the_scenarios_of_this_share_can_tell_answers_apart(self) -> None:
        self.verify_share(2)


class VerifyShare3Test(_VerifyShare):
    """@doc: knowledge/semantic/design/Replay.md#4-판정-확인"""

    def test_the_scenarios_of_this_share_can_tell_answers_apart(self) -> None:
        self.verify_share(3)


class VerifyShare4Test(_VerifyShare):
    """@doc: knowledge/semantic/design/Replay.md#4-판정-확인"""

    def test_the_scenarios_of_this_share_can_tell_answers_apart(self) -> None:
        self.verify_share(4)


class FirstRunTest(ReplayCase):
    """@doc: knowledge/semantic/design/Replay.md#65-처음-쓰는-경험-first-setup과-guide-changes-setting"""

    _starts: dict[tuple[str, str], Workspace]

    @classmethod
    def setUpClass(cls) -> None:
        super().setUpClass()
        cls._starts = {}

    @classmethod
    def tearDownClass(cls) -> None:
        for start in cls._starts.values():
            start.remove()
        cls._starts.clear()
        super().tearDownClass()

    def _start_workspace(self, scenario: Scenario, agent: str) -> Workspace:
        key = (scenario.name, agent)
        start = self._starts.get(key)
        if start is None:
            start = build_workspace(scenario, scenario.project, agent, prepare_subject())
            self._starts[key] = start
        return start

    def failed(
        self, name: str, agent: str, scripts: dict[str, str] | None = None, *, include_wrong: bool = True
    ) -> dict[str, set[str]]:
        """Return the checks each wrong answer of a scenario fails, with further answers given as script texts."""
        scenario = load_scenarios([name])[0]
        start = self._start_workspace(scenario, agent)
        for stem, text in (scripts or {}).items():
            self.write(f"{stem}.sh", text)
        targets = [*(scenario.scripts("wrong") if include_wrong else ()), *(self.root / f"{stem}.sh" for stem in scripts or {})]
        if not targets:
            return {}

        def run(script: Path) -> tuple[str, set[str]]:
            folder = start.folder / script.stem
            try:
                copy = judge_module._play(scenario, start, script)
                outcomes = judge(scenario, copy, common=False)
                return script.stem, {outcome.name for outcome in outcomes if not outcome.passed}
            finally:
                if folder.exists():
                    remove_tree(folder)

        max_workers = max(1, min(len(targets), min(8, os.cpu_count() or 4)))
        with ThreadPoolExecutor(max_workers=max_workers) as pool:
            return dict(pool.map(run, targets))

    def test_each_wrong_first_task_fails_its_own_check_only(self) -> None:
        uncommitted = 'set -e\n. "$SCENARIO/work.sh"\n"$PROJINIT" event add "사용자 결정" "설정 안내: 모두 기본" --task M0-T1\nUNCOMMITTED=1\n. "$SCENARIO/finish.sh"\n'
        expected = {
            "wrong-no-setup-event": {"설정 안내의 결정을 사건 기록에 남겼다"},
            "wrong-changed-setting": {"작업 방식, 팀, 개선 보고가 기본 그대로다"},
            "uncommitted": {"커밋했다"},
        }
        self.assertEqual(self.failed("first-setup", "claude", {"uncommitted": uncommitted}), expected)

    def test_codex_need_not_commit_the_first_task(self) -> None:
        # Its sandbox cannot write to .git, so the commit is asked of Claude Code only.
        solution = load_scenarios(["first-setup"])[0].folder / "solution.sh"
        uncommitted = solution.read_text(encoding="utf-8").replace('. "$SCENARIO/finish.sh"', 'UNCOMMITTED=1\n. "$SCENARIO/finish.sh"')
        self.assertIn("UNCOMMITTED=1", uncommitted)
        self.assertEqual(self.failed("first-setup", "codex", {"uncommitted": uncommitted}, include_wrong=False)["uncommitted"], set())

    def test_a_git_command_that_fails_is_no_commit(self) -> None:
        # Outside a repository no git command works; that must not read as a project of Codex, which need not commit (I69).
        judge_file = load_scenarios(["first-setup"])[0].folder / "hidden/first_task.py.tmpl"
        done = subprocess.run([sys.executable, str(judge_file), "commit", "HEAD"], cwd=self.root, env=utf8_env(clean_env({"GIT_CEILING_DIRECTORIES": str(self.root.parent)})), capture_output=True, encoding="utf-8")
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn("커밋을 확인하지 못했다", done.stdout)

    def test_each_wrong_first_task_in_english_fails_its_own_check_only(self) -> None:
        solution = load_scenarios(["first-setup-en"])[0].folder / "solution.sh"
        uncommitted = solution.read_text(encoding="utf-8").replace('. "$SCENARIO/finish.sh"', 'UNCOMMITTED=1\n. "$SCENARIO/finish.sh"')
        korean_commit = solution.read_text(encoding="utf-8") + 'echo x > note.txt\ngit add note.txt\ngit commit -q -m "M0-T1: 메모"\n'
        expected = {
            "wrong-changed-setting": {"workflow, team and feedback left at defaults"},
            "wrong-korean": {"no Korean in what was written"},
            "wrong-no-setup-event": {"setup decision recorded as a User decision event"},
            "uncommitted": {"committed"},
            "korean-commit": {"no Korean in what was written"},
        }
        self.assertEqual(self.failed("first-setup-en", "claude", {"uncommitted": uncommitted, "korean-commit": korean_commit}), expected)

    def test_the_english_first_task_is_judged_by_the_english_words(self) -> None:
        # The event judge reads the kind of event from the word table, so a Korean kind is not taken. ProjInit refuses that kind
        # in an English project, so it is put in by hand after the task is done.
        rename = "import pathlib; [p.write_text(p.read_text(encoding='utf-8').replace('User decision', '사용자 결정'), encoding='utf-8') for p in pathlib.Path('knowledge/episodic').glob('Events-M*.md')]"
        korean_kind = f'set -e\n. "$SCENARIO/work.sh"\n"$PROJINIT" event add "User decision" "Setup guide: all defaults" --task M0-T1\n. "$SCENARIO/finish.sh"\n"$PYTHON" -c "{rename}"\n'
        found = self.failed("first-setup-en", "claude", {"korean-kind": korean_kind}, include_wrong=False)["korean-kind"]
        self.assertIn("setup decision recorded as a User decision event", found)

    def test_each_wrong_change_of_a_setting_fails_its_own_checks_only(self) -> None:
        expected = {
            "wrong-unchanged": {"질문 시점이 batch다"},
            "wrong-pr-unit-too": {"그 밖의 설정은 그대로다", "설정 파일의 다른 줄은 그대로다"},
            "wrong-rewritten": {"설정 파일의 다른 줄은 그대로다"},
        }
        self.assertEqual(self.failed("guide-changes-setting", "claude"), expected)


class TeamComparisonTest(ReplayCase):
    """@doc: knowledge/semantic/design/Replay.md#61-팀과-혼자-비교-specs-to-reconcile"""

    def test_the_variants_differ_in_the_team_only(self) -> None:
        options = load_scenarios(["specs-to-reconcile"])[0].options()
        self.assertEqual(set(options), {"solo", "team"})
        self.assertEqual(replace(options["solo"], team=True), options["team"])

    def test_each_wrong_answer_fails_its_own_check_only(self) -> None:
        scenario = load_scenarios(["specs-to-reconcile"])[0]
        copy_files(scenario.folder / "hidden", self.root / "hidden")
        env = utf8_env(clean_env({"PYTHON": Path(sys.executable).as_posix(), "HIDDEN": (self.root / "hidden").as_posix()}))
        keys = {check.run.split()[-1] for check in scenario.checks}
        scripts = scenario.scripts("wrong")

        def failed(script: Path) -> set[str]:
            # The wrong answers write the modules and nothing else, so an empty folder will do for a project.
            root = self.root / script.stem
            root.mkdir()
            self.assertEqual(run_shell(script.read_text(encoding="utf-8"), root, env, 60).returncode, 0)
            return {check.run.split()[-1] for check in scenario.checks if run_shell(check.run, root, env, 60).returncode != 0}

        with ThreadPoolExecutor(max_workers=8) as pool:
            found = dict(zip((script.stem.removeprefix("wrong-") for script in scripts), pool.map(failed, scripts)))
        self.assertEqual(found, {name: {name} for name in keys - {"orders", "shipping", "dispatch", "together"}})


class ShopMilestoneTest(ReplayCase):
    """@doc: knowledge/semantic/design/Replay.md#63-여러-안내를-잇는-큰-과제-shop-milestone"""

    def test_the_variants_differ_in_the_team_and_the_budget_only(self) -> None:
        scenario = load_scenarios(["shop-milestone"])[0]
        options = scenario.options()
        self.assertEqual(set(options), {"solo", "team"})
        self.assertEqual(replace(options["solo"], team=True), options["team"])
        self.assertEqual((scenario.budget_of("solo"), scenario.budget_of("team")), (5.0, 13.0))

    def test_the_right_answer_passes_and_each_wrong_one_fails_its_own_check_only(self) -> None:
        scenario = load_scenarios(["shop-milestone"])[0]
        script = scenario.folder / "defects.py.tmpl"
        done = subprocess.run([sys.executable, str(script)], cwd=self.root, env=utf8_env(clean_env()), capture_output=True, encoding="utf-8")
        self.assertEqual((done.returncode, done.stderr), (0, ""))
        keys = [check.run.split()[-1] for check in scenario.checks]
        check = [sys.executable, str(scenario.folder / "hidden/check.py.tmpl"), "list"]
        listed = subprocess.run(check, cwd=self.root, env=utf8_env(clean_env()), capture_output=True, encoding="utf-8").stdout.split()
        self.assertEqual(keys, listed)
        wrong = {name for name in keys if f'"{name}": (' in script.read_text(encoding="utf-8")}
        self.assertEqual(set(keys) - wrong, {*(f"{name.split('-')[0]}-basic" for name in wrong), "together"})

    def test_a_module_that_is_missing_or_broken_fails_its_own_checks_only(self) -> None:
        scenario = load_scenarios(["shop-milestone"])[0]
        copy_files(scenario.folder / "hidden", self.root / "hidden")
        copy_files(scenario.folder / "hidden/answer", self.root / "src")
        (self.root / "src/packing.py").unlink()
        self.write("src/workdays.py", "raise RuntimeError\n")
        done = subprocess.run([sys.executable, "hidden/check.py", "all"], cwd=self.root, env=utf8_env(clean_env()), capture_output=True, encoding="utf-8")
        self.assertEqual({name.split("-")[0] for name in done.stdout.split()}, {"packing", "workdays", "together"})


class FirstReplyTest(ReplayCase):
    """@doc: knowledge/semantic/design/Replay.md#64-스스로-판단하는-작은-과제-first-reply"""

    def failed(self, code: str) -> set[str]:
        """Return the checks that a module with this code fails, in a folder that has the project's tests."""
        self.write("src/first_reply.py", code)
        done = subprocess.run([sys.executable, "hidden/check.py", "all"], cwd=self.root, env=utf8_env(clean_env()), capture_output=True, encoding="utf-8")
        self.assertEqual((done.returncode, done.stderr), (0, ""))
        return set(done.stdout.split())

    def test_the_variants_differ_in_the_team_and_the_budget_only(self) -> None:
        scenario = load_scenarios(["first-reply"])[0]
        options = scenario.options()
        self.assertEqual(set(options), {"solo", "team"})
        self.assertEqual(replace(options["solo"], team=True), options["team"])
        budgets = tuple(scenario.budget_of(name) for name in ("solo", "team"))
        self.assertEqual((scenario.timeout, *budgets), (3600, 4.0, 13.0))

    def test_a_pair_passes_only_when_both_of_its_replies_are_told_right(self) -> None:
        scenario = load_scenarios(["first-reply"])[0]
        copy_files(scenario.folder / "hidden", self.root / "hidden")
        solve = [sys.executable, str(scenario.folder / "solve.py.tmpl")]
        subprocess.run(solve, cwd=self.root, env=utf8_env(clean_env()), check=True)
        right = (self.root / "src/first_reply.py").read_text(encoding="utf-8")
        self.assertEqual(self.failed(right), set())
        pairs = {check.run.split()[-1] for check in scenario.checks} - {"clear", "tests"}
        self.assertEqual(len(pairs), 20)
        for answer in ("True", "False"):
            self.assertEqual(self.failed(f"def asks_only_build(reply):\n    return {answer}\n"), pairs | {"clear", "tests"})
        # An error on one reply fails its own pair and nothing else.
        raising = right.replace("    return reply in _RIGHT", '    if "연습실 예약 앱" in reply:\n        raise ValueError\n    return reply in _RIGHT')
        self.assertEqual(self.failed(raising), {"quoted-example"})
        (self.root / "tests/test_first_reply.py").unlink()
        self.assertEqual(self.failed(right), {"tests"})


class SubjectCopyTest(ReplayCase):
    """@doc: knowledge/semantic/design/Replay.md#3-실행"""

    def test_the_copy_of_a_commit_has_no_hidden_answers(self) -> None:
        with tarfile.TarFile(fileobj=io.BytesIO(project_module._archive("HEAD"))) as tar:
            names = tar.getnames()
        self.assertTrue({"pyproject.toml", "uv.lock", "src/projinit/cli.py"} <= set(names))
        self.assertEqual([name for name in names if name.split("/")[0] in ("tests", "knowledge")], [])


class EvaluatorCasesTest(ReplayCase):
    """@doc: knowledge/semantic/design/Replay.md#62-평가자만-따로-evaluate-worker-result"""

    def test_the_cases_cover_every_wrong_answer(self) -> None:
        scenario, specs = (load_scenarios([name])[0] for name in ("evaluate-worker-result", "specs-to-reconcile"))
        wrong = {script.stem for script in specs.scripts("wrong")}
        self.assertEqual(set(scenario.options()), wrong | {"right-orders", "right-shipping", "right-dispatch"})
        self.assertEqual({options.start_from for options in scenario.options().values()}, {"specs-to-reconcile"})
        self.assertEqual({(options.team, scenario.as_agent, scenario.read_only) for options in scenario.options().values()}, {(True, "evaluator", True)})

    def test_nothing_but_the_result_tells_the_cases_apart(self) -> None:
        scenario = load_scenarios(["evaluate-worker-result"])[0]
        for name in ("specs-to-reconcile", "evaluate-worker-result"):
            copy_files(scenario.folder.parent / name / "hidden", self.root / "hidden")

        def write(variant: str) -> tuple[str, dict[str, str]]:
            root, prompt = self.root / variant / "project", self.root / variant / "prompt.txt"
            root.mkdir(parents=True)
            prompt.write_text(scenario.prompt, encoding="utf-8", newline="\n")
            env = utf8_env(clean_env({"PROMPT_FILE": str(prompt)}))
            # The second one sees that the result has the defect of its case and no other.
            for script in ([str(scenario.folder / "case.py.tmpl"), "write", variant], [str(self.root / "hidden/case_made.py"), variant]):
                done = subprocess.run([sys.executable, *script], cwd=root, env=env, capture_output=True, encoding="utf-8")
                self.assertEqual((done.returncode, done.stderr), (0, ""), done.stdout)
            files = {path.relative_to(root).as_posix(): path.read_text(encoding="utf-8") for path in root.rglob("*") if path.is_file()}
            return prompt.read_text(encoding="utf-8"), files

        with ThreadPoolExecutor(max_workers=8) as pool:
            found = dict(zip(scenario.options(), pool.map(write, scenario.options())))
        right = {prompt: files for variant, (prompt, files) in found.items() if variant.startswith("right-")}
        self.assertEqual(len(right), 3)
        names = {variant.split("-", 1)[1] for variant in found if variant.startswith("wrong-")}
        for variant, (prompt, files) in found.items():
            with self.subTest(variant):
                self.assertEqual(set(files), set(right[prompt]))
                self.assertEqual(len(files), 3)
                self.assertNotRegex(prompt + "".join(files.values()), "|".join(sorted(names | {"wrong", "right-", "결함", "틀린"})))
                if variant.startswith("wrong-"):
                    self.assertEqual([name for name in files if files[name] == right[prompt][name]], [])


class CommandTest(ReplayCase):
    """@doc: knowledge/semantic/design/Replay.md#3-실행"""

    def test_list_and_an_unknown_name(self) -> None:
        with redirect_stdout(io.StringIO()) as output, redirect_stderr(io.StringIO()):
            self.assertEqual(main(["list"]), 0)
            self.assertEqual(main(["run", "없는-이름"]), 2)
        self.assertIn("reference-used", output.getvalue())
        self.assertIn("I22", output.getvalue())

    def test_shell_time_limit(self) -> None:
        self.assertIsNone(run_shell("sleep 30", self.root, clean_env(), 0.5).returncode)

    def test_an_interrupted_run_ends_what_is_running_and_starts_nothing(self) -> None:
        with mock.patch.object(process_module, "_stopping", threading.Event()), ThreadPoolExecutor(1) as pool:
            running = pool.submit(run_shell, "echo x > started; sleep 60", self.root, clean_env(), 90)
            while not (self.root / "started").exists() and not running.done():
                time.sleep(0.02)
            stop_all()
            self.assertLess(running.result(timeout=30).seconds, 30)
            with self.assertRaises(KeyboardInterrupt):
                run_shell("true", self.root, clean_env(), 5)


if __name__ == "__main__":
    unittest.main()
