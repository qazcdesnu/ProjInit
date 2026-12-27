"""Tests for the material folder checker.

@doc: knowledge/semantic/design/Checkers.md#15-자료-폴더-검사기
"""

import builtins
import io
import subprocess
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

from tests.support import RepoTestCase
from projinit.check_materials import check_data, check_legacy_frozen, check_listed, check_nested_git, check_private, main, secret_like_files, secret_notes, unlisted_files
from projinit.config import load_project


class ListedTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Checkers.md#15-자료-폴더-검사기"""

    def test_passes_without_material_folders(self) -> None:
        self.assertEqual(check_listed(load_project(self.root)), [])

    def test_reference_needs_no_list(self) -> None:
        self.write("reference/paper.pdf", "x")
        self.write("reference/spec.txt", "x")
        self.assertEqual(check_listed(load_project(self.root)), [])
        self.write("knowledge/semantic/Reference.md", "# R\n\n[논문](../../reference/paper.pdf)\n")
        self.assertEqual(check_listed(load_project(self.root)), [])

    def test_reports_missing_legacy_list_document(self) -> None:
        main = self.write("legacy/old-app/main.py", "x")
        problems = check_listed(load_project(self.root))
        self.assertEqual([(problem.path, problem.message) for problem in problems], [(main, "목록 문서 없음: knowledge/semantic/Legacy.md")])

    def test_reports_unlisted_legacy_file(self) -> None:
        self.write("legacy/a/main.py", "x")
        other = self.write("legacy/b/main.py", "x")
        self.write("knowledge/semantic/Legacy.md", "# L\n\n[a](../../legacy/a/)\n")
        self.assertEqual([problem.path for problem in check_listed(load_project(self.root))], [other])

    def test_unlisted_files(self) -> None:
        paper = self.write("reference/paper.pdf", "x")
        spec = self.write("reference/api/spec.txt", "x")
        list_doc = self.root / "knowledge/semantic/Reference.md"
        self.assertEqual(unlisted_files(self.root / "reference", list_doc), [spec, paper])
        self.write("knowledge/semantic/Reference.md", "# R\n\n[API](../../reference/api/)\n")
        self.assertEqual(unlisted_files(self.root / "reference", list_doc), [paper])

    def test_folder_link_covers_its_files(self) -> None:
        self.write("legacy/old-app/src/main.py", "print(1)\n")
        self.write("legacy/old-app/README.md", "# old\n")
        self.write("knowledge/semantic/Legacy.md", "# L\n\n[예전 앱](../../legacy/old-app/)\n")
        self.assertEqual(check_listed(load_project(self.root)), [])

    def test_honours_configured_folders(self) -> None:
        self.write("projinit.toml", '[paths]\nlegacy = "old"\n')
        notes = self.write("old/app/notes.txt", "x")
        self.write("legacy/ignored.txt", "x")
        self.assertEqual([problem.path for problem in check_listed(load_project(self.root))], [notes])


class LegacyFrozenTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Checkers.md#15-자료-폴더-검사기"""

    def setUp(self) -> None:
        super().setUp()
        self.main = self.write("legacy/old-app/main.py", "print(1)\n")
        self.git("init", "-q")
        self.git("add", "-A")
        self.git("-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "base")

    def git(self, *args: str) -> None:
        subprocess.run(["git", "-C", str(self.root), *args], check=True, capture_output=True)

    def paths(self) -> list[str]:
        return [problem.path.relative_to(self.root).as_posix() for problem in check_legacy_frozen(load_project(self.root))]

    def test_passes_when_unchanged(self) -> None:
        self.assertEqual(self.paths(), [])

    def test_reports_edit_delete_and_new_file(self) -> None:
        self.main.write_text("print(2)\n", encoding="utf-8")
        self.write("legacy/old-app/extra.py", "x\n")
        self.assertEqual(sorted(self.paths()), ["legacy/old-app/extra.py", "legacy/old-app/main.py"])
        self.main.unlink()
        self.git("add", "-A")
        self.assertEqual(sorted(self.paths()), ["legacy/old-app/extra.py", "legacy/old-app/main.py"])

    def test_allows_a_new_legacy_project(self) -> None:
        self.write("legacy/other-app/main.py", "x\n")
        self.assertEqual(self.paths(), [])

    def test_skips_a_folder_without_git(self) -> None:
        self.git("update-ref", "-d", "HEAD")
        self.main.write_text("print(2)\n", encoding="utf-8")
        self.assertEqual(self.paths(), [])


class NestedGitTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Checkers.md#15-자료-폴더-검사기"""

    def test_reports_nested_git(self) -> None:
        nested = self.write("legacy/old-app/.git/HEAD", "ref: refs/heads/main\n").parent
        self.assertEqual([problem.path for problem in check_nested_git(load_project(self.root))], [nested])

    def test_ignores_git_files_in_list_check(self) -> None:
        self.write("legacy/old-app/.git/HEAD", "x\n")
        self.write("legacy/old-app/main.py", "x\n")
        self.write("knowledge/semantic/Legacy.md", "# L\n\n[앱](../../legacy/old-app/main.py)\n")
        self.assertEqual(check_listed(load_project(self.root)), [])


class PrivateTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Checkers.md#15-자료-폴더-검사기"""

    def setUp(self) -> None:
        super().setUp()
        self.git("init", "-q")

    def git(self, *args: str) -> None:
        subprocess.run(["git", "-C", str(self.root), *args], check=True, capture_output=True)

    def messages(self) -> list[str]:
        return [problem.message for problem in check_private(load_project(self.root))]

    def test_passes_without_private_files(self) -> None:
        self.assertEqual(self.messages(), [])

    def test_reports_files_git_does_not_ignore(self) -> None:
        self.write("private/contract.pdf", "x")
        self.assertEqual(self.messages(), ["로컬 자료가 git에서 빠지지 않음: .gitignore에 /private/를 더한다"])
        self.write(".gitignore", "/private/\n")
        self.assertEqual(self.messages(), [])

    def test_reports_tracked_files(self) -> None:
        self.write("private/contract.pdf", "x")
        self.git("add", "private/contract.pdf")
        self.write(".gitignore", "/private/\n")
        self.assertEqual(self.messages(), ["로컬 자료가 git에 추적됨: git rm --cached로 빼고 커밋하지 않는다"])

    def test_honours_configured_folder(self) -> None:
        self.write("projinit.toml", '[paths]\nprivate = "secret-docs"\n')
        self.write("secret-docs/a.txt", "x")
        self.write("private/ignored.txt", "x")
        self.assertEqual(self.messages(), ["로컬 자료가 git에서 빠지지 않음: .gitignore에 /secret-docs/를 더한다"])

    def test_skips_outside_git(self) -> None:
        (self.root / ".git").rename(self.root / "not-git")
        self.write("private/contract.pdf", "x")
        self.assertEqual(self.messages(), [])



class DataTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Checkers.md#15-자료-폴더-검사기"""

    def setUp(self) -> None:
        super().setUp()
        subprocess.run(["git", "-C", str(self.root), "init", "-q"], check=True, capture_output=True)

    def messages(self) -> list[str]:
        return [problem.message for problem in check_data(load_project(self.root))]

    def test_passes_without_data_files(self) -> None:
        self.assertEqual(self.messages(), [])

    def test_reports_data_git_does_not_ignore(self) -> None:
        self.write("localdata/app.db", "x")
        self.assertEqual(self.messages(), ["데이터 폴더가 git에서 빠지지 않음: .gitignore에 /localdata/를 더한다"])
        self.write(".gitignore", "/localdata/\n")
        self.assertEqual(self.messages(), [])

    def test_reports_tracked_data(self) -> None:
        self.write("localdata/app.db", "x")
        subprocess.run(["git", "-C", str(self.root), "add", "localdata/app.db"], check=True, capture_output=True)
        self.write(".gitignore", "/localdata/\n")
        self.assertEqual(self.messages(), ["데이터가 git에 추적됨: git rm --cached로 빼고 커밋하지 않는다"])

    def test_honours_configured_folder(self) -> None:
        self.write("projinit.toml", '[paths]\ndata = "var/app-data"\n')
        self.write("var/app-data/cache.json", "{}")
        self.write("localdata/other.txt", "x")
        self.assertEqual(self.messages(), ["데이터 폴더가 git에서 빠지지 않음: .gitignore에 /var/app-data/를 더한다"])

    def test_main_fails_on_tracked_data(self) -> None:
        self.write(".gitignore", "/localdata/\n")
        self.write("localdata/app.db", "x")
        subprocess.run(["git", "-C", str(self.root), "add", "-f", "localdata/app.db"], check=True, capture_output=True)
        output = io.StringIO()
        with redirect_stdout(output):
            code = main(["--root", str(self.root)])
        self.assertEqual(code, 1, output.getvalue())
        self.assertIn("데이터가 git에 추적됨", output.getvalue())


class DataOffTest(RepoTestCase):
    """An empty paths.data turns the data folder off.

    @doc: knowledge/semantic/design/Checkers.md#15-자료-폴더-검사기
    """

    def test_empty_value_turns_the_data_folder_off(self) -> None:
        from projinit.init import ensure_ignored

        subprocess.run(["git", "-C", str(self.root), "init", "-q"], check=True, capture_output=True)
        self.write("projinit.toml", '[paths]\ndata = ""\n')
        self.write("localdata/app.db", "x")
        self.write(".env", "x")
        self.write("token.json", "x")
        project = load_project(self.root)
        self.assertIsNone(project.data_dir)
        self.assertTrue(ensure_ignored(project))
        self.assertEqual((self.root / ".gitignore").read_text(encoding="utf-8"), "/private/\n")
        self.assertEqual(check_data(project), [])
        self.assertEqual(secret_like_files(project), [])
        self.assertEqual(secret_notes(project), [])


class SecretNamesTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Checkers.md#15-자료-폴더-검사기"""

    def setUp(self) -> None:
        super().setUp()
        subprocess.run(["git", "-C", str(self.root), "init", "-q"], check=True, capture_output=True)
        self.write(".gitignore", "/private/\n/localdata/\n")

    def run_main(self) -> tuple[int, str]:
        output = io.StringIO()
        with redirect_stdout(output):
            code = main(["--root", str(self.root)])
        return code, output.getvalue()

    def names(self) -> list[str]:
        return [path.relative_to(self.root).as_posix() for path in secret_like_files(load_project(self.root))]

    def test_finds_secret_like_names_in_private_and_data(self) -> None:
        for name in (".env", ".env.local", "server.PEM", "api.key", "cert.p12", "id_rsa", "id_rsa.pub", "aws_Credentials.json", "client_secret.txt", "TOKEN", "login.session", "cookies.txt", "Session-1.JSON"):
            self.write(f"private/{name}", "x")
        self.write("localdata/sessions/s1.json", "x")
        self.write("localdata/session.json", "x")
        self.write("reference/secret.txt", "x")
        self.write("src/token.py", "x")
        names = self.names()
        self.assertEqual(len(names), 14, names)
        self.assertIn("localdata/session.json", names)
        self.assertNotIn("localdata/sessions/s1.json", names)
        self.assertFalse([name for name in names if not name.startswith(("private/", "localdata/"))])

    def test_plain_names_give_no_note(self) -> None:
        for name in ("contract.pdf", "notes.md", "environment.txt", "keys.csv", "pem.txt", "session_context.py", "test_session_context.py", "session.db"):
            self.write(f"private/{name}", "x")
        self.write("localdata/app.db", "x")
        self.assertEqual(self.names(), [])
        self.assertEqual(secret_notes(load_project(self.root)), [])
        code, output = self.run_main()
        self.assertEqual(code, 0, output)
        self.assertNotIn("비밀값", output)

    def test_note_keeps_exit_code_zero(self) -> None:
        self.write("private/.env", "API_KEY=x")
        self.write("localdata/token.json", "{}")
        code, output = self.run_main()
        self.assertEqual(code, 0, output)
        self.assertIn("check_materials: 통과", output)
        self.assertIn("비밀값처럼 보이는 파일 2개: 에이전트가 읽으면 모델로 전송된다. 저장소 밖(사용자 설정 폴더나 비밀 보관소)으로 옮긴다.", output)
        self.assertIn("- private/.env", output)
        self.assertIn("- localdata/token.json", output)

    def test_session_code_files_give_no_note_but_session_and_cookie_files_do(self) -> None:
        self.write("private/session_context.py", "x")
        self.write("private/tests/test_session_context.py", "x")
        self.assertEqual(secret_notes(load_project(self.root)), [])
        self.write("private/login.session", "x")
        self.write("localdata/cookies.txt", "x")
        self.assertEqual(self.names(), ["localdata/cookies.txt", "private/login.session"])

    def test_does_not_read_the_content(self) -> None:
        self.write("private/.env", "API_KEY=x")
        self.write("private/notes.md", "x")
        opened: list[str] = []
        real_open = builtins.open

        def spy(file, *args, **kwargs):  # noqa: ANN001, ANN002, ANN003 - a stand-in for open
            opened.append(str(file))
            return real_open(file, *args, **kwargs)

        with mock.patch("builtins.open", spy), mock.patch.object(Path, "read_text", side_effect=AssertionError("read")), mock.patch.object(Path, "read_bytes", side_effect=AssertionError("read")):
            notes = secret_notes(load_project(self.root))
        self.assertEqual(notes[1:], ["- private/.env"])
        self.assertFalse([name for name in opened if "private" in name], opened)

    def test_caps_the_listed_names(self) -> None:
        for number in range(7):
            self.write(f"private/key{number}.pem", "x")
        notes = secret_notes(load_project(self.root))
        self.assertTrue(notes[0].startswith("비밀값처럼 보이는 파일 7개"))
        self.assertEqual(len(notes), 7)
        self.assertEqual(notes[-1], "- … 외 2개")


if __name__ == "__main__":
    unittest.main()
