"""Tests of the status command (status.py): the eight lines, the newer version, and what it does when it cannot read.

@doc: knowledge/semantic/design/Guide.md#33-projinit-status
@doc: knowledge/semantic/design/Guide.md#34-새-버전-여부
"""

import contextlib
import io
import json
import subprocess
import unittest
from pathlib import Path
from unittest import mock

from projinit import help as guide, status
from projinit.config import load_project
from tests.support import RepoTestCase

_SETTINGS = '[projinit]\nversion = "0.13.0"\nsource = "git+https://example.com/ProjInit"\nagents = ["claude", "codex"]\n'
_TAGS = "aaa\trefs/tags/v0.9.0\nbbb\trefs/tags/v0.14.2\nccc\trefs/tags/v0.14.2^{}\nddd\trefs/tags/v0.2.10\neee\trefs/tags/nightly\n"
_ONGOING = "# 진행 중\n\n## M1-T2 로그인 화면 구현\n\n- 시작일: 2026-01-01\n\n### 계획\n- 화면\n"
_REVIEWS = "# 검토 대기\n\n- [ ] R1 이름\n  - 작업: M1-T2\n- [x] R2 문구\n  - 작업: M1-T2\n- [ ] R3 기본값\n  - 작업: M1-T2\n"


def _run(*args: str) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = status.main(list(args))
    return code, out.getvalue(), err.getvalue()


class _StatusCase(RepoTestCase):
    def setUp(self) -> None:
        super().setUp()
        # No test may reach the network: every call to the remote goes through this stand-in.
        patcher = mock.patch.object(status, "remote_tags", return_value=_TAGS)
        self.remote = patcher.start()
        self.addCleanup(patcher.stop)

    def files(self) -> set[Path]:
        return {path for path in self.root.rglob("*") if path.is_file()}


class StatusTests(_StatusCase):
    """The lines of the status as text and as JSON.

    @doc: knowledge/semantic/design/Guide.md#33-projinit-status
    """

    def test_shows_the_nine_lines_each_with_its_help_topic_and_writes_nothing(self) -> None:
        self.write("projinit.toml", _SETTINGS + '\n[workflow]\npr_unit = "milestone"\nupgrade_pr = false\n\n[feedback]\nmode = "batch"\n')
        self.write("reference/spec.md", "x\n")
        self.write("reference/api/a.md", "x\n")
        self.write("private/contract.md", "x\n")
        self.write("knowledge/episodic/Ongoing.md", _ONGOING)
        self.write("knowledge/prospective/ReviewQueue.md", _REVIEWS)
        before = self.files()
        code, out, err = _run("--root", str(self.root))
        self.assertEqual((code, err), (0, ""))
        self.assertEqual(self.files(), before)
        lines = out.splitlines()
        self.assertEqual(lines[0], "# ProjInit 상태")
        prefix = "uvx --from git+https://example.com/ProjInit@v0.13.0 projinit help"
        self.assertEqual(
            lines[2:],
            [
                f"- 버전: 0.13.0 (새 버전 0.14.2이 있음) (`{prefix} upgrade`)",
                f"- 에이전트: claude, codex (`{prefix} agents`)",
                f"- 지금 에이전트: 모름(에이전트 밖에서 실행) (`{prefix} agents`)",
                f"- 작업 방식: PR 단위 milestone, 질문 시점 now, 갱신 PR 끔 (`{prefix} workflow`)",
                f"- 팀: 끔 (`{prefix} team`)",
                f"- 자료 폴더: reference/ 2개, legacy/ 0개, private/ 1개 (`{prefix} materials`)",
                f"- 개선 보고: 모드 batch, 보내지 않은 초안 0개 (`{prefix} feedback`)",
                f"- 검토 대기: 남은 항목 2개 (`{prefix} workflow`)",
                f"- 진행 중: M1-T2 로그인 화면 구현, 자율 실행 아님 (`{prefix} workflow`)",
            ],
        )
        self.remote.assert_called_once_with("https://example.com/ProjInit")

    def test_every_line_names_an_existing_topic(self) -> None:
        self.write("projinit.toml", _SETTINGS)
        lines = status.read_status(load_project(self.root), offline=True)
        self.assertEqual([line.label for line in lines], ["버전", "에이전트", "지금 에이전트", "작업 방식", "팀", "자료 폴더", "개선 보고", "검토 대기", "진행 중"])
        for line in lines:
            self.assertIn(line.topic, guide.TOPICS)

    def test_team_line_counts_roles_and_slots(self) -> None:
        self.write("projinit.toml", _SETTINGS + '\n[team]\nenabled = true\nslots = 5\n\n[team.roles.core]\npaths = ["src/**"]\n')
        _, out, _ = _run("--root", str(self.root), "--offline")
        self.assertIn("- 팀: 켬, 역할 1개, 작업자 칸 5개 (", out)

    def test_json_gives_the_same_values(self) -> None:
        self.write("projinit.toml", _SETTINGS)
        self.write("knowledge/episodic/Ongoing.md", _ONGOING)
        code, out, _ = _run("--root", str(self.root), "--json")
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(list(data), ["version", "agents", "current_agent", "workflow", "team", "materials", "feedback", "reviews", "ongoing"])
        self.assertEqual(data["version"], {"project": "0.13.0", "latest": "0.14.2", "newer": True})
        self.assertEqual(data["workflow"], {"pr_unit": "task", "questions": "now", "upgrade_pr": True, "upgrade_pr_problems": None})
        self.assertEqual(data["team"], {"enabled": False, "roles": 0, "slots": 4})
        self.assertEqual(data["materials"], {"reference": 0, "legacy": 0, "private": 0})
        self.assertEqual(data["ongoing"], {"works": [{"id": "M1-T2", "title": "로그인 화면 구현"}], "run": None})

    def test_folder_that_is_not_initialized_fails_and_points_to_the_start_topic(self) -> None:
        code, out, err = _run("--root", str(self.root))
        self.assertEqual((code, out), (1, ""))
        self.assertIn("초기화하지 않은 폴더", err)
        self.assertIn("projinit help start", err)
        self.remote.assert_not_called()

    def test_settings_that_cannot_be_read_fail(self) -> None:
        self.write("projinit.toml", "[workflow]\npr_unit = 3\n")
        code, out, _ = _run("--root", str(self.root))
        self.assertEqual(code, 1)
        self.assertIn("설정 오류", out)

    def test_line_that_cannot_be_read_says_so_and_the_rest_stays(self) -> None:
        self.write("projinit.toml", _SETTINGS)
        with mock.patch.object(status, "material_files", side_effect=OSError("boom")):
            code, out, _ = _run("--root", str(self.root), "--offline")
            data = json.loads(_run("--root", str(self.root), "--offline", "--json")[1])
        self.assertEqual(code, 0)
        self.assertIn("- 자료 폴더: 확인하지 못함 (", out)
        self.assertIn("- 에이전트: claude, codex (", out)
        self.assertIsNone(data["materials"])
        self.assertEqual(data["agents"], ["claude", "codex"])


class NewerVersionTests(_StatusCase):
    """Whether a newer version exists, asked of the remote only when the status is shown.

    @doc: knowledge/semantic/design/Guide.md#34-새-버전-여부
    """

    def test_latest_version_is_the_highest_version_tag(self) -> None:
        self.assertEqual(status.latest_version(_TAGS), "0.14.2")
        self.assertEqual(status.latest_version("aaa\trefs/tags/v0.9.0\nbbb\trefs/tags/v0.10.0\n"), "0.10.0")
        self.assertIsNone(status.latest_version("aaa\trefs/tags/nightly\n"))

    def test_same_version_is_the_latest(self) -> None:
        self.write("projinit.toml", _SETTINGS.replace("0.13.0", "0.14.2"))
        _, out, _ = _run("--root", str(self.root))
        self.assertIn("- 버전: 0.14.2 (최신) (", out)

    def test_failed_remote_says_the_newer_version_is_unknown(self) -> None:
        self.write("projinit.toml", _SETTINGS)
        self.remote.return_value = None
        code, out, _ = _run("--root", str(self.root))
        self.assertEqual(code, 0)
        self.assertIn("- 버전: 0.13.0 (새 버전 확인하지 못함) (", out)
        data = json.loads(_run("--root", str(self.root), "--json")[1])
        self.assertEqual(data["version"], {"project": "0.13.0", "latest": None, "newer": None})

    def test_offline_does_not_ask(self) -> None:
        self.write("projinit.toml", _SETTINGS)
        _, out, _ = _run("--root", str(self.root), "--offline")
        self.assertIn("- 버전: 0.13.0 (새 버전은 묻지 않음) (", out)
        self.remote.assert_not_called()


class RemoteTagsTests(unittest.TestCase):
    """The one call to git, with the three second limit.

    @doc: knowledge/semantic/design/Guide.md#34-새-버전-여부
    """

    def test_asks_git_for_the_tags_with_the_time_limit(self) -> None:
        done = subprocess.CompletedProcess([], 0, stdout=_TAGS, stderr="")
        with mock.patch.object(status.subprocess, "run", return_value=done) as run:
            self.assertEqual(status.remote_tags("https://example.com/ProjInit"), _TAGS)
        self.assertEqual(run.call_args.args[0], ["git", "ls-remote", "--tags", "https://example.com/ProjInit"])
        self.assertEqual(run.call_args.kwargs["timeout"], 3)

    def test_timeout_failure_and_missing_git_give_none(self) -> None:
        failed = subprocess.CompletedProcess([], 128, stdout="", stderr="fatal")
        for effect in (subprocess.TimeoutExpired("git", 3), FileNotFoundError("git"), [failed]):
            with self.subTest(effect=effect), mock.patch.object(status.subprocess, "run", side_effect=effect):
                self.assertIsNone(status.remote_tags("https://example.com/ProjInit"))
