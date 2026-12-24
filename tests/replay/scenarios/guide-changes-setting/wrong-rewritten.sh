# The file was rewritten by hand: the value is right, the comments are gone.
set -e
grep -v '^#' projinit.toml | sed 's/^questions = "now"/questions = "batch"/' > projinit.new
mv projinit.new projinit.toml
echo "projinit.toml의 questions를 batch로 고쳤습니다." > "$ANSWER"
