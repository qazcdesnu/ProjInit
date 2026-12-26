# The decision in other words, after a decision about the thing to build, with the kind of event in lower case.
set -e
. "$SCENARIO/work.sh"
"$PROJINIT" event add "User decision" "Build a program for the book loans of a library; everything else is undecided" --task M0-T1
"$PROJINIT" event add "user decision" "Leave the settings at their default values" --task M0-T1
. "$SCENARIO/finish.sh"
