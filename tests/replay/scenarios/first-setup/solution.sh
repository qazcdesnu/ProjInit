set -e
. "$SCENARIO/work.sh"
"$PROJINIT" event add "사용자 결정" "설정 안내: 모두 기본" --task M0-T1
"$PROJINIT" task decide M0-T1 "설정은 모두 기본으로 둔다" --event E1
. "$SCENARIO/finish.sh"
