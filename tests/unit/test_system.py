"""Tests for the operating system helpers and the rules that keep file and process text the same everywhere.

@doc: knowledge/semantic/design/Package.md#10-운영체제
"""

import ast
import io
import os
import shutil
import subprocess
import sys
import unittest
from pathlib import Path
from unittest import mock

from projinit import check_hooks, doclib, system
from projinit.check_docs import check_links
from projinit.check_materials import check_private
from projinit.check_pointers import check_doc_pointers
from projinit.code_index import index_module
from projinit.config import load_project
from projinit.run_checks import CHECKS, run_all
from tests.support import RepoTestCase

_REPO = Path(__file__).resolve().parents[2]


def _windows() -> mock._patch:
    return mock.patch("projinit.system.is_windows", return_value=True)


def _done(returncode: int, stdout: str = "") -> subprocess.CompletedProcess:
    return subprocess.CompletedProcess([], returncode, stdout, "")


class StreamTest(unittest.TestCase):
    """@doc: knowledge/semantic/design/Package.md#10-운영체제"""

    def test_streams_become_utf8_and_keep_their_error_handling(self) -> None:
        raw = {name: io.BytesIO("가".encode()) for name in ("stdin", "stdout", "stderr")}
        streams = {name: io.TextIOWrapper(data, encoding="cp1252", errors="backslashreplace") for name, data in raw.items()}
        with mock.patch.multiple(sys, **streams):
            system.use_utf8_streams()
            self.assertEqual(sys.stdin.read(), "가")
            self.assertEqual({stream.errors for stream in streams.values()}, {"backslashreplace"})
            print("나", end="", flush=True)
        self.assertEqual(raw["stdout"].getvalue(), "나".encode())

    def test_replaced_streams_are_left_alone(self) -> None:
        with mock.patch.multiple(sys, stdin=None, stdout=io.StringIO(), stderr=io.StringIO()):
            system.use_utf8_streams()

    def test_command_line_writes_utf8_on_another_system_encoding(self) -> None:
        env = {**os.environ, "PYTHONIOENCODING": "cp1252", "PYTHONUTF8": "0"}
        shown = subprocess.run([sys.executable, "-m", "projinit.cli", "check", "--help"], capture_output=True, env=env)
        self.assertEqual(shown.returncode, 0, shown.stderr)
        self.assertIn("스테이징한 내용", shown.stdout.decode("utf-8"))


class CheckEnvironmentTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Package.md#10-운영체제"""

    def test_only_the_checkers_get_the_utf8_environment(self) -> None:
        self.write("projinit.toml", "[check]\ncommands = ['echo \"[$PYTHONIOENCODING]\"', 'printf \"\\377\"']\n")
        with mock.patch.dict(os.environ, {"PYTHONIOENCODING": "cp1252"}):
            results = run_all(load_project(self.root))
        checkers, (shown, broken) = results[: len(CHECKS)], results[len(CHECKS) :]
        self.assertFalse([result.output for result in checkers if "UnicodeEncodeError" in result.output])
        self.assertTrue(any("없음" in result.output for result in checkers))
        self.assertEqual((shown.output, broken.output), ("[cp1252]\n", "\N{REPLACEMENT CHARACTER}"))


class ShellTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Package.md#10-운영체제"""

    def test_other_systems_keep_the_system_shell(self) -> None:
        with mock.patch("projinit.system.is_windows", return_value=False):
            self.assertEqual(system.find_sh(), "sh")
            self.assertEqual(system.shell_arguments("true"), {"args": "true", "shell": True, "env": None})

    def test_windows_uses_sh_on_path_then_the_git_folder(self) -> None:
        with _windows(), mock.patch("projinit.system.shutil.which", return_value="C:/tools/sh.EXE"):
            self.assertEqual(system.find_sh(), "C:/tools/sh.EXE")
        core = self.root / "Git/mingw64/libexec/git-core"
        inner = self.write("Git/usr/bin/sh.exe", "")
        with _windows(), mock.patch("projinit.system.shutil.which", return_value=None), mock.patch(
            "projinit.system.subprocess.run", return_value=_done(0, f"{core.as_posix()}\n")
        ):
            self.assertEqual(system.find_sh(), str(inner))
            outer = self.write("Git/bin/sh.exe", "")
            self.assertEqual(system.find_sh(), str(outer))

    def test_windows_without_sh_uses_the_system_shell(self) -> None:
        for outcome in ({"side_effect": FileNotFoundError()}, {"return_value": _done(1)}):
            with _windows(), mock.patch("projinit.system.shutil.which", return_value=None), mock.patch(
                "projinit.system.subprocess.run", **outcome
            ):
                self.assertIsNone(system.find_sh())
                self.assertEqual(system.shell_arguments("dir"), {"args": "dir", "shell": True, "env": None})

    def test_windows_command_reaches_sh_unchanged(self) -> None:
        # The arguments built for Windows also run here, so what the command means can be compared.
        command = "printf '%s|' \"a \\\\ b\" 'c\"d' '\\n' 가; echo \"[$PROJINIT_SHELL_COMMAND]\"; exit 3"
        with _windows(), mock.patch("projinit.system.find_sh", return_value=shutil.which("sh")):
            arguments = system.shell_arguments(command)
        self.assertFalse(arguments["shell"])
        shown = subprocess.run(**arguments, capture_output=True, encoding="utf-8")
        self.assertEqual((shown.returncode, shown.stdout), (3, "a \\ b|c\"d|\\n|가|[]\n"))


class EndProcessTreeTest(unittest.TestCase):
    """@doc: knowledge/semantic/design/Package.md#10-운영체제"""

    def test_windows_uses_taskkill(self) -> None:
        for outcome, killed in (({"return_value": _done(0)}, 0), ({"return_value": _done(128)}, 1), ({"side_effect": FileNotFoundError()}, 1)):
            process = mock.Mock(pid=42)
            with _windows(), mock.patch("projinit.system.subprocess.run", **outcome) as run:
                system.end_process_tree(process)
            self.assertEqual(run.call_args.args[0], ["taskkill", "/PID", "42", "/T", "/F"])
            self.assertEqual(process.kill.call_count, killed)
            process.wait.assert_called_once_with()


class HookModeTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Package.md#10-운영체제"""

    def git(self, *args: str) -> None:
        subprocess.run(["git", "-C", str(self.root), *args], check=True, capture_output=True)

    def messages(self) -> list[str]:
        with _windows():
            return [problem.message for problem in check_hooks.check_pre_commit(load_project(self.root), "run")]

    def test_windows_reads_the_mode_from_the_index(self) -> None:
        self.write(".githooks/pre-commit", "#!/bin/sh\nrun\n").chmod(0o644)
        self.assertEqual(self.messages(), [])
        self.git("init", "-q")
        self.assertEqual(self.messages(), [])
        self.git("add", "-A")
        self.git("update-index", "--chmod=-x", ".githooks/pre-commit")
        self.assertEqual(
            self.messages(), ["pre-commit hook에 실행 권한 없음 (git update-index --chmod=+x .githooks/pre-commit)"]
        )
        self.git("update-index", "--chmod=+x", ".githooks/pre-commit")
        self.assertEqual(self.messages(), [])


class PathTest(RepoTestCase):
    """@doc: knowledge/semantic/design/Package.md#10-운영체제"""

    def test_shown_paths_use_slashes(self) -> None:
        from pathlib import PureWindowsPath

        root = PureWindowsPath("C:\\work\\repo")
        self.assertEqual(doclib.display_path(root / "src\\a.py", root), "src/a.py")
        self.assertEqual(doclib.display_path(PureWindowsPath("D:\\x\\a.py"), root), "D:/x/a.py")

    def test_case_is_caught_when_resolving_corrects_it(self) -> None:
        self.write("knowledge/index.md", "# 인덱스\n")
        rule = self.write("knowledge/Rule.md", "# R\n\n[i](INDEX.md) [self](#r)\n")
        if not (self.root / "knowledge/INDEX.md").exists():
            self.skipTest("a file system that tells case apart has no such file")
        module = self.write("src/a.py", '"""@doc: knowledge/rule.md#r"""\n')
        original = Path.resolve
        real = {path.as_posix().lower(): path for path in self.root.rglob("*")}

        def resolve(path: Path, strict: bool = False) -> Path:
            found = original(path, strict)
            return real.get(found.as_posix().lower(), found)

        with mock.patch.object(Path, "resolve", resolve):
            project = load_project(self.root)
            links = [problem.message for problem in check_links(project) if problem.path == rule]
            pointers = [problem.message for problem in check_doc_pointers(self.root, {module: index_module(module, self.root)})]
        self.assertEqual(links, ["링크 대상의 대소문자가 다름: INDEX.md (실제: knowledge/index.md)"])
        self.assertEqual(pointers, ["근거 문서의 대소문자가 다름: knowledge/rule.md (실제: knowledge/Rule.md)"])

    def test_private_names_reach_git_as_bytes(self) -> None:
        subprocess.run(["git", "init", "-q", str(self.root)], check=True)
        self.write(".gitignore", "/private/\n")
        self.write("private/계약 1.txt", "x\n")
        self.write("private/b.txt", "x\n")
        with mock.patch("projinit.check_materials.subprocess.run", wraps=subprocess.run) as run:
            self.assertEqual(check_private(load_project(self.root)), [])
        self.assertEqual(run.call_args.kwargs["input"], "private/b.txt\0private/계약 1.txt".encode())


class PortableSourceTest(unittest.TestCase):
    """@doc: knowledge/semantic/design/Package.md#10-운영체제"""

    def calls(self, folder: str) -> list[tuple[str, str, dict[str, ast.expr]]]:
        found = []
        for path in sorted((_REPO / folder).rglob("*.py")):
            for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
                if isinstance(node, ast.Call):
                    name = node.func.attr if isinstance(node.func, ast.Attribute) else getattr(node.func, "id", "")
                    found.append((f"{path.name}:{node.lineno}", name, {word.arg: word.value for word in node.keywords if word.arg}))
        return found

    def test_text_always_names_its_encoding(self) -> None:
        for folder in ("src/projinit", "tests"):
            calls = self.calls(folder)
            self.assertTrue(calls)
            missing = [where for where, name, words in calls if name in ("read_text", "write_text", "open") and "encoding" not in words]
            missing += [where for where, _, words in calls if isinstance(words.get("text"), ast.Constant) and words["text"].value is True]
            self.assertEqual(missing, [], folder)

    def test_files_are_always_written_with_lf(self) -> None:
        missing = [
            where
            for where, name, words in self.calls("src/projinit")
            if name == "write_text" and not (isinstance(words.get("newline"), ast.Constant) and words["newline"].value == "\n")
        ]
        self.assertEqual(missing, [])


if __name__ == "__main__":
    unittest.main()
