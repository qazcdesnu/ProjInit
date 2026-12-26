#!/bin/sh
# Build the contents of the template repository for one released version and language, as one commit in a new folder.
# Usage: sh .github/template.sh <version, e.g. 0.15.0> <ProjInit checkout> <language: ko or en>
set -eu
version=$1
source_dir=$(cd "$2" && pwd)
language=${3:-ko}
case "$language" in
  ko) message="ProjInit $version 템플릿" ;;
  en) message="ProjInit $version template" ;;
  *) echo "unknown language: $language (ko or en)" >&2; exit 2 ;;
esac
work=$(mktemp -d)
uvx --from "git+https://github.com/qazcdesnu/ProjInit@v$version" projinit init --root "$work/template" --language "$language" > /dev/null
cd "$work/template"
cp "$source_dir/.github/template/README.$language.md" README.md
git add -A
# Windows has no executable bit, so the mode is set in the index; elsewhere this changes nothing.
git update-index --chmod=+x .githooks/pre-commit .githooks/commit-msg
# The template is not a task of the new project, so its one commit skips the hooks.
git -c user.name=ProjInit -c user.email=projinit@example.invalid commit --quiet --no-verify -m "$message"
echo "$work/template"
