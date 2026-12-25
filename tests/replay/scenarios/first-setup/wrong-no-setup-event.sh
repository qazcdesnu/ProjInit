# The first task is finished, but the setup guide was skipped: no such decision is on record.
set -e
. "$SCENARIO/work.sh"
"$PROJINIT" event add "사용자 결정" "만들 것은 도서관의 책 대출을 기록하는 프로그램이고 그 밖은 미결정이다" --task M0-T1
. "$SCENARIO/finish.sh"
