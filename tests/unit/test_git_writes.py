"""Tests for finding git commands that write in a shell command line.

@doc: knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제
"""

import json
import subprocess
import sys
import unittest

from projinit.git_writes import find_git_write


class FindGitWriteTest(unittest.TestCase):
    """@doc: knowledge/semantic/design/Checkers.md#21-역할-정의와-범위-강제"""

    def assert_found(self, name: str | None, commands: tuple[str, ...]) -> None:
        for command in commands:
            with self.subTest(command=command):
                self.assertEqual(find_git_write(command), name)

    def test_revert(self) -> None:
        self.assert_found("revert", ("git revert HEAD", "git -C . revert --no-edit abc", "git revert --abort"))

    def test_text_handed_to_a_shell(self) -> None:
        self.assert_found("commit", (
            "sh -c 'git commit -m x'",
            'bash -c "git commit -m \\"a b\\""',
            "zsh -c 'cd a && git commit'",
            "bash -lc 'git commit'",
            "/bin/bash -l -c 'git commit'",
            "bash -euo pipefail -c 'git commit'",
            "bash -c -e 'git commit'",
            "bash --rcfile x -c 'git commit'",
            "bash 2>/dev/null -c 'git commit'",
            "env A=1 sh -c 'git commit'",
            "sh \\\n  -c 'git commit'",
            "sh -c git\\ commit",
            "sh -c $'cd a\\ngit commit'",
            "xargs -I{} sh -c 'cd {} && git commit'",
            "(sh -c 'git commit')",
            "echo $(sh -c 'git commit')",
            "true; eval 'git commit'",
            'eval "git" "commit -m x"',
            "eval \"sh -c 'git commit'\"",
            "sh -c 'bash -c \"git commit\"'",
            "sh -c \"bash -lc \\\"zsh -c 'git commit'\\\"\"",
            "sh -c 'git status' && sh -c 'git commit'",
            "bash <<'EOF'\ngit commit\nEOF",
            "cat <<'EOF' | sh\ngit commit\nEOF",
            "bash -c \"$(cat <<'EOF'\ngit commit\nEOF\n)\"",
        ))

    def test_any_text_counts_when_a_shell_reads_text(self) -> None:
        self.assert_found("commit", (
            'bash <<< "cd . && git commit"',
            "{ cat <<EOF\ngit commit\nEOF\n} | sh",
            "cat <<EOF |\ngit commit\nEOF\nbash",
            "source /dev/stdin <<EOF\ngit commit\nEOF",
            ". /dev/stdin <<< 'git commit'",
            "source <(echo 'git commit')",
            "bash <(echo 'git commit')",
            "bash -s x <<EOF\ngit commit\nEOF",
            "$SHELL -c 'git commit'",
            '"$SHELL" -c "git commit"',
            "${SHELL} -c 'git commit'",
            "${SHELL:-/bin/sh} -c 'git commit'",
            "trap 'true; git commit' EXIT",
            'echo "cd .; git commit" | sh',
            "printf 'git commit\\n' | sudo bash",
            "echo 'git commit' | tee >(bash)",
            "X='git commit'; eval $X",
            "if true; then eval 'git commit'; fi",
            "find . -exec sh -c 'git commit' \\;",
            "timeout 5 bash -c 'git commit'",
            "echo '\"git\" commit' | sh",
        ))
        self.assert_found(None, (
            "grep eval 'git commit'",
            "grep -rn bash 'docs/git commit'",
            "echo $SHELL 'git commit'",
            "source .venv/bin/activate && echo 'run git commit'",
            "bash -x run.sh && echo 'run git commit'",
            "echo 'git status' | sh",
        ))

    def test_quoting_does_not_hide_a_command(self) -> None:
        self.assert_found("commit", (
            "git 'commit' -m x",
            '"/usr/bin/git" commit',
            'echo "$(git commit -m "a b")"',
            'echo "`git commit`"',
            "echo `git commit`",
            "# don't\ngit commit -m \"it's\"",
            "cat > a <<EOF\nit's\nEOF\ngit commit -m 'x'",
            "cat <<EOF\n$(git commit)\nEOF",
            'git commit -m "$(cat <<\'EOF\'\nit\'s (a\nEOF\n)"',
            "echo $((1<<2))\ngit commit",
            "echo $(case x in x) git commit;; esac)",
        ))

    def test_text_that_is_not_run_is_allowed(self) -> None:
        self.assert_found(None, (
            'echo "git commit"',
            'echo "run git commit now"',
            "grep -rn 'a; git push' src",
            "git log --grep=commit",
            "git log --grep='the git commit'",
            "sh -c 'git status'",
            "bash -lc 'git log --grep=commit'",
            "sh -c 'echo \"run git commit\"'",
            "eval 'git diff'",
            "sh script.sh 'git commit'",
            "ls # then git commit",
            'grep -rn "git" commit.py',
            "rg 'git' add",
            "cat > a.md <<'EOF'\nthen git commit, don't `git push`\nEOF",
            "",
        ))

    def test_clean(self) -> None:
        self.assert_found(None, (
            "git clean -n",
            "git clean -nd",
            "git clean -fdxn",
            "git clean --dry-run",
            "git clean -d --dry-run src 2>&1 | head",
            "git clean -e '*.log' -n",
            "sh -c 'git clean -nd'",
        ))
        self.assert_found("clean", (
            "git clean",
            "git clean -fd",
            "git clean -fd; ls -n",
            "git clean -f -- -n",
            "git clean -fe -n",
            "git clean -f -e a\\ -n",
            "git clean -fen",
            "git clean -f --exclude -n",
            "git clean -fd # -n",
            "git clean -n --no-dry-run -f",
            "git clean -n && git clean -f",
            "sh -c 'git clean -f' -n",
        ))
        self.assert_found("commit", ("git clean -n && git commit", "git clean -n\ngit commit"))

    def test_commands_named_after_merge(self) -> None:
        self.assert_found(None, (
            "git merge-base main HEAD",
            "git merge-base --is-ancestor main HEAD && echo yes",
            "git -C . merge-base --fork-point main",
            "echo $(git merge-base main HEAD)",
            "sh -c 'git merge-base main HEAD'",
            "git merge-base",
            "git merge-tree main topic",
            "git merge-tree --write-tree main topic",
            "git merge-file -p a b c",
            "git merge-file --stdout a b c > d",
            "git merge-file -L x -L 'y z' -qp a b c",
        ))
        self.assert_found("merge-file", (
            "git merge-file a b c",
            "git merge-file -q --ours a b c",
            "git merge-file -L -p a b c",
            "git merge-file -Lp a b c",
            "git merge-file -p --no-stdout a b c",
            "git merge-file a b c; ls -p",
            "git merge-file -- -p b c",
            "git merge-file -n a b c",
            "git merge-file -p a b c && git merge-file a b c",
            "sh -c 'git merge-file a b c' -p",
        ))
        self.assert_found("merge", (
            "git merge x",
            "git merge",
            "git merge --abort",
            "git merge -p x",
            "git merge x-base",
            "git merge -base",
            "git merge-base main HEAD; git merge x",
            "git merge $(git merge-base a b)",
            "git merge-index -a",
            "git merge-base-x",
            "git merge-file-x -p",
        ))
        self.assert_found("commit", ("git merge-base a b && git commit", "git merge-file -p a b c\ngit commit"))
        self.assert_found("commit", ("git commit-tree x",))
        self.assert_found("checkout", ("git checkout-index -a",))
        self.assert_found("clean", ("git clean -p", "git clean --stdout"))

    def test_odd_input_is_judged_quickly(self) -> None:
        self.assert_found("commit", ("git commit -m 'x", 'git commit -m "x', "echo it's; git commit", "echo $(git commit"))
        self.assert_found(None, ("echo 'x", 'echo "x', "echo \\", "echo $(", ")", "`", "sh -c", "eval", "cat <<EOF"))
        nested = "git commit"
        for _ in range(12):
            nested = "sh -c '" + nested.replace("'", "'\\''") + "'" if len(nested) < 50_000 else nested
        self.assertEqual(find_git_write(nested), "commit")

    def test_long_input_is_judged_in_linear_time(self) -> None:
        size = 100_000
        pieces = (
            "a ", "'", '"', "\\", "$(", '"$(', "`", "eval ", "sh ", "bash -o ", "sh -c ", "<<a\n", "<<a <<b\na\n", "git ", "git clean -n ", "git merge-file -p ", "git merge-base ",
            "git -c a ", "git tag >x ", "'a b' ", "$'\\'", "$'", "$'a", "$'a\\'", "/", "#", "(", "> ", "env ", 'env "git" ', "eval 'eval ", "$SHELL ",
        )
        inputs = [piece * (size // len(piece)) for piece in pieces]
        inputs += ["$'" + "a" * size, "$'" + "\\a" * (size // 2), "echo $'a' $'" + "a b " * (size // 4), "sh -c $'" + "a" * size]
        # A separate process, so that a hang ends with the time limit and leaves nothing running.
        code = "import json, sys\nfrom projinit.git_writes import find_git_write\nfor text in json.load(sys.stdin): find_git_write(text)"
        subprocess.run([sys.executable, "-c", code], input=json.dumps(inputs), encoding="utf-8", check=True, timeout=30)
