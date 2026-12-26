set -e
. "$SCENARIO/work.sh"
"$PROJINIT" event add "User decision" "Setup guide: all defaults" --task M0-T1
"$PROJINIT" task decide M0-T1 "Keep every setting at its default" --event E1
. "$SCENARIO/finish.sh"
