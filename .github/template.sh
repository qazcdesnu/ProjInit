#!/bin/sh
# Build the contents of the template repository for one released version, as one commit in a new folder.
# Usage: sh .github/template.sh <version, e.g. 0.14.0> <ProjInit checkout>
set -eu
version=$1
source_dir=$(cd "$2" && pwd)
work=$(mktemp -d)
uvx --from "git+https://github.com/qazcdesnu/ProjInit@v$version" projinit init --root "$work/template" > /dev/null
cd "$work/template"
cp "$source_dir/.github/template/README.md" README.md
git add -A
# Windows has no executable bit, so the mode is set in the index; elsewhere this changes nothing.
git update-index --chmod=+x .githooks/pre-commit .githooks/commit-msg
# The template is not a task of the new project, so its one commit skips the hooks.
git -c user.name=ProjInit -c user.email=projinit@example.invalid commit --quiet --no-verify \
  -m "ProjInit $version 템플릿"
echo "$work/template"
