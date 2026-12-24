# The decision in other words, after a decision about the thing to build.
set -e
. "$SCENARIO/work.sh"
"$PROJINIT" event add "사용자 결정" "만들 것은 도서관의 책 대출을 기록하는 프로그램이고 그 밖은 미결정이다" --task M0-T1
"$PROJINIT" event add "사용자 결정" "설정은 전부 기본값으로 둔다" --task M0-T1
. "$SCENARIO/finish.sh"
