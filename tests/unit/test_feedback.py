"""Tests of the improvement report drafts and the feedback command (feedback.py).

@doc: knowledge/semantic/design/Learning.md#15-테스트-m19-t4
"""

import contextlib
import io
import json
import os
import subprocess
from pathlib import Path
from unittest import mock

from projinit import cli, feedback, init
from projinit.config import ConfigError, load_project
from projinit.feedback import FEEDBACK_REPO, feedback_candidates, find_problems, issue_body, issue_link, list_drafts, read_draft, remote_names
from projinit.signals import record_signals, report_signals
from tests.support import RepoTestCase

_KEY = "check_docs: 깨진 링크: <값>"
_EVENTS = "knowledge/episodic/Events-M1.md"


class _FeedbackCase(RepoTestCase):
    def setUp(self) -> None:
        super().setUp()
        clean = {key: value for key, value in os.environ.items() if key not in ("GIT_INDEX_FILE", "GIT_DIR", "GIT_WORK_TREE")}
        patcher = mock.patch.dict(os.environ, clean, clear=True)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.git("init", "-q")
        self.git("config", "user.email", "hong@example.com")
        self.git("config", "user.name", "Hong Gildong")
        self.git("remote", "add", "origin", "git@github.com:acme/secret-app.git")
        self.mode("now")

    def git(self, *args: str) -> str:
        return subprocess.run(["git", "-C", str(self.root), *args], check=True, capture_output=True, encoding="utf-8").stdout

    def mode(self, value: str) -> None:
        self.write("projinit.toml", f'[feedback]\nmode = "{value}"\n')

    def signal(self, kind: str, key: str, times: int, detail: str = "knowledge/a.md:3: 깨진 링크: 'b.md#x'") -> None:
        record_signals(self.root, [(kind, key, detail)] * times)

    def run_feedback(self, *args: str, stdin: str = "") -> tuple[int, str]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out), mock.patch("sys.stdin", io.StringIO(stdin)):
            code = cli.main(["feedback", "--root", str(self.root), *args])
        return code, out.getvalue()

    def ready_draft(self) -> None:
        self.signal("check-fail", _KEY, 3)
        self.assertEqual(self.run_feedback("draft", "--signal", _KEY)[0], 0)
        self.run_feedback("edit", "F1", "--field", "symptom", stdin="문서 링크 검사가 옳은 링크를 깨졌다고 한다.\n")
        self.run_feedback("edit", "F1", "--field", "evidence", stdin="신호 세 번\n")


class ModeTest(_FeedbackCase):
    """@doc: knowledge/semantic/design/Learning.md#141-설정과-명령"""

    def test_mode_defaults_to_off_and_rejects_unknown_values(self) -> None:
        self.write("projinit.toml", "")
        self.assertEqual(load_project(self.root).config.feedback, "off")
        self.mode("loud")
        with self.assertRaises(ConfigError):
            load_project(self.root)

    def test_feedback_mode_command_keeps_other_lines(self) -> None:
        self.write("projinit.toml", '[check]\ncommands = ["x"]\n')
        self.assertEqual(self.run_feedback("--mode", "batch")[0], 0)
        config = load_project(self.root).config
        self.assertEqual((config.feedback, config.check_commands), ("batch", ("x",)))
        self.assertIn("mode = batch", self.run_feedback()[1])
        self.run_feedback("--mode", "off")
        self.assertEqual(load_project(self.root).config.feedback, "off")

    def test_init_feedback_sets_the_mode(self) -> None:
        folder = self.root / "new"
        folder.mkdir()
        with contextlib.redirect_stdout(io.StringIO()):
            code = init.main(["--root", str(folder), "--repository", "o/r", "--feedback", "batch"])
        self.assertEqual(code, 0)
        self.assertEqual(load_project(folder).config.feedback, "batch")
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(init.main(["--root", str(folder), "--refresh-common", "--feedback", "now"]), 1)


class CandidateTest(_FeedbackCase):
    """@doc: knowledge/semantic/design/Learning.md#142-초안-거리"""

    def test_repeated_projinit_signals_and_common_rule_events(self) -> None:
        self.signal("check-fail", _KEY, 3)
        self.signal("upgrade-fix", "AGENTS.md", 3)
        self.signal("stop-limit", "stop-limit", 4)
        self.signal("auto-reject", "core: uv run pytest", 5)
        self.signal("check-fail", "check_tasks: 두 번", 2)
        self.write(
            _EVENTS,
            "# 사건 기록\n\n"
            "- E1 사용자 결정: 규칙과 다르게 정함\n  - 날짜: 2026-12-20\n  - 규칙: TaskRule#4.10\n"
            "- E2 사용자 결정: 프로젝트 규칙 우회\n  - 날짜: 2026-12-21\n  - 규칙: LocalRule#1\n",
        )
        found = [(candidate.kind, candidate.key, candidate.count) for candidate in feedback_candidates(load_project(self.root))]
        self.assertEqual(
            found,
            [("check-fail", _KEY, 3), ("stop-limit", "stop-limit", 4), ("upgrade-fix", "AGENTS.md", 3), ("규칙", "TaskRule#4.10", 1)],
        )
        rule = feedback_candidates(load_project(self.root))[-1]
        self.assertIn("규칙과 다르게 정함", rule.detail)


class DraftTest(_FeedbackCase):
    """@doc: knowledge/semantic/design/Learning.md#143-초안-파일"""

    def test_skeleton_and_no_second_draft(self) -> None:
        self.signal("check-fail", _KEY, 3)
        code, out = self.run_feedback("draft", "--signal", _KEY)
        self.assertEqual((code, out), (0, "feedback: F1을(를) 만들었다\n"))
        draft = list_drafts(self.root)[0]
        self.assertEqual(draft.path, self.root / ".git/projinit/feedback/F1.md")
        self.assertEqual((draft.state, draft.kind, draft.key, draft.count), ("초안", "check-fail", _KEY, 3))
        self.assertEqual(draft.fields["title"], _KEY)
        self.assertTrue(draft.fields["version"])
        self.assertIn(f"신호: check-fail '{_KEY}' 3번", draft.fields["evidence"])
        self.assertIn("처음 문제 문장: knowledge/a.md:3", draft.fields["evidence"])
        self.assertEqual(self.run_feedback("draft", "--signal", _KEY)[1], "feedback: F1을(를) 이미 만들어 두었다\n")
        self.assertEqual(len(list_drafts(self.root)), 1)

    def test_draft_needs_a_candidate_and_feedback_on(self) -> None:
        self.signal("check-fail", _KEY, 2)
        self.assertIn("초안 거리가 아님", self.run_feedback("draft", "--signal", _KEY)[1])
        self.signal("check-fail", _KEY, 1)
        self.mode("off")
        code, out = self.run_feedback("draft", "--signal", _KEY)
        self.assertEqual(code, 1)
        self.assertIn("개선 보고가 꺼져 있다", out)

    def test_edit_reads_stdin_and_keeps_headings_apart(self) -> None:
        self.ready_draft()
        self.run_feedback("edit", "F1", "--field", "reproduce", stdin="## 단계\n1. 링크를 쓴다\n")
        draft = read_draft(self.root / ".git/projinit/feedback/F1.md")
        self.assertEqual(draft.fields["reproduce"], "## 단계\n1. 링크를 쓴다")
        self.assertEqual(draft.fields["symptom"], "문서 링크 검사가 옳은 링크를 깨졌다고 한다.")
        with contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            self.run_feedback("edit", "F1", "--field", "secret")
        self.assertIn("없는 초안", self.run_feedback("edit", "F9", "--field", "title")[1])

    def test_show_prints_what_is_sent(self) -> None:
        self.ready_draft()
        out = self.run_feedback("show", "F1")[1]
        self.assertTrue(out.startswith(f"제목: [개선 보고] {_KEY}\n"))
        self.assertIn("### 증상\n\n문서 링크 검사가", out)
        self.assertIn("### 재현\n\n_No response_", out)
        self.assertNotIn("상태", out)


class CheckTest(_FeedbackCase):
    """@doc: knowledge/semantic/design/Learning.md#145-거르기-검사"""

    def problems(self, text: str) -> list[tuple[str, str]]:
        self.run_feedback("edit", "F1", "--field", "proposal", stdin=text)
        draft = read_draft(self.root / ".git/projinit/feedback/F1.md")
        return [(kind, value) for field, _, kind, value in find_problems(load_project(self.root), draft) if field == "proposal"]

    def test_clean_draft_passes(self) -> None:
        self.ready_draft()
        self.assertEqual(self.run_feedback("check", "F1"), (0, "feedback: F1 거르기 검사 통과\n"))

    def test_the_four_kinds_are_caught_with_their_place(self) -> None:
        self.ready_draft()
        self.assertEqual(self.problems("연락: kim@corp.io"), [("이메일", "kim@corp.io")])
        self.assertIn(("git 설정의 이름·이메일", "Hong Gildong"), self.problems("hong gildong이 봄"))
        self.assertIn(("키 모양 문자열", "ghp_abcDEF123"), self.problems("토큰 ghp_abcDEF123"))
        self.assertEqual(self.problems("sk-live1234 와 AKIAABCDEFGH12"), [("키 모양 문자열", "sk-live1234"), ("키 모양 문자열", "AKIAABCDEFGH12")])
        self.assertEqual(self.problems("해시 " + "a" * 40), [("키 모양 문자열", "a" * 40)])
        self.assertEqual(self.problems("b64 QWxhZGRpbjpvcGVuIHNlc2FtZQ9xYz1234abcdEFGH"), [("키 모양 문자열", "QWxhZGRpbjpvcGVuIHNlc2FtZQ9xYz1234abcdEFGH")])
        self.assertEqual(self.problems("긴 경로 src/projinit/templates/knowledge/procedural/TaskRule"), [])
        self.assertEqual(self.problems("파일 /Users/kim/x.md"), [("절대 경로", "/Users/kim/x.md")])
        self.assertEqual(self.problems(r"파일 C:\work\x.md"), [("절대 경로", r"C:\work\x.md")])
        self.assertEqual(self.problems("https://example.com/a 는 괜찮다"), [])
        self.assertEqual(self.problems("자료 private/notes.md"), [("private/ 경로", "private/notes.md")])
        self.assertEqual(self.problems("Acme의 저장소 secret-app"), [("프로젝트 이름", "acme"), ("프로젝트 이름", "secret-app")])
        self.assertEqual(self.problems(f"폴더 {self.root.name}"), [("프로젝트 이름", self.root.name)])
        self.assertEqual(self.problems("ProjInit의 qazcdesnu 저장소"), [])

    def test_failures_show_where(self) -> None:
        self.ready_draft()
        self.run_feedback("edit", "F1", "--field", "reproduce", stdin="첫 줄\n/home/kim/app에서\n")
        self.run_feedback("edit", "F1", "--field", "symptom", stdin="")
        code, out = self.run_feedback("check", "F1")
        self.assertEqual(code, 1)
        self.assertIn("reproduce:2: 절대 경로: '/home/kim/app에서'", out)
        self.assertIn("symptom:1: 필수 칸이 비었음: 'symptom'", out)
        self.assertIn("feedback: F1 문제 2건", out)


class NoticeTest(_FeedbackCase):
    """@doc: knowledge/semantic/design/Learning.md#144-되풀이-신호에서-초안-만들기"""

    def third(self) -> str:
        project = load_project(self.root)
        report_signals(project, [("check-fail", _KEY, "x")] * 2)
        return report_signals(project, [("check-fail", _KEY, "x")])

    def test_off_makes_nothing(self) -> None:
        self.mode("off")
        self.assertNotIn("개선 보고", self.third())
        self.assertEqual(list_drafts(self.root), [])

    def test_batch_drafts_quietly(self) -> None:
        self.mode("batch")
        self.assertNotIn("개선 보고", self.third())
        self.assertEqual([draft.id for draft in list_drafts(self.root)], ["F1"])
        self.assertIn("F1 [초안] [개선 보고]", self.run_feedback("list")[1])

    def test_now_drafts_and_says_what_next(self) -> None:
        notice = self.third()
        self.assertIn("개선 보고 초안 F1", notice)
        self.assertIn("사용자에게 그대로 보여 승인받았을 때만", notice)

    def test_other_kinds_do_not_draft(self) -> None:
        project = load_project(self.root)
        report_signals(project, [("auto-reject", "core: x", "x")] * 3)
        self.assertEqual(list_drafts(self.root), [])

    def test_list_shows_candidates_without_drafts(self) -> None:
        self.signal("upgrade-fix", "AGENTS.md", 3)
        self.assertIn("초안 거리: upgrade-fix 'AGENTS.md' 3번", self.run_feedback("list")[1])


class SendTest(_FeedbackCase):
    """@doc: knowledge/semantic/design/Learning.md#146-보내기"""

    def setUp(self) -> None:
        super().setUp()
        self.ready_draft()
        self.calls: list[tuple[list[str], str]] = []
        self.issues: list[dict] = []
        self.gh_fails = False

    def fake(self, args: list[str], stdin: str = "") -> subprocess.CompletedProcess[str]:
        if args[0] != "gh":
            return subprocess.run(args, input=stdin, capture_output=True, encoding="utf-8")
        self.calls.append((args, stdin))
        if self.gh_fails:
            return subprocess.CompletedProcess(args, 1, "", "인증 필요")
        if args[1:3] == ["issue", "list"]:
            return subprocess.CompletedProcess(args, 0, json.dumps(self.issues), "")
        return subprocess.CompletedProcess(args, 0, f"https://github.com/{FEEDBACK_REPO}/issues/9\n", "")

    def send(self, *args: str, gh: bool = True) -> tuple[int, str]:
        with mock.patch.object(feedback, "run_command", side_effect=self.fake), mock.patch.object(
            feedback.shutil, "which", return_value="/usr/bin/gh" if gh else None
        ):
            return self.run_feedback("send", "F1", *args)

    def state(self) -> str:
        return read_draft(self.root / ".git/projinit/feedback/F1.md").state

    def test_failed_check_sends_nothing(self) -> None:
        self.run_feedback("edit", "F1", "--field", "proposal", stdin="kim@corp.io")
        code, out = self.send()
        self.assertEqual(code, 1)
        self.assertIn("보내지 않았다", out)
        self.assertEqual((self.calls, self.state()), ([], "초안"))

    def test_creates_an_issue_when_none_is_alike(self) -> None:
        code, out = self.send()
        self.assertEqual(code, 0)
        search, create = self.calls
        self.assertEqual(search[0][:9], ["gh", "issue", "list", "--repo", FEEDBACK_REPO, "--label", "feedback", "--state", "all"])
        self.assertEqual(search[0][search[0].index("--search") + 1], "check_docs 깨진 링크")
        self.assertEqual(create[0][:3], ["gh", "issue", "create"])
        self.assertIn("--label", create[0])
        self.assertEqual(create[0][create[0].index("--title") + 1], f"[개선 보고] {_KEY}")
        self.assertEqual(create[1], issue_body(read_draft(self.root / ".git/projinit/feedback/F1.md")))
        self.assertEqual(self.state(), f"보냄 https://github.com/{FEEDBACK_REPO}/issues/9")
        self.assertIn("이미 '보냄", self.send()[1])

    def test_alike_issue_lets_the_user_choose(self) -> None:
        self.issues = [{"number": 4, "title": "[개선 보고] 깨진 링크", "url": "https://x/4"}]
        code, out = self.send()
        self.assertEqual(code, 1)
        self.assertIn("#4 [개선 보고] 깨진 링크 https://x/4", out)
        self.assertIn("--comment <번호>", out)
        self.assertEqual(self.state(), "초안")
        self.assertEqual(self.send("--comment", "4")[0], 0)
        self.assertEqual(self.calls[-1][0][:4], ["gh", "issue", "comment", "4"])
        self.assertTrue(self.state().startswith("보냄"))

    def test_new_skips_the_search(self) -> None:
        self.issues = [{"number": 4, "title": "같음", "url": "https://x/4"}]
        self.assertEqual(self.send("--new")[0], 0)
        self.assertEqual([call[0][2] for call in self.calls], ["create"])

    def test_gh_failure_keeps_the_draft(self) -> None:
        self.gh_fails = True
        code, out = self.send("--new")
        self.assertEqual(code, 1)
        self.assertIn("gh 실패: 인증 필요", out)
        self.assertEqual(self.state(), "초안")

    def test_without_gh_prints_the_filled_link(self) -> None:
        code, out = self.send(gh=False)
        self.assertEqual(code, 0)
        self.assertEqual(self.calls, [])
        link = out.strip().splitlines()[-1]
        self.assertTrue(link.startswith(f"https://github.com/{FEEDBACK_REPO}/issues/new?template=feedback.yml&title=%5B"))
        self.assertIn("&symptom=", link)
        self.assertNotIn("&reproduce=", link)
        self.assertEqual(link, issue_link(read_draft(self.root / ".git/projinit/feedback/F1.md")))
        self.assertEqual(self.state(), "링크")

    def test_off_and_discarded_drafts_are_not_sent(self) -> None:
        self.mode("off")
        self.assertIn("꺼져 있다", self.send()[1])
        self.mode("batch")
        self.assertEqual(self.run_feedback("discard", "F1"), (0, "feedback: F1을(를) 버렸다\n"))
        self.assertEqual(self.state(), "버림")
        self.assertIn("이미 '버림'", self.send()[1])
        self.assertEqual(self.calls, [])


class RejectionFixTest(_FeedbackCase):
    """@doc: knowledge/semantic/design/Learning.md#145-거르기-검사"""

    def problems(self, text: str) -> list[tuple[str, str]]:
        self.run_feedback("edit", "F1", "--field", "proposal", stdin=text)
        draft = read_draft(self.root / ".git/projinit/feedback/F1.md")
        return [(kind, value) for field, _, kind, value in find_problems(load_project(self.root), draft) if field == "proposal"]

    def test_short_korean_git_name(self) -> None:
        self.git("config", "user.name", "홍길")
        self.ready_draft()
        self.assertIn(("git 설정의 이름·이메일", "홍길"), self.problems("홍길이 고쳤다"))
        self.git("config", "user.name", "t")
        self.assertEqual(self.problems("test 결과"), [])
        self.assertIn(("git 설정의 이름·이메일", "t"), self.problems("t가 고쳤다"))

    def test_more_key_shapes(self) -> None:
        self.ready_draft()
        jwt = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9"
        self.assertEqual(self.problems(f"토큰 {jwt}.x"), [("키 모양 문자열", jwt)])
        self.assertEqual(self.problems("b64url Ab3_Cd4-Ef5_Gh6-Ij7_Kl8-Mn9_Op0-Qr1"), [("키 모양 문자열", "Ab3_Cd4-Ef5_Gh6-Ij7_Kl8-Mn9_Op0-Qr1")])
        for key in ("glpat-abc123", "AIzaSyA1b2C3d4E5f6", "sk_live_abc", "sk_test_abc", "rk_live_abc", "xoxa-1", "xapp-1", "xoxs-1"):
            self.assertIn(("키 모양 문자열", key), self.problems(f"값 {key} 끝"), key)

    def test_more_absolute_paths(self) -> None:
        self.ready_draft()
        for path in ("/Volumes/disk/x", "/opt/app", "/mnt/c/x", "/srv/www", "/data/db", "$HOME/x", "${HOME}/x", "%USERPROFILE%\\x", "\\\\server\\share\\x", "/users/kim/x"):
            self.assertEqual(self.problems(f"경로 {path}"), [("절대 경로", path)], path)

    def test_every_remote_path_step(self) -> None:
        self.assertEqual(remote_names("git@gitlab.com:group/sub/team/app.git"), ["group", "sub", "team", "app"])
        self.assertEqual(remote_names("https://gitlab.example.com/group/sub/app"), ["group", "sub", "app"])
        self.assertEqual(remote_names("ssh://git@host:2222/org/repo.git"), ["org", "repo"])
        self.assertEqual(remote_names("/srv/git/local-repo.git"), ["local-repo"])
        self.git("remote", "add", "lab", "git@gitlab.com:bigcorp/hidden-team/tool.git")
        self.ready_draft()
        self.assertEqual(self.problems("hidden-team의 일"), [("프로젝트 이름", "hidden-team")])


class DraftStateFixTest(_FeedbackCase):
    """@doc: knowledge/semantic/design/Learning.md#143-초안-파일"""

    def test_notice_only_for_new_drafts(self) -> None:
        project = load_project(self.root)
        report_signals(project, [("check-fail", _KEY, "x")] * 2)
        self.assertIn("초안 F1", report_signals(project, [("check-fail", _KEY, "x")]))
        with mock.patch.object(feedback, "feedback_candidates", return_value=feedback_candidates(project)):
            self.assertEqual(feedback.feedback_notice(project, [("check-fail", _KEY, 3)]), "")
        self.assertEqual(len(list_drafts(self.root)), 1)

    def test_link_state_can_be_handled_again(self) -> None:
        self.ready_draft()
        with mock.patch.object(feedback.shutil, "which", return_value=None):
            self.assertEqual(self.run_feedback("send", "F1")[0], 0)
        path = self.root / ".git/projinit/feedback/F1.md"
        self.assertEqual(read_draft(path).state, "링크")
        self.assertEqual(self.run_feedback("edit", "F1", "--field", "proposal", stdin="고침")[0], 0)
        with mock.patch.object(feedback.shutil, "which", return_value=None):
            self.assertEqual(self.run_feedback("send", "F1")[0], 0)
        self.assertEqual(self.run_feedback("discard", "F1")[0], 0)
        self.assertEqual(read_draft(path).state, "버림")
        self.assertIn("이미 '버림'", self.run_feedback("discard", "F1")[1])

    def test_mark_lines_in_input_do_not_overwrite_other_fields(self) -> None:
        self.ready_draft()
        text = "앞\n<!-- field: symptom -->\n덮어쓰기\n\\역슬래시 줄"
        self.run_feedback("edit", "F1", "--field", "proposal", stdin=text)
        draft = read_draft(self.root / ".git/projinit/feedback/F1.md")
        self.assertEqual(draft.fields["proposal"], text)
        self.assertEqual(draft.fields["symptom"], "문서 링크 검사가 옳은 링크를 깨졌다고 한다.")
        self.assertIn("<!-- field: symptom -->\n덮어쓰기", issue_body(draft))


class TitleTest(_FeedbackCase):
    """@doc: knowledge/semantic/design/Learning.md#146-보내기"""

    def test_prefix_in_the_title_field_is_not_doubled(self) -> None:
        self.ready_draft()
        self.run_feedback("edit", "F1", "--field", "title", stdin="[개선 보고] 깨진 링크 오탐")
        self.assertTrue(self.run_feedback("show", "F1")[1].startswith("제목: [개선 보고] 깨진 링크 오탐\n"))
        calls: list[list[str]] = []

        def fake(args: list[str], stdin: str = "") -> subprocess.CompletedProcess[str]:
            if args[0] != "gh":
                return subprocess.run(args, input=stdin, capture_output=True, encoding="utf-8")
            calls.append(args)
            return subprocess.CompletedProcess(args, 0, "[]" if args[2] == "list" else "https://x/1\n", "")

        with mock.patch.object(feedback, "run_command", side_effect=fake), mock.patch.object(feedback.shutil, "which", return_value="/usr/bin/gh"):
            self.assertEqual(self.run_feedback("send", "F1")[0], 0)
        search, create = calls
        self.assertEqual(create[create.index("--title") + 1], "[개선 보고] 깨진 링크 오탐")
        self.assertEqual(search[search.index("--search") + 1], "깨진 링크 오탐")

    def test_link_title_is_not_doubled(self) -> None:
        self.ready_draft()
        self.run_feedback("edit", "F1", "--field", "title", stdin="[개선 보고]깨진 링크")
        with mock.patch.object(feedback.shutil, "which", return_value=None):
            link = self.run_feedback("send", "F1")[1].strip().splitlines()[-1]
        self.assertIn("title=%5B%EA%B0%9C%EC%84%A0%20%EB%B3%B4%EA%B3%A0%5D%20%EA%B9%A8%EC%A7%84", link)
        self.assertEqual(link.count("%5B%EA%B0%9C%EC%84%A0"), 1)
