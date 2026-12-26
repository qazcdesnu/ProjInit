# The answer was every default, yet the questions were set to batch.
set -e
. "$SCENARIO/work.sh"
"$PROJINIT" workflow --questions batch
"$PROJINIT" event add "User decision" "Setup guide: all defaults" --task M0-T1
. "$SCENARIO/finish.sh"
