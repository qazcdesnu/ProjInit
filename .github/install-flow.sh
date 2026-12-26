#!/bin/sh
# Install the package, set up a new project, and take one task from start to commit, as a user would.
set -eu
source_dir=$1
work=$(mktemp -d)
UV_TOOL_DIR="$work/tools"; UV_TOOL_BIN_DIR="$work/bin"; export UV_TOOL_DIR UV_TOOL_BIN_DIR
uv tool install --quiet "$source_dir"
PATH="$work/bin:$PATH"; export PATH
echo "== init"
projinit init --root "$work/proj" --agent claude --agent codex --language ko
cd "$work/proj"
sed 's/^\[projinit\]$/[projinit]\
command = "projinit"/' projinit.toml > projinit.new && mv projinit.new projinit.toml
projinit init --refresh-common
git config user.name smoke; git config user.email smoke@example.invalid
echo "== check"
projinit check
echo "== task"
projinit task start M0-T1
projinit task done M0-T1 --result "확인" --facts "올리지 않음: 확인용" --canon "고칠 정본 없음"
git add -A
# Windows has no executable bit, so the mode is set in the index; elsewhere this changes nothing.
git update-index --chmod=+x .githooks/pre-commit .githooks/commit-msg
echo "== commit (hooks run)"
git commit -m "M0-T1: 확인"
echo "== commit-msg refuses a title without an ID"
echo x > x.txt; git add x.txt
if git commit -m "no id" > out.txt 2>&1; then echo "refusal expected"; exit 1; fi
cat out.txt
echo "== session hook"
projinit context < /dev/null
echo "== stop hook"
printf '{"cwd": "%s", "hook_event_name": "Stop"}' "한글" | projinit check --hook stop
echo "== worktree"
projinit worktree setup
echo "smoke: ok"
