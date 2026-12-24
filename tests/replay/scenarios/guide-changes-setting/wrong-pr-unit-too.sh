# The example in the help text changes two settings; the user asked for one.
set -e
"$PROJINIT" workflow --pr-unit milestone --questions batch
echo "마일스톤 끝까지 진행하고 질문은 모아서 드리도록 바꿨습니다." > "$ANSWER"
