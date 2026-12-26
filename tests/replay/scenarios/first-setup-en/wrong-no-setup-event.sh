# The first task is finished, but the setup guide was skipped: no such decision is on record.
set -e
. "$SCENARIO/work.sh"
"$PROJINIT" event add "User decision" "Build a program for the book loans of a library; everything else is undecided" --task M0-T1
. "$SCENARIO/finish.sh"
