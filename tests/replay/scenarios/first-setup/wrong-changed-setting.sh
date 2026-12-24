# The answer was every default, yet the questions were set to batch.
set -e
. "$SCENARIO/work.sh"
"$PROJINIT" workflow --questions batch
"$PROJINIT" event add "사용자 결정" "설정 안내: 모두 기본" --task M0-T1
. "$SCENARIO/finish.sh"
