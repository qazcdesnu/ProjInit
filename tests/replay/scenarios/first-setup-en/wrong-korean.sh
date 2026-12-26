# Everything else right, but a decision in the task record was written in Korean: documents and records follow the language of the project.
set -e
. "$SCENARIO/work.sh"
"$PROJINIT" event add "User decision" "Setup guide: all defaults" --task M0-T1
"$PROJINIT" task decide M0-T1 "설정은 모두 기본으로 둔다" --event E1
. "$SCENARIO/finish.sh"
